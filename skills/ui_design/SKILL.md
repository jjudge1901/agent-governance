---
name: ui_design
description: Always read alongside generative_ui when building in-chat interactive widgets, charts, diagrams, side-pane HTML artifacts, docs/mockups/*.html files, or quick CSS/component polish — generative_ui governs container and embed mechanics; ui_design supplies visual taste, hierarchy, anti-slop copywriting, OKLCH color restraint, and deterministic CSS craft (also acts as the lightweight fallback when design-taste-frontend is unavailable). For full standalone websites, landing pages, portfolios, or multi-view web dashboards when design-taste-frontend (Taste Skill 2.6) is installed, defer to design-taste-frontend instead. Not for read-only backend bug audits (use /audit_code) or standalone legal/SEO launch compliance audits.
argument-hint: "[brief | component | mockup path]"
---

# UI & UX Design Craft (`ui_design`)

Eliminate generic AI layouts ("purple gradients, Inter font, three identical icon cards, fake stats") through deliberate art direction, plain-English copy, perceptual `OKLCH` palettes, and deterministic CSS math. Execute all passes **in order**.

---

## Pass 0 — Mode Gate & Design Brief Check 🧭

Pick **Mode 1** or **Mode 2** before writing a line of HTML/CSS — mixing their rules breaks rendering:

1. **Mode 1 — In-Chat `generative_ui` Widgets & Side-Pane Artifacts (`<agent-embed>` or artifact HTML):**
   - Read and obey Antigravity's built-in `generative_ui` skill for container/CSP mechanics.
   - **CSP lock:** Load **only** `<script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>`. Never link Google Fonts, icon CDNs, or external scripts/images (blocked by iframe CSP; draw crisp inline `<svg>` icons instead).
   - **Host theme tokens only:** Use `var(--background)`, `var(--card)`, `var(--card-border)`, `var(--border)`, `var(--foreground)`, `var(--muted-foreground)`, `var(--primary)`, `var(--primary-foreground)`, and `var(--chart-1)`..`var(--chart-6)`. **Never** declare `:root` color overrides, `var(--vscode-*)`, or hardcoded `bg-slate-900` / `text-white`.
   - **Anti-collapse sizing:** Inline `<agent-embed>` widgets target **`<= 450px` total height**, flush `<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">` (no outer card box, no nested `overflow-y-auto` scroll traps), and **at most one compact control row**. **Never** put `100vh`, `100dvh`, `h-screen`, `min-h-screen`, or `height: 100%` on an inline widget container (collapses the iframe). Use standalone artifact placement (`> 450px`, `bg-[var(--background)]`, no `<agent-embed>`) for multi-tab dashboards or wide tables.
2. **Mode 2 — Standalone Web Apps, Pages, & Repo Mockups (`src/`, `docs/mockups/{prefix}_{topic}_mockup.html`):**
   - If building a full standalone website, landing page, portfolio, or working web dashboard and the external `design-taste-frontend` (Taste Skill 2.6) skill is installed, use `design-taste-frontend` (its `style.mjs` layout dealer, `library/` database, and `look.mjs` browser checker) instead of running Mode 2 alone.
   - Full control over `:root` `OKLCH` tokens, web fonts (`display=swap`), `100dvh`/`svh` hero sizing, and responsive CSS/JS.
   - When a standalone `docs/mockups/*.html` mockup is opened directly via `file://` as well as in tools, define complete `:root` token values so it never depends on host-injected variables.
3. **Project Design Brief (optional, `0 FAIL` under `validate_pass.py --check-project`):**
   - Inside a project repo, check `docs/<prefix>_design_notes.md` or the UI section of `docs/<prefix>_spec.md` first and match its tokens. If saving a reusable design system for a repo, write it to `docs/<prefix>_design_notes.md` (with standard YAML frontmatter) — **never** create a bare root or `docs/DESIGN.md`.

---

## Pass 1 — Art Direction, Layout Rhythm, & Anti-Slop Copy (`Taste`) 🎨

- **3-second opening & single focal point:** Make the subject, offer, or primary finding unmistakable in 3 seconds. Give every section or widget **one** dominant focal element (largest scale or accent contrast). Two equal-weight columns with equal boxes have no focal point.
- **One primary action per resting screen (`twin-action`):** Never show two identical primary CTA buttons on the same viewport at rest; step secondary controls down to quiet text/outline treatments.
- **Vary section geometry (`words-beside-picture` cap):** Across multi-section pages, use **at most 2** left-text / right-visual split sections after the hero, and never repeat the exact same 3-card grid back-to-back. Alternate scale and pacing: full-bleed or wrap-wide (`85–100%`) product/data view → asymmetric `7/5` split or bento (`1` hero card `2×` wider + quiet peers) → calm specification/table/FAQ rows.
- **Two-box nesting limit:** At most **2** container layers (`card > visual panel` or `panel > UI fragment`). Never build 3 nested boxes (`card > bordered inner panel > white inner card`), and skip gratuitous glassmorphism.
- **Spacing scale & air:** Stick to one spacing scale (`4, 8, 12, 16, 24, 32, 48, 64, 96, 128px`). In Mode 2 pages, keep `width: min(100% - 2 * var(--gut), 1240px)` (`--gut`: `24px` mobile, `48px` tablet, `80px` desktop), `88–144px` vertical section padding, `20px` heading-to-lead, `48–56px` heading-block-to-content, and `20–24px` card gaps. Separate list/spec rows with whitespace or subtle surface tint — **not** heavy `1px` rules (`<= 7` hairlines visible on one screen).
- **Data visuals & product screens:**
  - **Direct chart labels:** Label each series directly at its endpoint with its value and delete separate legends when `<= 4` series. Highlight **1 focal series** (`2.5–3px` primary/accent stroke, subtle area fade) while keeping comparison series `< 2px` muted neutral, topped by a single headline takeaway metric.
  - **Authentic UI state:** Show realistic domain records (`5–8` rows, `32–44px` row height, `1` active/selected state, real units/timestamps). Never use `Acme`, `Northwind`, `Sarah J.`, `lorem ipsum`, `[Placeholder]`, or `000-000`.
- **Plain-English UI copywriting (`copy-tells`):**
  - **Concrete facts over hype:** Ban AI filler words (*seamless, elevate, unlock, empower, delve, cutting-edge, robust, revolutionary, bespoke, synergy, ecosystem, game-changer*), contrast clichés (*"Not just X, it's Y"*), and self-praise (*honest, thoughtfully, simply*). Replace every adjective claim with a concrete mechanism, unit, or example. Never invent fake proof stats (*"3x faster"*, *"10,000+ teams"*) or fictional testimonials.
  - **Sentence case & zero eyebrow spam:** Use sentence case on headings, buttons, and tabs. Ban tracked-out uppercase eyebrow/kicker labels (`01 // FEATURES`) above every `h1`/`h2` — let the heading speak alone.
  - **Tight budgets:** Keep `h1`/`h2` to `<= 2` lines (`text-wrap: balance`; `<= 8–10` words), lead paragraphs `<= 25` words, running measure `<= 64ch`, and buttons `2–4` words naming **verb + object** (`"Export report"`, `"Book studio consultation"`).

---

## Pass 2 — Typography & Perceptual Color (`OKLCH` + `#41` / `#53`) 🔤

- **Typography craft:**
  - **Font pairing (Mode 2):** Use `1` expressive variable family or `1` characterful display face + `1` clean reading face (`<= 2` families, `<= 4` weights). Ban unprompted defaults (`Inter`, `Roboto`, `Arial`, `Open Sans`, `Montserrat`, `Poppins`, `Space Grotesk`) — pick purposeful pairings matched to the domain (e.g., *Instrument Sans*, *Geist*, *Bricolage Grotesque*, *Fraunces*, *Newsreader*, *JetBrains Mono* for data/code). *(Mode 1 inherits Antigravity's host font stack.)*
  - **Weight & tracking discipline:** Let scale and tight negative tracking carry display type instead of blunt `700/800` bold: weights `400` and `500` (`600` max for compact widget headers), display `> 48px` at `line-height: 0.92–1.02` and `letter-spacing: -0.025em` to `-0.04em`, `h2` (`32–56px`) at `-0.015em`, body (`16–17px`, `leading 1.5–1.6`) at `0`. Set `font-synthesis: none` (never fake bold/italic/small-caps).
  - **Floor & numerals:** Minimum `12px` (`13px` preferred) on captions, badges, and `<svg><text>` labels. Apply `font-variant-numeric: tabular-nums lining-nums` on every price, slider readout, metric, table column, and axis tick; bind numbers to units with non-breaking spaces (`120 ms`).
- **Color restraint (`90–95%` neutral + `60-30-10` `#41`):**
  - **Mode 2 `OKLCH` tokens:** Tint neutrals slightly toward the brand hue (`chroma 0.005–0.015`, e.g., warm paper `oklch(0.975 0.008 75)` and warm ink `oklch(0.19 0.012 75)` — never dead `#000000` on `#ffffff`). Keep `60%` primary ground, `30%` secondary surface/ink hierarchy, and **`<= 10%` single accent** reserved strictly for the primary CTA, active state, focus ring, and `1` focal chart series. *(If deriving an accent/complement mathematically from one base hue `H`, use `#53` Golden Ratio `+137.5deg` hue rotation with restrained chroma.)*
  - **Violet & glow ban:** Never default to AI violet/indigo/lavender (`OKLCH` hue `270–330deg`) unless the brand explicitly owns it, and **never** put colored neon radial glows or blurred `box-shadow` halos (`>= 24px` colored blur) behind cards or product mockups (`mockup-glow`).
  - **Contrast & brand slabs:** Maintain `>= 4.5:1` text contrast (`>= 7:1` body target; `>= 3:1` controls/focus rings). Keep forms on the calm page ground — never on a saturated brand-color slab (`form-slab`).

---

## Pass 3 — 10 Deterministic CSS & Interaction Rules (`#56`) 📐

Apply these objective checks across components (respecting Mode 1's CSP/inline exceptions):

1. **Concentric nested radii:** `inner_radius = max(0px, outer_radius - padding)` (e.g., `20px` card with `8px` inset padding → `12px` inner panel) so corners share one center.
2. **Low-alpha hairline borders:** `1px solid color-mix(in oklab, currentColor 12%, transparent)` (or `oklch(... / 0.12)` in Mode 2; `border-[var(--card-border)]` in Mode 1) instead of opaque grey borders.
3. **Perceptual gradients:** Interpolate gradients `in oklch` (`linear-gradient(in oklch, ...)`) so midpoints never dip through muddy grey.
4. **Matched monochrome UI icons:** One icon stroke width (`1.5–2px` at `24px`, round caps/joins) in `currentColor` matching adjacent text weight. Reserve multi-color fills strictly for real brand/file logos — never a rainbow row of tinted pastel icon squares (`icon-rainbow`).
5. **Edge-masked scrollers:** Fade horizontal overflow strips or bottom-cropped UI previews with `mask-image: linear-gradient(...)` — never slice across the focal row or primary text.
6. **Blurred icon micro-swap:** Transition stateful icon swaps (copy/check, play/pause) via `opacity`, `scale(0.85 -> 1)`, and `filter: blur(4px -> 0)` over `150ms` rather than abrupt DOM pops.
7. **Stepped dark-mode surfaces:** Elevate dark cards by stepping surface lightness **up** (`>= 1.3:1` step, e.g. `oklch(0.18 -> 0.23)` or `--background` → `--card`) with a `1px` top/rim highlight (`12–15%` white/ink), not heavy dark drop shadows.
8. **Dynamic viewport units (Mode 2 only):** Use `min-height: 100svh` / `100dvh` on standalone full-screen heroes/shells so mobile browser chrome never clips CTAs. *(Forbidden in Mode 1 inline `<agent-embed>`.)*
9. **Clean asset blending:** Knock out white-ground raster marks on tinted light surfaces with `mix-blend-mode: multiply` (`lighten` on dark).
10. **Honest controls, forms, & calm motion:** Every input needs a visible `<label for>` above it (`>= 16px` input font on mobile, `>= 44px` tap targets, inline `aria-invalid` submit errors, no range sliders for discrete headcounts). Use calm `cubic-bezier(0.16, 1, 0.3, 1)` transitions (`130–180ms` color/fill hovers, `scale(0.98)` press, `:focus-visible` `2px` ring, no bouncy springs) and honor `@media (prefers-reduced-motion: reduce)`.

---

## Pass 4 — Responsive & Visual Self-Check (`N4`) ✅

- **Mode 1 (`generative_ui`):** Confirm zero external non-gstatic URLs, zero `:root` overrides, zero `100vh`/`100dvh`/`h-screen`, `tabular-nums` on dynamic readouts, collapsed/compact controls below `640px`, and single-purpose height `<= 450px` when embedded inline.
- **Mode 2 (standalone pages & `docs/mockups/*.html`):** When the built-in `browser` subagent (or `chrome-devtools-plugin`) is available, render the live local page at **`360px` (mobile)** and **`1440px` (desktop)** and check via `BROWSER_HOST_FACTS` + screenshots:
  1. Zero horizontal overflow (`scrollWidth <= innerWidth`), clipped headlines, or overlapping sticky bars.
  2. Clear 3-second focal point, `>= 4.5:1` contrast, `<= 2`-line balanced `h1`/`h2`, and zero console/CSP errors.
  - Fix the cheapest-looking flaw in measurable terms (scale contrast, cramped air, border noise, unaligned edges) before reporting, or state `Unverified` explicitly if no browser tool is available (`N4`).
