# Icons, Brand Logos & Editable Visual Assets

Use visual assets strictly to clarify a slide's message—never to flatten editable content or decorate empty space.

---

## 1. Sourcing Icons & External Brand Logos (`allsvgicons` MCP)

This repo ships **without** a bulky offline icon library (Option A). Fetch clean open-source SVG icons and official third-party brand logos dynamically and cache them locally.

### MCP Tool Flow

1. **`search_icons(query, prefix?, limit?, picker?)`**
   - Search by intent (e.g., `"bar chart"`, `"shield check"`, `"factory"`, `"users"`).
   - Always pass `prefix` to stay inside the deck's single locked icon set (e.g., `tabler`, `lucide`, or `ph` from `company-profile/brand-profile.json`).
   - Pass `picker: false` when searching programmatically.
2. **`get_icon(name)`**
   - Fetch exact SVG markup for a returned `prefix:name`. Never guess or fabricate icon names or hand-draw SVG icon paths.
   - If an icon exceeds 32 KB and returns a URL instead of inline markup, download it from that URL.
3. **`find_brand_logo(brand)`**
   - Use exclusively for real external company, product, or technology logos (returns color/mono/wordmark variants and official brand hex color).
   - **Never** use your own company's logo from `find_brand_logo` if you already extracted the official local logo file in `company-profile/assets/`.
4. **`list_collections()`**
   - Call once if the user wants to pick a new icon family for their company profile.

### Quota & Offline Caching Strategy

- The free `allsvgicons` MCP plan allows **20 MCP tool calls/day** (`list_collections` does not count).
- **Local Cache First:** Before calling `get_icon`, check `<repo-root>/company-profile/icons-cache/<prefix>/<name>.svg`!
- **Direct SVG Download for Batch Saves:** Once you know verified `<prefix>:<name>` identifiers from `search_icons`, you may download directly from `https://i.allsvgicons.com/<prefix>/<name>.svg` into `<repo-root>/company-profile/icons-cache/<prefix>/<name>.svg` so you save MCP quota and reuse icons offline on future decks.
- **If `allsvgicons` MCP is unavailable or offline:**
  1. Reuse cached SVGs in `<repo-root>/company-profile/icons-cache/`.
  2. If offline with no matching cached icon, omit the decorative icon and rely on clean typography, numbers, or native PowerPoint geometric shapes—**never** hand-draw crude SVG paths or use emoji (`🚀`, `🔥`, `✅`) as corporate icons.

### Icon Consistency Rules

- **One Deck, One Icon Set:** Lock a single stylistic prefix (`tabler`, `lucide`, `ph`, etc.) across the entire presentation. Never mix filled and outline sets randomly.
- **Color Tinting:** Replace `currentColor` in monochrome SVGs with the company's primary, secondary, or muted hex color from `brand-profile.json` before embedding (or rasterizing at high DPI if needed for legacy PowerPoint compatibility—see SVG rules below). Keep official brand colors for third-party logos.
- **Meaning Over Decoration:** Only place an icon when it speeds up scanning. Do not slap an icon inside a tinted square onto every bullet or row.

---

## 2. Editable Visual Asset Placement Rules

Apply these strict rules to **every** company logo, icon, diagram, photo, or graphic inserted into `.pptx`:

1. **Comprehension Gate:** Only insert an asset if it directly improves understanding or enforces company brand identity (e.g., official logo). Omit filler clip art.
2. **Provenance & Usage Rights:** Record every inserted asset in `slide_manifest.json` with its local path, provider/source (`company-profile/assets`, `allsvgicons:tabler/...`, `user-supplied`), usage rights, and concise alt text. If rights or provenance are unknown, omit the asset and report the gap. Never put a placeholder graphic in a finished deck.
3. **True Vector SVGs Only:**
   - Never wrap a raster image inside an `.svg` container and claim it is vector/editable.
   - Note on cross-platform PowerPoint/LibreOffice rendering: modern PowerPoint supports SVG directly, while some LibreOffice builds render SVG icons more reliably when embedded via PptxGenJS `addImage({ path: svgPath })` **or** crisp 4x transparent PNG rendered from the verified SVG (record the source SVG path in `slide_manifest.json`). Always inspect the rendered PNG in Phase 3 to confirm clean edges and transparency!
4. **Native Editable Information Layer:**
   - **Never** bake titles, KPI values, chart axes, data labels, legends, process step labels, table values, headers, footers, or `SO WHAT` takeaways into an image or SVG.
   - All essential text and numbers must remain native editable PowerPoint textboxes, charts, or tables.
5. **Aspect Ratio & Framing:**
   - Always preserve the asset's native aspect ratio (`sizing: { type: "contain" }` or exact proportional `w`/`h`). Never stretch or squish company logos or photos.
   - If an asset leaves zero or negative breathing room around adjacent text, shrink or omit it and repair the layout.
6. **Captions & Z-Order:**
   - Place captions adjacent to images (below or beside), never overlaid across busy image areas.
   - Keep visual assets **below** readable text in z-order (add background/visual assets before textboxes in PptxGenJS).
