# Chinese Corporate Slide Copy Humanization

This guide applies to **all Chinese text** in the presentation: cover titles, action headlines, executive summaries, bullet points, table cells, KPI annotations, `SO WHAT` strips, and speaker notes.

The goal is **natural, precise, authoritative Chinese corporate writing**—reading like a seasoned Chinese business leader or senior consultant wrote it, not like an LLM generating templated corporate fluff.

---

## Core Priority Order

When editing or drafting Chinese slide copy, enforce this strict hierarchy (lower goals must never violate higher ones):

> **Factual Accuracy & Source Fidelity > Formal Corporate Tone & Clarity > Scannability & Rhythm > Stylistic Polish**

---

## Step 1: Freeze All Factual Anchors First

Before rewriting or tightening any Chinese copy, lock every immutable anchor:
- Numbers, percentages, currency values, units, and calculation scopes
- Dates, quarters, fiscal years, and time ranges
- Company, product, department, regulatory, and person names
- Quotes, citations, and Evidence IDs

"Humanizing" changes **phrasing and structure**, never facts, certainty, or scope. Never invent concrete details, customer anecdotes, or precision that the source materials do not contain.

---

## Step 2: Strip Corporate AI Tells (Chinese Signal Audit)

Scan all drafted Chinese slide copy for clustered AI-isms and repair them:

| AI-ism Pattern | Chinese Examples to Cut or Rewrite | Corporate Fix |
| :--- | :--- | :--- |
| **Empty Corporate Buzzwords** *(without concrete referents)* | `赋能`、`闭环`、`抓手`、`底座`、`生态`、`颗粒度`、`全链路`、`沉淀`、`打法`、`飞轮`、`协同增效` | Replace with the actual verb, mechanism, owner, or metric (e.g., `通过自动化对账将月结周期从 7 天缩短至 2 天`, not `打造财务数字化底座，实现全链路提效赋能`). Keep a term only if it names a real company product/system. |
| **Abstract Inflation** | `彰显重要战略意义`、`奠定坚实基础`、`推动高质量发展`、`不断演变的行业格局`、`迈向新阶段的重要里程碑` | State what actually changed, for whom, and by how much. If no details exist in sources, keep the statement plain rather than inflating it. |
| **Assistant / Road-Sign Filler** | `本文将`、`接下来我们将看到`、`值得注意的是`、`需要指出的是`、`总的来说`、`综上所述` | Delete completely. Start directly with the conclusion or fact. |
| **Fake Dichotomy Shells** | Repeated `不是 A，而是 B`、`不在于 A，而在于 B`、`与其 A，不如 B` | Use only when a genuine strategic trade-off exists in the data; never use it as a rhetorical habit across multiple slides. |
| **Forced 3-Part Parallelism & Synonym Cycling** | Padding 2 real drivers into 3 symmetric slogans; cycling `企业 / 组织 / 机构` for the same subject | List only the actual number of evidence-backed items (2, 4, etc.). Keep one consistent noun for the same entity across the entire deck. |
| **Vague Authority & Empty Assertions** | `业内普遍认为`、`有观点指出`、`在一定程度上`、`用户体验显著提升`、`表现良好` | Name the exact source/data or downgrade certainty honestly. Replace vague praise with concrete metrics, time range, and baseline comparison. |
| **Subtitle Echoing Title** | Slide title states the conclusion; subtitle or `SO WHAT` merely paraphrases the exact same words | Title = judgment; body = proof; `SO WHAT` = next action, risk, or owner. Cut any line that adds zero new information. |
| **Forced Slang / Fake Casualness** | `说实话`、`怎么说呢`、`哈哈`、exaggerated punctuation (`！` everywhere), rhetorical clickbait | **Strictly forbidden in corporate decks.** Formal, calm, direct Mandarin is authentic for executives; never fake "humanity" with casual filler. |

---

## Step 3: Slide-Specific Writing Rules (Chinese Corporate Register)

1. **Action Headlines (18–32 Chinese characters ideal; max 2 lines):**
   - Subject + concrete verb + quantified outcome or strategic contrast.
   - Example:
     - *AI-slop:* `数字化转型赋能供应链全链路升级，奠定未来增长坚实底座`
     - *Humanized:* `供应链系统上线 6 个月后，库存周转天数下降 11 天，缺货率降至 1.8%`
2. **Bullet Points (Scannable & Asymmetric):**
   - Lead each bullet with a **short bold anchor phrase** (`3–7` Chinese chars) followed by a colon or em-space, then 1 crisp fact/mechanism (`15–35` Chinese chars).
   - Avoid uniform robotic cadence where every slide has 3 cards x 3 bullets of identical character length. Vary structure naturally based on evidence (2 sharp drivers on one slide, a 4-row comparison table on another).
3. **Separate Facts, Judgments, and Actions:**
   - **Fact:** `2025 年华南区新客获取成本升至 420 元（同比 +24%，来源：E07）`
   - **Judgment:** `投放效率下降主要源于信息流竞价上升，而非转化页面故障`
   - **Action:** `Q2 将 30% 预算从泛流量转向老客转介绍，由增长团队于 4 月底前落地`
4. **Punctuation & Mixed Chinese/Latin Typography:**
   - Use standard Chinese full-width punctuation (`，。：；（）`) inside Chinese sentences; never mix half-width commas/colons inconsistently.
   - Put a clean half-width space between Chinese characters and Latin letters/numbers (e.g., `Q3 营收增长 18.4%`, `SaaS 续费率`), unless the company's `STYLE_GUIDE.md` specifies otherwise.
   - Avoid em-dash (`——`) overload in short slide bullets; use colons, commas, or crisp line breaks instead.
5. **De-Decoration Content Test:**
   - Mentally strip away colors, icons, and boxes. If a slide's plain Chinese text cannot answer **"发生了什么？为什么？接下来做什么？"**, fix the content before styling the slide.

---

## Step 4: Two-Pass Self-Check Before Locking Copy

1. **Pass 1 — Fidelity Check:** Verify every number, date, entity, unit, and caveat still matches the Evidence Table with zero hallucinated claims or inflated certainty.
2. **Pass 2 — Executive Read-Aloud Check:** Read each slide title and `SO WHAT` aloud as if presenting to a Chinese VP/CEO. Fix any spot that sounds like a generated template, repetitive slogan, or translated English prose. Do not output self-scores or meta-commentary in the final deck.
