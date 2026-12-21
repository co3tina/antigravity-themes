# Abyssal Neon (`abyssal-neon`)

A bioluminescent deep-sea dark theme built on a calm ocean-navy backdrop (`#07111a`) with softened cyan, sea-mint, and violet neon accents plus gently animated SVG marine wallpapers.

- **Plugin directory:** [`themes/abyssal-neon/`](../../themes/abyssal-neon/)
- **Preset label:** `Abyssal Neon`
- **Mode:** `dark`
- **Version:** `1.1.0`
- **Wallpaper surfaces:** `home`, `chat`, `chatColumn` (animated SVG with `prefers-reduced-motion` support)

---

## Visual Previews

![Abyssal Neon Palette & Syntax Preview](../../previews/abyssal-neon/palette.svg)

> **Screenshots & GIF coming soon:** Place `home.png`, `chat-empty.png`, `chat.png`, and `preview.gif` (or `preview.webp`) in `previews/abyssal-neon/` — or drop raw captures into `.tmp/` and ask an AI agent to optimize and publish them following [docs/preview-capture-guide.md](../preview-capture-guide.md), then uncomment the gallery block below.

<!--
### Animated Preview
![Abyssal Neon Animated Preview](../../previews/abyssal-neon/preview.gif)

### Screenshots
| Home View | Empty Chat | Chat with Text & Code |
| :---: | :---: | :---: |
| ![Abyssal Neon Home](../../previews/abyssal-neon/home.png) | ![Abyssal Neon Empty Chat](../../previews/abyssal-neon/chat-empty.png) | ![Abyssal Neon Chat](../../previews/abyssal-neon/chat.png) |
-->

---

## Quick Install (Linux)

```bash
# Recommended: symlink for automatic updates via git pull
./scripts/install.sh --symlink abyssal-neon

# Or standalone copy
./scripts/install.sh abyssal-neon
```

Manual install:

```fish
# fish
mkdir -p ~/.gemini/config/plugins
ln -s (pwd)/themes/abyssal-neon ~/.gemini/config/plugins/abyssal-neon
```

```bash
# bash / zsh
mkdir -p ~/.gemini/config/plugins
ln -s "$(pwd)/themes/abyssal-neon" ~/.gemini/config/plugins/abyssal-neon
```

Then enable **Abyssal Neon** under **Customizations / Plugins** and select it via **Apply** or **Settings > Appearance > Preset**. See [installation-linux.md](../installation-linux.md) for full details.

---

## Color Palette & WCAG AA Contrast

All accent hues are slightly softened (avoiding harsh `#00ffff` / `#ff00ff`) so bioluminescent highlights stand out clearly against the deep-sea canvas without causing eye strain during long coding sessions.

### Core & Extra UI Seeds (`seeds`)

| Token | Color | Role | Verified Contrast |
| :--- | :--- | :--- | :--- |
| `background` | `#07111a` | Primary deep-navy ocean canvas | — |
| `foreground` | `#dbeaf2` | Body text (cool off-white) | **15.45:1** (on `background`), **14.17:1** (on `card`) |
| `primary` | `#38d9d9` | Primary bioluminescent cyan accent | — |
| `primaryForeground` | `#05141a` | Text on `primary` buttons | **10.79:1** (on `primary`) |
| `codeForeground` | `#7ae7e5` | Inline code | **13.03:1** (on `background`), **11.95:1** (on `card`) |
| `sidebar` / `sidebarStrong` | `#050c13` / `#040a10` | Sidebar chrome | — |
| `card` / `cardStrong` | `#0d1b28` / `#112334` | Cards, composer, user prompt bubbles | — |
| `homeGlow` | `#38d9d922` | Subtle ambient Home glow | — |
| `border` / `borderStrong` | `#38d9d924` / `#5eead444` | Hairline luminous borders | — |
| `cardBorder` / `cardBorderStrong` | `#38d9d92e` / `#5eead452` | Card border highlights | — |
| `link` | `#5eead4` | Links (sea mint) | **12.86:1** (on `background`), **11.79:1** (on `card`) |
| `success` | `#5ee8a7` | Success status | **11.27:1** (on `card`) |
| `warning` | `#f2c66d` | Warning status | **10.85:1** (on `card`) |
| `error` | `#f7768e` | Error status (coral rose) | **6.59:1** (on `card`) |

### Syntax Highlighting (`syntax`)

- `comment`: `#6c8ea4` (**5.02:1** on `card`)
- `punctuation`: `#7aa2bc`
- `keyword` / `operator`: `#c084fc` (soft neon violet) / `#7dd3fc`
- `function` / `className` / `builtin`: `#38d9d9` (cyan) / `#67e8f9` / `#67e8f9`
- `string` / `inserted` / `attrValue`: `#5ee8a7` (bioluminescent mint)
- `number` / `regex`: `#f2c66d` (warm amber)
- `constant`: `#e879f9` (soft magenta)
- `tag` / `deleted`: `#f7768e` (coral rose)
- `property` / `attrName` / `variable`: `#93c5fd` / `#a5f3fc` / `#dbeaf2`

---

## Animated SVG Wallpaper Architecture

All wallpapers are pure, well-formed UTF-8 XML SVGs (`<= 512 KiB`, zero scripts, zero external resources), animated solely with native CSS `@keyframes` and pausing gracefully when `@media (prefers-reduced-motion: reduce)` is active.

### `assets/home.svg` (`wallpapers.home`, `opacity: 0.95`)
Designed around Antigravity's built-in Home vertical fade mask (`100%` at `0–12%`, `60%` at `35%`, `25%` at `55%`, `7%` at `72%`, `0%` at `85–100%`):
- **Jellyfish (3 distinct species & proportions):**
  - *Aurelia*-inspired cyan bell (top-left) with scalloped margin, translucent inner dome, delicate petal arcs, ribbon-like undulating oral arms, and 6 varied marginal tentacles.
  - *Chrysaora*-inspired violet/magenta bell (top-right) with a taller dome, subtle vertical bioluminescent ribs, long flowing oral arms, and 5 marginal tentacles.
  - Smaller slender sea-mint medusa (center-right) adding depth.
  - **Synchronized jet propulsion:** prime-number cycles (`29 s`, `37 s`, `31 s`) match bell contraction (`cubic-bezier`) with body thrust — two calm pulses followed by one noticeably livelier burst — while oral arms and outer tentacles lag behind with staggered delays.
- **Neon fish (2 distinct species silhouettes):**
  - Upper cyan/mint school of sleek lanternfish (dorsal/adipose/pectoral/ventral fins, gill arc, tiny flank photophores, forked caudal fin).
  - Middle violet/magenta school with a taller profile and swept dorsal/anal fins.
  - **Burst-and-glide swimming:** multi-stop `cubic-bezier` trajectories (`37 s` / `43 s`) alternate short accelerating bursts (with subtle pitch) and longer gliding decelerations, paired with staggered bobbing and peduncle-anchored tail wagging (`1.7–2.6 s`).
- **Kelp / marine plants:** organic stipes with translucent Bezier blades, center midribs, and glowing pneumatocysts along left and right edges, using **two-segment swaying** (gentle base bend + lagged canopy swing) with tops placed cleanly above the fade zone.
- **Plankton & micro-forms:** soft twinkling specks mixed with sparse luminous diatoms/star motes on gentle elliptical drift cycles (`19–31 s`).

### `assets/chat.svg` (`wallpapers.chat`, `opacity: 0.55`)
- Calm, dark ocean gradient with sparse edge-biased drifting plankton, minimal corner micro-forms, and two distant, dimmed fish silhouettes using the refined anatomy, soft burst-and-glide timing (`47 s` / `53 s`), and gentle tail wagging.
- The center stays dark and uncluttered so assistant prose (rendered without an opaque bubble) remains crisp and readable.

### `assets/chat-column.svg` (`wallpapers.chatColumn`, `opacity: 0.72`)
- Uses **nested `<svg>` anchors pinned independently to the left and right edges** of the reading column so shapes never stretch horizontally as the window or side panels resize.
- Places two-segment swaying kelp (with blades and pneumatocysts) and a refined miniature jellyfish on each outer margin with calm synchronized jet-propulsion pulses (`31 s` / `37 s`), keeping the reading area completely clear.

---

## Origin & Design Decisions

Abyssal Neon was the founding theme of `antigravity-themes` (initial creation: `2026-12-20`, initial repository commit: `e4b2be9`).

### Original Design Choices

| # | Design Question | Chosen Direction |
| :--- | :--- | :--- |
| 1 | Wallpaper surfaces | **Home + Chat + Chat Column** — richer upper scene on Home; calm dimmed backdrop in Chat with motifs pushed toward edges for readability. |
| 2 | Palette direction | **Bioluminescent Deep Sea** — dark ocean navy (`#07111a`) with softened neon cyan, sea mint, and violet/magenta accents. |
| 3 | Shape style | **Neon outline + soft glow** — minimalist silhouettes with crisp luminous strokes, `feGaussianBlur` glow, and subtle translucent fills. |
| 4 | Animation pacing | **Slow hypnotic drift (`18–45 s`)** — calm pulsing, drifting fish, swaying kelp, twinkling plankton, full `prefers-reduced-motion` support. |
| 5 | Color modes & syntax | **Dark mode only** (for v1.0.0) with WCAG AA-verified bioluminescent syntax highlighting. |
| 6 | Preset label | **Abyssal Neon** |

### Milestones

1. **2026-12-20:** Designed and authored the initial `abyssal-neon` plugin (`plugin.json`, `themes/abyssal-neon.json`, and 3 animated SVGs).
2. **2026-12-20 (`e4b2be9`):** Published the initial public GitHub repository `co3tina/antigravity-themes`.
3. **2026-12-20:** Restructured into `themes/abyssal-neon/`, enriched `plugin.json`, translated all docs and SVG comments to English, and added automated WCAG AA / SVG validation, palette card generation, and Linux CLI tooling.
4. **2026-12-20 (`v1.1.0`):** Upgraded all three SVG wallpapers with refined organic silhouettes (*Aurelia*/*Chrysaora* jellyfish with scalloped bells and oral arms, distinct lanternfish & deep-bodied fish species with fins and photophores, kelp with blades and pneumatocysts, and sparse diatom/star plankton), synchronized jet-propulsion jellyfish pulses with occasional faster bursts, burst-and-glide fish motion with peduncle-anchored tail wagging, two-segment kelp swaying, and drifting plankton.
