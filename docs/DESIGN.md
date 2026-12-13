# VietnamGuide Design System (v2.4)

## 1. Design Direction

VietnamGuide is an independent travel guide for people planning a trip to Vietnam. The interface follows **Warm Editorial Minimalism**: calm paper surfaces, clear typography, generous spacing, flat 1px borders, and plain everyday English.

Every element on the page must help a traveler read, compare, or plan. Anything decorative, repetitive, or vague is removed.

- **Visual Rhythm:** Flat, document-style editorial layout with macro-whitespace and crisp 1px hairlines. No heavy drop shadows, no decorative gradients, no glowing badges, and no solid pitch-black or loud colored banner sections interrupting light pages.
- **Single-Accent Discipline:** Warm paper monochrome (`#FAF9F6`, `#FFFFFF`, `#F3F1EC`, `#14181C`) paired with one primary brand accent (**Deep Jade `#0B5D4E`**) and muted semantic tones only where they carry meaning.
- **Plain-English Copy Rule:** Write short, direct sentences in everyday English across all templates, toolkits, block patterns, MU-plugin shortcodes, forms, table captions, and runtime output. Never use marketing clichés, corporate buzzwords, software jargon, or fake technical labels (`curated`, `telemetry`, `field desk`, `scam shield`, `concierge verdict`, `strategic overview`, `tariff ledger`, `state persistence`, `statutory`, `journey archetype`, `flashpacker`, `decision dimension`, `pristine`, `sanctuary`, `immerse`, `next-step journey`). Legacy database and immutable shortcode kickers (`Concierge verdict`, `VietnamGuide Verdict`, `Editorial proof`, `Source trail`, `Related decisions`) and robotic factsheet titles (`Ground Truth ... Factsheet`, `Authoritative ... Benchmarks`) are normalized at render time to plain English (`Key takeaway`, `Guide review`, `Sources checked`, `Related guides`, `... at a Glance`). Never echo the page `<h1>` verbatim as an immediately following `.vg-kicker`, and never expose internal WordPress draft/pipeline changelog notes in public `.vg-update-log` or `.vg-proof-panel` blocks.
- **One Primary Interactive Tool Per Page (Guides & Hubs):** Never stack multiple full interactive toolkits on the same page. Each route — including hub pages (`/destinations/` uses the regional map; `/itineraries/` uses the itinerary finder; `/` switches between map and photos inside a single 2-tab panel) — injects at most **one** visible primary interactive tool, linking quietly to sibling tools via the compact "More planning tools" strip.
- **Content-First Visibility:** Never hide primary page sections at `opacity: 0` behind scroll-reveal observers, and never apply `content-visibility: auto` to interactive toolkits where it causes blank paint frames during scrolling or print/snapshot passes. Every section must be immediately readable on load, anchor jump, and print.

---

## 2. Color System (WCAG 2.2 AA/AAA Verified)

Every text foreground/background pair meets or exceeds WCAG 2.2 AA (`4.5:1` normal text, `3.0:1` UI controls), with primary reading surfaces exceeding WCAG AAA (`7.0:1`).

| Role | CSS Token | Hex / Value | Contrast Proof | Usage |
| :--- | :--- | :--- | :--- | :--- |
| **Canvas (Warm Paper)** | `--vg-paper` | `#FAF9F6` | Base | Primary page background |
| **Card Surface** | `--vg-surface`, `--vg-white` | `#FFFFFF` | Base | Cards, toolkits, form inputs, tables |
| **Quiet Tint** | `--vg-surface-tint` | `#F3F1EC` | Base | Subtle section alternation, table striping, callout fills |
| **Hairline Border** | `--vg-limestone` | `#E4E0D8` | Structural | `1px` borders for cards, inputs, tables, dividers |
| **Soft Divider** | `--vg-line` | `rgba(20, 24, 28, 0.11)` | Structural | Row dividers and header/footer hairlines |
| **Primary Ink** | `--vg-ink` | `#14181C` | `16.9:1` on Paper, `17.8:1` on White | Headlines, body text, primary labels (never `#000000`) |
| **Secondary Text** | `--vg-muted`, `--vg-guide-muted` | `#525860` | `7.18:1` on White, `6.82:1` on Paper | Metadata, captions, helper text, secondary copy |
| **Primary Accent (Deep Jade)** | `--vg-jade` | `#0B5D4E` | `7.81:1` with White, `7.41:1` on Paper | Primary buttons, active states, links, positive verdicts |
| **Deep Slate (Hover / Contrast)** | `--vg-blue`, `--vg-guide-forest` | `#122B3E` | `14.57:1` with White, `13.84:1` on Paper | Primary hover state, dark table headers, emphasis |
| **Warm Bronze (UI Accent)** | `--vg-gold` | `#9E7028` | `4.15:1` on Paper (UI) | Focus outlines, subtle left callout hairlines, progress bar |
| **Warm Bronze (Text)** | `--vg-gold-text` | `#74500B` | `7.25:1` on White, `6.89:1` on Paper | Small uppercase labels, warnings, amber badges |
| **Light Gold (On Dark)** | `--vg-gold-light` | `#F2D58A` | `12.45:1` on Ink | Kickers and highlights over dark hero photography or footer |
| **Alert Terracotta (Text)** | `--vg-coral-text`, `--vg-danger` | `#9E3321` | `7.12:1` on White, `6.76:1` on Paper | Errors, caution notes, high-risk storm/scam warnings |
| **Alert Border** | `--vg-coral` | `#B84A37` | Decorative border only | Left-border accents for alert callouts |

### Banned Color & Visual Patterns
- No `#000000` body text or backgrounds.
- No neon colors, AI purple/indigo glows, rainbow palettes, or decorative background gradients.
- No raw hex literals inside component CSS outside `:root`, `var()` fallbacks, and `@media print`.
- Never convey meaning by color alone; always pair status colors with explicit text labels or clear SVG icons.

---

## 3. Typography & Scale

System-first editorial typography with zero third-party font blocking (`0ms` FOIT, `0` layout shift) and clean Vietnamese diacritic rendering:

1. **Display & Headings (`--vg-display`):**
   - Stack: `'Newsreader', 'Playfair Display', 'Iowan Old Style', Georgia, serif`
   - Optical sizing enabled, `text-wrap: balance`, tight negative tracking (`-0.025em` to `-0.03em`).
   - Homepage Hero H1: `clamp(2.5rem, 5.2vw, 4.375rem)` (`40px–70px`), `line-height: 1.04`.
   - Guide Cover H1: `clamp(2.125rem, 4.5vw, 3.625rem)` (`34px–58px`), `line-height: 1.08`.
   - Section H2: `clamp(1.625rem, 2.6vw, 2.375rem)` (`26px–38px`), `line-height: 1.15`.
   - Subsection H3 & Toolkit Titles: `clamp(1.25rem, 1.8vw, 1.5rem)` (`20px–24px`), `line-height: 1.25`.
   - Sequential heading order is mandatory (`h1 -> h2 -> h3`). Toolkits injected inside guide pages never emit `<h2>` so they never pollute the article table of contents (`role="heading" aria-level="3"`).

2. **Body & Interface (`--vg-body`):**
   - Stack: `'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif`
   - Desktop reading size: `17px` (`1.0625rem`); mobile: `16px` (`1rem`, prevents iOS input zoom).
   - **Strict 12px Floor:** Never render visible screen text, badges, kickers, metadata, or table headers smaller than `12px` (`0.75rem`).
   - Line height: `1.65–1.72`; reading measure capped at `68ch` (`700px`).

3. **Data & Tabular Numbers (`--vg-mono`):**
   - Stack: `'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`
   - Always enable `font-variant-numeric: tabular-nums` for prices (VND/USD), dates, durations, airport codes, and tables.

---

## 4. Geometry, Spacing & Elevation

### Consistent Border Radius (3 Tiers Only)
- `--vg-radius-sm: 6px` — buttons, form inputs, selects, tabs, filter chips, small tags.
- `--vg-radius-md: 10px` — cards, inner toolkit panels, callouts, dropdown menus, floating dock.
- `--vg-radius-lg: 14px` — outer interactive toolkit containers and large media frames.
- Avoid `0px` sharp buttons next to `9999px` pill buttons. Keep controls cohesive on the `6px`–`10px` scale.

### Spacing Scale (4px / 8px Grid)
- `--vg-space-1: 4px`, `--vg-space-2: 8px`, `--vg-space-3: 12px`, `--vg-space-4: 16px`, `--vg-space-5: 24px`, `--vg-space-6: 32px`, `--vg-space-7: 48px`, `--vg-space-8: 72px`.
- Wide shell: `max-width: 1200px` (`--vg-wide`). Reading column: `max-width: 720px` (`--vg-reading`). Header height: `72px` (`--vg-header-height`).

### Flat Elevation
- Resting cards and toolkits use `border: 1px solid var(--vg-limestone)` on `#FFFFFF` with minimal or zero shadow (`--vg-shadow-sm: 0 1px 2px rgba(20, 24, 28, 0.04)`).
- `--vg-shadow-md: 0 8px 24px rgba(20, 24, 28, 0.08)` is reserved strictly for floating overlays (megamenu, lightbox, QR dialog, floating dock, toast).

---

## 5. Layout Architecture & Components

### A. Site Header & Navigation
- Sticky `72px` top bar (`rgba(250, 249, 246, 0.94)` with subtle `12px` blur and `1px solid var(--vg-line)` border).
- On the homepage hero, starts transparent with crisp white text over a dark top scrim, transitioning cleanly to paper on scroll.
- Wordmark (`VietnamGuide.net`) + 5 top-level links (`Plan`, `Destinations`, `Itineraries`, `Compare`, `Costs`) + 1 primary button (`Plan your trip`, `6px` radius).
- Search uses native HTML5 `<form class="search-form">` via `searchform.php` so the input and submit button always sit cleanly on one line.

### B. Homepage Composition
1. **Above-the-Fold Hero:** Full-bleed Ha Long Bay photo with dark readability scrim, H1, 1-sentence plain-English subtitle, inline search bar, and 4 quiet quick-topic links. Fits cleanly above the fold on both desktop (`1440x900`) and mobile (`390x844`).
2. **Planning Tools:** 3 flat cards (Visa Checker, Trip Cost Calculator, Weather & Seasons) with plain descriptions and one clear fact per card.
3. **Explore by Region:** Single `<h2>` section switching cleanly between the Vietnam regional map and regional photos/ticket prices (no duplicate nested headings, no fabricated EXIF specs).
4. **Trip Length & Travel Style:** Compact 2-column hairline directory.
5. **Popular Itineraries:** Numbered editorial rows (`01`–`04`).
6. **Where to Go:** Sticky Hoi An photo beside 6 scannable destination summaries (`Best for` / `Skip if`).
7. **Comparisons & Practical Guides:** Calm light sections (`#F3F1EC` and `#FFFFFF`) with **zero duplicated links** between Planning Tools and Practical Guides, balanced multi-column grids down to tablet (`768px`), followed by a quiet, flat first-trip checklist banner above the charcoal footer.

### C. Canonical Guide Shell & Utility Page Purity
- Breadcrumb trail -> Hero (photo cover with bottom-weighted dark scrim for AAA white-text legibility, or clean typographic header) -> Inline text metadata (`Destination · 21 min read`) -> Adaptive desktop reading spine:
  - Standard prose guides use the 3-column spine; guides containing comparison tables or interactive toolkits automatically promote to a clean **2-column editorial canvas** (`216px` sticky TOC | `860px` content canvas) on `>= 1101px`, keeping body prose capped at `700px` (`~68ch`) while giving tables and interactive toolkits +170px of horizontal breathing room with zero empty right-rail void and moving `.vg-guide-trust` into a compact horizontal summary bar beneath the article in natural DOM/Tab order.
- Natural bottom-of-guide reading order: Article Body -> FAQ -> Share & Review Meta -> Compact 2-Column Related Guides (showing top 8 visibly with remaining links inside an accessible `>= 44px` native `<details>` expander so internal link equity stays 100% crawlable without multi-thousand-pixel link walls) -> Nearby Stops. Never inject FAQ sections after `Nearby stops`.
- Photo grids (`.vg-guide-photo-grid`, `.vg-guide-photo-feature`) and hero cover scrims work identically across both guide-shell pages and flagship subpages (such as `/plan/vietnam-travel-cost/`) — never collapsing to single-column full-bleed photo stacks.
- **Travel-Focused Site Search:** General travel queries automatically exclude utility/legal pages (`terms-of-service`, `privacy-policy`, `affiliate-disclosure`, `newsletter`, `contact`, `about`, `editorial-policy`, `source-update-policy`) unless the query explicitly searches for legal/policy terms.
- Single top reading progress hairline (`2px` warm bronze/jade). No progress bar on non-guide pages.
- Callout blocks use plain labels (`Key takeaway`, `Practical tip`), and CSS suppresses generated `::before` labels whenever an explicit `.vg-kicker`, `<h2>`, or `<h3>` is already present (zero duplicated `KEY TAKEAWAY / KEY TAKEAWAY` headers).
- Compact floating dock (`Top`, `Sections`, `Tools`) uses a clean opaque surface (`rgba(255, 255, 255, 0.97)`) with zero text bleed-through, appears after scrolling `280px`, clears any visible cookie notice dynamically, and suppresses the separate global `Back to top` button on guide pages.
- **Utility & Legal Page Purity:** `/newsletter/`, `/contact/`, `/about/`, `/privacy-policy/`, `/terms-of-service/`, `/affiliate-disclosure/`, `/editorial-policy/`, and `/source-update-policy/` never inject travel-cluster `Nearby stops` cards or redundant `Share / Print` bars.
- **Cookie Consent Notice:** Restrained floating Warm Editorial card (`#FFFFFF` surface, `1px solid var(--vg-limestone)`, `--vg-shadow-md`, Deep Jade `Accept all`, flat outline `Essential only`, `max-width: 440px` anchored bottom-left on desktop) — never a full-width pitch-black bar slicing across light parchment pages.

### D. Interactive Toolkits, Forms & Callouts
- All 6 toolkits (`Visa Checker`, `Cost Calculator`, `Season & Weather`, `Airport Arrivals`, `Itinerary Finder`, `Packing Checklist`) plus `Route Budget` share one flat visual grammar: `#FFFFFF` outer card (`1px solid var(--vg-limestone)`, `14px` radius), `#FAF9F6` inner panels (`10px` radius), serif `var(--vg-display)` titles (`role="heading" aria-level="3"` — zero `<h2>` inside widgets), `6px` controls with `--vg-jade` active fills, `@container` responsive grids, dedicated `aria-live="polite"` status regions (never putting `aria-live` on entire result containers), URL query sync, and `<noscript>` fallbacks.
- Auto-injected toolkits always insert **after** the rendered page hero/`<h1>`, never above the page headline, and follow the **One Primary Interactive Tool Per Page** rule so readers never scroll past stacked multi-toolkit walls.
- Linked cards (`.vg-contextual-journey__card`, toolkit "More planning tools" cards) never inherit article underline rules (`text-decoration: none` with high-specificity selectors).
- Forms (`/newsletter/`, `/contact/` via `.vg-conversion-desk`) and Markdown alerts (`.vg-callout` / `.vg-callout-{note|tip|important|warning|caution}`) follow the exact flat `#FFFFFF` / `#F3F1EC` surface and `1px solid var(--vg-limestone)` token grammar.

---

## 6. Motion, Accessibility & Performance Guardrails

- **Purposeful Motion Only:** Explicit property transitions (`150ms–200ms`, `cubic-bezier(0.23, 1, 0.32, 1)`). Zero `transition: all`, zero layout-triggering animations (`width`/`height`/`top`/`left`), hover transforms gated with `@media (hover: hover) and (pointer: fine)`.
- **Reduced Motion:** `@media (prefers-reduced-motion: reduce)` disables non-essential motion, smooth scrolling, and both reading-progress layers (`.vg-guide-experience::before` and `#vg-reading-progress`) globally.
- **Touch Targets & Tap Latency (WCAG 2.2 SC 2.5.8 / HIG):** Primary actions, mobile controls, modal close buttons, tabs, filter chips, accordion summaries, and interactive SVG map pins (using invisible hit-area circles so pins remain `>= 24×24px` even at `320px` width) meet strict target minimums with `>= 8px` spacing and `touch-action: manipulation` on interactive controls.
- **Keyboard, Focus Not Obscured & Focus Appearance (WCAG 2.2 AA/AAA):**
  - Root `html` declares `scroll-padding-top: calc(var(--vg-header-height) + 20px)` and `scroll-padding-bottom: 84px` so keyboard focus and hash anchors are never hidden behind the sticky header or floating dock.
  - Light-surface `:focus-visible` uses canonical `2px solid var(--vg-jade)` (`7.41:1` on paper) with `2px` offset; dark-surface `:focus-visible` (hero chips, dark buttons, cookie banner, footer, lightbox) uses `2px solid var(--vg-gold-light)` (`#F2D58A`, `12.45:1` on ink).
  - Visually hidden radios/checkboxes (such as Cost Calculator travel-style cards) surface `:focus-within` / `:focus-visible` on their visible container.
  - All dialogs, mobile drawers, popovers, lightboxes, and desktop megamenus support `Escape` dismissal, proper `aria-expanded` / `hidden` state, and focus trapping/restoration.
- **Icons & Semantics:** Clean inline stroke SVGs (`1.75–2px` stroke) with `aria-hidden="true"` on every decorative icon/glyph. Zero emojis anywhere in UI templates, `<select>` options, CSS, JS, or offline HTML.
- **Typography, Data Tables & Overflow Resilience:** Never apply `overflow-wrap: anywhere` inside `<table>`, `<th>`, or `<td>` (which causes mid-word single-character column collapse). Use `overflow-wrap: break-word` on reading containers, `overflow-wrap: normal; word-break: normal;` on table cells (`break-word` on `td a` URLs only), `min-width: 120px` on first columns, `font-variant-numeric: tabular-nums` on all price/data tables and counters, horizontal scroll rails on mobile photo-switcher pills, and `dvh` (with `vh` fallback) for modal max-heights.
- **Performance & Print:** `CLS = 0.000`, `0px` horizontal overflow from `320px` to `1440px+`, `homepage.css <= 52 KB` raw, conditional per-toolkit CSS/JS enqueuing, clean monochrome `@media print` that suppresses headers, footers, cookie notices, floating docks, share bars, and `Nearby stops` cards while expanding only external citation URLs (never printing raw internal `vietnamguide.net` URLs inside tables).
