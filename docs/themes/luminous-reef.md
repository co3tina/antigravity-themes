# Luminous Reef (`luminous-reef`)

A living, photorealistic bioluminescent coral reef dark theme built on deep velvety abyssal navy (`#05111d`), powered by **hybrid animated SVGs embedding Nano Banana `.webp` sprites** with pulsing jellyfish, schooling reef fish swimming behind foreground rock occluders, swaying kelp, **zero-clip `chatColumn` side-panel masks**, and **Antigravity Remote** mobile framing.

- **Plugin directory:** [`themes/luminous-reef/`](../../themes/luminous-reef/)
- **Preset label:** `Luminous Reef`
- **Mode:** `dark`
- **Version:** `1.1.0`
- **Wallpaper surfaces:** `home`, `chat`, `chatColumn` (hybrid animated SVG with embedded Nano Banana `.webp` sprites + `prefers-reduced-motion` + `@media` portrait adaptation)

---

## Visual Previews

![Luminous Reef Palette & Syntax Preview](../../previews/luminous-reef/palette.svg)

> **Screenshots & GIF coming soon:** Place `home.png`, `chat-empty.png`, `chat.png`, and `preview.gif` (or `preview.webp`) in `previews/luminous-reef/` — or drop raw captures into `.tmp/` and ask an AI agent to optimize and publish them following [docs/preview-capture-guide.md](../preview-capture-guide.md), then uncomment the gallery block below.

<!--
### Animated Preview
![Luminous Reef Animated Preview](../../previews/luminous-reef/preview.gif)

### Screenshots
| Home View | Empty Chat | Chat with Text & Code |
| :---: | :---: | :---: |
| ![Luminous Reef Home](../../previews/luminous-reef/home.png) | ![Luminous Reef Empty Chat](../../previews/luminous-reef/chat-empty.png) | ![Luminous Reef Chat](../../previews/luminous-reef/chat.png) |
-->

---

## Quick Install (Linux)

```bash
# Recommended: symlink for automatic updates via git pull
./scripts/install.sh --symlink luminous-reef

# Or standalone copy
./scripts/install.sh luminous-reef
```

Manual install:

```fish
# fish
mkdir -p ~/.gemini/config/plugins
ln -s (pwd)/themes/luminous-reef ~/.gemini/config/plugins/luminous-reef
```

```bash
# bash / zsh
mkdir -p ~/.gemini/config/plugins
ln -s "$(pwd)/themes/luminous-reef" ~/.gemini/config/plugins/luminous-reef
```

Then enable **Luminous Reef** under **Customizations / Plugins** and select it via **Apply** or **Settings > Appearance > Preset**. See [installation-linux.md](../installation-linux.md) for full details.

---

## Color Palette & WCAG AA Contrast

Sampled directly from the bioluminescent reef palette — electric sapphire-cyan, warm golden-amber bell glow, sea-glass mint, ruby-crimson reef fish, and tangerine coral — while comfortably exceeding WCAG 2.1 AA across all UI surfaces.

### Core & Extra UI Seeds (`seeds`)

| Token | Color | Role | Verified Contrast |
| :--- | :--- | :--- | :--- |
| `background` | `#05111d` | Abyssal midnight-navy ocean canvas | — |
| `foreground` | `#e4f0f8` | Body text (crisp sea-mist white) | **16.41:1** (on `background`), **14.87:1** (on `card`) |
| `primary` | `#38c8e8` | Primary bioluminescent cyan accent | — |
| `primaryForeground` | `#03131f` | Text on `primary` buttons | **9.49:1** (on `primary`) |
| `codeForeground` | `#8ce5f8` | Inline code | **13.29:1** (on `background`), **12.05:1** (on `card`) |
| `sidebar` / `sidebarStrong` | `#030c15` / `#020910` | Sidebar chrome | — |
| `card` / `cardStrong` | `#0a1c2e` / `#0f263d` | Cards, composer, user prompt bubbles | — |
| `homeGlow` | `#38c8e824` | Subtle ambient Home glow | — |
| `border` / `borderStrong` | `#48bfe326` / `#72ddf748` | Hairline sapphire borders | — |
| `cardBorder` / `cardBorderStrong` | `#48bfe332` / `#72ddf756` | Card border highlights | — |
| `link` | `#6be2ff` | Links (electric sky-cyan for crisp built-in hover pop) | **12.63:1** (on `background`), **11.45:1** (on `card`) |
| `success` | `#5ce0a8` | Success status (sea mint) | **11.48:1** (on `background`), **10.41:1** (on `card`) |
| `warning` | `#f6bf64` | Warning status (warm jellyfish amber) | **11.37:1** (on `background`), **10.30:1** (on `card`) |
| `error` | `#f5766e` | Error status (reef coral) | **6.97:1** (on `background`), **6.32:1** (on `card`) |

### Syntax Highlighting (`syntax`)

- `comment`: `#7498b3` (**6.23:1** on `background`, **5.65:1** on `card`)
- `punctuation`: `#88abc4`
- `keyword` / `operator`: `#f59b6e` (tangerine reef fish) / `#85c7f2`
- `function` / `className` / `builtin`: `#3fd1f0` (electric cyan) / `#7be3fa` / `#5ed8f5`
- `string` / `inserted` / `attrValue`: `#6de0b0` (bioluminescent mint)
- `number` / `regex`: `#f6c86e` (golden core glow) / `#f6bf64` (amber)
- `constant`: `#c6a4f8` (amethyst companion jellyfish)
- `tag` / `deleted`: `#f78a6b` / `#f5766e` (coral)
- `property` / `attrName` / `variable`: `#7ecbf5` / `#9be8fa` / `#e4f0f8`

---

## Hybrid Animated SVG Architecture (Nano Banana Sprites)

All three wallpapers are pure UTF-8 XML SVGs compliant with Chromium's **secure image mode** (`<img src="data:image/svg+xml,...">`) — zero scripts, zero external URLs, zero dead `:hover`/click triggers, and mandatory `@media (prefers-reduced-motion: reduce)`.

**Articulated Nano Banana `.webp` sprites (`~106.6 KiB` raw total, reused via `<defs>` + `<use>`):**
- `backdrop-ocean` (`1280×720`, `6.0 KiB`) — empty pelagic sunbeam stage fading smoothly into `#05111d`.
- `jelly-hero` split into `spr-jh-bell` (`270×186`, `13.3 KiB`) + `spr-jh-core` (`160×282`, `18.1 KiB`) — scalloped sapphire-cyan & golden-amber dome separated from ruffled central oral arms, paired with 5 independent phase-lagged SVG outer tentacle groups tucked beneath the rim.
- `jelly-violet` split into `spr-jv-bell` (`156×152`, `7.0 KiB`) + `spr-jv-core` (`96×230`, `8.8 KiB`) — translucent amethyst dome + ruffled oral arms + independent SVG tentacles.
- `fish-tangerine` split into `spr-ft-body` (`199×142`, `8.2 KiB`) + `spr-ft-tail` (`62×76`, `2.2 KiB`) — sapphire-and-tangerine angelfish hinged at the caudal peduncle `(52, 67)` with dorsal/anal streamers intact.
- `fish-crimson` split into `spr-fc-body` (`154×117`, `5.6 KiB`) + `spr-fc-tail` (`68×74`, `1.6 KiB`) — ruby-crimson soldierfish hinged at the caudal peduncle `(58, 54)`.
- `kelp-plant` (`198×307`, `16.1 KiB`) — emerald-teal kelp & coral-amber gorgonian cluster (root-anchored sway).
- `reef-rock` (`518×239`, `19.7 KiB`) — solid dark volcanic reef rock occluder with subtle coral polyps.

### `assets/home.svg` (`wallpapers.home`, `opacity: 0.96`, `~169 KiB`)
6-layer depth stack ensuring zero popping, realistic fluid motion, and crisp framing:
1. Empty ocean backdrop & breathing radial aura.
2. Distant articulated violet jellyfish (`6.1 s`) + far schooling crimson fish (`41 s`).
3. 4 root-anchored swaying kelp/gorgonian clusters flanking the rock bases (`11–15 s`).
4. **Midground articulated fauna:** hero centerpiece jellyfish (`4.6 s` asymmetric jet-propulsion surge + bell contraction + phase-lagged oral arms & 5 independent SVG tentacle layers, strictly inside the **Antigravity Remote `390×844` safe-zone**), 2 companion side jellyfish (`4.2 s` / `5.2 s`), and 6 articulated swimming tangerine/crimson reef fish (peduncle-hinged `1.25–1.85 s` tail wag + body counter-sway along curved multi-keyframe surge-and-glide tracks starting and ending behind the foreground rocks).
5. **Foreground rock occluders** (left & mirrored right `reef-rock` layered **above** the fish swim tracks) + bottom dark vignette behind the greeting pill and composer.
6. Rising specular bubbles & soft bokeh sparkles.
- **Mobile (`@media (max-width: 640px), (orientation: portrait)`):** hides `.wide-only` flanking fauna/rocks so portrait phones frame the complete unclipped hero jellyfish and passing reef fish.

### `assets/chat.svg` (`wallpapers.chat`, `opacity: 0.58`, `~154 KiB`)
- Calm ambient reef backdrop with **3 articulated pulsing jellyfish** along the side wings and **4 articulated fish** routed strictly in the upper (`y: 68..136`) and lower (`y: 752..816`) pelagic bands — zero fish crossing directly behind desktop assistant prose.
- Corner rocks and swaying kelp sit anchored firmly to the bottom seafloor edge (`y >= 670`) so they never float mid-screen or intrude behind diff/timestamp rows.
- Portrait mobile mode attenuates `.c-fauna` (`0.48`) and `.c-wide` (`0.36`) for crisp OLED reading.

### `assets/chat-column.svg` (`wallpapers.chatColumn`, `opacity: 0.88`, `~5.2 KiB`)
- Adds a **borderless feathered dark reading-column scrim** (`#05111d`, horizontal `0% → 0.72 → 0%` gradient) directly behind unbubbled assistant prose — achieving **`15.46:1` avg / `13.64:1` worst-case** (`noiseStd=0.0035`) on desktop and **`15.34:1` avg / `13.49:1` worst-case** (`noiseStd=0.0037`) on mobile as measured by `scripts/visual-test.py`.
- Softens `.reading-veil` to `0.42` on narrow split panes and portrait phones (`@media (max-width: 760px), (orientation: portrait)`) to preserve the open **Antigravity Remote** ocean look while keeping prose sharp.
- Uses nested `<svg>` anchors (`xMinYMid meet` / `xMaxYMid meet`) wrapped in **horizontal edge-fade `<mask>` elements** so open side panels (Artifacts / Uploaded Files) **never slice glowing bokeh vertically**, hiding `.col-ambient` on narrow panes.

---

## Origin & Design Decisions

Luminous Reef replaces the earlier vector-only `pelagic-reef` prototype and static `.webp` pass to showcase the repository's **Nano Banana 3 / latest hybrid animated SVG pipeline**, **foreground rock occlusion**, and **zero-clip side-panel masking** — all verified end-to-end with `scripts/visual-test.py`.

### Milestones

1. **2026-12-20 (`v1.0.0`):** Built `luminous-reef` on branch `dev/devmiczal` using 7 isolated Nano Banana assets embedded as RGBA `.webp` sprites across 3 hybrid animated SVGs (`home.svg` `150 KiB`, `chat.svg` `146 KiB`, `chat-column.svg` `4.3 KiB`), added right-side-panel testing to `scripts/visual-test.py`, and documented the pipeline in `AGENTS.md` and `docs/ai-agent-guide.md`.
2. **2026-12-21 (`v1.1.0`):** Split jellyfish and fish sprites into articulated parts (bells + phase-lagged oral arms & independent SVG tentacles; peduncle-hinged wagging fish tails along curved surge-and-glide trajectories), added a feathered dark reading-column scrim in `chat-column.svg` while anchoring `chat.svg` rocks to the bottom edge, brightened `seeds.link` to `#6be2ff` (`12.63:1` / `11.45:1`) for crisp built-in hover states, and added deterministic `--animate` MP4 + `4×2` filmstrip auditing to `scripts/visual-test.py`.
