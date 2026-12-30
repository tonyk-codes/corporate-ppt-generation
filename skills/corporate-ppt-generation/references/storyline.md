# SCR Storyline & Slide Architecture

## Building the Executive Argument (SCR)

Structure the deck as a decision-driving narrative—not a dump of raw facts:

- **Situation (S):** Stable, agreed context the audience already accepts.
- **Complication (C):** The shift, tension, bottleneck, risk, or opportunity forcing a decision now.
- **Resolution (R):** Evidence-backed strategic choices, priorities, capabilities, and concrete next actions.

SCR is an argument spine, not three decorative section labels. Every slide must create the logical reason to read the next slide.

---

## Evaluating Candidate Storylines

Before locking the final outline, compare the 2–3 candidate SCR storylines from Source Analysis across five criteria:
1. **Argument Sharpness:** Does it state an actionable executive judgment rather than summarizing materials?
2. **Evidence Strength:** Are the core claims backed by high-confidence source data?
3. **Visualizability:** Can key pages become real charts, tables, matrices, funnels, or roadmaps rather than walls of bullets?
4. **Information Density:** Does each slide carry enough structured substance without turning into sparse filler cards?
5. **Audience Fit:** Does it match the decision-makers, meeting length, and requested slide count?

---

## Slide-by-Slide Blueprint Requirements

For every content slide in the Gate 1 outline, specify:

| Field | Requirement |
| :--- | :--- |
| **Slide # & Archetype** | `cover`, `toc`, `divider`, `content`, or `closing` (mapped to `company-profile/brand-profile.json`) |
| **SCR Role** | Situation, Complication, Resolution, Bridge, or Executive Summary |
| **Chinese Action Title** | Complete, defensible judgment sentence in crisp executive Chinese |
| **Core Argument** | Logical chain supporting the title, including necessary assumptions |
| **Evidence IDs** | Traceable IDs from the Evidence Table (`E01`, `E04`, ...) |
| **Caveat / Gap** | Missing data, directional-only limits, or scope qualifiers |
| **Primary Visual & Chart Plan** | Chart/table/matrix/flow type, metrics, series, comparisons, callouts, and source IDs |
| **Layout & Density Plan** | Zone count, primary visual vs. commentary ratio (e.g., 65/35 split), table/callout/KPI count |
| **SO WHAT Takeaway** | One crisp Chinese business implication or action box |
| **Transition** | What question the next slide answers |

---

## Chinese Corporate Action-Title Test

Avoid passive topic labels; write complete, evidence-backed executive judgments in Chinese:

- **Weak (Topic Labels — Avoid):**
  - `市场概览` (Market Overview)
  - `Q3 销售数据分析` (Q3 Sales Analysis)
  - `渠道策略` (Channel Strategy)
- **Strong (Action Titles — Use):**
  - `整体市场回暖，但增量利润正加速向高毛利细分赛道集中`
  - `Q3 营收同比增长 18%，主要由华东大客户续费率提升拉动`
  - `缺乏单店盈利模型支撑的渠道扩张将持续稀释净利率`

Every strong title must survive the test: *"If an executive challenges this headline, does the chart/table on this exact slide prove it?"*

---

## Slide Information Hierarchy

Build every content slide in top-to-bottom / left-to-right scanning order:

1. **Action Title** (executive judgment)
2. **Primary Visual / Core Evidence** (chart, structured table, matrix, or process diagram)
3. **Supporting Evidence / Breakdown** (2–4 concise, structured commentary blocks or KPI callouts)
4. **SO WHAT / Decision Action Bar** (concrete business implication, owner, or next step)
5. **Source & Period Footnote** (exact citation, units, and scope)

Never drop a chart onto a slide without stating what it proves.

---

## Slide Capacity & Density Balance

- Target **one core question per slide**. High executive value comes from structured evidence, never from microscopic fonts or crammed paragraphs.
- Typical high-value corporate content slide:
  - 1 Chinese Action Title (1–2 lines max)
  - 1 Primary Chart, Table, or Structured Framework (55%–70% of content area)
  - 2–4 Concise Evidence / Insight Callouts (30%–45% of content area)
  - 1 `SO WHAT` Takeaway Strip (optional when title + callouts already state the action clearly—do not repeat the title verbatim)
  - 1 Clean Source/Scope Line
- **Split** a slide when it carries two unrelated conclusions. **Merge** slides when evidence repeats without advancing the argument.
- If a planned slide lacks evidence, flag it as a **Low-Density Risk** at Gate 1 and ask the user for data or merge the slide—never pad it with generic filler text.

---

## Gate 1 Approval Package

Before generating PPTX code, present:
1. **MBB Evidence Summary** (key facts, open conflicts, and missing data)
2. **Storyline Options & Recommended SCR** (2–3 options briefly compared + recommended choice)
3. **Full Chinese Slide-by-Slide Outline** (archetype, humanized Chinese action title, key bullets/data, chart/visual plan, `SO WHAT`, Evidence IDs)
4. **Open User Decisions** (any conflicting figures, scope choices, or missing data)

**Stop and wait for user approval before Phase 2.**
