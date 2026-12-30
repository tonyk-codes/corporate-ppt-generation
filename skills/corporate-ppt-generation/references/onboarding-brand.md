# Phase 0: Company Style Onboarding Guide

Use this guide during first-time setup (or whenever the user switches companies/templates) to learn a company's authentic visual identity from finished PowerPoint samples.

---

## Goal

Convert 1–5 finished or ideal company `.pptx` files into two reusable local files inside `<repo-root>/company-profile/` (which is gitignored so private company assets never leak to GitHub):

1. `company-profile/brand-profile.json` — Machine-readable design tokens, coordinates, font stack, logo asset paths, and page archetype specs consumed directly by PptxGenJS scripts.
2. `company-profile/STYLE_GUIDE.md` — Concise human-readable summary for the user to review and confirm once.

---

## Step-by-Step Onboarding Workflow

### 1. Collect Sample Presentations

Ask the user for **1–5 finished company `.pptx` decks** that best represent their real brand standard. Ideal samples collectively include:
- A **Cover (First) Slide**
- A **Table of Contents / Section Divider Slide** (if the company uses them)
- **3–5 Typical Content Slides** (showing header, slide title, body layout, charts/tables, footer, confidentiality notice, and page number)
- A **Closing (End) Slide** (e.g., Thank You / Q&A / Contact / End logo)

Users can either place files in `<repo-root>/company-profile/samples/` or pass absolute paths directly.

### 2. Run Automated Extraction

Execute the cross-platform brand extraction script:

```bash
python scripts/extract_brand_profile.py \
  --samples "<sample1.pptx>" "<sample2.pptx>" \
  --out-dir "<repo-root>/company-profile"
```

What the script extracts automatically:
- **Canvas dimensions:** Exact width & height in inches (e.g., `13.333 x 7.5` for 16:9 widescreen, or `10.0 x 7.5` for 4:3).
- **Theme & observed colors:** OOXML theme color scheme (`dk1`, `lt1`, `dk2`, `lt2`, `accent1`–`accent6`) plus frequency-ranked fill, line, and text hex colors actually used across slides.
- **Font inventory:** East Asian (CJK) fonts (`a:ea`), Latin fonts (`a:latin`), and most frequent font sizes per slide zone (cover title, slide title, section header, body, footer/caption).
- **Embedded media & candidate logos:** Extracts images from slide masters, slide layouts, cover slides, repeating header/footer corners, and closing slides into `company-profile/assets/`, recording each image's exact bounding box (`x, y, w, h` in inches), aspect ratio, and frequency across slides.
- **Candidate page archetypes:** Heuristic inspection of Slide 1 (cover), divider slides, standard content slides (top header zone, footer/page-number zone, content safe box), and the final slide (closing).
- **Raw summary JSON:** Writes `company-profile/extracted-raw.json` and a draft `company-profile/brand-profile.json`.

### 3. Render & Visually Inspect Key Sample Slides

Run `scripts/render_pptx.py` on the primary sample `.pptx` to export PNGs (at minimum: Cover slide, 1–2 representative Content slides, Divider slide if present, and Closing slide):

```bash
python scripts/render_pptx.py "<sample1.pptx>" --out-dir "<repo-root>/company-profile/sample-renders"
```

Open the rendered PNGs with `read_file` and verify what XML alone cannot tell you:
- Which extracted image is the **actual company logo** (vs. decorative photos or partner logos), and whether the cover/closing slides use an inverted (white) logo on a dark brand background vs. a color logo on white content slides.
- Whether content slides use a **top accent bar, header band, subtle divider line, or clean whitespace** under the slide title.
- Exact **footer wording** (e.g., company name, confidentiality tag like `内部资料 · 请勿外传` or `Confidential`, date format, and page number position/style).
- Whether the company prefers **flat editorial panels, hairline borders, or tinted surface zones** (so generated slides match the company's real aesthetic instead of generic boxes).
- **Cover & Closing geometry:** Background color or gradient, accent stripe/ribbon, title alignment (left vs. centered), subtitle/presenter/date positioning, and closing slogan (e.g., `谢谢聆听` / `感谢观看` / `Thank You`).

### 4. Finalize `brand-profile.json` and `STYLE_GUIDE.md`

Refine the draft `<repo-root>/company-profile/brand-profile.json` using your visual verification so every required field is clean and accurate (compare against `<repo-root>/company-profile.example/brand-profile.json` for the canonical schema):

- `company_name` (Chinese & optional English)
- `canvas`: `width_in`, `height_in`, `aspect_ratio`, `margins_in` (`top`, `right`, `bottom`, `left`)
- `colors`: `background`, `surface`, `primary`, `secondary`, `accent`, `text_primary`, `text_secondary`, `text_muted`, `border`, `chart_palette` (array of 4–6 hex colors)
- `typography`: `cjk_font`, `latin_font`, `linux_fallback_font` (e.g., `Noto Sans CJK SC`), `scale_pt` (`cover_title`, `cover_subtitle`, `divider_title`, `slide_title`, `section_heading`, `body`, `table_header`, `table_body`, `kpi_number`, `kpi_label`, `so_what`, `footer`, `page_number`)
- `logos`: `primary_path` (content slides), `inverse_path` (optional, for dark covers/closings), placements for `cover`, `content`, `closing` (`x`, `y`, `w`, `h` in inches, `preserve_aspect: true`)
- `header`: `enabled`, `kicker_style`, `title_box` (`x, y, w, h`), `divider_line` (`enabled, y, color, width_pt`)
- `footer`: `enabled`, `y`, `text`, `confidentiality_text`, `color`, `font_size_pt`, `page_number` (`enabled, x, y, w, h, align, show_on_cover, show_on_closing`)
- `cover_slide`: `background_type` (`solid` | `image` | `split_panel`), `background_color`, `background_asset`, `accent_shapes`, `title_box`, `subtitle_box`, `meta_box`, `logo_placement`
- `divider_slide`: `enabled`, `background_color`, `number_style`, `title_box`, `subtitle_box`
- `closing_slide`: `background_color`, `background_asset`, `headline_text`, `subtext`, `contact_box`, `logo_placement`
- `icon_style`: single locked `allsvgicons` prefix (e.g., `"tabler"` or `"lucide"`) + default tint color

Also write `<repo-root>/company-profile/STYLE_GUIDE.md` summarizing the extracted brand profile in plain English/Chinese so the user can quickly review it.

### 5. Confirm with the User (Gate 0)

Show the user a concise summary of:
- Detected company name, canvas ratio, and primary/secondary/accent hex colors
- Selected Chinese + Latin font stack
- Identified logo file(s) and placement
- Cover slide, Content header/footer/page number, and Closing slide rules
- Any ambiguities (e.g., if multiple candidate logos or inconsistent footer formats were found across samples)

Wait for user confirmation (or adjustments), then update `brand-profile.json` and `STYLE_GUIDE.md`. All future decks will load this profile automatically.
