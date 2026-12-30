#!/usr/bin/env python3
"""Cross-platform PPTX-to-PNG slide renderer (Windows, macOS, Linux/Fedora).

Engine selection (--engine auto):
  - Windows: Microsoft PowerPoint COM via export_ppt_render.ps1 (highest fidelity),
             falling back to LibreOffice + pdftoppm if PowerPoint is unavailable.
  - macOS / Linux (Fedora, Ubuntu, Arch): LibreOffice (soffice --headless) -> PDF -> pdftoppm PNG.

Outputs normalized slide PNGs: slide-01.png, slide-02.png, ...
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def find_soffice() -> str | None:
    for candidate in (
        "soffice",
        "libreoffice",
        "/Applications/LibreOffice.app/Contents/MacOS/soffice",
        r"C:\Program Files\LibreOffice\program\soffice.exe",
        r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
    ):
        found = shutil.which(candidate)
        if found:
            return found
        if Path(candidate).is_file():
            return candidate
    return None


def render_with_powerpoint_windows(pptx_path: Path, out_dir: Path, width_px: int) -> list[Path]:
    ps_script = Path(__file__).with_name("export_ppt_render.ps1")
    if not ps_script.is_file():
        raise RuntimeError(f"Missing Windows helper script: {ps_script}")

    ps_exe = shutil.which("powershell") or shutil.which("pwsh")
    if not ps_exe:
        raise RuntimeError("PowerShell is not available on PATH.")

    cmd = [
        ps_exe,
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-File",
        str(ps_script),
        "-PptxPath",
        str(pptx_path),
        "-OutDir",
        str(out_dir),
        "-WidthPx",
        str(width_px),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"PowerPoint COM export failed (exit {proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}"
        )
    return sorted(out_dir.glob("slide-*.png"))


def render_with_libreoffice(pptx_path: Path, out_dir: Path, dpi: int) -> list[Path]:
    soffice = find_soffice()
    if not soffice:
        raise RuntimeError(
            "LibreOffice (soffice) was not found. Install it:\n"
            "  Fedora:  sudo dnf install -y libreoffice-impress poppler-utils google-noto-sans-cjk-sc-fonts\n"
            "  Ubuntu:  sudo apt-get install -y libreoffice-impress poppler-utils fonts-noto-cjk\n"
            "  macOS:   brew install --cask libreoffice && brew install poppler\n"
            "  Windows: winget install TheDocumentFoundation.LibreOffice"
        )

    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        raise RuntimeError(
            "pdftoppm (poppler) was not found. Install it:\n"
            "  Fedora: sudo dnf install -y poppler-utils\n"
            "  Ubuntu: sudo apt-get install -y poppler-utils\n"
            "  macOS:  brew install poppler"
        )

    with tempfile.TemporaryDirectory(prefix="corp_ppt_render_") as tmp:
        tmp_dir = Path(tmp)
        lo_profile = tmp_dir / "lo_profile"
        lo_profile.mkdir(parents=True, exist_ok=True)

        cmd_lo = [
            soffice,
            "--headless",
            "--norestore",
            f"-env:UserInstallation={lo_profile.as_uri()}",
            "--convert-to",
            "pdf",
            "--outdir",
            str(tmp_dir),
            str(pptx_path),
        ]
        proc_lo = subprocess.run(cmd_lo, capture_output=True, text=True)
        if proc_lo.returncode != 0:
            raise RuntimeError(
                f"LibreOffice PDF conversion failed: {proc_lo.stderr.strip() or proc_lo.stdout.strip()}"
            )

        pdf_files = list(tmp_dir.glob("*.pdf"))
        if not pdf_files:
            raise RuntimeError("LibreOffice did not produce a PDF output file.")
        pdf_path = pdf_files[0]

        raw_prefix = tmp_dir / "page"
        cmd_ppm = [pdftoppm, "-png", "-r", str(dpi), str(pdf_path), str(raw_prefix)]
        proc_ppm = subprocess.run(cmd_ppm, capture_output=True, text=True)
        if proc_ppm.returncode != 0:
            raise RuntimeError(
                f"pdftoppm failed: {proc_ppm.stderr.strip() or proc_ppm.stdout.strip()}"
            )

        raw_pngs = sorted(
            tmp_dir.glob("page-*.png"),
            key=lambda p: int(p.stem.split("-")[-1]),
        )
        if not raw_pngs:
            raise RuntimeError("pdftoppm produced no PNG files.")

        # Clear stale slide-*.png files in out_dir before copying fresh renders
        for stale in out_dir.glob("slide-*.png"):
            stale.unlink()

        outputs: list[Path] = []
        for idx, src in enumerate(raw_pngs, start=1):
            dst = out_dir / f"slide-{idx:02d}.png"
            shutil.copy2(src, dst)
            outputs.append(dst)
        return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description="Cross-platform PPTX to PNG slide renderer.")
    parser.add_argument("pptx", type=Path, help="Path to the .pptx file to render.")
    parser.add_argument("--out-dir", type=Path, required=True, help="Directory for output slide PNGs.")
    parser.add_argument("--dpi", type=int, default=150, help="DPI for LibreOffice/pdftoppm (default: 150).")
    parser.add_argument(
        "--width-px",
        type=int,
        default=1920,
        help="Target pixel width for Windows PowerPoint COM export (default: 1920).",
    )
    parser.add_argument(
        "--engine",
        choices=("auto", "powerpoint", "libreoffice"),
        default="auto",
        help="Rendering backend (default: auto).",
    )
    args = parser.parse_args()

    pptx_path = args.pptx.expanduser().resolve()
    if not pptx_path.is_file():
        print(f"[ERROR] PPTX file not found: {pptx_path}", file=sys.stderr)
        return 1

    out_dir = args.out_dir.expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    system = platform.system()
    used_engine = ""
    warnings: list[str] = []

    try:
        if args.engine == "powerpoint" or (args.engine == "auto" and system == "Windows"):
            try:
                files = render_with_powerpoint_windows(pptx_path, out_dir, args.width_px)
                used_engine = "powerpoint-com"
            except Exception as exc:
                if args.engine == "powerpoint":
                    raise
                warnings.append(f"PowerPoint COM unavailable ({exc}); falling back to LibreOffice.")
                files = render_with_libreoffice(pptx_path, out_dir, args.dpi)
                used_engine = "libreoffice+pdftoppm"
        else:
            files = render_with_libreoffice(pptx_path, out_dir, args.dpi)
            used_engine = "libreoffice+pdftoppm"
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "platform": system,
                "engine": used_engine,
                "pptx": str(pptx_path),
                "slides_rendered": len(files),
                "files": [str(f) for f in files],
                "warnings": warnings,
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
