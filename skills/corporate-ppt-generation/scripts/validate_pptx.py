#!/usr/bin/env python3
"""Cross-platform structural, brand, and editable-layer validator for Corporate PPTX decks.

Parses OOXML directly (pure Python stdlib — zero OS-specific dependencies) to catch:
  - Broken zip/OOXML structure
  - Canvas dimension mismatches against company-profile/brand-profile.json
  - Non-positive dimensions (w <= 0 or h <= 0) or negative coordinates (x < 0 or y < 0)
  - Out-of-bounds shapes extending past the slide canvas
  - Flattened full-slide screenshots on content slides (>85% area) or unjustified large images (>40%)
  - Missing editable text on content slides
  - Text runs below readable corporate typography floors (<7.5pt error, <9.0pt warning)
  - Placeholder strings and leaked execution metadata
  - Slide manifest mismatches (slide count, picture count, generation engine)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

EMU_PER_INCH = 914400.0
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}

FORBIDDEN_PATTERNS = [
    (re.compile(r"\blorem ipsum\b", re.IGNORECASE), "PLACEHOLDER_TEXT", "Lorem ipsum placeholder text found"),
    (re.compile(r"\bclick to add\b", re.IGNORECASE), "PLACEHOLDER_TEXT", "Default PowerPoint placeholder prompt found"),
    (re.compile(r"\b(TBD|TODO|FIXME|XXXX)\b"), "PLACEHOLDER_TEXT", "Unresolved placeholder token found"),
    (
        re.compile(r"\b(target_language|effective_language|language_overrides|allowed_foreign_terms)\b"),
        "METADATA_LEAK",
        "Internal prompt/language metadata leaked into visible slide text",
    ),
]


def emu_to_in(val: int) -> float:
    return round(val / EMU_PER_INCH, 3)


def get_sorted_slides(zf: zipfile.ZipFile) -> list[str]:
    slides = [
        name
        for name in zf.namelist()
        if re.fullmatch(r"ppt/slides/slide\d+\.xml", name)
    ]
    slides.sort(key=lambda n: int(re.search(r"slide(\d+)\.xml$", n).group(1)))
    return slides


def get_slide_size_in(zf: zipfile.ZipFile) -> tuple[float, float]:
    root = ET.fromstring(zf.read("ppt/presentation.xml"))
    sld_sz = root.find("p:sldSz", NS)
    if sld_sz is None:
        return 13.333, 7.5
    cx = int(sld_sz.attrib.get("cx", str(int(13.333 * EMU_PER_INCH))))
    cy = int(sld_sz.attrib.get("cy", str(int(7.5 * EMU_PER_INCH))))
    return emu_to_in(cx), emu_to_in(cy)


def extract_xfrm(el: ET.Element) -> tuple[float, float, float, float] | None:
    xfrm = el.find("p:spPr/a:xfrm", NS)
    if xfrm is None:
        xfrm = el.find("p:xfrm", NS)
    if xfrm is None:
        return None
    off = xfrm.find("a:off", NS)
    ext = xfrm.find("a:ext", NS)
    if off is None or ext is None:
        return None
    try:
        x = int(off.attrib["x"]) / EMU_PER_INCH
        y = int(off.attrib["y"]) / EMU_PER_INCH
        w = int(ext.attrib["cx"]) / EMU_PER_INCH
        h = int(ext.attrib["cy"]) / EMU_PER_INCH
        return (round(x, 3), round(y, 3), round(w, 3), round(h, 3))
    except (KeyError, ValueError):
        return None


def validate_deck(
    pptx_path: Path,
    manifest: dict[str, Any] | None,
    brand: dict[str, Any] | None,
) -> dict[str, Any]:
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    slide_summaries: list[dict[str, Any]] = []

    if not zipfile.is_zipfile(pptx_path):
        errors.append({"code": "INVALID_ZIP", "slide": 0, "message": "File is not a valid PPTX/ZIP archive."})
        return {"ok": False, "errors": errors, "warnings": warnings, "slides": []}

    with zipfile.ZipFile(pptx_path, "r") as zf:
        bad_file = zf.testzip()
        if bad_file:
            errors.append({"code": "CORRUPT_ZIP_ENTRY", "slide": 0, "message": f"Corrupt entry in archive: {bad_file}"})
            return {"ok": False, "errors": errors, "warnings": warnings, "slides": []}

        if "ppt/presentation.xml" not in zf.namelist():
            errors.append({"code": "MISSING_PRESENTATION_XML", "slide": 0, "message": "Missing ppt/presentation.xml."})
            return {"ok": False, "errors": errors, "warnings": warnings, "slides": []}

        slide_w, slide_h = get_slide_size_in(zf)
        slide_area = max(slide_w * slide_h, 0.01)

        if brand and "canvas" in brand:
            exp_w = float(brand["canvas"].get("width_in", slide_w))
            exp_h = float(brand["canvas"].get("height_in", slide_h))
            if abs(slide_w - exp_w) > 0.08 or abs(slide_h - exp_h) > 0.08:
                errors.append(
                    {
                        "code": "BRAND_CANVAS_MISMATCH",
                        "slide": 0,
                        "message": f"Canvas {slide_w}x{slide_h} in does not match brand profile {exp_w}x{exp_h} in.",
                    }
                )

        slide_files = get_sorted_slides(zf)
        if not slide_files:
            errors.append({"code": "NO_SLIDES", "slide": 0, "message": "Presentation contains 0 slides."})
            return {"ok": False, "errors": errors, "warnings": warnings, "slides": []}

        manifest_by_slide: dict[int, dict[str, Any]] = {}
        if manifest is not None:
            engine = str(manifest.get("generation_engine", "")).lower()
            if engine and engine not in ("pptxgenjs", "pptx-generator"):
                errors.append(
                    {
                        "code": "INVALID_GENERATION_ENGINE",
                        "slide": 0,
                        "message": f"generation_engine must be 'pptxgenjs', got '{engine}'.",
                    }
                )
            for item in manifest.get("slides", []):
                if "slide" in item:
                    manifest_by_slide[int(item["slide"])] = item
            if len(manifest_by_slide) != len(slide_files):
                errors.append(
                    {
                        "code": "MANIFEST_SLIDE_COUNT_MISMATCH",
                        "slide": 0,
                        "message": f"PPTX has {len(slide_files)} slides, but manifest lists {len(manifest_by_slide)}.",
                    }
                )

        for idx, sfile in enumerate(slide_files, start=1):
            try:
                root = ET.fromstring(zf.read(sfile))
            except ET.ParseError as exc:
                errors.append({"code": "XML_PARSE_ERROR", "slide": idx, "message": str(exc)})
                continue

            sp_tree = root.find(".//p:cSld/p:spTree", NS)
            if sp_tree is None:
                errors.append({"code": "MISSING_SPTREE", "slide": idx, "message": "Slide missing spTree."})
                continue

            m_entry = manifest_by_slide.get(idx, {})
            archetype = str(m_entry.get("archetype", "cover" if idx == 1 else ("closing" if idx == len(slide_files) else "content")))

            text_shapes = 0
            total_chars = 0
            tables = 0
            charts = 0
            pictures = 0
            min_font_pt: float | None = None

            # Inspect top-level shapes, pictures, graphicFrames (tables/charts), connectors
            for elem in list(sp_tree):
                tag = elem.tag.split("}")[-1]
                if tag in ("nvGrpSpPr", "grpSpPr"):
                    continue

                bbox = extract_xfrm(elem)
                if bbox is not None:
                    x, y, w, h = bbox
                    # Lines/connectors may have 0 height or 0 width along one axis
                    is_connector = tag == "cxnSp"
                    if is_connector:
                        if w < 0 or h < 0 or (w == 0 and h == 0):
                            errors.append(
                                {
                                    "code": "INVALID_CONNECTOR_GEOMETRY",
                                    "slide": idx,
                                    "message": f"Connector has invalid geometry: x={x}, y={y}, w={w}, h={h}",
                                }
                            )
                    else:
                        if w <= 0 or h <= 0:
                            errors.append(
                                {
                                    "code": "NON_POSITIVE_DIMENSION",
                                    "slide": idx,
                                    "message": f"Element <{tag}> has non-positive size: w={w}, h={h} (may corrupt PowerPoint).",
                                }
                            )
                    if x < -0.05 or y < -0.05:
                        errors.append(
                            {
                                "code": "NEGATIVE_COORDINATE",
                                "slide": idx,
                                "message": f"Element <{tag}> has negative coordinate: x={x}, y={y}.",
                            }
                        )
                    if x + w > slide_w + 0.15 or y + h > slide_h + 0.15:
                        warnings.append(
                            {
                                "code": "OUT_OF_CANVAS",
                                "slide": idx,
                                "message": f"Element <{tag}> extends outside canvas ({slide_w}x{slide_h}): bbox=({x}, {y}, {w}, {h}).",
                            }
                        )

                if tag == "pic":
                    pictures += 1
                    if bbox is not None:
                        _, _, w, h = bbox
                        ratio = (w * h) / slide_area
                        if archetype == "content" and ratio > 0.85:
                            errors.append(
                                {
                                    "code": "FULL_SLIDE_BACKGROUND_RISK",
                                    "slide": idx,
                                    "message": f"Content slide has image covering {round(ratio * 100, 1)}% of slide area (flattened slide risk).",
                                }
                            )
                        elif archetype == "content" and ratio > 0.40 and not m_entry.get("assets"):
                            errors.append(
                                {
                                    "code": "UNJUSTIFIED_LARGE_IMAGE",
                                    "slide": idx,
                                    "message": f"Content slide has large image ({round(ratio * 100, 1)}% area) with no declared assets in manifest.",
                                }
                            )

                elif tag == "graphicFrame":
                    if elem.find(".//a:tbl", NS) is not None:
                        tables += 1
                    if elem.find(".//c:chart", {"c": "http://schemas.openxmlformats.org/drawingml/2006/chart"}) is not None:
                        charts += 1

                # Inspect all text runs inside element (shapes, tables, groups)
                texts = [t.text for t in elem.findall(".//a:t", NS) if t.text]
                if texts:
                    joined = "".join(texts).strip()
                    if joined:
                        text_shapes += 1
                        total_chars += len(joined)
                        for regex, code, msg in FORBIDDEN_PATTERNS:
                            if regex.search(joined):
                                errors.append(
                                    {
                                        "code": code,
                                        "slide": idx,
                                        "message": f"{msg}: '{joined[:80]}'",
                                    }
                                )
                    for rpr in elem.findall(".//a:rPr", NS):
                        sz = rpr.attrib.get("sz")
                        if sz and sz.isdigit():
                            pt = round(int(sz) / 100.0, 1)
                            if min_font_pt is None or pt < min_font_pt:
                                min_font_pt = pt
                            if pt < 7.5:
                                errors.append(
                                    {
                                        "code": "FONT_BELOW_HARD_FLOOR",
                                        "slide": idx,
                                        "message": f"Text run font size {pt}pt is below hard readability floor (7.5pt).",
                                    }
                                )
                            elif pt < 9.0 and bbox is not None and bbox[1] < slide_h * 0.85:
                                warnings.append(
                                    {
                                        "code": "SMALL_BODY_FONT",
                                        "slide": idx,
                                        "message": f"Non-footer text run is {pt}pt (<9.0pt); verify CJK readability.",
                                    }
                                )

            if archetype == "content" and total_chars == 0:
                errors.append(
                    {
                        "code": "NO_EDITABLE_TEXT",
                        "slide": idx,
                        "message": "Content slide contains 0 editable text characters.",
                    }
                )

            if manifest is not None and idx in manifest_by_slide:
                exp_pics = m_entry.get("expected_pictures")
                if exp_pics is not None and int(exp_pics) != pictures:
                    errors.append(
                        {
                            "code": "PICTURE_COUNT_MISMATCH",
                            "slide": idx,
                            "message": f"Manifest expects {exp_pics} picture(s), but slide has {pictures}.",
                        }
                    )

            slide_summaries.append(
                {
                    "slide": idx,
                    "archetype": archetype,
                    "text_shapes": text_shapes,
                    "total_chars": total_chars,
                    "tables": tables,
                    "charts": charts,
                    "pictures": pictures,
                    "min_font_pt": min_font_pt,
                }
            )

    return {
        "ok": len(errors) == 0,
        "pptx": str(pptx_path),
        "canvas_in": {"width": slide_w, "height": slide_h},
        "slide_count": len(slide_summaries),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
        "slides": slide_summaries,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Corporate PPTX structure, brand alignment, and editability.")
    parser.add_argument("pptx", type=Path, help="Path to the .pptx deck to validate.")
    parser.add_argument("--manifest", type=Path, default=None, help="Optional slide_manifest.json path.")
    parser.add_argument("--brand", type=Path, default=None, help="Optional company-profile/brand-profile.json path.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if any errors are found (and require manifest if provided).")
    parser.add_argument("--fail-on-warnings", action="store_true", help="Also exit non-zero on warnings.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional path to write JSON validation report.")
    args = parser.parse_args()

    pptx_path = args.pptx.expanduser().resolve()
    if not pptx_path.is_file():
        print(f"[ERROR] File not found: {pptx_path}", file=sys.stderr)
        return 1

    manifest = json.loads(args.manifest.read_text(encoding="utf-8")) if args.manifest and args.manifest.is_file() else None
    brand = json.loads(args.brand.read_text(encoding="utf-8")) if args.brand and args.brand.is_file() else None

    report = validate_deck(pptx_path, manifest, brand)
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(rendered, encoding="utf-8")
    print(rendered)

    if report["error_count"] > 0 and args.strict:
        return 1
    if report["warning_count"] > 0 and args.fail_on_warnings:
        return 1
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
