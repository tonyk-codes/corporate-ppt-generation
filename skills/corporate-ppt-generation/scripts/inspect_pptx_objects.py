#!/usr/bin/env python3
"""Inspect objects, bounding boxes, fonts, charts, tables, and images inside a .pptx deck.

Pure Python stdlib (cross-platform: Windows, macOS, Linux/Fedora).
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
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
}


def emu_to_in(val: int) -> float:
    return round(val / EMU_PER_INCH, 3)


def inspect_pptx(pptx_path: Path) -> dict[str, Any]:
    with zipfile.ZipFile(pptx_path, "r") as zf:
        pres = ET.fromstring(zf.read("ppt/presentation.xml"))
        sld_sz = pres.find("p:sldSz", NS)
        slide_w = emu_to_in(int(sld_sz.attrib["cx"])) if sld_sz is not None else 13.333
        slide_h = emu_to_in(int(sld_sz.attrib["cy"])) if sld_sz is not None else 7.5
        slide_area = max(slide_w * slide_h, 0.01)

        slide_files = sorted(
            (n for n in zf.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)),
            key=lambda n: int(re.search(r"slide(\d+)\.xml$", n).group(1)),
        )

        slides_out = []
        for idx, sfile in enumerate(slide_files, start=1):
            root = ET.fromstring(zf.read(sfile))
            sp_tree = root.find(".//p:cSld/p:spTree", NS)
            objects = []
            if sp_tree is not None:
                for elem in list(sp_tree):
                    tag = elem.tag.split("}")[-1]
                    if tag in ("nvGrpSpPr", "grpSpPr"):
                        continue
                    xfrm = elem.find("p:spPr/a:xfrm", NS) or elem.find("p:xfrm", NS)
                    bbox = None
                    if xfrm is not None:
                        off = xfrm.find("a:off", NS)
                        ext = xfrm.find("a:ext", NS)
                        if off is not None and ext is not None:
                            bbox = {
                                "x": emu_to_in(int(off.attrib["x"])),
                                "y": emu_to_in(int(off.attrib["y"])),
                                "w": emu_to_in(int(ext.attrib["cx"])),
                                "h": emu_to_in(int(ext.attrib["cy"])),
                            }

                    obj_type = tag
                    extra: dict[str, Any] = {}
                    if tag == "graphicFrame":
                        tbl = elem.find(".//a:tbl", NS)
                        if tbl is not None:
                            obj_type = "table"
                            rows = tbl.findall("a:tr", NS)
                            cols = len(rows[0].findall("a:tc", NS)) if rows else 0
                            extra["rows"] = len(rows)
                            extra["cols"] = cols
                        elif elem.find(".//c:chart", NS) is not None:
                            obj_type = "chart"
                    elif tag == "pic" and bbox:
                        obj_type = "picture"
                        extra["area_pct"] = round((bbox["w"] * bbox["h"]) / slide_area * 100.0, 1)

                    texts = [t.text for t in elem.findall(".//a:t", NS) if t.text]
                    if texts:
                        joined = " ".join(t.strip() for t in texts if t.strip())
                        extra["text_preview"] = joined[:100]
                        sizes = [
                            round(int(r.attrib["sz"]) / 100.0, 1)
                            for r in elem.findall(".//a:rPr", NS)
                            if r.attrib.get("sz", "").isdigit()
                        ]
                        if sizes:
                            extra["font_pt_range"] = [min(sizes), max(sizes)]
                        fonts = sorted(
                            {
                                el.attrib["typeface"]
                                for el in elem.findall(".//a:rPr/a:ea", NS) + elem.findall(".//a:rPr/a:latin", NS)
                                if el.attrib.get("typeface")
                            }
                        )
                        if fonts:
                            extra["fonts"] = fonts

                    objects.append({"type": obj_type, "bbox_in": bbox, **extra})

            slides_out.append({"slide": idx, "object_count": len(objects), "objects": objects})

    return {
        "pptx": str(pptx_path),
        "canvas_in": {"width": slide_w, "height": slide_h},
        "slide_count": len(slides_out),
        "slides": slides_out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Inspect slide objects inside a .pptx file.")
    parser.add_argument("pptx", type=Path, help="Path to the .pptx file.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional JSON output path.")
    args = parser.parse_args()

    pptx_path = args.pptx.expanduser().resolve()
    if not pptx_path.is_file():
        print(f"[ERROR] File not found: {pptx_path}", file=sys.stderr)
        return 1

    data = inspect_pptx(pptx_path)
    out_str = json.dumps(data, indent=2, ensure_ascii=False)
    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(out_str, encoding="utf-8")
    print(out_str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
