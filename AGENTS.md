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
  - `previews/<slug>/palette.svg` (auto-generated) plus optional `home.png`, `chat-empty.png`, `chat.png`, `preview.gif` / `preview.webp`.
  - `docs/themes/<slug>.md` (created from `docs/themes/_template.md`).
- **Safety guardrails:**
  - Never hand-edit `~/.gemini/config/config.json`.
  - **Never push any branch prefixed with `local/`** (such as `local/wip`) to any remote. Treat `local/*` branches as strictly private local scratchpads. When publishing finished work to `main`, switch to `main` and bring over only the polished final files in clean Conventional Commit(s) (e.g., via `git checkout local/wip -- <paths>` or `git merge --squash`), never exposing raw WIP commit history.
  - `.tmp/` is a gitignored staging drop-zone for raw user screenshots and recordings. Never force-add (`git add -f`) anything from `.tmp/`.
  - Never use absolute paths, URLs, or symlinks escaping `themes/<slug>/` inside `plugin.json` or `wallpapers`.
  - Never use `.gif` files as Antigravity wallpapers (`.svg` or animated `.webp` only); GIFs belong in `previews/<slug>/`.
  - Never add unsupported top-level fields to `plugin.json` (Antigravity silently drops them; `scripts/validate.py` fails on unknown keys).
  - Never shadow reserved built-in preset labels (enforced by `scripts/validate.py`).

---

## 3. Workflow: Creating a New Theme

1. Confirm direction with the user if unspecified: `mode` (`dark`, `light`, or paired `dark` + `light`), palette mood, wallpaper surfaces (`home`, `chat`, `chatColumn`, or none), static vs. animated, and SVG vs. raster.
2. Pick a unique kebab-case `<slug>` and non-reserved `label`.
3. Create the plugin bundle:
   - `themes/<slug>/plugin.json` (`name`, `displayName`, `version: "1.0.0"`, `description`, `author`, `homepage`, `repository`).
   - `themes/<slug>/themes/<id>.json` (`<= 64 KiB`, valid JSONC, opaque core seeds, WCAG AA contrast).
   - Optional `themes/<slug>/assets/*.svg` (`<= 512 KiB`, well-formed XML, `xmlns="http://www.w3.org/2000/svg"`, no DTD/`<script>`, mandatory `@media (prefers-reduced-motion: reduce)` when animated) or raster `.webp`/`.png`/`.jpg` (`<= 4 MiB`).
4. Generate the preview card: `python3 scripts/generate-previews.py`.
5. Create `docs/themes/<slug>.md` from `docs/themes/_template.md`.
6. Add a row to the **Theme Gallery** table in `README.md`.
7. Validate everything (see Section 6).

---

## 4. Workflow: Improving an Existing Theme

When asked to improve, polish, fix, or expand a theme in `themes/<slug>/`:

1. **Inspect first:** Read `themes/<slug>/plugin.json`, `themes/<slug>/themes/*.json`, any `assets/*`, and `docs/themes/<slug>.md`.
2. **Audit contrast & legibility:** Verify WCAG 2.1 AA (`>= 4.5:1` for `foreground` on `background`/`card` and `primaryForeground` on `primary`; `>= 3.0:1` for `codeForeground`, `link`, `success`, `warning`, `error`, `syntax.comment`). Also check eye comfort (avoid harsh pure `#00ffff` / `#ff00ff` unless explicitly requested) and ensure Strong Contrast mode remains harmonious.
3. **Audit wallpapers (if present):**
   - `home`: key focal artwork should sit in the upper region respecting Antigravity's vertical fade mask (`100%` at `0–12%`, `60%` at `35%`, `25%` at `55%`, `7%` at `72%`, `0%` at `85–100%`), and keep at least one focal/ambient anchor inside the central horizontal safe-zone for portrait/mobile `object-cover` crops.
   - `chat`: keep the center calm and low-contrast — assistant prose renders directly over the wallpaper with no opaque bubble.
   - `chatColumn`: anchor left/right decorative elements with nested `<svg>` elements so shapes never distort horizontally when panes resize.
   - Check animation smoothness (calm loops, low GPU cost, mandatory `@media (prefers-reduced-motion: reduce)`) and SVG byte size.
4. **Update metadata & docs:**
   - Bump semantic `version` in `themes/<slug>/plugin.json` (`patch` for tweaks/fixes, `minor` for new variants/wallpapers, `major` for breaking palette redesigns).
   - Regenerate `previews/<slug>/palette.svg` via `python3 scripts/generate-previews.py`.
   - Update `docs/themes/<slug>.md` (palette table, wallpaper notes, milestones) and `README.md` if description, mode, or wallpaper surfaces changed.
5. **Validate everything** (see Section 6).

---

## 5. Workflow: Processing Raw Previews from `.tmp/`

When raw screenshots or screen recordings are placed in `.tmp/` (gitignored):

1. **Inspect & privacy-check:** List `.tmp/` and visually inspect image files to confirm no private emails, API keys, tokens, or personal workspace paths are visible. Stop and flag the user if anything sensitive appears.
2. **Optimize into `previews/<slug>/`:** Crop/resize/compress using available tools (`ffmpeg`, `magick` / `optipng`, or Python):
   - Screenshots (`home.png`, `chat-empty.png`, `chat.png`): 1280–1600px wide, target `< 1 MiB` each.
   - Animated loops (`preview.gif` target `2–5 MiB` via two-pass `palettegen`/`paletteuse`, or `preview.webp` target `1–3 MiB`).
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

When modifying `scripts/install.sh`, also test copy, symlink, list, and uninstall flows against an isolated temp directory (`--target "$(mktemp -d)"`), never against the user's live `~/.gemini/config/plugins/`.

---

## 7. Mandatory Living Documentation & Self-Improvement Rule

Every AI agent working in this repository is responsible for keeping documentation and instructions accurate and continuously improving them:

1. **Always update affected docs in the same change:** Whenever you add/modify a theme, script, flag, preview convention, or CI check, update the relevant files (`README.md`, `docs/themes/<slug>.md`, `docs/installation-linux.md`, `docs/preview-capture-guide.md`, `CONTRIBUTING.md`, etc.).
2. **Proactively improve agent instructions when you learn something new:** If you encounter an ambiguous instruction, an undocumented Antigravity quirk/limit, a recurring validation mistake, a stale reference, or a better workflow, update `AGENTS.md`, `docs/ai-agent-guide.md`, and/or `scripts/validate.py` right away in the same task.
3. **Keep instructions sharp:** Prefer crisp, verifiable rules over vague prose. Remove contradictions or outdated statements instead of piling on duplicates.
4. **Summarize doc/instruction improvements:** In your final message to the user (in the user's language), briefly note any documentation or instruction improvements you made.
