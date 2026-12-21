---
name: theme-prototype
description: >-
  Fast desktop-first prototyping workflow for exploring a new Antigravity theme
  look (palette, scenery, visual style, sprite motion) or experimenting on an
  existing theme without breaking its responsive views. Use when the user asks
  to prototype a theme, quickly test a visual direction on desktop, or
  experiment with styling before running full multi-viewport responsiveness.
---

# Theme Prototype (`theme-prototype`)

Iterate rapidly on **desktop visual direction** (`1600×900` Home + `1440×900` Chat) before investing effort in mobile/tablet/split-pane breakpoints, gallery previews, or documentation.

For soothing/calming scenery ideas, eye-comfort palettes, and slow-motion choreography, read [Soothing Theme Blueprint](./references/soothing-theme-blueprint.md).

---

## 1. Choose the Safe Workspace Mode First

Inspect whether `themes/<slug>/` already exists before writing any file:

### Case A: Brand-new theme (`themes/<slug>/` does not exist)
- Scaffold a gitignored sandbox in `.tmp/proto/<slug>/` (keeps `themes/` clean until the direction is approved):
  ```bash
  python3 .agents/skills/theme-prototype/scripts/proto_sandbox.py init <slug> --new
  ```
  *(If the user explicitly asks to build directly inside `themes/<slug>/`, create only `plugin.json`, `themes/<id>.json`, and desktop `assets/` — defer `docs/themes/<slug>.md`, `README.md`, and `previews/<slug>/palette.svg` until promotion.)*

### Case B: Existing theme (`themes/<slug>/` already exists) — Hybrid Protection Guard
**NEVER destructively overwrite or strip responsive code in an existing theme.** Choose the tier that matches the user's request:

1. **Default — Isolated Sandbox Clone (recommended for any layout, scenery, sprite, or major style experiment):**
   ```bash
   python3 .agents/skills/theme-prototype/scripts/proto_sandbox.py init <slug>
   ```
   - Clones `themes/<slug>/` into gitignored `.tmp/proto/<slug>/` with `"name": "<slug>-proto"` and `"label": "<Label> (Proto)"`.
   - Leaves `themes/<slug>/` 100% untouched.
   - Optional live preview in Antigravity alongside the original theme (never edits `config.json`):
     ```bash
     python3 .agents/skills/theme-prototype/scripts/proto_sandbox.py link <slug>
     ```
     Then tell the user to enable **<Display Name> (Proto)** under **Customizations / Plugins** and click **Apply**.

2. **Opt-in — Surgical In-Place Edit (ONLY when the user explicitly requests a small tweak directly in `themes/<slug>/`, e.g., palette color, opacity, or minor desktop element):**
   - **Before editing**, capture the responsive fingerprint:
     ```bash
     python3 .agents/skills/theme-prototype/scripts/proto_sandbox.py snapshot <slug>
     ```
   - **Hard preservation rules during in-place edits:**
     - **NEVER** delete, collapse, or rewrite existing `@media (...)` blocks.
     - **NEVER** remove or rename responsive visibility hooks (`.mobile-only`, `.wide-only`, `.col-ambient`, `.reading-veil`, `.desktop-only`, `.tablet-only`).
     - **NEVER** move a nested `<svg viewBox="...">` back onto the root `<svg width="100%" height="100%">` (breaks Chromium `@media` evaluation).
     - **NEVER** remove `chat-column.svg` horizontal edge-fade `<mask>`s or add an unmasked full-width vertical vignette `<rect>`.
     - Keep existing mobile Home centerpieces inside `x: 630–970, y: 48–340`.
   - **Immediately after editing**, verify zero responsive regressions:
     ```bash
     python3 .agents/skills/theme-prototype/scripts/proto_sandbox.py verify-preserved <slug>
     ```
     If verification fails, restore the missing responsive blocks immediately before continuing.

---

## 2. Prototype Scope (Keep Iterations Fast & Focused)

Focus exclusively on answering **"Does this theme feel great to look at and work in?"**:

- **Surfaces:** Core `seeds` + `syntax` (WCAG AA compliant from the start: `>= 4.5:1` body text, `>= 3.0:1` accents/comments) plus desktop `home`, `chat`, and a smoothstep `chatColumn` reading cushion.
- **Asset discipline:** Keep SVG assets well-formed UTF-8 XML (`<= 512 KiB`, zero `<script>`/external URLs/dead `:hover`, include `@media (prefers-reduced-motion: reduce)`), and start with a **viewport-less root `<svg width="100%" height="100%">` + nested `viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice"`** so upgrading to full responsiveness later requires zero structural rewrites.
- **Defer during prototyping:**
  - Multi-breakpoint `@media` rules (Ultrawide, Laptop, Split, Tablet, Mobile `.mobile-only` layers).
  - `docs/themes/<slug>.md`, `README.md` gallery row, `previews/<slug>/palette.svg`, and version bumps.

---

## 3. Fast Desktop Visual Loop

Run the lightweight 2-view desktop profile (`1600×900` Home + `1440×900` Chat + desktop reading-zone contrast probe):

```bash
# For sandboxed prototypes in .tmp/proto/<slug>/
python3 scripts/visual-test.py <slug> --profile prototype --proto

# Add --animate (or --animate --anim-surface both) when testing SVG motion
python3 scripts/visual-test.py <slug> --profile prototype --proto --animate

# For direct in-place edits under themes/<slug>/
python3 scripts/visual-test.py <slug> --profile prototype
```

Always inspect `.tmp/visual-audit/<slug>-proto/contact-sheet.png` (or `<slug>/contact-sheet.png`) — plus `animation-home.mp4` and `animation-home-filmstrip.png` for animated SVGs — via `read_file` before presenting progress to the user.

---

## 4. Handoff to Production & Cleanup

Once the user approves the prototype direction:

1. **New theme:** Promote `.tmp/proto/<slug>/` into `themes/<slug>/` (restoring the real `name`, `displayName`, `id`, and `label`):
   ```bash
   python3 .agents/skills/theme-prototype/scripts/proto_sandbox.py promote <slug>
   ```
2. **Existing theme:** Carefully merge only the approved desktop visual changes into `themes/<slug>/` while preserving existing `@media` / `.mobile-only` structures (or re-running the full responsive pass).
3. **Clean up sandbox & temporary symlink:**
   ```bash
   python3 .agents/skills/theme-prototype/scripts/proto_sandbox.py clean <slug>
   ```
4. **Activate [`theme-responsive`](../theme-responsive/SKILL.md)** to add fluid multi-viewport responsiveness, `Toggle Overview Panel` protection, full 12-view verification, docs, and `validate.py`.
