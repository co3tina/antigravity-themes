# AI Agent Technical Guide (`antigravity-themes`)

This guide supplements [AGENTS.md](../AGENTS.md) with the complete Google Antigravity theme schema, surface rendering constraints, concrete theme-improvement recipes, ready-to-use prompts, and a living-documentation checklist.

---

## 1. Language & Communication Rule

- **In chat:** Always reply to the user **in the language they are writing in** (Polish, English, etc.) unless they explicitly ask for another language.
- **In the repository:** Write every file, comment, JSON description, SVG comment, commit message, PR body, and doc page in **English**.

---

## 2. Antigravity Theme Plugin Reference

Each theme in this repository is a standalone plugin under `themes/<slug>/`:

```text
themes/<slug>/
├── plugin.json             # Manifest (official top-level fields only)
├── themes/<id>.json        # Theme JSONC (<= 64 KiB, up to 32 per plugin)
└── assets/<file>.svg       # Optional wallpapers (<= 512 KiB SVG; <= 4 MiB raster)
```

### Allowed `plugin.json` Top-Level Fields

Do **not** add custom top-level fields — Antigravity silently discards them and `scripts/validate.py` rejects them:

| Field | Required | Notes |
| :--- | :---: | :--- |
| `name` | Yes | Lowercase kebab-case global unique ID. Must match `<slug>` in this repo. |
| `description` | Yes | 1–2 concise sentences describing the theme. |
| `displayName` | Recommended | Human-readable title shown in UI headers and cards. |
| `version` | Recommended | Semantic version (`MAJOR.MINOR.PATCH`). |
| `author` | Recommended | String or `{ "name": "...", "url": "https://..." }`. |
| `homepage` | Optional | `https://` documentation page URL. |
| `repository` | Optional | `https://` URL or `{ "type": "git", "url": "https://..." }`. |
| `logo` | Optional | Relative path to `.png`, `.svg`, `.jpg`, `.jpeg`, or `.webp` inside the plugin. |
| `suggestedPrompts` | Optional | Up to 3 starter prompts. |
| `disabled` | Optional | Boolean. Ships plugin disabled if `true`. |

### Theme Schema (`themes/<id>.json`, JSONC)

> **Declarative-only limitation:** Antigravity theme plugins only support color `seeds`, Prism `syntax` overrides, and `wallpapers`. They cannot inject custom UI CSS (such as link `:hover` glows, transitions, text shadows, or custom text animations) into the Antigravity app UI.

```jsonc
{
  "id": "my-theme",
  "label": "My Theme",
  "mode": "dark", // "dark" (default) or "light"
  "seeds": {
    // Core seeds (opaque #rgb or #rrggbb ONLY)
    "background": "#07111a",
    "foreground": "#dbeaf2",
    "primary": "#38d9d9",
    "primaryForeground": "#05141a",
    "codeForeground": "#7ae7e5",

    // Extra seeds (#rgb, #rrggbb, or #rrggbbaa)
    "sidebar": "#050c13",
    "sidebarStrong": "#040a10",
    "card": "#0d1b28",
    "cardStrong": "#112334",
    "homeGlow": "#38d9d922",
    "border": "#38d9d924",
    "borderStrong": "#5eead444",
    "cardBorder": "#38d9d92e",
    "cardBorderStrong": "#5eead452",
    "link": "#5eead4",
    "success": "#5ee8a7",
    "warning": "#f2c66d",
    "error": "#f7768e"
  },
  "syntax": {
    // All 18 supported Prism tokens:
    "comment": "#6c8ea4",
    "punctuation": "#7aa2bc",
    "property": "#93c5fd",
    "deleted": "#f7768e",
    "inserted": "#5ee8a7",
    "tag": "#f7768e",
    "constant": "#e879f9",
    "number": "#f2c66d",
    "string": "#5ee8a7",
    "attrName": "#a5f3fc",
    "builtin": "#67e8f9",
    "operator": "#7dd3fc",
    "variable": "#dbeaf2",
    "attrValue": "#5ee8a7",
    "keyword": "#c084fc",
    "function": "#38d9d9",
    "className": "#67e8f9",
    "regex": "#f2c66d"
  },
  "wallpapers": {
    "home": { "src": "assets/home.svg", "rendering": "auto", "opacity": 0.95 },
    "chat": { "src": "assets/chat.svg", "rendering": "auto", "opacity": 0.55 },
    "chatColumn": { "src": "assets/chat-column.svg", "rendering": "auto", "opacity": 0.72 }
  }
}
```

### Reserved Built-In Preset Labels

Plugins declaring any of these labels for the matching mode are silently ignored by Antigravity (and rejected by `scripts/validate.py`):

- **Both modes:** `Default`, `Catppuccin`, `Everforest`, `Gruvbox Material`
- **Light mode:** `Default Light`, `Legacy Light`, `One Light`, `Solarized Light`
- **Dark mode:** `Default Dark`, `Legacy Dark`, `Dracula`, `Monokai`, `Nord`, `One Dark Pro`, `Solarized Dark`, `Tokyo Night`, `Vesper`

---

## 3. Wallpaper Rendering Quirks & Limits

- **Supported formats:**
  - `.svg` (`<= 512 KiB`): UTF-8 XML with root `<svg xmlns="http://www.w3.org/2000/svg">`, no DTD internal subset, no `<script>`, no external subresources. Inline CSS `@keyframes` and `@media (prefers-reduced-motion: reduce)` run natively inside `<img src="data:image/svg+xml,...">`.
  - `.webp` (including animated), `.png`, `.jpg`, `.jpeg` (`<= 4 MiB`).
  - **`.gif` is NOT supported** as an Antigravity wallpaper (use GIFs only inside `previews/<slug>/`).
- **`rendering`:** `"auto"` (default) or `"pixelated"`. **`opacity`:** number in `(0, 1]` (default `1`).
- **`wallpapers.home`:** `object-cover`, centered, with a built-in vertical fade mask into `background`:
  - `0–12%`: `100%` opacity
  - `35%`: `60%` opacity
  - `55%`: `25%` opacity
  - `72%`: `7%` opacity
  - `85–100%`: `0%` opacity
  - *Design tip:* Place key visual subjects in the upper 55% of the `viewBox`.
- **`wallpapers.chat`:** covers the full conversation pane (`object-cover`, centered). Aspect ratio swings widely from ultra-wide landscape to narrow portrait when sidebars/panels open, so keep focal objects subtle and away from hard edges. Assistant prose, thinking rows, and tool rows sit directly over the wallpaper with **no opaque bubble**; fenced code blocks use translucent `bg-muted` (~4% tint). Keep the center dark/calm (or bright/calm in light mode). **Floating `Toggle Overview Panel` quirk:** clicking `Toggle Overview Panel` opens a floating panel on the right (`~280px`) and shifts the reading column + `chatColumn` **left** while `wallpapers.chat` remains full-width centered (it cannot detect the floating toggle). Keep the mid-left zone of `chat.svg` calm/low-contrast and rely on `chatColumn`'s moving 19-stop smoothstep `reading-scrim` to protect shifted prose.
- **`wallpapers.chatColumn`:** layered above `chat`, anchored to the reading column (`3rem` wider than text on each side). SVGs render with `object-fill`, so use **nested `<svg>` anchors pinned to the left and right edges** to prevent horizontal stretching of decorative motifs.
- **Mobile & narrow-viewport safe-zone:** Because `home` and `chat` render with `object-cover` centered, portrait/mobile screens (`9:16`) crop far left and right edges (on a `1600×900` canvas, roughly only the central third `x ≈ 550–1050` remains visible). Keep at least one focal subject or ambient anchor inside this central safe-zone so mobile views still look intentional, and consider `@media` rules in `chatColumn` SVGs so outer margin motifs stay subtle or scale gracefully on very narrow panes.
- **SVG `transform` attribute vs. CSS `transform` animation:** Never place an SVG `transform="..."` attribute and a CSS `transform` animation on the same `<g>` element — CSS `transform` overrides the SVG attribute and snaps elements to `(0, 0)`. Instead, wrap a static positioning `<g transform="...">` around an inner animated `<g class="...">`.
- **Strong contrast mode:** adds a `55% background` veil over the chat wallpaper stack.

### Secure Image Mode & Interactivity Boundaries

Antigravity renders SVG wallpapers strictly via `<img src="data:image/svg+xml,...">` (Chromium **secure image mode**), isolating each asset as a non-interactive sub-document:

- **Blocked / non-functional (enforced by `scripts/validate.py`):**
  - JavaScript: `<script>` elements and inline `on*` event handlers (`onclick`, `onmousemove`, `onkeydown`, etc.).
  - Pointer & keyboard CSS pseudo-classes: `:hover`, `:active`, `:focus`, `:focus-within`, `:focus-visible` never receive input events inside `<img>`.
  - Interactive SMIL triggers: `begin`/`end` expressions referencing `click`, `mouseover`, `mouseout`, `mousedown`, `mouseup`, `mousemove`, `focusin`, `focusout`, or `accessKey(...)`.
  - `<foreignObject>` elements and external subresources (`http://`, `https://`, `//`, CSS `@import`, external fonts/images).
- **Supported for dynamic & reactive backgrounds:**
  - Autonomous CSS `@keyframes` and purely time-based SMIL (`<animate>`, `<animateTransform>`, `<animateMotion>`).
  - **Layout-reactive `@media` queries inside SVG `<style>` (CRITICAL Chromium quirk):** In Chromium, `@media (max-width: ...)` and `@media (orientation: portrait)` evaluate against the **rendered CSS `<img>` box** *ONLY* when the root `<svg>` has **no `viewBox`** (use `<svg width="100%" height="100%">` and wrap the scene in a nested `<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">`). If `viewBox` is placed on the root `<svg>`, Chromium freezes `@media` evaluation at the intrinsic `1600×900` landscape box and portrait phone rules **never fire**! Also avoid raw `<` or `&` characters inside CSS comments in `<style>` (both break strict XML parsing). Prefer `max-width: 640px` over `orientation: portrait` for phone-only chat layers so `800×900` desktop split panes remain serene.
  - `@media (prefers-reduced-motion: reduce)` — mandatory for all animated SVGs.
  - Animated `.webp` (`<= 4 MiB`) when complex raster/painterly motion is needed.

### Chromium GPU & Compositor Performance Rules

- **Animate compositor-friendly properties only:** Prefer `transform` (`translate`, `scale`, `rotate`), `opacity`, and subtle `stroke-dashoffset`. Avoid animating path geometry (`d`), layout attributes, or gradient stops.
- **Never animate `<feTurbulence>`:** Animating `baseFrequency` or `numOctaves` forces per-frame CPU noise regeneration in Chromium/Skia (`scripts/validate.py` warns on this).
- **Prefer layered volumetric gradients over heavy filters:** Build depth, atmospheric haze, glowing halos, and specular highlights with stacked multi-stop `linearGradient` / `radialGradient` shapes rather than per-element `<feGaussianBlur>`. When static glow/blur filters are used, keep `stdDeviation` modest, tighten filter bounds (`x`, `y`, `width`, `height`), and apply the filter to an outer layer `<g>` rather than dozens of animated child nodes.
- **Use prime-number loop periods + negative delays:** Staggering durations (`13 s`, `17 s`, `23 s`, `29 s`, `37 s`, `43 s`, `53 s`) with negative `animation-delay` offsets keeps multi-object scenes organic, non-repetitive, and immediately alive on first paint.

### Mobile & Antigravity Remote Design Spec

When users connect from a phone via **Antigravity Remote** (typically `390×844` / `9:19.5` portrait OLED screens), `wallpapers.home` and `wallpapers.chat` scale with `object-fit: cover` centered. That severely crops the left and right edges of a `16:9` canvas:

| Target Viewport | Aspect Ratio | Visible Horizontal Band on `1600×900` | Safe Unclipped Hero Box |
| :--- | :---: | :---: | :---: |
| Desktop (`1600×900`) | `16:9` | `x: 0–1600` (`100%`) | `x: 80–1520`, `y: 36–460` |
| **Tiled / Near-Square (`~1150×1020`)** | **`~1.13`** | **`x: 290–1310` (`64%`; on `1600×1000`: `x: 235–1365`)** | **Use `@media (max-aspect-ratio: 6/5)` — width `> 960px` so `max-width` alone misses it!** |
| Split pane (`760×900`) | `~0.84` | `x: 420–1180` (`47%`) | `x: 470–1130`, `y: 44–420` |
| **Antigravity Remote (`390×844`)** | **`~0.46` (`9:19.5`)** | **`x: 592–1008` (`26%`)** | **`x: 630–970`, `y: 48–340`** |

- **Hero placement on `home`:** Center one complete, unclipped focal subject inside **`x: 630–970, y: 48–340`** (roughly `39%–61%` width, `5%–38%` height) so phones display an intentional centerpiece above the greeting pill while desktop monitors enjoy flanking depth/scenery.
- **Thumb-zone & greeting clearance:** Keep the lower half (`y > 48%`) calm and matched to `background` so the mobile greeting pill, composer bar, and approval cards remain clean and legible.
- **OLED chat readability:** Keep mobile chat backdrops dark/calm across nearly the full width (`x: 6–94%`) because prose, code blocks, and `Approve`/`Reject` cards span almost edge-to-edge.
- **Portrait SVG adaptation:** In animated SVG wallpapers, use `@media (max-width: 640px), (orientation: portrait)` (or `(max-width: 760px)` for `chatColumn`) to hide peripheral decorations that would otherwise get sliced or crowd narrow phone margins.
- **Asset weight for cellular networks:** Aim for `<= 700 KiB` on `home.webp` and `<= 350 KiB` on `chat.webp` (hard limit `4 MiB`).

### SVG vs. Raster `.webp` Decision Matrix

| Visual Goal | Best Format | Why |
| :--- | :--- | :--- |
| Photorealistic nature, underwater lighting, bokeh, painterly art | `.webp` (via `image-generator` / photography) | True optical depth, translucency, and surface detail without crude clip-art polygons |
| Stylized neon outlines, geometric/architectural motifs, calm vector ambience | Animated `.svg` (`<= 512 KiB`) | Infinite sharpness, tiny payload, native CSS `@keyframes` & `@media` breakpoints |
| Photorealistic base + gentle ambient motion | Hybrid (`.webp` for `home`/`chat` + lightweight animated `.svg` for `chatColumn`) | Cinematic realism paired with subtle GPU-friendly edge motion & zero mobile clutter |
| **Living photorealistic animated scene (recommended for flagship themes)** | **Hybrid Animated SVG** (`.svg` embedding Nano Banana `.webp` sprites via `data:image/webp;base64,...` + `<use>`) | True Nano Banana 3 / latest photographic detail **plus** 60 FPS CSS `@keyframes`, foreground occlusion behind rocks/coral, and `@media` breakpoints inside Chromium secure image mode |

### Nano Banana 3 / Latest: Hybrid Animated SVG & Sprite Pipeline

Antigravity renders SVGs in Chromium *secure image mode* (`<img src="data:image/svg+xml,...">`), which **natively supports embedded `data:image/webp;base64,...` sprites inside `<defs>` + `<use>`**. This lets themes combine photorealistic **Nano Banana 3 / latest** (`image-generator`) art with smooth, compositor-accelerated CSS animations — without any JavaScript or external URLs.

1. **Prompting rules for isolated Nano Banana sprites:**
   - Generate the **empty atmospheric backdrop** separately (`NO fish, NO jellyfish, NO foreground rocks`) so every moving subject can animate independently.
   - Generate each **moving sprite & foreground occluder** on a **strictly uniform pure solid black (`#000000`) background** (for dark themes; pure white `#ffffff` for light themes) with generous margins around the entire silhouette and *zero* bokeh, haze, bubbles, text, or watermarks.
   - Lock consistent lighting direction (e.g., *soft top-down cyan-aqua rim light matching `#05111d` deep ocean*), side profiles facing right for swimmers (flip left-facing instances via nested `<g transform="scale(-1, 1)">`), and upright centered posture for jellyfish/plants.
   - Always inspect every generated image via `read_file` before extraction; reject and regenerate any cropped or noisy output.

2. **Clean alpha extraction (local Python + Pillow, staged in `.tmp/sprites/`):**
   - **Translucent bioluminescent sprites (jellyfish, glows, nebulae):** Use smooth **luminance-to-alpha** extraction (`lum = max(R, G, B)`; map `<= 12` → `alpha=0`, ramp `12..62` → `0..255`, lift RGB gently by `1 / max(a, 0.28)` clamped to `255` to preserve luminous filaments without dark halos).
   - **Opaque subjects (fish, reef rocks, branches):** Use **4-corner BFS flood-fill** on near-black background pixels so dark interior details (eyes, rock crevices) remain 100% opaque, then feather the alpha edge with `GaussianBlur(1.2)` for crisp anti-aliasing. For **overlapping foliage (kelp, ferns)** on pure `#000000` where overlapping blades trap enclosed background pockets (and there are no black eyes to protect), use a **global near-black gap ramp** instead of border-only BFS so enclosed pockets become transparent while true leaf interiors stay solid `alpha=255`. When starting from a **native transparent PNG** (e.g., via `toolbox-ai-image -b transparent`), zero RGB where `alpha == 0` before premultiplied-alpha resizing, and suppress bright neutral-grey matte RGB on semi-transparent dark rock border pixels (`alpha < 235`) before solidifying interior alpha to `255` — otherwise a faint 1-px dotted fringe appears around dark rock silhouettes.
   - **Desktop `chat.svg` sidebar offset:** Account for the left sidebar (`~220 px`) when framing `chat.svg` wing flora/jellyfish (`object-cover` centered inside the conversation pane) — keep focal wing motifs inward around `x ≈ 150–1260` on `1600×900` so they frame the reading column symmetrically rather than hiding off-screen.
   - Crop tightly to the non-transparent bounding box (+4 px padding) and inspect a composite preview sheet over the theme `background` before embedding.

3. **Base64 byte budgeting (`<= 512 KiB` SVG hard limit):**
   - Base64 adds `+33%` overhead, so keep the sum of all raw `.webp` files embedded inside one SVG **`<= 360 KiB`** (aim for `<= 470 KiB` total SVG size).
   - Define each unique sprite **once** inside `<defs><image id="spr-..." href="data:image/webp;base64,..."/></defs>` and instantiate multiple school members/plants via `<use href="#spr-..."/>` at zero extra byte cost!

4. **Foreground occlusion layer stack (no awkward pops or edge cuts):**
   - Order layers deliberately back-to-front:
     1. Empty atmospheric backdrop (`backdrop.webp`).
     2. Distant dimmed fauna (small scale, lower opacity).
     3. Root-anchored swaying plants/foliage (`transform-origin` at the root base).
     4. Hero centerpiece & midground swimming fauna (trajectories start and end **behind** the foreground occluders!).
     5. **Foreground occluders** (sculpted rocks, coral outcrops, foliage edges placed **above** the swim tracks so fauna emerge from and hide smoothly behind scenery). **NEVER lower `<g opacity="...">` below `1` on foreground rock/stone occluders** — fish will visibly ghost through semi-transparent stone! Darken RGB values directly in Pillow and solidify interior alpha to `255` instead.
     6. Ambient bokeh, 3-depth marine snow particles, and rising micro-bubbles.
   - **Never** combine an SVG `transform="..."` attribute and a CSS `transform` animation on the same `<g>` — always nest a static `<g transform="...">` wrapper (e.g., for position or `scale(-1, 1)` mirroring) inside/around the animated `<g class="...">`.

5. **Articulated Hybrid Sprites (natural jellyfish & fish motion):**
   - **Never scale a whole jellyfish sprite uniformly** or glide a rigid fish cutout along a straight `linear` track — both read immediately as robotic paper cutouts.
   - **Jellyfish:** Split the upper scalloped bell dome from its ruffled central oral arms using smooth arched alpha feathering in Pillow. Place independent, translucent curved SVG outer tentacles slightly tucked *under* the scalloped bell rim (so they never detach at peak contraction) in staggered phase-lagged `<g>` groups (`+0.3–1.1 s` behind the bell). Drive the bell with an asymmetric **4.2–5.4 s** jet-propulsion cycle (fast contraction `scale(0.87, 1.11)` → upward surge `translateY(-16..-24px)` → slow passive expansion).
   - **Fish:** Split each profile sprite cleanly at the narrow caudal peduncle with a `10–14 px` feathered overlap so no seam opens while flexing. Animate the caudal tail fin around the exact peduncle joint (`1.2–1.9 s` `scaleX` + subtle `skewY`/`rotate`) paired with an opposite-phase body counter-sway (`rotate(±1.6deg)`). Route fish along multi-keyframe **curved surge-and-glide trajectories** with gentle pitch (`rotate(-3.5deg)` climbing, `rotate(+3deg)` diving), starting and ending behind foreground occluders.

6. **Mandatory `chatColumn` horizontal edge-fade `<mask>` & feathered reading scrim:**
   - Open side panels (Artifacts, Uploaded Files) sit directly flush against `chatColumn`'s outer boundary. Any bokeh orb, glow, or plant touching `x=0` or `x=width` gets sliced cleanly in half.
   - Wrap left and right nested `<svg>` contents in horizontal linear-gradient `<mask>` elements fading smoothly from `0` at the outer edge (`0–2%`) to `1` across the active margin (`6–11%`) and back to `0` before entering the reading prose (`14%+`):
     ```xml
     <linearGradient id="fade-left" x1="0" y1="0" x2="1" y2="0">
       <stop offset="0%" stop-color="#000"/>
       <stop offset="5.5%" stop-color="#fff"/>
       <stop offset="11%" stop-color="#fff"/>
       <stop offset="15%" stop-color="#000"/>
     </linearGradient>
     <mask id="mask-left"><rect width="1400" height="1000" fill="url(#fade-left)"/></mask>
     ```
   - **Seamless reading-column fade (NO hard vertical seams!):** When an animated `chat` wallpaper sits behind unbubbled assistant prose, the transition between the reading-column cushion (`chatColumn`) and the side `chat` wallpaper **MUST** be a wide, silky horizontal gradient reaching `stop-opacity="0"` across a dead-flat **`0%..2%` and `98%..100%` outer buffer** (19-stop zero-derivative smoothstep curve, peaking around `0.84–0.88` across `34%–66%`):
     ```xml
     <linearGradient id="reading-scrim" x1="0" y1="0" x2="1" y2="0">
       <stop offset="0%" stop-color="#050e17" stop-opacity="0"/>
       <stop offset="2%" stop-color="#050e17" stop-opacity="0"/>
       <stop offset="5%" stop-color="#050e17" stop-opacity="0.015"/>
       <stop offset="9%" stop-color="#050e17" stop-opacity="0.06"/>
       <stop offset="14%" stop-color="#050e17" stop-opacity="0.16"/>
       <stop offset="19%" stop-color="#050e17" stop-opacity="0.34"/>
       <stop offset="24%" stop-color="#050e17" stop-opacity="0.56"/>
       <stop offset="29%" stop-color="#050e17" stop-opacity="0.74"/>
       <stop offset="34%" stop-color="#050e17" stop-opacity="0.84"/>
       <stop offset="50%" stop-color="#050e17" stop-opacity="0.88"/>
       <stop offset="66%" stop-color="#050e17" stop-opacity="0.84"/>
       <stop offset="71%" stop-color="#050e17" stop-opacity="0.74"/>
       <stop offset="76%" stop-color="#050e17" stop-opacity="0.56"/>
       <stop offset="81%" stop-color="#050e17" stop-opacity="0.34"/>
       <stop offset="86%" stop-color="#050e17" stop-opacity="0.16"/>
       <stop offset="91%" stop-color="#050e17" stop-opacity="0.06"/>
       <stop offset="95%" stop-color="#050e17" stop-opacity="0.015"/>
       <stop offset="98%" stop-color="#050e17" stop-opacity="0"/>
       <stop offset="100%" stop-color="#050e17" stop-opacity="0"/>
     </linearGradient>
     ```
     **NEVER** layer an unmasked full-width vertical vignette `<rect>` (`x=0..100%`) inside `chat-column.svg` — because its top/bottom opacity stays non-zero right up to `x=0%` and `x=100%`, it creates a sharp vertical cutoff line against `chat.svg`. Soften `.reading-veil` strictly at `@media (max-width: 640px)` (not `orientation: portrait`) so `800×900` desktop split panes stay crisp while mobile screens keep their atmospheric glow. Anchor any corner seafloor rocks cleanly to the bottom edge (`y + height >= 900`) so they never appear to float mid-screen.

### AI Visual & Animation Testing Workflow (`scripts/visual-test.py`)

Never ship wallpaper changes blind. Run the local Chromium visual harness (uses system Chromium + Pillow + `ffmpeg` — zero extra npm/Playwright installs):

```bash
python3 scripts/visual-test.py <slug>                                # standard 6-view audit (default)
python3 scripts/visual-test.py <slug> --profile prototype --proto    # fast 2-view desktop audit on .tmp/proto/<slug>/
python3 scripts/visual-test.py <slug> --profile responsive           # full 12-view fluid matrix (incl. Overview Panel, Ultrawide, Laptop, Tablet)
python3 scripts/visual-test.py <slug> --animate                      # deterministic CSS scrubbing -> MP4 + 4x2 filmstrip PNG
python3 scripts/visual-test.py <slug> --animate --anim-surface both  # records home + chat MP4 & filmstrips
```

> **Workspace skills:** Use [`.agents/skills/theme-prototype/SKILL.md`](../.agents/skills/theme-prototype/SKILL.md) for fast desktop visual exploration (with isolated `.tmp/proto/<slug>/` sandboxes and `@media` preservation snapshots) and [`.agents/skills/theme-responsive/SKILL.md`](../.agents/skills/theme-responsive/SKILL.md) for upgrading any theme across all 12 responsive views and `Toggle Overview Panel`.

`--animate` deterministically pauses and shifts CSS `animation-delay` inside the SVG `<style>` block (working around headless Chromium's `--virtual-time-budget` not reliably advancing animations inside `<img src="data:image/svg+xml,...">`), captures frames in parallel, encodes `animation-home.mp4` via `ffmpeg`, builds `animation-home-filmstrip.png` (`4×2` timestamped grid), and logs `meanFrameDiff` / `maxFrameDiff` motion metrics (warning if `maxFrameDiff < 0.05`).

Outputs are saved strictly to gitignored `.tmp/visual-audit/<slug>/` (or `<slug>-proto/` with `--proto`):

| Profile | Views & Probes | Purpose |
| :--- | :--- | :--- |
| `prototype` | `01-desktop-home` (`1600×900`), `02-desktop-chat` (`1440×900`), `2×1` `contact-sheet.png` + Desktop contrast probe | Rapid ~2–3 s desktop aesthetic iteration without mobile/tablet/doc overhead |
| `standard` *(default)* | 6 views (`01-desktop-home`, `02-desktop-chat`, `03-desktop-chat-split`, `04-desktop-chat-strong`, `05-mobile-home`, `06-mobile-chat`), `3×2` `contact-sheet.png` + Desktop & Mobile probes | Fast everyday verification across desktop, split pane, Strong Contrast, and Mobile Remote |
| `responsive` | 12 views: Ultrawide Home/Chat (`2560×1080`), Desktop Home/Chat (`1600×900` / `1440×900`), **Overview Panel Open (`1440×900`, shifted-left column)**, Compact Laptop (`1280×800`), Split + Side Panel (`1120×900`), Tablet Home/Chat (`768×1024`), Strong Contrast (`1440×900`), Mobile Remote Home/Chat (`390×844`), `4×3` `contact-sheet.png` + 4 reading-zone probes (Desktop, **Overview**, Tablet, Mobile) | Complete fluid responsiveness audit from Ultrawide to Antigravity Remote phones |
| `--animate` | `animation-home.mp4` (`960×540`) + `animation-home-filmstrip.png` (`4×2` grid) (plus `chat` when `--anim-surface both`) | Real-time motion & articulation review via `read_file` |

The script also probes UI-free chat backdrops to measure **worst-case reading-zone contrast** (`p95` luminance in dark mode / `p05` in light mode) and **visual noise (`std_lum`)**, warning if prose legibility drops below `4.5:1` or the center is too busy.

**AI Visual Self-Critique Checklist (before finishing):**
- [ ] No harsh polygon edges, awkward shapes, or mismatched art styles on `01-desktop-home.png`.
- [ ] Hero subject sits cleanly above the greeting pill with zero awkward overlap.
- [ ] `05-mobile-home.png` frames a complete, unclipped centerpiece (no half-cut animals/objects on edges).
- [ ] `02-desktop-chat.png` and `06-mobile-chat.png` keep unbubbled prose calm and effortless to read (`worstContrast >= 4.5:1`, low `noiseStd`), and any corner rocks/scenery sit anchored to the bottom edge.
- [ ] `03-desktop-chat-split.png` shows zero horizontal stretching of `chatColumn` and clean `@media` behavior.
- [ ] For animated SVGs: `animation-home.mp4` and `animation-home-filmstrip.png` confirm organic motion (no rigid whole-sprite scaling, no straight-line linear gliding, no detached tentacles or fish tail seams).

---

## 4. Recipes for Improving Existing Themes

1. **Contrast, Eye-Strain & Link Hover Tuning:**
   - Run `python3 scripts/validate.py` first to measure exact ratios.
   - Aim for `>= 10:1` on primary body copy when possible (never below `4.5:1`), `>= 4.5:1` for `syntax.comment` on `card` even though AA accent minimum is `3.0:1`, and soften saturated neons slightly so long sessions remain comfortable.
   - Because Antigravity theme plugins cannot inject custom `:hover` CSS for text or `https://` links, keep `seeds.link` crisp and distinctly separated in hue/luminance from both `foreground` and `codeForeground` (`>= 10:1` on `background` and `card` for dark themes) so Antigravity's built-in underline and hover state feel intentional and legible.
2. **Syntax Hierarchy Polish:**
   - Give distinct visual roles to `keyword`, `function`, `string`, `number`, `comment`, and `error`/`deleted`.
   - Avoid using the exact same hue for `comment`, `punctuation`, and `variable`.
3. **SVG Wallpaper Performance & Polish:**
   - Prefer GPU-friendly CSS animations (`transform`, `opacity`) over animating blur radii or large SVG filters continuously.
   - Use slow, non-distracting loops (`18–45 s` for ambient themes) with staggered `animation-delay`.
   - Always include:
     ```css
     @media (prefers-reduced-motion: reduce) {
       *, *::before, *::after {
         animation: none !important;
       }
     }
     ```
   - Keep SVGs crisp and compact (well under `512 KiB`).
   - **Raster flora sharpness & tall desktop chat flanks:** Never upscale embedded WebP kelp/flora sprites in SVG — encode slightly above the rendered pixel height with subtle RGB-only sharpening (leaving alpha halos untouched) and scale down (`<= 0.90`). For tall continuous `9:16` flanking flora in Chat, place them in the wide open outer flanks of `chat.svg` (outside `x=400..1200`, guarded by `@media (max-width: 960px)` so split panes and mobile stay clean) rather than squeezing them into the narrow `48px` margins of `chat-column.svg` — leaving `chat-column.svg` as a clean smoothstep reading cushion — and tune WebP `alpha_quality` (`~65–72`) to keep detailed transparent silhouettes well under `512 KiB`.
   - **Figure-ground separation over raster flora:** When luminous creatures swim in front of detailed raster plants, dim the background flora (`opacity ~0.65–0.70`) and attach a soft dark radial backdrop halo (`#050e17` `0.68 -> 0`) inside each creature's moving group so silhouettes remain crisp at every position.
4. **Adding a Paired Light + Dark Variant:**
   - Add a second JSON file inside `themes/<slug>/themes/<id>-light.json` sharing the same `label` with `"mode": "light"`.
   - Antigravity scopes preset labels by `mode`, so both variants appear cleanly under one name.
   - Re-run `python3 scripts/generate-previews.py` — it automatically stacks both mode panels in `previews/<slug>/palette.svg`!
5. **Versioning:**
   - Bump `version` in `themes/<slug>/plugin.json`: `patch` (minor tweaks/fixes), `minor` (new variant/wallpaper/polish), `major` (breaking redesign).

---

## 5. Ready-to-Copy User Prompts for AI Agents

Users can paste these prompts to have an AI agent improve themes or documentation:

### Improve an existing theme
> "Audit and improve `themes/abyssal-neon/` following `AGENTS.md` and `docs/ai-agent-guide.md`: check WCAG AA contrast on all surfaces, refine syntax token separation, verify SVG animation smoothness and `prefers-reduced-motion`, bump the patch/minor version, regenerate `previews/abyssal-neon/palette.svg`, update `docs/themes/abyssal-neon.md`, and run `python3 scripts/validate.py`."

### Create a new theme
> "Create a new Antigravity theme plugin in `themes/<slug>/` matching all standards in `AGENTS.md` and `docs/ai-agent-guide.md`. Ask me about mode (dark/light/both), palette vibe, and wallpaper preferences first, then build the plugin, generate `previews/<slug>/palette.svg`, add `docs/themes/<slug>.md`, update `README.md`, and pass all checks."

### Add a companion Light mode
> "Add a paired Light mode variant to `themes/<slug>/` sharing the same preset `label`, maintaining the theme's visual identity and WCAG AA contrast. Regenerate `previews/<slug>/palette.svg`, update `docs/themes/<slug>.md` and `README.md`, bump the minor version, and validate."

### Optimize screenshots/recordings from `.tmp/` into Visual Previews
> "Inspect the raw captures in `.tmp/` for `<slug>` following `AGENTS.md` and `docs/preview-capture-guide.md`. Check them for any sensitive information first, then optimize and save them to `previews/<slug>/` (`home.png`, `chat-empty.png`, `chat.png`, `preview.gif` or `preview.webp`), wire them into `docs/themes/<slug>.md` (and `README.md` if appropriate), and run `python3 scripts/validate.py`."

### Audit & improve docs and AI instructions
> "Review `README.md`, `AGENTS.md`, `docs/`, and `scripts/validate.py` for outdated statements, gaps, or unclear instructions. Tighten and improve them in English while keeping them concise and consistent, then run all validation checks."

---

## 6. Self-Improvement & Living Docs Checklist

Before concluding any task, verify:
- [ ] Were any user-facing behaviors, flags, paths, or theme specs changed? Update `README.md`, `docs/installation-linux.md`, `docs/preview-capture-guide.md`, or `docs/themes/<slug>.md`.
- [ ] Did you discover an Antigravity limitation, validation edge case, or repeated friction point? Document it concisely in `AGENTS.md` / `docs/ai-agent-guide.md` and consider encoding it as a check in `scripts/validate.py`.
- [ ] Is all repository content in English (while replying to the user in their language)?
- [ ] If working on a `local/*` branch (e.g., `local/wip`), did you keep it strictly local and never push it to any remote?
- [ ] Were raw files in `.tmp/` kept out of Git (never force-added)?
- [ ] Do all checks pass (`validate.py`, `generate-previews.py --check`, `bash -n scripts/install.sh`)?
