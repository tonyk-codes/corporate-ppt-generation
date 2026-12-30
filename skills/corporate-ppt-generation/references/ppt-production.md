# Editable Corporate PPTX Production (Cross-Platform PptxGenJS)

## 1. Mandatory Engine & Brand Loading

- **Generation Engine:** Build all final `.pptx` decks using **Node.js + `PptxGenJS`** (installed at `<repo-root>/node_modules/pptxgenjs`).
  - Do **not** use `python-pptx` for building final decks (keep `python-pptx` strictly for read-only brand extraction and validation).
  - Do **not** use HTML-to-PPT or screenshot-to-PPT wrappers.
- **Load Company Brand Profile First:** At the top of your generator script (e.g., `build_deck.js`), load `<repo-root>/company-profile/brand-profile.json` directly so every color, font, canvas dimension, margin, logo coordinate, header, footer, cover layout, and closing layout is driven programmatically—never hardcode ad-hoc colors or fonts.

---

## 2. Canvas & Coordinate System

1. Set slide dimensions from `brand-profile.json` before adding any slide:
   - Standard 16:9 widescreen: `13.333 x 7.5 in` (`pres.layout = "LAYOUT_WIDE"` or `pres.defineLayout(...)`)
   - Custom company ratio (e.g., 4:3 `10.0 x 7.5 in` or 16:9 `10.0 x 5.625 in`): call `pres.defineLayout({ name: "COMPANY", width, height })` and `pres.layout = "COMPANY"`.
2. **Coordinate Safety Rules (Zero-Corruption Guardrail):**
   - Every element (`text`, `shape`, `table`, `chart`, `image`) must have strictly positive dimensions (`w > 0`, `h > 0`) and valid in-bounds coordinates (`x >= 0`, `y >= 0`, `x + w <= slideWidth`, `y + h <= slideHeight`).
   - Never pass `NaN`, `undefined`, negative coordinates, or zero-width/height lines (use `h: 0.01` or `line` shape with non-zero span).
   - Keep all content elements inside the company's safe margins (`margins_in`).

---

## 3. Enforcing Company Page Archetypes

Implement reusable helper functions in `build_deck.js` that reproduce every onboarded archetype from `brand-profile.json`:

1. **Cover Slide (`addCoverSlide`)**
   - Exact background color/panel/graphic from `cover_slide`.
   - Company logo (`logos.inverse_path` on dark cover backgrounds, else `logos.primary_path`) at exact `cover` coordinates with preserved aspect ratio.
   - Editable Chinese main title, subtitle, presenter/department, and date in exact `title_box` / `subtitle_box` / `meta_box`.
   - Respect `footer.page_number.show_on_cover` (normally `false`).
2. **Table of Contents / Section Divider (`addDividerSlide`)** *(when used by company profile or multi-section decks)*
   - Consistent section numbering, Chinese chapter title, and brief section preview matching `divider_slide`.
3. **Standard Content Slide (`addContentSlide`)**
   - **Header Zone:** Optional kicker/section breadcrumb, Chinese Action Title (`T2`), company header divider line or top accent strip, and company logo at exact `content` placement.
   - **Body Safe Area:** Strictly bounded between `header.bottom + gap` and `footer.y - gap`.
   - **Footer Zone:** Company footer text, confidentiality label (`内部资料 · 请勿外传` etc., matching `brand-profile.json`), source footnote zone (just above footer), and native editable slide number at exact `page_number` coordinates.
4. **Closing Slide (`addClosingSlide`)**
   - Matches `closing_slide` background, company logo, Chinese closing headline (e.g., `谢谢聆听` / `感谢观看`), and optional contact block.
   - Respect `footer.page_number.show_on_closing` (normally `false`).

---

## 4. Chinese Corporate Typography & CJK Overflow Guardrails

Chinese glyphs are roughly square (`1em x 1em`), wider than Latin characters, and render slightly differently between Windows (`Microsoft YaHei`), macOS (`PingFang SC`), and Linux (`Noto Sans CJK SC`). Prevent wrapping and clipping defects proactively:

### Recommended Typography Scale (Adjust to Company Profile)

| Role | Typical Size (pt) | Hard Floor (pt) | Usage |
| :--- | :---: | :---: | :--- |
| Cover Title (`C0`) | 32–40 | 26 | Main presentation title on Slide 1 |
| Divider Title (`T1`) | 26–32 | 22 | Section divider headline |
| Slide Action Title (`T2`) | 20–24 | 18 | Chinese judgment headline (max 2 lines) |
| Section / Card Header (`T4`) | 14–16 | 12 | Panel, column, or chart titles |
| KPI Hero Metric (`T5`) | 24–36 | 20 | Large spotlight numbers (`+18.4%`, `¥2.4亿`) |
| Body & Bullets (`T7`) | 11–13 | 10 | Main readable Chinese copy |
| Table Header / Body (`T8`) | 10–12 | 9.5 | Readable table cells (never shrink prose rows below 9.5pt) |
| SO WHAT Strip (`T10`) | 11–13 | 10 | Executive implication / action box |
| Chart Axis & Data Labels (`T11`) | 9–10.5 | 8 | Native chart labels and legends |
| Source & Footer (`T14`) | 8–9.5 | 7.5 | Source citation, confidentiality tag, page number |

### CJK Layout Buffers (Cross-Platform Safety)

1. **Width Buffer:** Give every Chinese textbox **12%–15% extra horizontal width** beyond tight character count estimates (formula: `chars * fontSizePt / 72 * 1.15` inches for full-width Chinese characters).
2. **Height Buffer:** Set `lineSpacingMultiple: 1.2` to `1.35` for multi-line Chinese body text and reserve at least `1.4x` expected line height inside fixed panels/cards so LibreOffice and PowerPoint never clip the bottom line.
3. **Font Specification:** Set `fontFace` to the company's primary CJK font from `brand-profile.json` (e.g., `Microsoft YaHei` or `PingFang SC` or `Noto Sans CJK SC`). Document cross-platform font mapping in `STYLE_GUIDE.md` so Linux QA renders cleanly with `Noto Sans CJK SC` when Windows proprietary fonts are absent.
4. **No Split-Sentence Textboxes:** Keep a continuous Chinese sentence (including bold/accented keywords) inside **one** PptxGenJS text array (`[{ text: "关键结论：", options: { bold: true } }, { text: "..." }]`) rather than positioning separate textboxes side-by-side—this prevents broken spacing and baseline drift across OS renderers.
5. **No Metadata Leakage:** Never render internal IDs or instructions (`Evidence ID`, `target_language`, `SO WHAT:` raw English tag if the deck is pure Chinese—use `核心结论` / `管理启示` / `行动建议` unless the company prefers `SO WHAT`) unless explicitly intended for the audience.

---

## 5. Native Charts, Tables & Diagrams

- **Charts:** Use PptxGenJS native charts (`pres.ChartType.bar`, `line`, `area`, `doughnut`, `pie`, `scatter`) for standard business visuals so executives can click and edit underlying numbers directly in PowerPoint. Always use the company's `chart_palette` from `brand-profile.json`, highlight the focal series in the primary/accent color, and keep comparison series in muted neutral tones.
- **Tables:** Use PptxGenJS native `addTable` with explicit `colW`, balanced padding (`margin: [4, 6, 4, 6]`), crisp hairline borders (`colors.border`), bold header fill (`colors.primary` or tinted `colors.surface`), and readable `>= 9.5pt` Chinese text. Avoid giant empty whitespace cells.
- **Diagrams & Process Flows:** Build clean native PowerPoint shapes (`roundRect`, arrows, chevrons, connecting lines) with native editable text and `allsvgicons` vector icons. Keep connectors aligned to exact box centers/edges.

---

## 6. Mandatory `slide_manifest.json`

Have your generator script write a companion `slide_manifest.json` alongside the `.pptx` so `scripts/validate_pptx.py` can audit every slide automatically:

```json
{
  "deck_title": "2026年Q1业务复盘与Q2增长策略",
  "brand_profile": "company-profile/brand-profile.json",
  "generation_engine": "pptxgenjs",
  "icon_library": "tabler",
  "slides": [
    {
      "slide": 1,
      "archetype": "cover",
      "title": "2026年Q1业务复盘与Q2增长策略",
      "expected_pictures": 1,
      "assets": [
        {
          "path": "company-profile/assets/logo_inverse.png",
          "source": "company-profile",
          "role": "company_logo",
          "rights": "company-owned",
          "alt": "Company Logo"
        }
      ],
      "native_components": ["cover_title", "cover_subtitle", "cover_meta"],
      "min_font_size_pt": 12
    }
  ]
}
```
