# Antigravity Themes

[![Validate Themes & Docs](https://github.com/co3tina/antigravity-themes/actions/workflows/validate.yml/badge.svg)](https://github.com/co3tina/antigravity-themes/actions/workflows/validate.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-38d9d9.svg)](./LICENSE)
[![Platform: Linux-first](https://img.shields.io/badge/Platform-Linux--first-5ee8a7.svg)](./docs/installation-linux.md)

A curated, WCAG AA-validated collection of custom UI themes and animated SVG wallpapers for **Google Antigravity** — structured as independent plugins so you can install, enable, update, and disable each theme separately.

---

## Theme Gallery

More themes are planned. Every theme lives in its own standalone plugin directory under `themes/<slug>/`, while screenshots, animated GIFs/WebP loops, and generated palette cards live in `previews/<slug>/`.

| Preview | Theme | Mode | Wallpapers | Details |
| :---: | :--- | :---: | :--- | :--- |
| [<img src="./previews/abyssal-neon/palette.svg" alt="Abyssal Neon palette preview" width="380" />](./docs/themes/abyssal-neon.md) | **Abyssal Neon** (`abyssal-neon`)<br/>Bioluminescent dark-glass X-ray neon deep-sea theme with subtle abyssal light shafts, 3-strand jellyfish, radiolarian and copepod plankton, bottom-faded tall chat kelps, dynamic two-sided guests, and varied fish braking motion. | Dark | Home · Chat · Chat Column *(hybrid animated SVG)* | [Docs & Specs](./docs/themes/abyssal-neon.md) |
| [<img src="./previews/abyssal-neon-dream/palette.svg" alt="Abyssal Neon Dream palette preview" width="380" />](./docs/themes/abyssal-neon-dream.md) | **Abyssal Neon Dream** (`abyssal-neon-dream`)<br/>Painterly luminous bioluminescent companion variant of Abyssal Neon with hybrid animated Nano Banana 3 sprites, seamless feathered chat cushion, zero-clip side-panel masks, and Antigravity Remote framing. | Dark | Home · Chat · Chat Column *(hybrid animated SVG)* | [Docs & Specs](./docs/themes/abyssal-neon-dream.md) |
| [<img src="./previews/luminous-reef/preview.webp" alt="Luminous Reef animated preview" width="380" />](./docs/themes/luminous-reef.md) | **Luminous Reef** (`luminous-reef`)<br/>Living photorealistic bioluminescent reef dark theme with Nano Banana jellyfish, schooling fish hiding behind foreground rocks, swaying kelp, and zero-clip side-panel masks. | Dark | Home · Chat · Chat Column *(hybrid animated SVG)* | [Docs & Specs](./docs/themes/luminous-reef.md) |
| [<img src="./previews/kelp-drift/palette.svg" alt="Kelp Drift palette preview" width="380" />](./docs/themes/kelp-drift.md) | **Kelp Drift** (`kelp-drift`)<br/>Soothing anti-neon painterly kelp-forest dark theme built on deep marine slate with warm golden-sand sunlight shafts, meditative articulated jellyfish, 3 fish species, 2 distant schools, kelp seahorse, and fluid 12-viewport responsiveness. | Dark | Home · Chat · Chat Column *(hybrid animated SVG)* | [Docs & Specs](./docs/themes/kelp-drift.md) |

> **Want to add real app screenshots or GIFs?** Follow the Linux / Wayland guide in [docs/preview-capture-guide.md](./docs/preview-capture-guide.md) and drop files into `previews/<slug>/`.

---

## Quick Start (Linux)

Clone the repository and install themes into `~/.gemini/config/plugins/` using the zero-dependency installer script:

```bash
git clone https://github.com/co3tina/antigravity-themes.git
cd antigravity-themes

# See available themes and install status
./scripts/install.sh --list

# Install one theme via symlink (recommended: updates automatically on git pull)
./scripts/install.sh --symlink abyssal-neon

# Or install all themes via symlink
./scripts/install.sh --symlink --all

# Or install as a standalone copy instead of a symlink
./scripts/install.sh abyssal-neon
```

### Manual Installation

```fish
# fish (symlink)
mkdir -p ~/.gemini/config/plugins
ln -s (pwd)/themes/abyssal-neon ~/.gemini/config/plugins/abyssal-neon
```

```bash
# bash / zsh (symlink)
mkdir -p ~/.gemini/config/plugins
ln -s "$(pwd)/themes/abyssal-neon" ~/.gemini/config/plugins/abyssal-neon
```

For full copy/symlink instructions, troubleshooting, and macOS/Windows notes, see [docs/installation-linux.md](./docs/installation-linux.md).

---

## Managing Themes in Antigravity

- **Enable a newly added theme:** Open **Customizations / Plugins** in Antigravity and ensure the plugin (e.g., **Abyssal Neon**) is enabled. If a brand-new folder does not appear yet in the UI cache, refresh the UI or restart Antigravity once.
- **Apply a theme:** Click **Apply** on the theme card under **Themes**, or choose it under **Settings > Appearance > Preset**.
- **Switch or disable a theme:** Select **Default** (or another preset) under **Settings > Appearance > Preset**. You can also toggle the plugin off under **Customizations / Plugins** (takes effect live).
- **Uninstall a theme:** Switch to **Default** first if active, then run:
  ```bash
  ./scripts/install.sh --uninstall abyssal-neon
  ```

---

## Repository Structure

```text
antigravity-themes/
├── themes/<slug>/          # Standalone Antigravity theme plugins (runtime files only)
├── previews/<slug>/        # Generated palette.svg cards, screenshots, and GIF/WebP loops
├── docs/                   # Installation, preview capture, AI agent guide, and theme pages
│   └── themes/<slug>.md    # Standardized documentation page per theme
├── scripts/
│   ├── install.sh          # Linux CLI installer (--list, --symlink, --all, --uninstall)
│   ├── validate.py         # Zero-dependency schema, WCAG AA, SVG, and docs validator
│   ├── visual-test.py      # Headless Chromium visual audit (desktop, split, mobile Remote)
│   └── generate-previews.py# Deterministic SVG palette card generator (--check for CI)
├── AGENTS.md               # Primary AI agent instructions & living-documentation policy
├── CLAUDE.md               # Pointer to AGENTS.md
└── CONTRIBUTING.md         # Contributor workflow and standards
```

---

## Improving & Creating Themes with AI Agents

This repository is built to work smoothly with AI coding agents (Antigravity, Claude Code, GitHub Copilot, and others):

- **[AGENTS.md](./AGENTS.md)** — core workflows for creating and improving themes, validation rules, language policy (reply in the user's language; keep repository content in English), and the mandatory **living documentation & self-improvement rule**.
- **[docs/ai-agent-guide.md](./docs/ai-agent-guide.md)** — deep technical reference for the Antigravity theme schema, surface rendering quirks, improvement recipes, and ready-to-copy prompts.

---

## Validation & Contributing

Before opening a pull request or pushing theme changes, run:

```bash
python3 scripts/generate-previews.py
python3 scripts/validate.py
python3 scripts/generate-previews.py --check
bash -n scripts/install.sh
```

See [CONTRIBUTING.md](./CONTRIBUTING.md) for guidelines and Conventional Commits conventions.

## License

Licensed under the [MIT License](./LICENSE).
