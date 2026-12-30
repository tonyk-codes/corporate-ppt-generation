# Source Material Analysis (MBB Evidence Standard)

## Purpose

Before writing any slide outline, convert heterogeneous source materials (`.docx`, `.pdf`, `.xlsx`, `.csv`, `.txt`, `.md`, or pasted notes) into an auditable, traceable **Evidence Table**. Every executive claim on every slide must be defensible: what supports it, what qualifies or weakens it, what is missing, and which visual best expresses it.

---

## Mandatory Evidence Table

Record every key claim, metric, comparison, recommendation, caveat, or decision implication as its own row:

| ID | Claim or Metric | Value | Unit | Period | Source Location | Confidence | Conflict / Caveat | Business Implication | Recommended Visual |
| :--- | :--- | ---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| E01 | ... | ... | ... | ... | `file.xlsx / Sheet2!B14` | High | ... | ... | Grouped Bar Chart |

- Record **exact locations**: filename, page number, sheet/cell range, section heading, or table name.
- Preserve **original units** while noting normalized units for cross-item comparison.
- Separate **facts**, **interpretations**, and **recommendations** clearly.

---

## Analysis Workflow

1. **Inventory inputs:** List every input file and define its role (primary financial data, market research, internal strategy memo, interview notes, etc.).
2. **Extract structured facts:** Pull titles, narrative arguments, tables, chart values, dates, units, scopes, and footnotes.
3. **Normalize carefully:** Align periods and units for comparison without overwriting original values. Only compute derived metrics (e.g., YoY %, CAGR, share %) when all inputs and formulas are explicit in the sources.
4. **Flag missing evidence:** Mark gaps openly—never backfill missing numbers with general knowledge or assumptions.
5. **Reconcile duplicates and conflicts:** Merge identical claims and surface contradictions explicitly.
6. **Stress-test conclusions:** For each candidate executive takeaway, identify both the strongest supporting evidence and the strongest counter-argument or caveat.
7. **Map to visuals:** Pair every evidence cluster with a concrete visual form (bar/line/waterfall chart, structured table, 2x2 matrix, funnel, roadmap, or structured callout).

---

## Evidence-Driven Brainstorming

Never jump straight from reading source files to a single rigid outline. Run a concise brainstorming step grounded in the evidence table:

1. **Propose 2–3 candidate storylines**, each stating:
   - Core executive thesis (1 sentence)
   - Issue tree or hypothesis tree
   - Top 5–8 anchor Evidence IDs
   - Major caveats, conflicts, or data gaps that weaken this angle
   - Best-fit audience / meeting context (e.g., Board review, Quarterly Business Review, Sales pitch, Project kickoff)
   - Why to choose or reject this storyline
2. **Build a Slide Material Pool:**
   - Quantified highlights (KPIs, rankings, trends, comparisons, distributions, funnels, timelines)
   - Structured qualitative evidence (tables, frameworks, risks, owners, milestones)
   - Items that are **directional only** (cannot be plotted as exact charts)
   - Open data questions requiring user input before finalizing numbers

Recommend one primary storyline and explain why it serves the user's decision goal better than the alternatives.

---

## Handling Data Conflicts

When two sources disagree:
1. Keep **both** values visible in the evidence table.
2. Cite each source's exact location, period, and scope.
3. Recompute only if raw underlying inputs exist.
4. Explain likely causes (rounding, fiscal vs. calendar period, scope/denominator difference, forecast vs. actual, stale draft).
5. Recommend how to present it on the slide—and ask the user to choose whenever the discrepancy changes an executive conclusion.

Never silently "fix" or average conflicting numbers.

---

## Missing Information Labels

Use explicit tags whenever evidence is incomplete:
- `Not Provided` (`未提供`)
- `Cannot Derive` (`无法推导`)
- `Directional Only` (`仅方向性判断`)
- `External Verification Needed` (`需要外部验证`)

Never fabricate market sizes, growth rates, customer counts, rankings, quotes, or sources.

---

## Exit Criteria (Before Storyline Convergence)

Do not move to SCR slide planning until:
- All key claims have explicit source locations, units, and periods.
- Material data conflicts and missing evidence are surfaced openly.
- 2–3 candidate storylines have been compared with a clear recommendation.
- Every candidate slide has a real material pool (not empty topic placeholders).
