# Fluid Responsive & Overview Panel Architecture Reference

Technical blueprint for making Antigravity SVG wallpapers (`home.svg`, `chat.svg`, `chat-column.svg`) adapt smoothly from `2560×1080` Ultrawide monitors down to `390×844` Antigravity Remote phones — including floating `Toggle Overview Panel` behavior.

---

## 1. Multi-Viewport Coordinate Map (`1600×900` Canvas, `xMidYMid slice`)

Because `home` and `chat` render with `object-fit: cover; object-position: center`, changing the viewport aspect ratio crops either horizontally (narrow screens) or vertically (ultrawide screens):

| Viewport Tier | Example Size | Aspect Ratio | Visible Band on `1600×900` | Safe Unclipped Focal Box |
| :--- | :---: | :---: | :---: | :---: |
| **Ultrawide** | `2560×1080` | `2.37` (`21:9`) | Full width `x: 0–1600`; vertical cropped to `y: 112–788` | `x: 80–1520, y: 140–520` |
| **Desktop 16:9** | `1600×900` | `1.78` (`16:9`) | Full canvas `x: 0–1600, y: 0–900` | `x: 80–1520, y: 36–460` |
| **Desktop Chat Pane** | `1204×900` (`1440` minus sidebar) | `1.34` | `x: 198–1402` (`75%`) | Outer wings: `x: 220–420` & `1180–1380` |
| **Compact Laptop Chat** | `1044×800` (`1280` minus sidebar) | `1.31` | `x: 214–1386` (`73%`) | Outer wings narrow (~`150px` each side) |
| **Tiled / Near-Square Chat** | `1150×1020` (tiled beside IDE, no sidebar) | `1.13` | `x: 292–1308` (`64%`; on `1600×1000`: `x: 235–1365`) | **Width `> 960px`!** Use `@media (max-aspect-ratio: 6/5)` to hide `.wide-only` and show unclipped `.compact-only` corner accents inside `x: 340–1260` |
| **Docked Split Pane** | `800×900` (`1120` minus `320px` panel) | `0.89` | `x: 400–1200` (`50%`) | Prose fills ~`90%` width — hide `.wide-only` |
| **Tablet Portrait** | `768×1024` | `0.75` | `x: 462–1138` (`42%`) | `x: 500–1100, y: 48–380` |
| **Antigravity Remote** | `390×844` | `0.46` (`9:19.5`) | `x: 592–1008` (`26%`) | **`x: 630–970, y: 48–340`** |

> **Ultrawide vertical crop reminder:** On `2560×1080`, the top `~112 px` and bottom `~112 px` of a `1600×900` `slice` canvas are cropped. Keep `home` focal subjects below `y ≈ 125` (or use `@media (min-aspect-ratio: 2/1)` to nudge the hero slightly downward) so heads/peaks are not clipped on ultrawide monitors.

---

## 2. `Toggle Overview Panel` Layout Physics

```text
Standard Desktop Chat (1440px, 236px sidebar -> 1204px <main>):
+---------+--------------------------------------------------+
| Sidebar |  [left wing]  [=== chatColumn + prose ===] [right] |
+---------+--------------------------------------------------+

Toggle Overview Panel Open (floating ~276px panel on right):
+---------+--------------------------------------------------+
| Sidebar | [=== chatColumn + prose ===]     +-------------+ |
|         |  (shifted LEFT over left wing!)  |  Overview   | |
|         |  chat.svg STILL full-width       |  Panel      | |
|         |  centered across entire <main>   +-------------+ |
+---------+--------------------------------------------------+
```

### Design Rules for Zero-Collision Overview Panel
1. **Treat `chat.svg` left-mid (`x: 180–650, y: 140–720`) as a secondary reading landing zone:**
   - Avoid high-luminance focal creatures, bright white glows, or busy high-contrast patterns in that rectangle.
   - Anchor richer left scenery closer to the bottom edge (`y >= 680`) or soften left-wing luminance/opacity (`0.55–0.72`).
2. **Let `chat-column.svg` do the dynamic protection:**
   - Because Antigravity shifts `chatColumn` **1:1 with the reading column**, a wide 19-stop smoothstep `reading-scrim` glides right along with the text over the left wing and guarantees `>= 4.5:1` contrast (target `>= 11:1`) with `noiseStd <= 0.015`.
   - Any delicate framing motifs inside `chatColumn`'s `3rem` outer margins (protected by `edge-mask-l` / `edge-mask-r`) also travel smoothly left with the text!

---

## 3. Graduated `@media` Breakpoint Ladder (Chromium-Safe)

Place inside `<style>` of a **viewport-less root `<svg width="100%" height="100%">`**:

```css
/* Base: Desktop (1200px - 1999px) */
.mobile-only  { display: none; }
.compact-only { display: none; }
.wing-outer   { opacity: 1; }
.wide-only    { opacity: 1; }

/* Ultrawide monitors (21:9): gently recenter tall hero scenes if needed */
@media (min-aspect-ratio: 2/1) {
  .ultrawide-shift { transform: translateY(28px); }
}

/* Compact laptops (e.g. 1280x800 chat pane ~1044px): soften outer flanks */
@media (max-width: 1120px) {
  .wing-outer { opacity: 0.68; }
}

/* Zero-gap 3-tier cascade (Wide > 1.20 -> Compact 0.92..1.20 -> Portrait/Mobile <= 0.92 or <= 640px) */
/* Tier 2: Tiled / near-square desktop windows (e.g. 1150x1020 beside an IDE, width > 960px!):
   object-fit: cover crops ~15% off each edge at aspect <= 1.20 and slices wide flank motifs.
   Switch cleanly to unclipped compact corner framing! */
@media (max-aspect-ratio: 6/5) {
  .wide-only    { display: none; }
  .compact-only { display: inline; }
}

/* Tier 3: Narrow tiled windows, docked split panes (800x900), tablets (768x1024), and phones (<= 640px):
   Hand off directly to serene portrait/mobile corner framing so there is ZERO empty dead zone between breakpoints. */
@media (max-aspect-ratio: 92/100), (max-width: 640px) {
  .wide-only    { display: none; }
  .compact-only { display: none; }
  .mobile-only  { display: inline; }
}

/* Tablet / narrow column (768x1024): hide chatColumn margin bokeh */
@media (max-width: 760px) {
  .col-ambient { display: none; }
}

/* Antigravity Remote phones (390x844): OLED-friendly portrait mode */
/* IMPORTANT: Use max-width: 640px, NOT orientation: portrait, so 800x900 split panes stay serene */
@media (max-width: 640px) {
  .desktop-only { display: none; }
  .mobile-only  { display: inline; }
  .reading-veil { opacity: 0.44; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation: none !important; }
}
```

---

## 4. Seamless `chat-column.svg` Templates

### 19-Stop Zero-Derivative Smoothstep `reading-scrim`

Replace `#07111a` with your theme's `background` (or a slightly deeper tint in dark mode / warm canvas in light mode). The flat `0%..2%` and `98%..100%` zero buffers guarantee **zero vertical cutoff seam** against `chat.svg` at top and bottom edges:

```xml
<linearGradient id="reading-scrim" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%"   stop-color="#07111a" stop-opacity="0"/>
  <stop offset="2%"   stop-color="#07111a" stop-opacity="0"/>
  <stop offset="5%"   stop-color="#07111a" stop-opacity="0.015"/>
  <stop offset="9%"   stop-color="#07111a" stop-opacity="0.06"/>
  <stop offset="14%"  stop-color="#07111a" stop-opacity="0.16"/>
  <stop offset="19%"  stop-color="#07111a" stop-opacity="0.34"/>
  <stop offset="24%"  stop-color="#07111a" stop-opacity="0.56"/>
  <stop offset="29%"  stop-color="#07111a" stop-opacity="0.74"/>
  <stop offset="34%"  stop-color="#07111a" stop-opacity="0.84"/>
  <stop offset="50%"  stop-color="#07111a" stop-opacity="0.88"/>
  <stop offset="66%"  stop-color="#07111a" stop-opacity="0.84"/>
  <stop offset="71%"  stop-color="#07111a" stop-opacity="0.74"/>
  <stop offset="76%"  stop-color="#07111a" stop-opacity="0.56"/>
  <stop offset="81%"  stop-color="#07111a" stop-opacity="0.34"/>
  <stop offset="86%"  stop-color="#07111a" stop-opacity="0.16"/>
  <stop offset="91%"  stop-color="#07111a" stop-opacity="0.06"/>
  <stop offset="95%"  stop-color="#07111a" stop-opacity="0.015"/>
  <stop offset="98%"  stop-color="#07111a" stop-opacity="0"/>
  <stop offset="100%" stop-color="#07111a" stop-opacity="0"/>
</linearGradient>
```

> **Never** layer an unmasked full-width vertical vignette `<rect>` (`x=0..100%`) inside `chat-column.svg` — it leaves a visible vertical stripe along the outer edges of `chatColumn`.

### Zero-Clip Side-Panel Edge Masks (`3rem` Margin Accents)

```xml
<linearGradient id="mask-grad-l" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%"    stop-color="#000"/>
  <stop offset="2.4%"  stop-color="#000"/>
  <stop offset="6.0%"  stop-color="#fff"/>
  <stop offset="11.5%" stop-color="#fff"/>
  <stop offset="15.5%" stop-color="#000"/>
  <stop offset="100%"  stop-color="#000"/>
</linearGradient>
<mask id="edge-mask-l"><rect width="1400" height="1000" fill="url(#mask-grad-l)"/></mask>

<linearGradient id="mask-grad-r" x1="0" y1="0" x2="1" y2="0">
  <stop offset="0%"    stop-color="#000"/>
  <stop offset="84.5%" stop-color="#000"/>
  <stop offset="88.5%" stop-color="#fff"/>
  <stop offset="94.0%" stop-color="#fff"/>
  <stop offset="97.6%" stop-color="#000"/>
  <stop offset="100%"  stop-color="#000"/>
</linearGradient>
<mask id="edge-mask-r"><rect width="1400" height="1000" fill="url(#mask-grad-r)"/></mask>
```
