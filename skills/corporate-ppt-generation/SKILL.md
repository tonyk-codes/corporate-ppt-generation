---
name: corporate-ppt-generation
description: >-
  End-to-end Chinese corporate PowerPoint (.pptx) generator and visual polisher.
  Learns your company's real visual identity (logo, color scheme, fonts, cover
  page, section dividers, header, footer, page numbers, and closing page) from
  finished .pptx samples during first-time setup, then turns business documents,
  reports, or data into consulting-grade, humanized Chinese corporate decks
  using PptxGenJS, AllSVG Icons MCP, strict editable-asset rules, and
  cross-platform visual anti-slop QA (Windows, macOS, and Linux/Fedora). Use
  whenever the user asks to set up a company PPT template/style, create a
  Chinese corporate presentation, turn source reports into slides, or audit and
  polish an existing .pptx deck.
---

# Corporate PPT Generation

Generate consulting-grade, fully editable **Chinese corporate PowerPoint (`.pptx`)** decks that faithfully match your company's real slide templates—without generic AI aesthetics, without 8-palette guesswork, and without requiring an image-generation account.

`<skill-dir>` refers to the directory containing this `SKILL.md` file. `<repo-root>` is `<skill-dir>/../..` (where `package.json`, `.venv/`, and the local gitignored `company-profile/` directory live).

---

## Non-Negotiable Principles

1. **Company Brand First:** Every generated deck must follow the user's onboarded `company-profile/brand-profile.json` (logo, palette, fonts, cover, header, footer, page numbers, closing slide). Never overwrite a real corporate identity with generic templates.
2. **Zero Fabricated Facts:** Every metric, quote, date, ranking, and claim must trace directly to user-supplied source materials or be explicitly labeled as a gap.
3. **Humanized Chinese Executive Copy:** Output slides in crisp, natural, formal Chinese corporate prose—no empty buzzwords (`赋能`, `闭环`, `抓手`, `底座`), no robotic three-part parallelism, no filler transitions.
4. **Native Editable Objects:** All titles, subtitles, bullets, KPIs, tables, chart labels, legends, sources, headers, footers, and `SO WHAT` takeaways must be native editable PowerPoint elements. Never flatten slides into screenshots.
5. **Real Vector Icons Only:** Fetch icons and official brand logos via `allsvgicons` MCP (or cached SVGs). Stick to one icon set per deck. Never hand-draw SVG icon paths or use emoji as icons.
6. **Rendered Visual Proof:** Generating a `.pptx` file is not completion. Validate structure, render every slide to PNG locally, inspect the rendered PNGs for layout/CJK/anti-slop defects, fix issues, and re-render before delivery.

---

## Workflow Overview & Reference Gates

Read the mandatory reference file(s) **before** executing each phase—never rely on memory or summaries.

| Phase | Goal | Mandatory References | Gate / Exit Condition |
| :--- | :--- | :--- | :--- |
| **0. Company Onboarding** *(first-time or brand update)* | Learn company style from 1–5 finished `.pptx` samples | `references/onboarding-brand.md` | User confirms `company-profile/brand-profile.json` & `STYLE_GUIDE.md` |
| **1. Evidence, Storyline & Copy** | MBB evidence table, SCR storyline, Chinese slide outline & humanized copy | `references/source-analysis.md`, `references/storyline.md`, `references/copy-humanization.md` | **Gate 1:** User approves storyline, slide count, outline, chart plan & Chinese copy |
| **2. Icons, Assets & PPTX Build** | Fetch vector icons/logos and build editable `.pptx` via PptxGenJS | `references/icons-and-assets.md`, `references/ppt-production.md` | Editable `.pptx` + `slide_manifest.json` built cleanly |
| **3. Render, Validate & Anti-Slop QA** | Validate XML, render PNGs cross-platform, audit visuals & fix defects | `references/quality-assurance.md`, `references/visual-anti-slop.md` | Validator passes + rendered PNGs visually verified defect-free |

---

## Phase 0: First-Time Company Style Onboarding

Before generating any deck, check whether `<repo-root>/company-profile/brand-profile.json` exists.

- **If it already exists:** Load it and announce which company profile is active (skip onboarding unless the user asks to refresh or switch company style).
- **If it does NOT exist:**
  1. Read `references/onboarding-brand.md`.
  2. Ask the user to provide **1–5 finished or ideal company `.pptx` sample files** (either place them in `<repo-root>/company-profile/samples/` or give file paths directly).
  3. Run the local extraction script:
     ```bash
     python scripts/extract_brand_profile.py --samples "<sample1.pptx>" "<sample2.pptx>" --out-dir "<repo-root>/company-profile"
     ```
  4. Render sample slides with `scripts/render_pptx.py` and visually inspect them to confirm:
     - Company logo asset(s), aspect ratio, and exact placement on Cover, Content, and Closing slides.
     - Color palette (background, primary brand color, secondary/accent, text, muted gray, divider lines, chart series palette).
     - Chinese & Latin font stack (e.g., `Microsoft YaHei` / `Noto Sans CJK SC` / `PingFang SC` + `Arial`/`Calibri`) and typography scale.
     - Cover (first) page structure, Section Divider / TOC (if used), Content header/footer/confidentiality notice/page-number layout, and Closing (end) page structure.
  5. Write `<repo-root>/company-profile/brand-profile.json` and `<repo-root>/company-profile/STYLE_GUIDE.md`.
  6. Present a concise summary to the user and ask for confirmation before proceeding.
  - *Fallback:* If the user explicitly wants to generate a deck without providing company samples yet, ask for their company's primary color, font preference, and logo path (or use a clean neutral executive default from `company-profile.example/`) and clearly note that onboarding was skipped.

---

## Phase 1: Evidence Audit, SCR Storyline & Chinese Copy Lock

1. Read `references/source-analysis.md`, `references/storyline.md`, and `references/copy-humanization.md`.
2. **Audit Source Materials:** Build an MBB-grade evidence table recording every key fact, number, unit, time period, source location, confidence, caveat, and recommended visual. Flag data conflicts and missing evidence explicitly—never fill gaps with invented numbers.
3. **Brainstorm & Select SCR Storyline:** Propose 2–3 candidate storylines grounded in the evidence table, recommend the sharpest Situation–Complication–Resolution (SCR) arc for the target executive audience, and explain the trade-off.
4. **Build Slide-by-Slide Plan (Chinese Content):** For every slide, specify:
   - Slide archetype (`cover`, `toc`, `divider`, `content`, `closing`) mapped to the company brand profile
   - Action-oriented Chinese conclusion title (complete judgment sentence, not a passive topic label)
   - Key argument, supporting evidence IDs, caveats, chart/table/diagram plan, `SO WHAT` executive takeaway, and target layout density
5. **Humanize Chinese Copy Before Locking:** Apply `references/copy-humanization.md` to all drafted Chinese titles, bullets, KPI labels, and `SO WHAT` blocks:
   - Freeze all factual anchors (numbers, dates, units, entities, source IDs).
   - Strip AI buzzwords, hollow framing, forced 3-part symmetry, and lecture-style filler while keeping formal corporate Mandarin register.
6. **STOP at Gate 1:** Present the evidence summary, open data conflicts/questions, recommended SCR, and full Chinese slide outline. Wait for user approval before writing PPTX code.

---

## Phase 2: Icons, Editable Assets & PptxGenJS Build

1. Read `references/icons-and-assets.md` and `references/ppt-production.md`.
2. **Icons & External Brand Logos:**
   - Lock **one** consistent icon set for the entire deck (default: `tabler` or `lucide`, matching the company profile's `icon_style`).
   - Use the `allsvgicons` MCP tools (`search_icons`, `get_icon`, `find_brand_logo`)—or direct SVG download (`https://i.allsvgicons.com/<prefix>/<name>.svg`) when saving many icons—and cache downloaded SVGs under `<repo-root>/company-profile/icons-cache/` so reused icons work offline.
   - Tint monochrome icons to match the company's primary/accent/muted palette; keep official brand colors for third-party company logos.
3. **Editable Visual Asset Discipline:**
   - Only add visual assets that directly aid comprehension.
   - Preserve native aspect ratios; place captions adjacent rather than overlaid; keep visuals behind readable text in z-order.
   - Use clean vector SVGs (never raster wrapped in SVG) and keep all essential text, legends, axis labels, values, and process steps as native editable PowerPoint objects.
4. **Build Editable `.pptx` with Node.js + PptxGenJS:**
   - Load `<repo-root>/company-profile/brand-profile.json` programmatically so slide size, colors, fonts, logos, headers, footers, page numbers, cover slide, and closing slide match the company style deterministically.
   - Use PptxGenJS native textboxes, tables, charts, and shapes. Ensure every element has strictly positive width/height and stays inside safe slide margins.
   - Apply CJK width & line-height buffers (from `references/ppt-production.md`) so Chinese characters never wrap unexpectedly or clip across Windows PowerPoint, macOS, and Linux LibreOffice.
   - Emit `slide_manifest.json` alongside the `.pptx` recording slide roles, editable text objects, native components, icons/assets provenance, and font sizes.

---

## Phase 3: Cross-Platform Validation, Rendering & Anti-Slop Visual QA

1. Read `references/quality-assurance.md` and `references/visual-anti-slop.md`.
2. **Structural & Editable Validation:**
   ```bash
   python scripts/validate_pptx.py "<output.pptx>" --manifest "<slide_manifest.json>" --brand "<repo-root>/company-profile/brand-profile.json" --strict
   python scripts/inspect_pptx_objects.py "<output.pptx>"
   ```
   Fix all reported errors (negative/zero dimensions, out-of-bounds shapes, placeholder leftovers, sub-floor font sizes, uneditable flattened visuals, brand mismatches).
3. **Cross-Platform Slide Rendering to PNG:**
   ```bash
   python scripts/render_pptx.py "<output.pptx>" --out-dir "<renders_dir>"
   ```
   *(Automatically uses Microsoft PowerPoint COM on Windows for native fidelity, or LibreOffice + `pdftoppm` on macOS, Linux/Fedora, and Windows without PowerPoint.)*
4. **Visual Inspection & Anti-Slop Critique:**
   - Open and inspect **every** rendered slide PNG with `read_file`.
   - Check against both `references/quality-assurance.md` (text clipping, CJK line-wrap overflow, overlapping labels, misaligned header/footer/logo, missing sources/units) and `references/visual-anti-slop.md` (monotonous white card grids, gratuitous gradients, icon-in-tinted-square monotony, decorative pills/dots, weak hierarchy, generic-template feel).
   - Fix structural/readability defects first, then visual polish, re-run validation + rendering, and verify clean PNGs before handing back to the user.

---

## Adapting Scope (Express / Revision Mode)

- **Full Corporate Deck (default):** Run Phases 0 (if needed) -> 1 (Gate 1) -> 2 -> 3.
- **Quick Draft or Targeted Revision on an Existing `.pptx`:** If the user explicitly asks for a fast update or polishing an existing deck, you may compress Phase 1 into a concise bulleted change plan before editing, while **still enforcing** the company brand profile, Chinese copy humanization, editable visual asset rules, and Phase 3 validation + PNG visual QA.
- **Style Re-Onboarding Only:** Run Phase 0 alone whenever the user wants to register or update company `.pptx` samples.
