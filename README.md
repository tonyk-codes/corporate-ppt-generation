# Corporate PPT Generation (`corporate-ppt-generation`)

A single, consolidated AI agent skill (packaged as a thin Antigravity plugin) for generating **executive-grade, fully editable Chinese corporate PowerPoint (`.pptx`) decks** that match your company's real slide templates—cross-platform on **Windows, macOS, and Linux (Fedora / Ubuntu / Arch)**.

Instead of forcing you to choose among generic color templates or requiring an AI image-generation account, `corporate-ppt-generation` learns your company's actual **logo, color palette, typography, cover slide, section dividers, header, footer, page numbers, and closing slide** directly from 1–5 finished company `.pptx` samples during first-time setup.

---

## Key Capabilities Consolidated Into One Skill

1. **First-Time Company Style Onboarding** — Extracts your real corporate brand profile (`company-profile/brand-profile.json` + `STYLE_GUIDE.md`) and logo assets locally from your own `.pptx` samples. Private company files stay strictly local (`.gitignore`d).
2. **MBB Evidence Audit & SCR Storyline** — Turns raw `.docx`, `.pdf`, `.xlsx`, `.txt`, or business notes into a traceable evidence table, sharp Situation–Complication–Resolution (SCR) narrative, and action-titled slide plan—zero fabricated metrics.
3. **Humanized Chinese Corporate Copy** — Strips AI buzzwords (`赋能`, `闭环`, `抓手`, `底座`), template symmetry, and robotic phrasing while preserving factual anchors and formal Chinese executive register.
4. **Vector Icons & Strict Editable Assets** — Dynamically fetches clean SVG icons and external brand logos via the lightweight `allsvgicons` MCP server (no 60 MB local icon dump), caches reused SVGs locally, and keeps all titles, tables, charts, labels, and takeaways as native editable PowerPoint objects.
5. **Cross-Platform Build, Validation & Anti-Slop Visual QA** — Builds editable `.pptx` files with **Node.js + PptxGenJS**, validates OOXML integrity & typography floors, renders every slide to PNG locally, and audits rendered slides to eliminate AI-template clutter before handoff.

---

## Online vs. Offline Requirements

| Process / Component | Online or Offline? | Notes |
| :--- | :---: | :--- |
| **AI Agent (LLM)** | Online | Plans storyline, writes Chinese copy, generates PptxGenJS code, inspects rendered PNGs. |
| **Icons & Brand Logos (`allsvgicons` MCP)** | Online *(cached locally)* | Uses `https://i.allsvgicons.com/mcp` (free tier: 20 calls/day). Downloaded SVGs are cached in `company-profile/icons-cache/` for offline reuse. |
| **First-time Dependency Install** | Online *(once)* | `npm install` (`pptxgenjs`), Python `.venv` (`python-pptx`, `Pillow`), and OS renderer tools. |
| **Company `.pptx` Sample Onboarding** | **100% Offline** | `extract_brand_profile.py` parses local `.pptx` samples on your machine. |
| **Source Document Analysis & PPTX Build** | **100% Offline** | Local Python/Node.js execution via PptxGenJS. |
| **Validation & Slide PNG Rendering** | **100% Offline** | Windows PowerPoint COM (or LibreOffice) / macOS & Linux LibreOffice + `pdftoppm`. |
| **ImageGen Account** | **Not Required** | Completely removed; your real company template drives visual styling. |

---

## Installation (Windows, macOS, Linux / Fedora)

Clone or download this repository anywhere on your laptop (you never need to push anything back to GitHub):

```bash
git clone https://github.com/<your-username>/corporate-ppt-generation.git
cd corporate-ppt-generation
```

### Linux (Fedora / Ubuntu / Arch) & macOS

1. **Install local slide-rendering tools & Chinese fonts** (needed for visual QA PNG previews):
   - **Fedora Linux:**
     ```bash
     sudo dnf install -y nodejs npm python3 libreoffice-impress poppler-utils \
       google-noto-sans-cjk-sc-fonts google-noto-serif-cjk-sc-fonts
     fc-cache -fv
     ```
   - **Ubuntu / Debian:**
     ```bash
     sudo apt-get update && sudo apt-get install -y nodejs npm python3 python3-venv \
       libreoffice-impress poppler-utils fonts-noto-cjk
     fc-cache -fv
     ```
   - **macOS (Homebrew):**
     ```bash
     brew install node python poppler
     brew install --cask libreoffice
     ```

2. **Run the installer script:**
   ```bash
   bash setup/install.sh
   ```
   This installs `pptxgenjs`, creates a local `.venv` with `python-pptx` and `Pillow`, creates your gitignored `company-profile/` directory, and links the plugin (including the `allsvgicons` MCP config) into `~/.gemini/config/plugins/corporate-ppt-generation`.

### Windows (PowerShell)

1. Ensure **Node.js (LTS)** and **Python 3.10+** are installed (plus **Microsoft PowerPoint**—or LibreOffice as a fallback—for PNG rendering).
2. Run the PowerShell installer from the repo directory:
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\setup\install.ps1
   ```
   This installs `pptxgenjs` and `.venv` dependencies and links the plugin into `%USERPROFILE%\.gemini\config\plugins\corporate-ppt-generation`.

### Using Outside Antigravity (Claude Code / Cursor / Codex)

The skill itself lives cleanly at `skills/corporate-ppt-generation/SKILL.md`. Copy or symlink `skills/corporate-ppt-generation/` into your agent's skills folder and register the `allsvgicons` MCP server (`https://i.allsvgicons.com/mcp`) in your agent's MCP config.

---

## First-Time Company Setup (Do Once Per Laptop)

1. Place **1–5 finished company `.pptx` decks** (ideally showing Cover, Content, and Closing slides) inside:
   ```text
   corporate-ppt-generation/company-profile/samples/
   ```
   *(Everything in `company-profile/` is gitignored and stays strictly local on your machine.)*

2. Open Antigravity and tell the agent:
   > *"Set up my company PPT style from my sample .pptx files using corporate-ppt-generation."*

3. The agent runs `extract_brand_profile.py`, renders sample slides, inspects them visually, and saves `company-profile/brand-profile.json` and `company-profile/STYLE_GUIDE.md` for your confirmation.

4. Once confirmed, you can generate Chinese corporate decks anytime:
   > *"Turn this Q1 report into a 12-slide Chinese executive PPTX in our company style."*

---

## Repository Structure

```text
corporate-ppt-generation/
├── plugin.json                              # Thin Antigravity plugin manifest (exposes 1 skill)
├── mcp_config.json                          # Auto-wires allsvgicons MCP server
├── package.json                             # Node dependency: pptxgenjs
├── requirements.txt                         # Python dependencies: python-pptx, Pillow
├── setup/
│   ├── install.sh                           # macOS & Linux (Fedora/Ubuntu/Arch) setup script
│   └── install.ps1                          # Windows PowerShell setup script
├── company-profile.example/                 # Canonical example schema & style guide
└── skills/
    └── corporate-ppt-generation/
        ├── SKILL.md                         # Single unified English skill entrypoint
        ├── references/                      # Progressive-disclosure guides loaded per phase
        │   ├── onboarding-brand.md
        │   ├── source-analysis.md
        │   ├── storyline.md
        │   ├── copy-humanization.md
        │   ├── icons-and-assets.md
        │   ├── ppt-production.md
        │   ├── quality-assurance.md
        │   └── visual-anti-slop.md
        └── scripts/                         # Cross-platform automation scripts
            ├── extract_brand_profile.py
            ├── render_pptx.py
            ├── export_ppt_render.ps1
            ├── validate_pptx.py
            └── inspect_pptx_objects.py
```

---

## Upstream Inspiration & Attribution

This single consolidated skill distills and adapts workflow ideas from five open-source skills into one unified corporate PPT pipeline:
- **CyberPPT** (`https://github.com/crazyykhllc-bit/CyberPPT`) — MBB evidence table, SCR storyline discipline, editable PptxGenJS production & QA gates.
- **humanize-chinese-writing** (`https://github.com/fy-agent/humanize-chinese-writing`) — Chinese copy anti-AI-ism audit & factual-anchor discipline.
- **allsvgicons-skills** (`https://github.com/TheTechBasket/allsvgicons-skills`) — Real open-source SVG icon & brand logo sourcing via MCP.
- **pptx-visual-assets** (`https://github.com/wshobson/agents/tree/main/plugins/pptx-deck-creation/skills/pptx-visual-assets`) — Editable PPTX visual asset placement, provenance & SVG hygiene.
- **unslop-anything** (`https://github.com/erkamyaman/unslop-anything`) — Anti-slop visual critique principles adapted for corporate slide design.
