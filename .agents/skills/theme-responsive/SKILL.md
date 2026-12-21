---
name: theme-responsive
description: >-
  Audit and upgrade a current or specified Antigravity theme for fluid
  multi-viewport responsiveness across Ultrawide, Desktop, Toggle Overview
  Panel, Laptop, Split Pane, Tablet, Strong Contrast, and Antigravity Remote
  mobile views. Use when the user asks to make a theme responsive, fix mobile
  or split-pane cropping, resolve Toggle Overview Panel text overlap, or
  graduate a desktop prototype into a production-ready theme.
---

# Theme Responsive (`theme-responsive`)

Turn a desktop prototype — or audit and upgrade any existing theme in `themes/<slug>/` — so every wallpaper surface (`home`, `chat`, `chatColumn`) adapts smoothly across all Antigravity desktop, panel, tablet, and **Antigravity Remote** mobile viewports.

Read [Responsive Architecture Reference](./references/responsive-architecture.md) for the complete coordinate table, `Toggle Overview Panel` geometry, graduated `@media` ladder, and copy-pasteable SVG templates.

---

## Step 1: Run the 12-View Baseline Audit

Run the full responsive visual audit before editing any file:

```bash
python3 scripts/visual-test.py <slug> --profile responsive
```

Inspect `.tmp/visual-audit/<slug>/contact-sheet.png` via `read_file`, plus close-ups of any failing or crowded viewports (especially `05-desktop-chat-overview.png`, `07-split-chat-panel.png`, `09-tablet-chat.png`, `11-mobile-home.png`, and `12-mobile-chat.png`). Note all four automated probe outputs:
- Desktop chat reading zone (`worstContrast >= 4.5:1`, `noiseStd <= 0.045`)
- **Overview-shifted chat reading zone** (`worstContrast >= 4.5:1`, `noiseStd <= 0.045`)
- Tablet chat reading zone (`worstContrast >= 4.5:1`, `noiseStd <= 0.045`)
- Mobile chat reading zone (`worstContrast >= 4.5:1`, `noiseStd <= 0.045`)

---

## Step 2: Verify Viewport-Less Root `<svg>` Structure

In Chromium secure image mode (`<img src="data:image/svg+xml,...">`), `@media (max-width: ...)` and `@media (min-aspect-ratio: ...)` evaluate against the rendered `<img>` dimensions **ONLY** when the root `<svg>` has **no `viewBox`**:

```xml
<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="100%">
  <!-- defs & <style> with @media rules -->
  <svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">
    <!-- scene layers -->
  </svg>
</svg>
```

Never place raw `<` characters inside CSS comments in `<style>` (breaks XML parsing).

---

## Step 3: Apply Graduated Fluid Breakpoints

Instead of a single abrupt desktop/mobile cliff, transition peripheral scenery smoothly across tiers (see [references/responsive-architecture.md](./references/responsive-architecture.md) for exact coordinates and CSS):

1. **Ultrawide (`>= 2000px` / `min-aspect-ratio: 2/1`):** Ensure `object-cover` vertical cropping keeps the `home` focal subject comfortably inside the visible band (`y: 60–440` on `1600×900`) and outer `chat` flanks remain balanced.
2. **Desktop (`1200–1999px`):** Full flanking atmosphere, anchored cleanly inside the desktop conversation pane (`x ≈ 150–1260` on `1600×900` to account for the `~236px` left sidebar).
3. **Compact Laptop (`960–1199px`, aspect `> 1.20`):** Gently dim or slim outer `.wing-outer` motifs (`opacity: 0.65–0.85`) so they frame tighter panes without crowding the `720px` prose column.
4. **Tiled / Near-Square Desktop (`aspect-ratio: 0.90–1.20`, e.g., `~1150×1020` half-screen tiled beside an editor):** Even when CSS width exceeds `960px`, `object-fit: cover` crops ~15% off each side of a `16:10` `chat.svg` and slices wide flank subjects right along the window borders. Gate wide flanks with `@media (max-aspect-ratio: 6/5)` (`<= 1.20`) and swap cleanly to a subtle, unclipped `.compact-only` (mobile-inspired corner) composition inside the visible band.
5. **Docked Split Pane (`760–959px` / `aspect <= 0.90`):** Hide wide flank flora/creatures (`.wide-only { display: none; }`) while keeping the full serene `chatColumn` reading cushion (`@media (max-width: 640px)` — **never** `orientation: portrait` — for cushion softening so `800×900` desktop split panes stay crisp).
6. **Tablet / Narrow (`641–759px`):** Hide `chatColumn` margin accents (`.col-ambient { display: none; }`) and keep `home` centered cleanly above the greeting pill.
7. **Antigravity Remote Mobile (`<= 640px`, `390×844`):**
   - `home`: one complete, unclipped centerpiece inside **`x: 630–970, y: 48–340`**; calm dark/matched thumb-zone below `y > 48%`.
   - `chat`: dedicated OLED-friendly `.mobile-only` layer (subtle corner accents only) + softened `.reading-veil` (`opacity: 0.44`) so prose stays effortlessly legible edge-to-edge (`x: 6–94%`).

---

## Step 4: Fix `Toggle Overview Panel` Overlap

Understand the Antigravity layout physics:
- Clicking **Toggle Overview Panel** opens a floating panel on the right (`~280px`) and **shifts the reading column + `wallpapers.chatColumn` to the LEFT**.
- `wallpapers.chat` stays full-width (`object-fit: cover; center`) and cannot detect the floating panel toggle.

Therefore, make **both** surfaces cooperate:
1. **`assets/chat.svg`:** Keep the mid-left landing zone (where shifted text sits, roughly `x: 120–760, y: 120–720` on `1600×900`) calm, dark/soft, and free of bright high-contrast subjects — anchor richer left accents closer to the bottom/top edges or at reduced opacity.
2. **`assets/chat-column.svg`:** Rely on a wide **19-stop zero-derivative smoothstep `reading-scrim`** (`0%..2%` and `98%..100%` flat `0.0` outer buffers; **no** unmasked full-width vertical vignette `<rect>`) so as `chatColumn` travels left 1:1 with the text, it smoothly cushions the prose over any underlying left artwork with zero vertical seam. Wrap any `3rem` margin accents inside zero-clip horizontal `<mask>`s (`edge-mask-l` / `edge-mask-r`).

---

## Step 5: Verify Everything & Finalize

1. Re-run the full responsive audit (add `--animate --anim-surface both` if SVGs are animated):
   ```bash
   python3 scripts/visual-test.py <slug> --profile responsive
   ```
   Inspect `.tmp/visual-audit/<slug>/contact-sheet.png` and `05-desktop-chat-overview.png` via `read_file` until there are **0 warnings** and every viewport looks cohesive.
2. Ensure `@media (prefers-reduced-motion: reduce)` pauses all animations, foreground occluders remain `opacity="1"` (solid interior alpha `255`), and SVG sizes stay `<= 512 KiB`.
3. Update plugin `version` in `themes/<slug>/plugin.json`, update `docs/themes/<slug>.md` (and `README.md` if new), and run the full repository verification checklist:
   ```bash
   python3 scripts/generate-previews.py
   python3 scripts/validate.py
   python3 scripts/generate-previews.py --check
   bash -n scripts/install.sh
   ```
