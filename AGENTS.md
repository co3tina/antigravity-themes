# AI Agent Instructions (`antigravity-themes`)

This file is the single source of truth for AI coding agents working in this repository. For deep Antigravity schema details, surface rendering notes, improvement recipes, and copy-paste prompts, read [docs/ai-agent-guide.md](./docs/ai-agent-guide.md).

---

## 1. Language Policy (Mandatory)

- **User communication:** Always respond to the user **in the user's own language** (e.g., Polish, German, Spanish, English — match the language they write in) unless they explicitly request a different language.
- **Repository content:** Keep **100% of repository content in clear, idiomatic English** — documentation, `README.md`, `plugin.json`, theme labels/comments, SVG XML comments, scripts, commit messages, pull requests, and issue templates. *(Exception: strictly private scratchpad notes such as `TASKS.md` kept exclusively on `local/*` branches — never pushed to any remote or merged into `main`/`develop` — may be written in the user's preferred language.)*

---

## 2. Repository Architecture & Hard Invariants

- **One plugin per theme:** Each theme lives in its own standalone Google Antigravity plugin directory at `themes/<slug>/` (lowercase kebab-case).
- **Clean plugin bundles:** Store ONLY runtime Antigravity files inside `themes/<slug>/` (`plugin.json`, `themes/<id>.json`, optional `assets/`). **Never** place preview PNGs, GIFs, or documentation inside `themes/<slug>/`.
- **Previews & docs live separately:**
  - `previews/<slug>/palette.svg` (auto-generated) plus optional `home.webp` (`home.png`), `chat-empty.webp` (`chat-empty.png`), `chat.webp` (`chat.png`), `mobile.webp`, `preview.webp` (preferred) / `preview.gif`.
  - `docs/themes/<slug>.md` (created from `docs/themes/_template.md`).
- **Workspace skills (`.agents/skills/`):**
  - `theme-prototype` (`.agents/skills/theme-prototype/SKILL.md`) — rapid desktop-first visual prototyping (`visual-test.py --profile prototype --proto`) with hybrid safety guards (isolated `.tmp/proto/<slug>/` sandbox clone by default for existing themes, or snapshot/verify `@media` protection for surgical in-place edits).
  - `theme-responsive` (`.agents/skills/theme-responsive/SKILL.md`) — full 12-view fluid responsiveness & `Toggle Overview Panel` upgrade (`visual-test.py --profile responsive`) across Ultrawide, Desktop, Overview-shifted Chat, Laptop, Split Pane, Tablet, Strong Contrast, and Antigravity Remote Mobile.
- **Safety guardrails:**
  - Never hand-edit `~/.gemini/config/config.json`.
  - **GitHub branching & promotion workflow:**
    - `main` — stable, release-ready themes only.
    - `develop` — verified integration branch (PR target for new themes, fixes, and docs).
    - `dev/<github-handle>` (e.g., `dev/devmiczal`), `feat/<slug>`, `fix/<slug>` — active working branches for shareable progress and pull requests into `develop` using Conventional Commits.
    - **Never push any branch prefixed with `local/`** (such as `local/wip`) to any remote. Treat `local/*` branches as strictly private local scratchpads; bring over only polished final files in clean Conventional Commit(s).
  - `.tmp/` is a gitignored staging drop-zone for raw user screenshots, recordings, and `.tmp/visual-audit/` renders. Never force-add (`git add -f`) anything from `.tmp/`.
  - Never use absolute paths, URLs, or symlinks escaping `themes/<slug>/` inside `plugin.json` or `wallpapers`.
  - Never use `.gif` files as Antigravity wallpapers (`.svg` or animated `.webp` only); GIFs belong in `previews/<slug>/`.
  - Never include `<script>`, inline `on*` event handlers, `<foreignObject>`, external URLs (`http://`, `https://`, `@import`), or non-functional input triggers (`:hover`, `:active`, `:focus`, `:focus-within`, interactive SMIL `begin="click|mouseover|accessKey..."`) in SVG wallpapers — Antigravity renders SVGs in Chromium *secure image mode* (`<img src="data:image/svg+xml,...">`).
  - Never add unsupported top-level fields to `plugin.json` (Antigravity silently drops them; `scripts/validate.py` fails on unknown keys).
  - Never shadow reserved built-in preset labels (enforced by `scripts/validate.py`).

---

## 3. Workflow: Creating a New Theme

1. Confirm direction with the user if unspecified: `mode` (`dark`, `light`, or paired `dark` + `light`), palette mood, wallpaper surfaces (`home`, `chat`, `chatColumn`, or none), static vs. animated, and **format strategy**:
   - **Pure `.svg`:** crisp stylized, geometric, or luminous silhouette themes.
   - **Static `.webp`:** serene photographic/painterly backdrops with zero motion.
   - **Hybrid animated `.svg` with embedded Nano Banana `.webp` sprites** (`<image href="data:image/webp;base64,...">` + `<use>`): **recommended** when combining photorealism (via `image-generator` / Nano Banana 3 or latest) with rich living motion (swimming fish, pulsing jellyfish, swaying plants). Always place moving fauna behind foreground occluders (rocks/coral/foliage) so objects never pop in/out or slice awkwardly against edges.
2. Pick a unique kebab-case `<slug>` and non-reserved `label`.
3. Create the plugin bundle:
   - `themes/<slug>/plugin.json` (`name`, `displayName`, `version: "1.0.0"`, `description`, `author`, `homepage`, `repository`).
   - `themes/<slug>/themes/<id>.json` (`<= 64 KiB`, valid JSONC, opaque core seeds, WCAG AA contrast).
   - Optional `themes/<slug>/assets/*.svg` (`<= 512 KiB`, well-formed XML, `xmlns="http://www.w3.org/2000/svg"`, no DTD/`<script>`, mandatory `@media (prefers-reduced-motion: reduce)` when animated) or raster `.webp`/`.png`/`.jpg` (`<= 4 MiB`; aim for `<= 700 KiB` Home and `<= 350 KiB` Chat for fast mobile loads on Antigravity Remote).
4. **Mandatory Visual & Animation Verification Loop (never ship wallpapers blind):**
   - Run `python3 scripts/visual-test.py <slug> --animate` for animated SVG Home wallpapers (or omit `--animate` for static themes).
   - Open `.tmp/visual-audit/<slug>/contact-sheet.png`, `01-desktop-home.png`, and `05-mobile-home.png` via `read_file` — AND for animated SVGs, inspect `animation-home.mp4` and `animation-home-filmstrip.png` via `read_file` to verify organic motion, seamless sprite joints, and zero detached limbs.
   - Iterate and re-run `visual-test.py` until all 6 simulated views and the motion preview look cohesive, smooth, and clutter-free with zero reading-zone contrast warnings.
5. Generate the preview card: `python3 scripts/generate-previews.py`.
6. Create `docs/themes/<slug>.md` from `docs/themes/_template.md`.
7. Add a row to the **Theme Gallery** table in `README.md`.
8. Validate everything (see Section 6).

---

## 4. Workflow: Improving an Existing Theme

When asked to improve, polish, fix, or expand a theme in `themes/<slug>/`:

1. **Inspect first:** Read `themes/<slug>/plugin.json`, `themes/<slug>/themes/*.json`, any `assets/*`, and `docs/themes/<slug>.md`.
2. **Audit contrast & legibility:** Verify WCAG 2.1 AA (`>= 4.5:1` for `foreground` on `background`/`card` and `primaryForeground` on `primary`; `>= 3.0:1` for `codeForeground`, `link`, `success`, `warning`, `error`, `syntax.comment`). Also check eye comfort (avoid harsh pure `#00ffff` / `#ff00ff` unless explicitly requested) and ensure Strong Contrast mode remains harmonious.
3. **Audit wallpapers (if present):**
   - `home`: key focal artwork should sit in the upper region respecting Antigravity's vertical fade mask (`100%` at `0–12%`, `60%` at `35%`, `25%` at `55%`, `7%` at `72%`, `0%` at `85–100%`), AND keep the hero centerpiece inside the **Antigravity Remote mobile (`390×844`) safe-zone** — `object-cover` shows only the center ~26% width (`x ≈ 592–1008` on `1600×900`; unclipped interior `x: 630–970`, `y: 48–340`). Keep foreground rock/scenery occluders **100% opaque (`opacity="1"`, solid interior alpha `255`)** so swimming fauna never ghost through stone — darken RGB in Pillow instead of lowering group opacity!
   - `chat`: keep the center calm and low-contrast (especially for OLED mobile screens in Antigravity Remote) — assistant prose renders directly over the wallpaper with no opaque bubble. Also keep the **mid-left zone** calm/low-contrast because opening the floating **Toggle Overview Panel** on the right shifts the reading column + `chatColumn` LEFT over the static full-width `chat.svg`. **Do NOT gate flank art solely on `max-width`:** on tiled / half-screen / sidebar-collapsed desktop windows (e.g., `~1150×1020`, `aspect-ratio ≈ 1.13`), CSS width still exceeds `960px`, yet `object-fit: cover` (`xMidYMid slice`) already crops ~15% off each side of a `16:10` canvas and slices outer flank motifs in half. Add an aspect-ratio tier (`@media (max-aspect-ratio: 6/5)`) to hide wide desktop flanks and switch cleanly to compact/mobile-style corner framing inside the visible band. When adding a `.mobile-only` portrait layer inside `x: 592–1008`, wrap the scene inside a **nested `<svg x="0" y="0" width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">`** under a root `<svg width="100%" height="100%">` (NO root `viewBox`), otherwise Chromium evaluates `@media (max-width: ...)` against `1600×900` instead of the `390×844` `<img>` box!
   - `chatColumn`: anchor left/right decorative elements with nested `<svg>` elements so shapes never distort horizontally when panes resize, **ALWAYS wrap edge decorations in a horizontal edge-fade `<mask>` (`0% -> 100%` over the outer ~4–6% margin) with safe inset padding** so open side panels (Artifacts / Files) never slice glowing orbs or plants vertically. **The transition between the reading-column backdrop behind text (`chatColumn`) and the side `chat` wallpaper MUST always be a wide, gentle horizontal gradient reaching `stop-opacity="0"` across a `0%..2%` / `98%..100%` outer buffer (19-stop zero-derivative smoothstep)** — **NEVER** place an unmasked full-width vertical vignette `<rect>` inside `chat-column.svg` (which creates a hard straight vertical seam at the top and bottom edges of `chatColumn`) and avoid full-width `<feGaussianBlur>` on `<rect>`. Trigger mobile cushion softening at `@media (max-width: 640px)` (not `orientation: portrait`) so `800×900` desktop split panes stay serene.
   - Check animation realism & Chromium compositor performance: **never scale whole rigid jellyfish or slide flat fish cutouts on dead-straight `linear` tracks** — split translucent bells from phase-lagged trailing tentacles (4–6 s asymmetric jet-propulsion cycles) and split fish bodies from peduncle-hinged wagging caudal tails (1.2–1.9 s) moving along curved multi-keyframe surge-and-glide paths behind foreground occluders. Animate compositor-friendly CSS properties (`transform`, `opacity`, subtle `stroke-dashoffset`); never animate `<feTurbulence>` (`baseFrequency`/`numOctaves`) or large `<feGaussianBlur>` radii continuously; prefer layered volumetric gradients over heavy per-element SVG filters; include mandatory `@media (prefers-reduced-motion: reduce)`; and use layout-reactive `@media` queries (`min-width`, `max-width`, `orientation: portrait`) to adapt scenes across desktop, split panes, and phones. Keep SVG byte size well under `512 KiB`.
   - Always run `python3 scripts/visual-test.py <slug> --animate` (for animated wallpapers) after visual changes and inspect `contact-sheet.png`, `01-desktop-home.png`, `05-mobile-home.png`, `animation-home.mp4`, and `animation-home-filmstrip.png` via `read_file`.
4. **Update metadata & docs:**
   - Bump semantic `version` in `themes/<slug>/plugin.json` (`patch` for tweaks/fixes, `minor` for new variants/wallpapers, `major` for breaking palette redesigns).
   - Regenerate `previews/<slug>/palette.svg` via `python3 scripts/generate-previews.py`.
   - Update `docs/themes/<slug>.md` (palette table, wallpaper notes, milestones) and `README.md` if description, mode, or wallpaper surfaces changed.
5. **Validate everything** (see Section 6).

---

## 5. Workflow: Processing Raw Previews from `.tmp/`

When raw screenshots or screen recordings are placed in `.tmp/` (gitignored):

1. **Inspect & privacy-check:** List `.tmp/` and visually inspect image files to confirm no private emails, API keys, tokens, or personal workspace paths are visible. Stop and flag the user if anything sensitive appears.
2. **Optimize into `previews/<slug>/`:** Prefer modern **WebP** (strips metadata, preserves dark gradients, ~90% smaller than PNG):
   - Desktop screenshots (`home.webp`, `chat-empty.webp`, `chat.webp`): `cwebp -q 82..84 -m 6 -sharp_yuv -resize 1280 0` (target `< 180 KiB` each; PNG fallback `< 1 MiB`).
   - Mobile Remote screenshot (`mobile.webp`): `cwebp -q 80 -m 6 -sharp_yuv -resize 540 0` (target `< 120 KiB`).
   - Animated loops (`preview.webp`, preferred): `ffmpeg` frames + `img2webp -loop 0 -min_size -mixed -d 83 -q 68 -m 6` (~`0.5–1.5 MiB`, far smaller and cleaner than GIF). Legacy GIF fallback (`preview.gif`) target `2–5 MiB` via two-pass `palettegen`/`paletteuse`.
   - Do **not** modify `.tmp/` originals unless asked, and never force-add `.tmp/` to Git.
3. **Wire into docs & validate:** Uncomment or add the preview links in `docs/themes/<slug>.md` (and `README.md` if appropriate), then run the verification checklist below.

---

## 6. Verification Checklist (Always Run Before Finishing)

```bash
python3 scripts/generate-previews.py
python3 scripts/validate.py
python3 scripts/generate-previews.py --check
bash -n scripts/install.sh
```

When creating or visually modifying any theme/wallpaper, also run:

```bash
python3 scripts/visual-test.py <slug> --profile prototype --proto   # fast 2-view desktop prototype check
python3 scripts/visual-test.py <slug> --animate                     # standard 6-view audit (+ MP4/filmstrip)
python3 scripts/visual-test.py <slug> --profile responsive          # full 12-view fluid audit (incl. Overview Panel)
```

and inspect `.tmp/visual-audit/<slug>/contact-sheet.png` (plus `05-desktop-chat-overview.png` for responsive audits, and `animation-home.mp4` / `animation-home-filmstrip.png` for animated SVGs) via `read_file` before finishing.

When modifying `scripts/install.sh`, also test copy, symlink, list, and uninstall flows against an isolated temp directory (`--target "$(mktemp -d)"`), never against the user's live `~/.gemini/config/plugins/`.

---

## 7. Mandatory Living Documentation & Self-Improvement Rule

Every AI agent working in this repository is responsible for keeping documentation and instructions accurate and continuously improving them:

1. **Always update affected docs in the same change:** Whenever you add/modify a theme, script, flag, preview convention, or CI check, update the relevant files (`README.md`, `docs/themes/<slug>.md`, `docs/installation-linux.md`, `docs/preview-capture-guide.md`, `CONTRIBUTING.md`, etc.).
2. **Proactively improve agent instructions when you learn something new:** If you encounter an ambiguous instruction, an undocumented Antigravity quirk/limit, a recurring validation mistake, a stale reference, or a better workflow, update `AGENTS.md`, `docs/ai-agent-guide.md`, and/or `scripts/validate.py` right away in the same task.
3. **Keep instructions sharp:** Prefer crisp, verifiable rules over vague prose. Remove contradictions or outdated statements instead of piling on duplicates.
4. **Summarize doc/instruction improvements:** In your final message to the user (in the user's language), briefly note any documentation or instruction improvements you made.
5. **Propose a commit when uncommitted:** If repository files were modified and you did not create a Git commit, include a ready-to-copy Conventional Commit message at the end of your final reply based directly on the session's changes (avoid re-running diff scans just to draft it, keeping token usage low).
6. **Suggest next steps:** End every substantive final reply with 2–3 brief, actionable next-step suggestions.
