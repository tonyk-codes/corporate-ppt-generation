# Quality Assurance & Cross-Platform Verification

Generating a `.pptx` file is **never** proof of completion. Every deck must pass **both** automated structural validation and human-eye visual inspection of locally rendered slide PNGs.

---

## 1. Automated Structural Validation

Run the validator and object inspector immediately after building the `.pptx`:

```bash
python scripts/validate_pptx.py "<output.pptx>" \
  --manifest "<slide_manifest.json>" \
  --brand "<repo-root>/company-profile/brand-profile.json" \
  --strict \
  --json-out "<qa_dir>/validation_report.json"

python scripts/inspect_pptx_objects.py "<output.pptx>" --json-out "<qa_dir>/objects_report.json"
```

### What `validate_pptx.py --strict` Enforces

- **Package & OOXML Integrity:** Valid `.pptx` zip structure, readable slides, zero broken XML relationships.
- **Canvas & Brand Alignment:** Slide count matches manifest; canvas width/height matches `brand-profile.json`.
- **Zero-Corruption Geometry:** Flags any shape/text/image with non-positive dimensions (`w <= 0` or `h <= 0`), negative coordinates (`x < 0` or `y < 0`), or elements extending outside the slide canvas.
- **Editable Information Layer:** Confirms content slides contain real editable textboxes, tables, or native charts—flags full-slide flattened background screenshots (`> 85%` slide area on content slides) and unjustified large images (`> 40%` area not declared in manifest).
- **Typography Floor:** Flags text runs below readable corporate floors (body/table text `< 9pt`, footer/label text `< 7.5pt`).
- **Placeholder & Metadata Hygiene:** Catches leftover `Lorem ipsum`, `TBD`, `TODO`, `Click to add`, `XXXX`, or leaked prompt metadata (`target_language`, `Evidence ID:`, etc.).
- **Asset Provenance:** Verifies slide picture counts match `slide_manifest.json` and every image asset has a recorded source/role.

Fix **every** `ERROR` reported under `--strict` before proceeding to visual inspection.

---

## 2. Cross-Platform Slide Rendering to PNG

Render every slide locally to high-resolution PNG (`150 DPI` default):

```bash
python scripts/render_pptx.py "<output.pptx>" --out-dir "<qa_dir>/renders"
```

### Platform Behavior

| Operating System | Primary Renderer | Fallback Renderer |
| :--- | :--- | :--- |
| **Windows** | Microsoft PowerPoint COM (`scripts/export_ppt_render.ps1`) — highest fidelity | LibreOffice (`soffice`) + `pdftoppm` / `Pillow` |
| **macOS** | LibreOffice (`soffice --headless --convert-to pdf`) + `pdftoppm` | `qlmanage` / `sips` if `pdftoppm` absent |
| **Linux (Fedora, Ubuntu, Arch)** | LibreOffice (`soffice --headless --convert-to pdf`) + `pdftoppm -png -r 150` | Reports exact `dnf`/`apt` command if missing |

### Linux / Fedora CJK Font Check

If rendered PNGs on Fedora or another Linux distro show **empty rectangles (tofu boxes □□□)** or weird wide fallback spacing for Chinese characters:
1. Verify CJK fonts are installed: `fc-list :lang=zh`.
2. On Fedora, install Noto CJK fonts:
   ```bash
   sudo dnf install -y google-noto-sans-cjk-sc-fonts google-noto-serif-cjk-sc-fonts && fc-cache -fv
   ```
3. Note that LibreOffice substitutes `Microsoft YaHei` / `PingFang SC` with `Noto Sans CJK SC` when rendering on Linux—verify line wrapping generously so slides remain clean on both Windows PowerPoint and Linux LibreOffice.

---

## 3. Visual Inspection Checklist (Inspect Every Slide PNG)

Open every rendered PNG in `<qa_dir>/renders/` using `read_file` and verify each item:

### A. Company Brand Consistency
- [ ] Cover slide matches company layout, logo variant, title alignment, and color scheme.
- [ ] Content slides have consistent header height, title position, logo placement, footer text, confidentiality tag, and page numbers.
- [ ] Closing slide matches company ending style and logo.
- [ ] Chart and accent colors strictly follow `brand-profile.json` (no random default Office/Tailwind colors).

### B. Readability, Layout & CJK Integrity
- [ ] Zero text clipped by box/card/table borders or overflowing into footer/margins.
- [ ] Zero overlapping text, chart data labels, legends, icons, or arrows.
- [ ] No orphan single-character Chinese line wraps (`的` / `了` / `。` stranded alone on a line).
- [ ] Table rows have balanced padding and legible `>= 9.5pt` Chinese text without huge empty voids.
- [ ] Every chart includes clear Chinese axis/series labels, units, period, and source footnote.
- [ ] Every quantitative slide pairs its visual with an explicit executive interpretation or `SO WHAT` takeaway.

### C. Editable & Asset Integrity
- [ ] Company logos and photos are crisp with undistorted aspect ratios (never stretched).
- [ ] All SVG icons come from the single locked `allsvgicons` family, match company palette tinting, and render cleanly without jagged boxes or broken paths.
- [ ] No essential data values, titles, or legends are trapped inside raster images.

### D. Anti-Slop Polish
- [ ] Run the full visual audit in `references/visual-anti-slop.md`.

---

## 4. Defect Fix & Re-Render Loop

Whenever structural validation or visual PNG inspection catches any defect:
1. List the exact slide numbers and defects found (fix structural/clipping/overlap defects first, then visual polish).
2. Update the PptxGenJS generator script (`build_deck.js`) and regenerate the `.pptx` + `slide_manifest.json`.
3. Re-run `validate_pptx.py --strict` and `render_pptx.py`.
4. Re-inspect the updated slide PNGs with `read_file` to confirm every fix visually before delivering to the user.
