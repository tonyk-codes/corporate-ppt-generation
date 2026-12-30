# Slide Visual Anti-Slop Audit

Distilled from design-critique principles specifically for **corporate PowerPoint presentations**. Inspect every rendered slide PNG with a skeptical executive eye—do not settle for "clean enough for an AI template."

---

## Priority Order of Visual Critique

Always fix higher-priority issues before cosmetic polish:

1. **Truth & Brand Fidelity** — Fabricated stats, placeholder text, wrong/stretched logos, or ignoring the company's real brand identity.
2. **Executive Readability & Layout Defects** — Text clipping, CJK overflow, colliding labels, microscopic tables, buried key takeaway, or wasted screen area.
3. **Anti-Slop Visual Craft** — Generic AI-generated slide clichés (both "old default" and "new default").

---

## 1. Non-Negotiable Rules

- **Company Brand Always Wins:** Respect the onboarded `company-profile/brand-profile.json` (logo, colors, typography, header/footer). Never replace a real company identity with a trendy generic template.
- **Never Trade One Template for Another:** Fixing an ugly purple gradient by turning every slide into identical rounded white boxes with thin gray borders is just swapping old slop for new slop.
- **Never Invent Polish Data:** Never pad a chart, KPI strip, or comparison table with estimated/invented numbers (`"效率提升 300%"`, `"行业领先"` without source) just to fill layout symmetry.
- **Never Change a Healthy Slide Just to Look Different:** If a slide is sharp, scannable, on-brand, and proves its headline cleanly, leave it alone.

---

## 2. Old AI-Slop Tells (Must Eliminate Unless Explicitly Part of Company Brand)

- **Gratuitous purple/indigo/blue-to-pink gradients** on covers, cards, or chart bars.
- **Sparkle icons (`✨`), rocket/lightbulb clichés, or raw emoji (`🚀`, `🔥`, `💡`, `✅`)** standing in for corporate vector icons.
- **Heavy drop shadows, neon glows, decorative floating blobs, or glassmorphism** behind text.
- **Cards nested inside cards** (redundant boxes within boxes).
- **Decorative pill badges** (`"核心"`, `"重点"`, `"升级"`, `"NEW"`) slapped onto items that are not real status tags.

---

## 3. New AI-Slop Tells (Subtle "Tasteful Generic" Patterns to Break)

Modern LLM slide decks often look neat at first glance yet feel unmistakably synthetic. Check every rendered PNG for these tells:

| Tell | What It Looks Like on Slides | How to Fix It |
| :--- | :--- | :--- |
| **Monotonous White Card Grid** | Every slide has 3–4 identical rounded white cards with 1px gray borders and soft drop shadows. | Use the company's natural layout language: clean whitespace, hairline dividers, asymmetric chart + commentary splits, full-width structured tables, or subtle tinted panels. Vary slide layouts to match the data structure. |
| **Icon-in-Tinted-Square Rows** | Every bullet, feature, or column begins with a stock icon inside a pastel rounded square. | Use icons selectively where categories genuinely benefit from visual scanning; otherwise use crisp bold Chinese lead-ins, clean alignment, or subtle numeric indices. |
| **Thick Left Accent Stripes Everywhere** | Every box/panel has a thick 4pt colored stripe down its left border. | Reserve a left accent stripe strictly for a single true callout, quote, or `SO WHAT` bar—never every card on the slide. |
| **Fake `01 / 02 / 03` Numbering** | Giant `01`, `02`, `03` badges placed over parallel categories that are not sequential steps. | Use numbers only for real ordered phases, ranked priorities, or timelines. |
| **Meaningless Colored Dots** | Little colored circles beside labels that carry no RAG/status meaning. | Remove decorative dots; use colored dots only for true status indicators (e.g., 正常/风险/延期 with legend). |
| **Accent-Highlighted Single Word in Headlines** | Coloring one random phrase in every slide title with the accent color for drama. | Keep slide action titles clean and unified in primary dark text; reserve accent color for the focal data series, key KPI number, or `SO WHAT` action bar. |
| **Subtitle Repeating the Title** | Gray sub-headline directly under the action title saying the exact same thing in slightly different Chinese words. | Delete redundant subtitles. Use the space for the actual chart, table, or quantified evidence. |
| **3-KPI-Tiles Top Bar on Every Slide** | Putting a row of 3 big stat tiles across the top of slides that don't need them. | Use spotlight KPIs only where 2–4 anchor metrics frame the core proof; let charts and tables own the visual focus on analytical slides. |
| **Off-Grid Spacing & Token Sprawl** | Inconsistent margins, random corner radii (`4px`, `8px`, `12px`), 5 different gray shades, or misaligned column tops. | Snap every element to a clean column grid (`12-column` or `2/3 + 1/3` / `60/40`), lock 1 corner radius (or sharp editorial corners per company style), and reuse exact tokens from `brand-profile.json`. |
| **Centered Walls of Text** | Center-aligning multi-line Chinese paragraphs or bullet lists inside cards. | Left-align all Chinese body copy, bullet lists, and narrative cells. Reserve center alignment strictly for Cover/Closing titles, short KPI numbers, and compact table headers. |

---

## 4. The Brand Identity Test & Fresh-Eyes Pass

Before signing off on the final rendered PNGs:

1. **The Brand Identity Test:** Mentally cover the company logo in the corner. Does this deck still look unmistakably like it belongs to **this company's** executive presentation library (surface colors, typography, density, tone)—or could it belong to any random AI pitch deck?
2. **Slide-to-Slide Rhythm Check:** View all rendered PNGs in sequence (`slide-01.png` through `slide-NN.png`). Verify that no 3 consecutive content slides repeat the exact same visual template unless intentionally structured as a comparative series (e.g., regional deep dives).
3. **Final Fix Pass:** Fix the highest-impact 2–3 visual weaknesses, re-render, and re-verify before handing off the `.pptx`.
