# Contributing to Antigravity Themes

Thank you for helping grow this collection of Google Antigravity UI themes!

## Language Policy

- **Repository content:** All documentation, code, JSON manifests, SVG comments, commit messages, issues, and pull requests must be written in **English**.
- **AI agent chats:** When using AI coding agents on this repo, agents should still reply to users in the user's own language (see [AGENTS.md](./AGENTS.md)).

## Branching & GitHub Workflow

We follow a clean GitHub promotion model:

- **`main`** — stable, release-ready themes only.
- **`develop`** — verified integration branch (target for pull requests).
- **`dev/<github-handle>`** (e.g., `dev/devmiczal`), **`feat/<slug>`**, **`fix/<slug>`** — working branches for active development, merged into `develop` via pull request using [Conventional Commits](https://www.conventionalcommits.org/).
- **`local/*`** — strictly private local scratchpads (never pushed to any remote).

## Adding a New Theme

1. Fork/branch the repository.
2. Create a standalone plugin directory at `themes/<slug>/` (lowercase kebab-case):
   - `themes/<slug>/plugin.json` — official manifest fields only (`name`, `displayName`, `version`, `description`, `author`, `homepage`, `repository`).
   - `themes/<slug>/themes/<id>.json` — valid JSONC (`<= 64 KiB`), non-reserved `label`, WCAG AA contrast.
   - `themes/<slug>/assets/` — optional `.svg` (`<= 512 KiB`, valid XML, `@media (prefers-reduced-motion: reduce)` if animated) or `.webp`/`.png`/`.jpg` (`<= 4 MiB`). Wallpaper SVGs must be self-contained for Chromium secure image mode (no `<script>`, `on*` handlers, `<foreignObject>`, external URLs, or dead `:hover`/click triggers). Never place `.gif` wallpapers or preview screenshots inside `themes/<slug>/`.
3. Generate the palette preview card:
   ```bash
   python3 scripts/generate-previews.py
   ```
4. Copy `docs/themes/_template.md` to `docs/themes/<slug>.md` and fill in the details.
5. Add a row for your theme to the **Theme Gallery** table in [README.md](./README.md).
6. *(Optional)* Capture real screenshots (`home.webp`, `chat-empty.webp`, `chat.webp`, optional `mobile.webp`) and a short animated preview (`preview.webp` preferred, or `preview.gif` fallback) into `previews/<slug>/` — see [docs/preview-capture-guide.md](./docs/preview-capture-guide.md).
   - **Preview weight budget:** Aim to keep all preview binaries for a theme under **`~1 MiB` total** using modern WebP (`cwebp -sharp_yuv` for screenshots and `img2webp -min_size` for animations).
   - **Keep Git history lean:** Avoid overwriting binary preview files on minor patch tweaks unless the visual change is meaningful.

## Improving an Existing Theme

- Preserve or improve WCAG AA contrast (`>= 4.5:1` for body/primary button text; `>= 3.0:1` for accents and comments).
- Bump the semantic `version` in `themes/<slug>/plugin.json`.
- Regenerate `previews/<slug>/palette.svg` and update `docs/themes/<slug>.md`.

## Validation Before Submitting

Run all checks locally:

```bash
python3 scripts/validate.py
python3 scripts/generate-previews.py --check
python3 scripts/visual-test.py <slug>
bash -n scripts/install.sh
```

Open `.tmp/visual-audit/<slug>/contact-sheet.png` to visually inspect desktop, split-pane, strong contrast, and **Antigravity Remote** (`390×844`) mobile views before opening a pull request.

If you changed `scripts/install.sh`, test it against a temporary target directory:

```bash
TMP_DIR=$(mktemp -d)
./scripts/install.sh --target "$TMP_DIR" --list
./scripts/install.sh --target "$TMP_DIR" --symlink abyssal-neon
./scripts/install.sh --target "$TMP_DIR" --uninstall abyssal-neon
rm -rf "$TMP_DIR"
```

## Commit Style

We follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat(theme-slug): add new theme or major feature`
- `fix(theme-slug): fix contrast, SVG rendering, or manifest issue`
- `refactor(scope): restructure files without visual/behavioral changes`
- `docs: update guides, README, or AI agent instructions`
- `chore(github): update CI workflow or templates`
