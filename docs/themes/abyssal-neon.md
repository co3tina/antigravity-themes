# Abyssal Neon (`abyssal-neon`)

A bioluminescent deep-sea dark theme built on a calm ocean-navy backdrop (`#07111a`) with softened cyan, sea-mint, and violet neon accents plus gently animated SVG marine wallpapers.

- **Plugin directory:** [`themes/abyssal-neon/`](../../themes/abyssal-neon/)
- **Preset label:** `Abyssal Neon`
- **Mode:** `dark`
- **Version:** `1.6.1`
- **Wallpaper surfaces:** `home`, `chat`, `chatColumn` (hybrid animated SVG with embedded Nano Banana 3 transparent WebP sprites and `prefers-reduced-motion` support)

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

## Hybrid Animated SVG Wallpaper Architecture

All wallpapers are pure, well-formed UTF-8 XML SVGs (`<= 512 KiB`, zero scripts, zero external resources) embedding 18 cohesive **Nano Banana 3** (`gemini-nano-banana-3`) **dark-glass X-ray neon** native-RGBA transparent WebP sprites (midnight-navy translucent silhouettes illuminated by crisp cyan `#38d9d9`, sea-mint `#5eead4`, and violet/magenta `#c084fc`/`#e879f9` glowing contours and veins). Each unique sprite is defined once inside `<defs>` and reused via `<use>`. Motion is driven solely by compositor-friendly native CSS `@keyframes` (`transform`, `opacity`) and pauses gracefully when `@media (prefers-reduced-motion: reduce)` is active.

### `assets/home.svg` (`wallpapers.home`, `opacity: 0.95`)
Uses a root `<svg width="100%" height="100%">` (no root `viewBox`) wrapping a nested `viewBox="0 0 1600 900"` scene so Chromium evaluates `@media (max-width: 640px)` against the rendered image box.
- **Realistic diverging underwater light shafts:** over the original dark abyssal gradient (`#051422` → `#07111a`) and calm top auras, 3 perspective-diverging ray clusters (`penumbra + hero core + thin slivers`) radiate from a shared surface vanishing point `S(760, -1800)` with perpendicular Gaussian cross-beam feathering and a Beer–Lambert exponential decay mask (`#ray-vmask`, `y=0..900`, `29–47 s` gentle drift, zero blur filter); outer clusters hide on mobile (`@media (max-width: 640px)`) so the center cluster frames the Pelagia medusa comfortably on dark OLED displays.
- **Supersampled lower-anchored kelp canopies (dual-period sway):** `flora_kelp_cyan` (`760 px`) and `flora_kelp_violet` (`740 px`) sharpened slightly on RGB channels and scaled **down** (`0.86` / `0.78`) — zero upscaling — anchored down at `y ≈ 880–882` so their roots dissolve naturally into Antigravity's built-in bottom fade mask (`72–100%`).
- **Bioluminescent plankton layer:** 18 lightweight radial-gradient glowing motes (`cyan`, `mint`, `violet`, `magenta`, zero `<filter>` blur overhead) paired with 4 gently rotating dark-glass radiolarians (`plankton_radiolarian`) and 3 darting copepods (`plankton_copepod`) framing the upper/mid ocean outside the center mobile hero core.
- **3 Permanent Articulated Jellyfish with Triple-Axis Coprime Wandering & 3-Strand Tentacles (>20 h non-repeating):**
  - *Aurelia aurita* (top-left, `wx: 67 s / wy: 53 s / pulse: 23 s`), *Chrysaora* (top-right, `wx: 79 s / wy: 71 s / pulse: 29 s`), and *Pelagia*/*Atolla*-inspired medusa centered at **`x=800`** (`wx: 89 s / wy: 59 s / pulse: 19 s`) inside the **Antigravity Remote mobile hero safe-zone (`x: 630–970, y: 48–340`)**. Each splits its bell dome from 3 overlapping, phase-lagged tentacle groups (`arms_l`, `arms_c`, `arms_r`) for gentle, organic billowing.
- **5 Articulated Open-Water Swimmers (mixed sudden-brake and slow-coast rhythm; `47–107 s` prime passes + `79–131 s` depth/scale shifts):**
  - 4 distinct peduncle-split fish species (`16 px` overlap) with stronger species-specific tail wagging (`±10.5°` veil-fin to `±17°` dartfish), subtle body counter-yaw, and varied deceleration profiles (sharp sudden brakes paired with lazy coasting glides): *Myctophidae* lanternfish school (`47 s / 79 s`), sleek violet pelagic fish (`59 s / 83 s`), tall-finned veil-fin angelfish (`73 s / 101 s`; split restricted to tail-fin band so flowing veil tips stay solid), and slender neon dartfish (`89 s / 113 s`).
  - Collar-and-midline-split firefly squid (`107 s / 131 s`): pulsing mantle paired with asynchronously billowing upper and lower tentacle fans (`3.4 s` jet-surge rhythm with brief coasting pauses).
- **4 Kelp-Dwelling Peeking Guests (sandwiched behind foreground kelp fronds):**
  - Nudibranch sea slug creeping slowly directly **on** a left kelp blade (`97 s`), seahorse peeking from left kelp (`67 s`), Dumbo octopus split into `body` + independently **flapping `ear_l` + `ear_r`** (`±26°..+30°`) peeking from right kelp (`83 s`), and comb jelly drifting out from right-mid kelp (`113 s`).

### `assets/chat.svg` (`wallpapers.chat`, `opacity: 0.55`)
- Uses a root `<svg width="100%" height="100%">` + nested `viewBox="0 0 1600 1000"` so `@media (max-width: 960px)` cleanly hides the desktop flank flora/jellyfish/guests on narrow split panes (`800×900`) and phones, while `@media (max-width: 640px)` softens swimmer opacity (`0.72`) for OLED mobile comfort.
- Calm dark abyssal ocean gradient with edge-biased marine snow, 22 glowing radial-gradient plankton motes, 4 rotating radiolarians, and 3 darting copepods keeping the central reading zone spotless.
- **Calm diverging underwater light shafts:** over the original dark `#051422` → `#07111a` → `#050d15` canvas, eye-safe diverging flank clusters (`penumbra + hero core + slivers`) and two faint mid-column wisps radiate from `S(800, -2000)` with perpendicular Gaussian feathering and Beer–Lambert exponential attenuation (`#chat-ray-vmask`, `y=0..1000`, `31–47 s` drift, peak flank `0.050` / wisps `0.013`), preserving `> 15.4:1` worst-case prose contrast and OLED comfort.
- **Desktop open-flank kelps (`20%` smaller, dimmed) + deeper composer-level root fade + figure-ground halos (strictly outside `x = 400..1200`):** dedicated narrow `9:16` silhouettes (`flora_chat_kelp_left` and `flora_chat_kelp_right`, `920 px`, RGB-sharpened, scaled down to `0.76`, dimmed to `opacity="0.68"`, and raised to `y=262`) fade deeply into `#040a11` via `#kelp-bottom-fade` (`y=815..948`) so the roots dissolve smoothly right below the chat composer level. Every foreground flank creature carries a subtle dark radial `#creature-halo` behind it so glowing silhouettes stand out crisply over fronds.
- **Dynamic full-height side jellyfish (>200 h non-repeating):** *Aurelia* (left, `wx: 73 s / wy: 97 s / wy2: 137 s`) and *Chrysaora* (right, `wx: 83 s / wy: 113 s / wy2: 149 s`) roam independently along the full kelp height (`y ≈ 135..877`) in front of the dimmed stalks.
- **Multi-height two-sided kelp guests (`131–283 s` coprime visits + `179–239 s` vertical shifts):** left flank hosts seahorse (`131 s`), blade-creeping nudibranch (`173 s`), and bonus comb jelly (`283 s`); right flank hosts flapping-ear Dumbo octopus (`157 s`), comb jelly (`227 s`), and bonus flipped seahorse (`263 s`).
- **5-species polyrhythmic articulated rotation (`127–317 s` coprime sparse passes + `109–251 s` depth/scale shifts):** lanternfish pair (`127 s`), violet pelagic fish (`167 s`), veil-fin angelfish (`211 s`), neon dartfish pair (`257 s`), and articulated pulsing squid (`317 s`) — featuring mixed sudden-brake and slow-coast deceleration plus livelier tail wags while keeping unbubbled prose crisp.

### `assets/chat-column.svg` (`wallpapers.chatColumn`, `opacity: 0.72`)
- Lightweight pure-gradient **19-stop zero-derivative smoothstep horizontal reading cushion** (`#07111a`, `stop-opacity="0"` across `0%..2%` and `98%..100%`, gentle peak `0.240` across `22%..78%`) with zero vertical seams and no blur filter, softened at `@media (max-width: 640px)` (`opacity: 0.45`) for mobile OLED comfort so unbubbled prose and code stay effortlessly crisp (`> 15.2:1`) even when open-water fish glide behind the column.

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
5. **2026-12-20 (`v1.2.0`):** Transitioned all three wallpapers to bioluminescent anatomical realism (volumetric multi-stop gradients, translucency, gonads/radial canals, flexing velum margins, rayed fish fins, operculum, layered eyes with specular highlights, ruffled kelp with venation and specular pneumatocysts, plus copepods, radiolarians, diatoms, and marine snow) and increased jellyfish cadence to ~5–7 s per pulse with 5-layer coupled biomechanics (dome, margin, inner bioluminescent pulse, thrust/tilt, and phase-lagged trailing arms/tentacles).
6. **2026-12-21 (`v1.3.0`):** Upgraded all marine flora and fauna across all three wallpapers to hybrid animated SVGs embedding 15 cohesive **Nano Banana 3** (`gemini-nano-banana-3`) native-RGBA transparent WebP sprites (premultiplied-alpha resized, trimmed, and split cleanly at jellyfish bell rims and fish caudal peduncles for natural articulated motion), paired with a pure-CSS polyrhythmic rotating wildlife engine (`home.svg`: `47–127 s` cruisers + `67–113 s` hovering guests; `chat.svg`: `131–353 s` sparse passes adding sea turtle, squid, nudibranch, and manta ray beneath the chat), all 4 pausing margin guests (seahorse, Dumbo octopus, comb jelly, chambered nautilus) plus `userSpaceOnUse` horizontal edge-fade `<mask>`s and responsive `@media` rules in `chat-column.svg`, and centered mobile hero jellyfish on `home.svg` at `x=800`.
7. **2026-12-21 (`v1.4.0`):** Rebuilt all 14 sprites in true **dark-glass X-ray neon** style matching `#07111a`, replaced rigid non-articulated swimmers (manta ray, sea turtle) with 4 peduncle-split deep-sea fish species (`lanternfish`, `pelagic`, `veil-fin`, `dartfish`) plus a collar-and-midline-split firefly squid with pulsing mantle and asynchronously waving upper/lower tentacles, split Dumbo octopus into `body` + flapping `ear_l`/`ear_r`, moved nudibranch onto a kelp frond, anchored `home.svg` kelp down into the bottom fade mask (`y ≈ 860–900`), added tall kelp canopies (`y=1000..200`) with foreground occlusion in `chat-column.svg`, and upgraded permanent jellyfish to triple-axis coprime wandering (`>20 h` non-repeating) with dual-period kelp sway.
8. **2026-12-21 (`v1.5.0`):** Generated 2 dedicated ultra-tall slender `9:16` dark-glass neon kelp sprites (`flora_chat_kelp_left`, `flora_chat_kelp_right`) replacing vertically stacked kelps; placed them along with the 2 miniature 3-strand side jellyfish and 4 kelp-dwelling guests in the wide open desktop flanks of `chat.svg` (hidden cleanly via `@media (max-width: 960px)` on split panes and mobile so zero fronds touch the `720 px` prose/code block) and converted `chat-column.svg` into a seamless 19-stop zero-derivative smoothstep reading cushion; upgraded `home.svg` kelps to supersampled `760 px` / `740 px` RGB-sharpened WebP scaled down (`0.86` / `0.78`) with zero upscaling; split every jellyfish's tentacles into 3 overlapping phase-lagged strand layers (`arms_l`, `arms_c`, `arms_r`) for livelier organic billowing; widened fish peduncle overlaps (`16 px`) for stronger species-specific tail wagging (`±10.5°` to `±17°`) with body counter-yaw; and restored the signature burst → brake → brief hover-pause → burst swimming choreography across both `home.svg` and `chat.svg`.
9. **2026-12-21 (`v1.6.0`):** Restored luminous plankton across `home.svg` and `chat.svg` using 2 new dark-glass X-ray neon **Nano Banana 3** sprites (`plankton_radiolarian`, `plankton_copepod`) plus lightweight radial-gradient glowing motes; scaled `chat.svg` kelps 20% smaller (`0.76`) and dimmed them (`0.68`) with breathing cyan/violet bioluminescent base mist; added soft dark radial `#creature-halo` backdrops behind flank jellyfish and guests for crisp figure-ground contrast; gave flank jellyfish coprime dual-Y quasi-random roaming (`>200 h` non-repeating) along the full kelp height; expanded kelp guests to appear on both sides at varied coprime heights with balanced cadence; and varied fish deceleration profiles to mix sudden sharp brakes with slow lazy coasting glides.
10. **2026-12-21 (`v1.6.1`):** Restored the original dark ocean background (`#051422` → `#07111a`) for long-session eye comfort, replaced `chat.svg` kelp base mist with a raised kelp placement (`y=262`) and deeper `#kelp-bottom-fade` root mask (`y=815..948`), and added physically grounded perspective-diverging underwater light shafts (penumbra + hero core + thin slivers from shared off-screen surface vanishing points with perpendicular Gaussian gradients and Beer–Lambert exponential depth masks, zero blur filter).
