# Kelp Drift (`kelp-drift`)

A soothing, atmospheric painterly kelp-forest dark theme built on deep marine slate (`#0b161b`) with warm pale golden-sand sunlight shafts (`#e2c68d`), muted sage-teal accents (`#63b8b4`), meditative hybrid animated SVG wallpapers, a seamless 19-stop chat reading cushion, and fluid 12-viewport responsiveness.

- **Plugin directory:** [`themes/kelp-drift/`](../../themes/kelp-drift/)
- **Preset label:** `Kelp Drift`
- **Mode:** `dark`
- **Version:** `1.0.0`
- **Wallpaper surfaces:** `home`, `chat`, `chatColumn` (hybrid animated SVG with embedded Nano Banana 3 painterly `.webp` sprites, `prefers-reduced-motion` support, and graduated multi-viewport `@media` breakpoints)

---

## Visual Previews

![Kelp Drift Palette & Syntax Preview](../../previews/kelp-drift/palette.svg)

> **Screenshots & WebP animation preview coming soon:** Drop raw captures into `.tmp/` and ask an AI agent to optimize and publish them following [docs/preview-capture-guide.md](../preview-capture-guide.md).

<!--
### Animated Preview
![Kelp Drift Animated Preview](../../previews/kelp-drift/preview.webp)

### Desktop Screenshots
| Home View | Empty Chat | Chat with Text & Code |
| :---: | :---: | :---: |
| ![Kelp Drift Home](../../previews/kelp-drift/home.webp) | ![Kelp Drift Empty Chat](../../previews/kelp-drift/chat-empty.webp) | ![Kelp Drift Chat](../../previews/kelp-drift/chat.webp) |

### Mobile Preview (Antigravity Remote)
<p align="center">
  <img src="../../previews/kelp-drift/mobile.webp" alt="Kelp Drift Antigravity Remote mobile view" width="280" />
</p>
-->

---

## Quick Install (Linux)

```bash
# Recommended: symlink for automatic updates via git pull
./scripts/install.sh --symlink kelp-drift

# Or standalone copy
./scripts/install.sh kelp-drift
```

Manual install:

```fish
# fish
mkdir -p ~/.gemini/config/plugins
ln -s (pwd)/themes/kelp-drift ~/.gemini/config/plugins/kelp-drift
```

```bash
# bash / zsh
mkdir -p ~/.gemini/config/plugins
ln -s "$(pwd)/themes/kelp-drift" ~/.gemini/config/plugins/kelp-drift
```

Then enable **Kelp Drift** under **Customizations / Plugins** and select it via **Apply** or **Settings > Appearance > Preset**. See [installation-linux.md](../installation-linux.md) for full details.

---

## Color Palette & WCAG AA Contrast

Designed intentionally as an anti-neon, low-fatigue sanctuary for long coding sessions. Body text uses soft misty white (`#dce7e5`) in the comfortable **13:1–14.5:1** contrast band, while all syntax tokens stay within a harmonious 35–55% saturation range with zero harsh electric neons.

### Core & Extra UI Seeds (`seeds`)

| Token | Color | Role | Verified Contrast |
| :--- | :--- | :--- | :--- |
| `background` | `#0b161b` | Deep marine slate canvas | — |
| `foreground` | `#dce7e5` | Body text (soft sea-mist white) | **14.50:1** (on `background`), **13.05:1** (on `card`) |
| `primary` | `#63b8b4` | Primary muted sage-teal accent | — |
| `primaryForeground` | `#081719` | Text on `primary` buttons | **7.89:1** (on `primary`) |
| `codeForeground` | `#9ad4cc` | Inline code (soft sea-glass mint) | **11.06:1** (on `background`), **9.95:1** (on `card`) |
| `sidebar` / `sidebarStrong` | `#081115` / `#060d11` | Calm sidebar chrome | — |
| `card` / `cardStrong` | `#122127` / `#172a31` | Cards, composer, code blocks | — |
| `homeGlow` | `#e2c68d1c` | Warm pale sunlit ambient Home glow | — |
| `border` / `borderStrong` | `#63b8b422` / `#9ad4cc3e` | Subtle organic hairline borders | — |
| `cardBorder` / `cardBorderStrong` | `#63b8b42a` / `#9ad4cc48` | Card border highlights | — |
| `link` | `#78cbc4` | Links (muted sea-teal) | **9.73:1** (on `background`), **8.75:1** (on `card`) |
| `success` | `#7bc99f` | Success status (kelp sage) | **9.34:1** (on `background`), **8.41:1** (on `card`) |
| `warning` | `#e2c68d` | Warning status (warm pale gold) | **11.09:1** (on `background`), **9.98:1** (on `card`) |
| `error` | `#e28b87` | Error status (muted terracotta coral) | **7.23:1** (on `background`), **6.50:1** (on `card`) |

### Syntax Highlighting (`syntax`)

- `comment`: `#78969b` (**5.21:1** on `card`)
- `punctuation`: `#8da8ad`
- `keyword` / `operator`: `#d9b682` (warm sand gold) / `#8ec0cc`
- `function` / `className` / `builtin`: `#6bc4be` (sage teal) / `#8ed4cf` / `#7fc9c8`
- `string` / `inserted` / `attrValue`: `#84cca3` (soft kelp mint)
- `number` / `regex`: `#e0b87c` / `#e2c68d` (warm pale gold)
- `constant`: `#c3a8d8` (dusty lavender)
- `tag` / `deleted`: `#df8e86` / `#e28b87` (muted coral)
- `property` / `attrName` / `variable`: `#94c3d6` / `#a3d6cf` / `#dce7e5`

---

## Hybrid Animated SVG Wallpaper Architecture

All three wallpapers are pure, well-formed UTF-8 XML SVGs (`<= 512 KiB`, zero scripts, zero external URLs, zero dead `:hover` triggers, and mandatory `@media (prefers-reduced-motion: reduce)`) embedding cohesive **Nano Banana 3** atmospheric gouache `.webp` sprites color-integrated into `#0b161b` water depth and reused via `<defs>` + `<use>`.

### Embedded Painterly Sprites
- `backdrop-home.webp` (`6.6 KiB`) & `backdrop-chat.webp` (`2.9 KiB`) — empty open-water gouache backdrops with diagonal warm sunlit diffusion fading seamlessly into `#0b161b`.
- `kelp-tall` & `kelp-soft` (Home + pre-darkened 100%-opaque Chat variants) — giant Pacific kelp and ribbon seagrass with interior black pockets cleanly extracted and solid leaf interiors (`opacity="1"`) so swimming fish never ghost through fronds.
- `jelly-amber` & `jelly-mist` (split into translucent `bell` + ruffled `core` + 4 vertical-gradient silk vector tentacles) — meditative `6.8–7.8 s` asymmetric jet-propulsion pulses with phase-lagged trailing arms and prime-period multi-axis wandering.
- **3 peduncle-split solo fish species:** olive-silver kelp perch (`fish-perch`), tall banded sage angelfish (`fish-angel`, split restricted to the caudal peduncle band to keep flowing streamers solid), and muted warm amber darter (`fish-darter`), each with natural tail wagging and opposite-phase body counter-yaw.
- **2 distinct distant fish schools:** elongated silvery minnows (`school-silversides`) and a cozy arching fry cluster (`school-fry`), softened into deep-water haze for atmospheric depth.
- **Kelp-dwelling guest:** muted golden-ochre Pacific kelp seahorse (`seahorse`) emerging occasionally from the left kelp grove.

### `assets/home.svg` (`wallpapers.home`, `opacity: 0.96`, `~333 KiB`)
- Viewport-less root `<svg width="100%" height="100%">` + nested `viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"`.
- Asymmetric open-water sanctuary (~60% breathing room) with slow breathing warm diagonal sunbeams (`41–59 s`), distant hazy kelp silhouettes, 2 distant schools (`67 s`, `97 s`), 3 solo articulated swimmers (`53 s`, `79 s`, `113 s`), 2 unhurried companion jellyfish (`71–109 s` wandering), a lush left-dominant kelp grove with a rare peeking seahorse (`139 s`), a lighter right kelp counterbalance, and 24 warm sunlit dust-mote plankton particles (zero cartoon stars).
- **Fluid breakpoints:** `@media (min-aspect-ratio: 2/1)` shifts the jellyfish downward `38 px` for generous Ultrawide (`2560×1080`) headroom; `@media (max-width: 640px)` switches to a dedicated `.mobile-only` portrait framing centering `jelly-amber` cleanly inside `x: 630–970, y: 48–340` above the dark thumb-zone.

### `assets/chat.svg` (`wallpapers.chat`, `opacity: 0.66`, `~271 KiB`)
- Calm, continuous deep ocean backdrop with subtle top light diffusion, asymmetric pre-darkened opaque kelp flanks, two slow-pulsing side jellyfish companions, a rare peeking seahorse (`191 s`), edge-biased dust-mote plankton, and sparse dimmed swimmers (`127–283 s`) gliding quietly across the deep water behind the reading cushion.
- **Fluid breakpoints & Overview Panel safety:** keeps left flank accents soft and below the Overview-shifted code block; gently softens `.wing-outer` on compact laptops (`<= 1120px`); and uses a **zero-gap 3-tier aspect-ratio cascade** — wide flanks above `1.20`, unclipped `.compact-only` corners for tiled / near-square desktop windows (`0.92–1.20`, `@media (max-aspect-ratio: 6/5)`), and serene `.mobile-only` portrait corner framing for narrower tiled windows, docked split panes, tablets, and Antigravity Remote phones (`@media (max-aspect-ratio: 92/100), (max-width: 640px)`) so motifs never vanish in a dead zone between breakpoints.

### `assets/chat-column.svg` (`wallpapers.chatColumn`, `opacity: 0.90`, `~2.0 KiB`)
- Viewport-less root `<svg>` wrapping a seamless **19-stop zero-derivative smoothstep horizontal reading cushion** (`#0b161b`, flat `0.0` outer buffers across `0%..2%` and `98%..100%`, gentle center peak `0.78`, zero vertical cutoff seams, zero blur filters).
- Softens `.reading-veil` to `0.48` strictly on narrow phones (`@media (max-width: 640px)`), keeping desktop split panes (`800×900`) serene.
- Verified across all 4 automated reading-zone probes (`scripts/visual-test.py --profile responsive`):
  - **Desktop:** `14.29:1` avg / `13.76:1` worst (`noiseStd=0.0011`)
  - **Toggle Overview Panel:** `14.24:1` avg / `13.63:1` worst (`noiseStd=0.0018`)
  - **Tablet:** `14.23:1` avg / `13.61:1` worst (`noiseStd=0.0013`)
  - **Antigravity Remote Mobile:** `14.00:1` avg / `13.07:1` worst (`noiseStd=0.0020`)

---

## Origin & Design Decisions

Kelp Drift was designed from scratch through an interactive critique of the repository's earlier underwater themes (`abyssal-neon`, `abyssal-neon-dream`, `luminous-reef`) to solve four subtle visual-fatigue triggers: cutout/photomontage edges, mirrored poster symmetry, neon color saturation, and stiff 2D swimming animations.

### Milestones

1. **2026-12-21 (`v1.0.0`):** Prototyped in desktop-first sandbox (`theme-prototype`) with 12 unified atmospheric gouache Nano Banana 3 assets, graduated into `themes/kelp-drift/`, upgraded with 12-viewport fluid responsiveness (`theme-responsive`) covering Ultrawide, Overview Panel, Compact Laptop, Split Pane, Tablet, Strong Contrast, and Antigravity Remote mobile views, and verified with `0 warnings` across both `scripts/visual-test.py --profile responsive --animate --anim-surface both` and `scripts/validate.py`.
