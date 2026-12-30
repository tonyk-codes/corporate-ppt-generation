#!/usr/bin/env python3
"""Extract a company brand profile from 1-5 finished .pptx sample decks.

Cross-platform (Windows, macOS, Linux/Fedora). Uses python-pptx + standard library
OOXML parsing to extract:
  - Slide canvas dimensions & aspect ratio
  - Theme color scheme + frequency-ranked observed RGB colors
  - Chinese (CJK) and Latin font families & size ranges by slide zone
  - Embedded logo/media assets from masters, layouts, cover, content corners, and closing slides
  - Heuristic cover, divider, content (header/footer/page-number), and closing layouts

Outputs:
  - <out-dir>/assets/<extracted images>
  - <out-dir>/extracted-raw.json
  - <out-dir>/brand-profile.json (or brand-profile.draft.json if brand-profile.json exists unless --force)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

try:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
except ImportError:
    print(
        "[ERROR] python-pptx is required. Run setup/install.sh (or setup/install.ps1) "
        "or install with: pip install python-pptx Pillow",
        file=sys.stderr,
    )
    sys.exit(1)

EMU_PER_INCH = 914400.0
NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}


def emu_to_in(val: int | None) -> float:
    if val is None:
        return 0.0
    return round(val / EMU_PER_INCH, 3)


def normalize_hex(hex_str: str | None) -> str | None:
    if not hex_str:
        return None
    s = hex_str.strip().lstrip("#").upper()
    if len(s) == 6 and all(c in "0123456789ABCDEF" for c in s):
        return f"#{s}"
    return None


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def is_near_neutral(hex_color: str) -> bool:
    r, g, b = hex_to_rgb(hex_color)
    spread = max(r, g, b) - min(r, g, b)
    return spread < 22


def luminance(hex_color: str) -> float:
    r, g, b = hex_to_rgb(hex_color)
    return (0.299 * r + 0.587 * g + 0.114 * b) / 255.0


def extract_theme_colors_and_fonts(pptx_path: Path) -> dict[str, Any]:
    theme_colors: dict[str, str] = {}
    theme_fonts: dict[str, str] = {}
    with zipfile.ZipFile(pptx_path, "r") as zf:
        theme_files = sorted(
            n for n in zf.namelist() if n.startswith("ppt/theme/theme") and n.endswith(".xml")
        )
        if not theme_files:
            return {"colors": theme_colors, "fonts": theme_fonts}
        root = ET.fromstring(zf.read(theme_files[0]))
        clr_scheme = root.find(".//a:clrScheme", NS)
        if clr_scheme is not None:
            for child in clr_scheme:
                tag = child.tag.split("}")[-1]
                srgb = child.find("a:srgbClr", NS)
                sys_clr = child.find("a:sysClr", NS)
                val = None
                if srgb is not None:
                    val = normalize_hex(srgb.attrib.get("val"))
                elif sys_clr is not None:
                    val = normalize_hex(sys_clr.attrib.get("lastClr"))
                if val:
                    theme_colors[tag] = val

        font_scheme = root.find(".//a:fontScheme", NS)
        if font_scheme is not None:
            for group_name, tag in (("major", "a:majorFont"), ("minor", "a:minorFont")):
                grp = font_scheme.find(tag, NS)
                if grp is None:
                    continue
                latin = grp.find("a:latin", NS)
                ea = grp.find("a:ea", NS)
                if latin is not None and latin.attrib.get("typeface"):
                    theme_fonts[f"{group_name}_latin"] = latin.attrib["typeface"]
                if ea is not None and ea.attrib.get("typeface"):
                    theme_fonts[f"{group_name}_ea"] = ea.attrib["typeface"]
                for font_el in grp.findall("a:font", NS):
                    if font_el.attrib.get("script") in ("Hans", "Hant") and font_el.attrib.get("typeface"):
                        theme_fonts[f"{group_name}_hans"] = font_el.attrib["typeface"]
    return {"colors": theme_colors, "fonts": theme_fonts}


def iter_all_shapes(shapes):
    for shape in shapes:
        yield shape
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from iter_all_shapes(shape.shapes)


def extract_run_fonts_and_colors(
    shape,
    zone: str,
    latin_fonts: Counter,
    ea_fonts: Counter,
    text_colors: Counter,
    zone_sizes: dict[str, Counter],
) -> None:
    if not shape.has_text_frame:
        return
    for para in shape.text_frame.paragraphs:
        for run in para.runs:
            txt = (run.text or "").strip()
            if not txt:
                continue
            rpr = run._r.find("a:rPr", NS)
            if rpr is not None:
                sz = rpr.attrib.get("sz")
                if sz and sz.isdigit():
                    pt = round(int(sz) / 100.0, 1)
                    zone_sizes[zone][pt] += len(txt)
                latin = rpr.find("a:latin", NS)
                if latin is not None and latin.attrib.get("typeface"):
                    tf = latin.attrib["typeface"]
                    if not tf.startswith("+"):
                        latin_fonts[tf] += len(txt)
                ea = rpr.find("a:ea", NS)
                if ea is not None and ea.attrib.get("typeface"):
                    tf = ea.attrib["typeface"]
                    if not tf.startswith("+"):
                        ea_fonts[tf] += len(txt)
                srgb = rpr.find(".//a:solidFill/a:srgbClr", NS)
                if srgb is not None:
                    c = normalize_hex(srgb.attrib.get("val"))
                    if c:
                        text_colors[c] += len(txt)
            elif run.font.size is not None:
                pt = round(run.font.size.pt, 1)
                zone_sizes[zone][pt] += len(txt)
            if run.font.name and not run.font.name.startswith("+"):
                if any("\u4e00" <= ch <= "\u9fff" for ch in txt):
                    ea_fonts[run.font.name] += len(txt)
                else:
                    latin_fonts[run.font.name] += len(txt)


def extract_shape_fill_color(shape) -> str | None:
    el = shape._element
    srgb = el.find(".//p:spPr/a:solidFill/a:srgbClr", NS)
    if srgb is not None:
        return normalize_hex(srgb.attrib.get("val"))
    return None


def extract_slide_bg_color(slide) -> str | None:
    srgb = slide._element.find(".//p:cSld/p:bg//a:solidFill/a:srgbClr", NS)
    if srgb is not None:
        return normalize_hex(srgb.attrib.get("val"))
    return None


def save_image_blob(
    blob: bytes,
    ext: str,
    assets_dir: Path,
    seen_hashes: dict[str, str],
) -> tuple[str, str]:
    digest = hashlib.sha256(blob).hexdigest()[:12]
    if digest in seen_hashes:
        return digest, seen_hashes[digest]
    clean_ext = ext.lstrip(".").lower() or "png"
    filename = f"asset_{digest}.{clean_ext}"
    out_path = assets_dir / filename
    out_path.write_bytes(blob)
    rel = f"company-profile/assets/{filename}"
    seen_hashes[digest] = rel
    return digest, rel


def inspect_sample_pptx(
    pptx_path: Path,
    assets_dir: Path,
    seen_hashes: dict[str, str],
    global_stats: dict[str, Any],
) -> dict[str, Any]:
    prs = Presentation(str(pptx_path))
    slide_w = emu_to_in(prs.slide_width)
    slide_h = emu_to_in(prs.slide_height)
    theme = extract_theme_colors_and_fonts(pptx_path)

    global_stats["canvas_sizes"][f"{slide_w}x{slide_h}"] += 1
    for k, v in theme["colors"].items():
        global_stats["theme_colors"][k][v] += 1
    for k, v in theme["fonts"].items():
        global_stats["theme_fonts"][k][v] += 1

    # Extract images on slide masters and slide layouts (very common place for company logos!)
    master_images: list[dict[str, Any]] = []
    for m_idx, master in enumerate(prs.slide_masters):
        for sh in iter_all_shapes(master.shapes):
            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                try:
                    img = sh.image
                    digest, rel_path = save_image_blob(img.blob, img.ext, assets_dir, seen_hashes)
                    rec = {
                        "hash": digest,
                        "path": rel_path,
                        "source": f"master[{m_idx}]",
                        "x": emu_to_in(sh.left),
                        "y": emu_to_in(sh.top),
                        "w": emu_to_in(sh.width),
                        "h": emu_to_in(sh.height),
                    }
                    master_images.append(rec)
                    global_stats["asset_occurrences"][digest].append(
                        {"file": pptx_path.name, "where": "master", **rec}
                    )
                except Exception:
                    pass
        for l_idx, layout in enumerate(master.slide_layouts):
            for sh in iter_all_shapes(layout.shapes):
                if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    try:
                        img = sh.image
                        digest, rel_path = save_image_blob(img.blob, img.ext, assets_dir, seen_hashes)
                        rec = {
                            "hash": digest,
                            "path": rel_path,
                            "source": f"layout[{m_idx}.{l_idx}:{layout.name}]",
                            "x": emu_to_in(sh.left),
                            "y": emu_to_in(sh.top),
                            "w": emu_to_in(sh.width),
                            "h": emu_to_in(sh.height),
                        }
                        master_images.append(rec)
                        global_stats["asset_occurrences"][digest].append(
                            {"file": pptx_path.name, "where": f"layout:{layout.name}", **rec}
                        )
                    except Exception:
                        pass

    slides_info: list[dict[str, Any]] = []
    total_slides = len(prs.slides)

    for idx, slide in enumerate(prs.slides, start=1):
        bg = extract_slide_bg_color(slide)
        if bg:
            if idx == 1:
                global_stats["cover_backgrounds"][bg] += 1
            elif idx == total_slides:
                global_stats["closing_backgrounds"][bg] += 1
            else:
                global_stats["content_backgrounds"][bg] += 1

        role_guess = "content"
        if idx == 1:
            role_guess = "cover"
        elif idx == total_slides and total_slides >= 3:
            role_guess = "closing"

        text_blocks = []
        pictures = []
        for sh in iter_all_shapes(slide.shapes):
            x, y, w, h = emu_to_in(sh.left), emu_to_in(sh.top), emu_to_in(sh.width), emu_to_in(sh.height)
            fill_hex = extract_shape_fill_color(sh)
            if fill_hex:
                global_stats["fill_colors"][fill_hex] += 1

            # Determine vertical zone
            if role_guess == "cover":
                zone = "cover"
            elif role_guess == "closing":
                zone = "closing"
            elif y <= slide_h * 0.18:
                zone = "header"
            elif y >= slide_h * 0.88:
                zone = "footer"
            else:
                zone = "body"

            if sh.has_text_frame:
                txt = "\n".join(p.text for p in sh.text_frame.paragraphs).strip()
                if txt:
                    extract_run_fonts_and_colors(
                        sh,
                        zone,
                        global_stats["latin_fonts"],
                        global_stats["ea_fonts"],
                        global_stats["text_colors"],
                        global_stats["zone_sizes"],
                    )
                    text_blocks.append(
                        {
                            "zone": zone,
                            "x": x,
                            "y": y,
                            "w": w,
                            "h": h,
                            "text": txt[:140],
                        }
                    )
                    if zone == "footer" and role_guess == "content":
                        if not txt.isdigit():
                            global_stats["footer_texts"][txt[:80]] += 1
                        else:
                            global_stats["page_num_boxes"].append({"x": x, "y": y, "w": w, "h": h})
                    if zone == "header" and role_guess == "content" and len(txt) >= 4:
                        global_stats["title_boxes"].append({"x": x, "y": y, "w": w, "h": h})

            if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
                try:
                    img = sh.image
                    digest, rel_path = save_image_blob(img.blob, img.ext, assets_dir, seen_hashes)
                    area_ratio = round((w * h) / max(slide_w * slide_h, 0.01), 3)
                    pic = {
                        "hash": digest,
                        "path": rel_path,
                        "x": x,
                        "y": y,
                        "w": w,
                        "h": h,
                        "area_ratio": area_ratio,
                    }
                    pictures.append(pic)
                    global_stats["asset_occurrences"][digest].append(
                        {"file": pptx_path.name, "where": f"slide-{idx}:{role_guess}", **pic}
                    )
                except Exception:
                    pass

        if role_guess == "content" and len(text_blocks) <= 3 and sum(len(b["text"]) for b in text_blocks) <= 50:
            role_guess = "divider_candidate"

        slides_info.append(
            {
                "slide": idx,
                "role_guess": role_guess,
                "layout_name": slide.slide_layout.name if slide.slide_layout else "",
                "background_color": bg,
                "text_blocks": text_blocks,
                "pictures": pictures,
            }
        )

    return {
        "file": str(pptx_path),
        "slide_count": total_slides,
        "canvas": {"width_in": slide_w, "height_in": slide_h},
        "theme": theme,
        "master_and_layout_images": master_images,
        "slides": slides_info,
    }


def pick_most_common(counter: Counter, default: Any = None) -> Any:
    if not counter:
        return default
    return counter.most_common(1)[0][0]


def synthesize_draft_brand_profile(
    global_stats: dict[str, Any],
    sample_reports: list[dict[str, Any]],
) -> dict[str, Any]:
    # Canvas
    canvas_key = pick_most_common(global_stats["canvas_sizes"], "13.333x7.5")
    w_str, h_str = canvas_key.split("x")
    slide_w, slide_h = float(w_str), float(h_str)
    aspect = "16:9" if abs((slide_w / slide_h) - (16 / 9)) < 0.08 else f"{round(slide_w / slide_h, 2)}:1"

    # Colors from theme + observed
    theme_primary = pick_most_common(global_stats["theme_colors"].get("accent1", Counter()))
    theme_secondary = pick_most_common(global_stats["theme_colors"].get("accent2", Counter()))
    theme_accent = pick_most_common(global_stats["theme_colors"].get("accent3", Counter()))
    theme_dk1 = pick_most_common(global_stats["theme_colors"].get("dk1", Counter()), "#1F2937")
    theme_lt1 = pick_most_common(global_stats["theme_colors"].get("lt1", Counter()), "#FFFFFF")

    # Non-neutral observed fill colors as fallback / confirmation
    chromatic_fills = [
        c for c, _ in global_stats["fill_colors"].most_common(20) if not is_near_neutral(c)
    ]
    primary = theme_primary or (chromatic_fills[0] if chromatic_fills else "#0B3D91")
    secondary = theme_secondary or (chromatic_fills[1] if len(chromatic_fills) > 1 else "#2B6CB0")
    accent = theme_accent or (chromatic_fills[2] if len(chromatic_fills) > 2 else "#D97706")

    content_bg = pick_most_common(global_stats["content_backgrounds"], theme_lt1 or "#FFFFFF")
    cover_bg = pick_most_common(global_stats["cover_backgrounds"], primary)
    closing_bg = pick_most_common(global_stats["closing_backgrounds"], cover_bg)

    chart_palette = []
    for k in ("accent1", "accent2", "accent3", "accent4", "accent5", "accent6"):
        c = pick_most_common(global_stats["theme_colors"].get(k, Counter()))
        if c and c not in chart_palette:
            chart_palette.append(c)
    for c in chromatic_fills:
        if c not in chart_palette and len(chart_palette) < 6:
            chart_palette.append(c)
    if not chart_palette:
        chart_palette = [primary, secondary, accent, "#64748B", "#94A3B8"]

    # Fonts
    cjk_font = (
        pick_most_common(global_stats["ea_fonts"])
        or pick_most_common(global_stats["theme_fonts"].get("minor_hans", Counter()))
        or pick_most_common(global_stats["theme_fonts"].get("minor_ea", Counter()))
        or "Microsoft YaHei"
    )
    latin_font = (
        pick_most_common(global_stats["latin_fonts"])
        or pick_most_common(global_stats["theme_fonts"].get("minor_latin", Counter()))
        or "Arial"
    )

    # Candidate logos (small/medium images that appear on master/layout or repeat across >=2 slides)
    logo_candidates = []
    for digest, occs in global_stats["asset_occurrences"].items():
        first = occs[0]
        area_ratio = (first["w"] * first["h"]) / max(slide_w * slide_h, 0.01)
        is_master_or_repeating = any(
            o["where"].startswith(("master", "layout")) for o in occs
        ) or len(occs) >= 2
        if is_master_or_repeating and area_ratio < 0.18:
            logo_candidates.append(
                {
                    "hash": digest,
                    "path": first["path"],
                    "occurrences": len(occs),
                    "sample_placement": {
                        "x": first["x"],
                        "y": first["y"],
                        "w": first["w"],
                        "h": first["h"],
                    },
                    "seen_on": sorted({o["where"] for o in occs})[:8],
                }
            )
    logo_candidates.sort(key=lambda item: item["occurrences"], reverse=True)

    primary_logo = logo_candidates[0]["path"] if logo_candidates else ""
    primary_logo_box = (
        logo_candidates[0]["sample_placement"]
        if logo_candidates
        else {"x": round(slide_w - 1.8, 3), "y": 0.25, "w": 1.3, "h": 0.4}
    )

    # Average header title & page number boxes if observed
    title_boxes = global_stats["title_boxes"]
    title_box = (
        {
            "x": round(sum(b["x"] for b in title_boxes) / len(title_boxes), 3),
            "y": round(sum(b["y"] for b in title_boxes) / len(title_boxes), 3),
            "w": round(min(slide_w - 1.2, max(b["w"] for b in title_boxes)), 3),
            "h": 0.72,
        }
        if title_boxes
        else {"x": 0.55, "y": 0.35, "w": round(slide_w - 2.6, 3), "h": 0.72}
    )

    footer_text = pick_most_common(global_stats["footer_texts"], "")
    pnum_boxes = global_stats["page_num_boxes"]
    pnum_box = (
        pnum_boxes[0]
        if pnum_boxes
        else {"x": round(slide_w - 0.9, 3), "y": round(slide_h - 0.42, 3), "w": 0.45, "h": 0.25}
    )

    return {
        "status": "draft_pending_user_confirmation",
        "company_name": "TODO: Confirm Company Name (中文 / English)",
        "source_samples": [Path(r["file"]).name for r in sample_reports],
        "canvas": {
            "width_in": slide_w,
            "height_in": slide_h,
            "aspect_ratio": aspect,
            "margins_in": {"top": 0.35, "right": 0.55, "bottom": 0.5, "left": 0.55},
        },
        "colors": {
            "background": content_bg,
            "surface": "#F6F7F9" if luminance(content_bg) > 0.85 else "#FFFFFF",
            "primary": primary,
            "secondary": secondary,
            "accent": accent,
            "text_primary": theme_dk1 if luminance(theme_dk1) < 0.35 else "#1F2937",
            "text_secondary": "#4B5563",
            "text_muted": "#6B7280",
            "border": "#D1D5DB",
            "chart_palette": chart_palette,
        },
        "typography": {
            "cjk_font": cjk_font,
            "latin_font": latin_font,
            "linux_fallback_font": "Noto Sans CJK SC",
            "scale_pt": {
                "cover_title": pick_most_common(global_stats["zone_sizes"]["cover"], 34),
                "cover_subtitle": 18,
                "divider_title": 28,
                "slide_title": pick_most_common(global_stats["zone_sizes"]["header"], 21),
                "section_heading": 15,
                "body": pick_most_common(global_stats["zone_sizes"]["body"], 12),
                "table_header": 11,
                "table_body": 10.5,
                "kpi_number": 28,
                "kpi_label": 11,
                "so_what": 12,
                "footer": pick_most_common(global_stats["zone_sizes"]["footer"], 8.5),
                "page_number": 9,
            },
        },
        "logos": {
            "primary_path": primary_logo,
            "inverse_path": "",
            "candidates": logo_candidates,
            "placements": {
                "cover": {"x": 0.6, "y": 0.5, "w": primary_logo_box["w"], "h": primary_logo_box["h"]},
                "content": primary_logo_box,
                "closing": {"x": 0.6, "y": 0.5, "w": primary_logo_box["w"], "h": primary_logo_box["h"]},
            },
        },
        "header": {
            "enabled": True,
            "kicker_style": "uppercase_muted",
            "title_box": title_box,
            "divider_line": {
                "enabled": True,
                "y": round(title_box["y"] + title_box["h"] + 0.08, 3),
                "color": "#D1D5DB",
                "width_pt": 0.75,
            },
        },
        "footer": {
            "enabled": True,
            "y": round(slide_h - 0.42, 3),
            "text": footer_text or "公司名称 · 内部资料",
            "confidentiality_text": "内部资料 · 请勿外传",
            "color": "#6B7280",
            "font_size_pt": 8.5,
            "page_number": {
                "enabled": True,
                **pnum_box,
                "align": "right",
                "show_on_cover": False,
                "show_on_closing": False,
            },
        },
        "cover_slide": {
            "background_type": "solid",
            "background_color": cover_bg,
            "text_color": "#FFFFFF" if luminance(cover_bg) < 0.45 else "#111827",
            "title_box": {"x": 0.75, "y": 2.3, "w": round(slide_w - 2.0, 3), "h": 1.6},
            "subtitle_box": {"x": 0.75, "y": 4.05, "w": round(slide_w - 2.5, 3), "h": 0.8},
            "meta_box": {"x": 0.75, "y": round(slide_h - 1.25, 3), "w": 6.5, "h": 0.7},
        },
        "divider_slide": {
            "enabled": True,
            "background_color": primary,
            "text_color": "#FFFFFF" if luminance(primary) < 0.45 else "#111827",
            "title_box": {"x": 1.0, "y": 2.8, "w": round(slide_w - 2.0, 3), "h": 1.2},
        },
        "closing_slide": {
            "background_color": closing_bg,
            "text_color": "#FFFFFF" if luminance(closing_bg) < 0.45 else "#111827",
            "headline_text": "谢谢聆听",
            "subtext": "欢迎交流与指正",
            "contact_box": {"x": 0.75, "y": round(slide_h - 1.3, 3), "w": 7.0, "h": 0.65},
        },
        "icon_style": {
            "prefix": "tabler",
            "default_color": primary,
            "cache_dir": "company-profile/icons-cache",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Extract company brand profile tokens & assets from sample .pptx files."
    )
    parser.add_argument(
        "--samples",
        nargs="*",
        default=[],
        help="Paths to 1-5 finished company .pptx sample files.",
    )
    parser.add_argument(
        "--samples-dir",
        type=Path,
        default=None,
        help="Directory containing sample .pptx files (default: <out-dir>/samples if --samples omitted).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        required=True,
        help="Output directory for company-profile (e.g., <repo-root>/company-profile).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing brand-profile.json directly instead of writing brand-profile.draft.json.",
    )
    args = parser.parse_args()

    out_dir: Path = args.out_dir.resolve()
    assets_dir = out_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "icons-cache").mkdir(parents=True, exist_ok=True)

    sample_paths: list[Path] = [Path(p).expanduser().resolve() for p in args.samples]
    if not sample_paths:
        sdir = args.samples_dir.expanduser().resolve() if args.samples_dir else (out_dir / "samples")
        if sdir.is_dir():
            sample_paths = sorted(sdir.glob("*.pptx"))

    sample_paths = [p for p in sample_paths if p.is_file() and p.suffix.lower() == ".pptx"]
    if not sample_paths:
        print(
            "[ERROR] No valid .pptx sample files found. Pass --samples <file.pptx> ... "
            "or place .pptx files inside company-profile/samples/.",
            file=sys.stderr,
        )
        return 1

    seen_hashes: dict[str, str] = {}
    global_stats: dict[str, Any] = {
        "canvas_sizes": Counter(),
        "theme_colors": defaultdict(Counter),
        "theme_fonts": defaultdict(Counter),
        "fill_colors": Counter(),
        "text_colors": Counter(),
        "cover_backgrounds": Counter(),
        "content_backgrounds": Counter(),
        "closing_backgrounds": Counter(),
        "latin_fonts": Counter(),
        "ea_fonts": Counter(),
        "zone_sizes": defaultdict(Counter),
        "footer_texts": Counter(),
        "title_boxes": [],
        "page_num_boxes": [],
        "asset_occurrences": defaultdict(list),
    }

    sample_reports = [
        inspect_sample_pptx(p, assets_dir, seen_hashes, global_stats) for p in sample_paths
    ]

    raw_out = out_dir / "extracted-raw.json"
    raw_out.write_text(
        json.dumps(
            {
                "samples_analyzed": len(sample_reports),
                "reports": sample_reports,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    draft_profile = synthesize_draft_brand_profile(global_stats, sample_reports)
    target_profile = out_dir / "brand-profile.json"
    if target_profile.exists() and not args.force:
        target_profile = out_dir / "brand-profile.draft.json"

    target_profile.write_text(
        json.dumps(draft_profile, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    summary = {
        "samples_analyzed": [p.name for p in sample_paths],
        "extracted_assets_count": len(seen_hashes),
        "logo_candidates_count": len(draft_profile["logos"]["candidates"]),
        "raw_report_path": str(raw_out),
        "draft_profile_path": str(target_profile),
        "detected_canvas": draft_profile["canvas"],
        "detected_primary_colors": {
            "primary": draft_profile["colors"]["primary"],
            "secondary": draft_profile["colors"]["secondary"],
            "accent": draft_profile["colors"]["accent"],
            "background": draft_profile["colors"]["background"],
        },
        "detected_fonts": {
            "cjk_font": draft_profile["typography"]["cjk_font"],
            "latin_font": draft_profile["typography"]["latin_font"],
        },
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
