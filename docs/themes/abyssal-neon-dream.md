# Abyssal Neon Dream (`abyssal-neon-dream`)

A painterly, luminous bioluminescent companion variant of [Abyssal Neon](./abyssal-neon.md) built on the same calm ocean-navy palette (`#07111a`) with softened cyan, sea-mint, and violet neon accents — upgraded with **hybrid animated SVGs embedding Nano Banana 3 `.webp` sprites**, cyan-left ↔ violet-right dual symmetry, sandy seafloor caustics in Chat, a **seamless 19-stop feathered reading cushion** with zero vertical edge seams, zero-clip `chatColumn` side-panel masks, and **Antigravity Remote** portrait framing.

- **Plugin directory:** [`themes/abyssal-neon-dream/`](../../themes/abyssal-neon-dream/)
- **Preset label:** `Abyssal Neon Dream`
- **Mode:** `dark`
- **Version:** `1.0.0`
- **Wallpaper surfaces:** `home`, `chat`, `chatColumn` (hybrid animated SVG with embedded Nano Banana 3 `.webp` sprites + `prefers-reduced-motion` + `@media` portrait adaptation)

---

## Visual Previews

![Abyssal Neon Dream Palette & Syntax Preview](../../previews/abyssal-neon-dream/palette.svg)

> **Screenshots & WebP animation preview coming soon:** Drop raw captures into `.tmp/` and ask an AI agent to optimize and publish them following [docs/preview-capture-guide.md](../preview-capture-guide.md).

---

## Quick Install (Linux)

```bash
# Recommended: symlink for automatic updates via git pull
./scripts/install.sh --symlink abyssal-neon-dream

# Or standalone copy
./scripts/install.sh abyssal-neon-dream
```

Manual install:

```fish
# fish
mkdir -p ~/.gemini/config/plugins
ln -s (pwd)/themes/abyssal-neon-dream ~/.gemini/config/plugins/abyssal-neon-dream
```

```bash
# bash / zsh
mkdir -p ~/.gemini/config/plugins
ln -s "$(pwd)/themes/abyssal-neon-dream" ~/.gemini/config/plugins/abyssal-neon-dream
```

Then enable **Abyssal Neon Dream** under **Customizations / Plugins** and select it via **Apply** or **Settings > Appearance > Preset**. See [installation-linux.md](../installation-linux.md) for full details.

---

## Color Palette & WCAG AA Contrast

Shares the exact WCAG 2.1 AA-verified bioluminescent palette with `abyssal-neon`, keeping long coding sessions comfortable while avoiding harsh pure `#00ffff` / `#ff00ff` neons.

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

## Hybrid Animated SVG Architecture (Nano Banana 3 Sprites)

All three wallpapers are pure, well-formed UTF-8 XML SVGs compliant with Chromium's **secure image mode** (`<img src="data:image/svg+xml,...">`) — zero scripts, zero external URLs, zero dead `:hover`/click triggers, and mandatory `@media (prefers-reduced-motion: reduce)`.

**Articulated Nano Banana 3 `.webp` sprites (embedded via `<defs>` + `<use>`):**
- `backdrop-home.webp` (`1280×720`, `5.6 KiB`) — moonlit painterly water surface ripples with teal-to-indigo shafts fading smoothly into `#07111a`.
- `backdrop-chat.webp` (`1280×720`, `5.9 KiB`) — serene dark midnight-navy canvas with subtle cyan-left to indigo-violet-right sandy seafloor caustics across the bottom `18%`.
- `jelly-cyan` (`spr-jc-bell` `14.7 KiB` + `spr-jc-core` `35.9 KiB`) — *Aurelia*-inspired translucent cyan/sea-mint dome with internal crescent membranes (no cartoon eyes), ruffled oral arms, 5 phase-lagged SVG outer tentacles, and stardust trail.
- `jelly-violet` (`spr-jv-bell` `16.3 KiB` + `spr-jv-core` `38.6 KiB`) — *Chrysaora*-inspired amethyst-violet/magenta dome with orchid inner glow, ruffled ribbon arms, 5 phase-lagged SVG outer tentacles, and stardust trail.
- `jelly-cobalt` (`spr-jb-bell` `9.3 KiB` + `spr-jb-core` `26.5 KiB`) — iridescent cobalt/cyan/violet companion medusa bridging both hues (also serving as the unclipped **Antigravity Remote** mobile centerpiece).
- `fish-violet` (`spr-fv-body` `9.2 KiB` + `spr-fv-tail` `4.3 KiB`) — glowing periwinkle-violet pelagic fish hinged at the caudal peduncle `(50, 54)`.
- `fish-aqua` (`spr-fa-body` `7.2 KiB` + `spr-fa-tail` `3.1 KiB`) — slender cyan/sea-mint lanternfish hinged at the caudal peduncle `(42, 40)`.
- `flora-cyan.webp` (`214×388`, `52.2 KiB`) & `flora-violet.webp` (`218×378`, `46.2 KiB`) — luminous painterly deep-sea fern fronds, curled spiral tendrils, and a glowing amethyst anemone bud (root-anchored sway).
- `rock-home.webp` (`480×118`, `4.1 KiB`) & darkened `rock-chat.webp` (`480×118`, `3.1 KiB`) — solidified basalt seafloor occluders (interior alpha `255`, rendered strictly at `opacity="1"` so fish never ghost through stone).

### `assets/home.svg` (`wallpapers.home`, `opacity: 0.96`, `~399 KiB`)
- Viewport-less root `<svg width="100%" height="100%">` + nested `viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"` so Chromium evaluates `@media (max-width: 640px)` strictly against the rendered `<img>` box.
- 6-layer depth stack with dual-hue heroes (`jelly-cyan` left `4.8 s`, `jelly-violet` right `5.2 s`, generous headroom at peak jet surge), upper-center `jelly-cobalt` (`4.4 s`), distant echoing jellyfish + slow roaming medusa (`53 s`), glowing `fish-violet` trio above the greeting pill, flanking `fish-aqua` swimmers behind opaque rocks, raised luminous flora with curled vector tendrils, 36 marine-snow motes, 9 twinkling 4-point star plankton, and 4 rising micro-bubbles.
- **Mobile (`@media (max-width: 640px)`):** frames an unclipped centered `jelly-cobalt` hero, companion `fish-violet`, balanced mini fern fronds, and star plankton above a serene dark thumb-zone.

### `assets/chat.svg` (`wallpapers.chat`, `opacity: 0.68`, `~377 KiB`)
- Serene deep-navy center with subtle cyan-to-violet sandy seafloor caustics across the bottom `18%`, wing flora/jellyfish pulled inside the desktop conversation pane safe margins (`x ≈ 150–1260`), calm roaming `jelly-cobalt` (`49 s`), 4 peripheral articulated fish, bottom-anchored 100%-opaque `rock-chat` occluders, and a dedicated OLED-friendly `.mobile-only` portrait layer.

### `assets/chat-column.svg` (`wallpapers.chatColumn`, `opacity: 0.95`, `~6.8 KiB`)
- **Seamless 19-stop zero-derivative smoothstep horizontal reading cushion** (`#050e17`, flat `0.0` outer buffers at `0–2%` and `98–100%` ramping gently to `0.88` at center, with **no unmasked vertical vignette `<rect>`** so top water ripples and seafloor caustics blend seamlessly with zero vertical seam).
- Verified by `scripts/visual-test.py`: **`15.64:1` avg / `15.27:1` worst-case** (`noiseStd=0.0006`) on desktop and **`14.85:1` avg / `11.36:1` worst-case** (`noiseStd=0.0072`) on mobile; zoomed boundary strips measured max 1-px luminance jumps of `0.07–0.57 / 255`.
- Softens `.reading-veil` to `0.44` strictly at `@media (max-width: 640px)`, and renders dual-hue zero-clip masked margin bokeh & 4-point sparkles (cyan/mint left, amethyst-violet/magenta right), hidden below `760px`.

---

## Origin & Design Decisions

Created as a standalone painterly companion variant alongside the original pure-vector [`abyssal-neon`](./abyssal-neon.md) so users can enjoy both the crisp vector anatomical edition and this dreamy Nano Banana 3 illustrated edition side by side.

### Milestones

1. **2026-12-21 (`v1.0.0`):** Created `abyssal-neon-dream` from the painterly Nano Banana 3 hybrid animated SVG overhaul, replaced the unmasked vertical vignette in `chat-column.svg` with a wide 19-stop zero-buffer smoothstep horizontal gradient to eliminate top/bottom vertical cutoff seams, and verified all 6 views + both surface animations (`0 warnings` in `scripts/visual-test.py --animate --anim-surface both` and `scripts/validate.py`).
