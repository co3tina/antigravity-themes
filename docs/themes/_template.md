# Theme Name (`<slug>`)

One- or two-sentence description of the mood, color palette, and standout features.

- **Plugin directory:** `themes/<slug>/`
- **Preset label:** `<Display Label>`
- **Mode:** `dark` | `light` | `dark + light`
- **Version:** `1.0.0`
- **Wallpaper surfaces:** None | `home` | `chat` | `chatColumn`

---

## Visual Previews

![Theme Name Palette](../../previews/<slug>/palette.svg)

<!-- Uncomment when captured (see ../preview-capture-guide.md):
### Animated Preview
![Theme Name Animated Preview](../../previews/<slug>/preview.webp)

### Desktop Screenshots
| Home | Empty Chat | Chat with Text & Code |
| :---: | :---: | :---: |
| ![Home View](../../previews/<slug>/home.webp) | ![Empty Chat View](../../previews/<slug>/chat-empty.webp) | ![Chat View](../../previews/<slug>/chat.webp) |

### Mobile Preview (Antigravity Remote)
<p align="center">
  <img src="../../previews/<slug>/mobile.webp" alt="Theme Name mobile view" width="280" />
</p>
-->

---

## Quick Install (Linux)

```bash
./scripts/install.sh --symlink <slug>
```

Or install manually (see [installation-linux.md](../installation-linux.md)):

```fish
# fish
ln -s (pwd)/themes/<slug> ~/.gemini/config/plugins/<slug>
```

```bash
# bash / zsh
ln -s "$(pwd)/themes/<slug>" ~/.gemini/config/plugins/<slug>
```

---

## Color Palette & WCAG AA Contrast

| Token | Hex | Role | Verified Contrast |
| :--- | :--- | :--- | :--- |
| `background` | `#000000` | Primary background | — |
| `foreground` | `#ffffff` | Body text | **XX.XX:1** (on `background`), **XX.XX:1** (on `card`) |
| `primary` | `#000000` | Primary interactive accent | — |
| `primaryForeground` | `#ffffff` | Text on `primary` buttons | **XX.XX:1** (on `primary`) |
| `codeForeground` | `#000000` | Inline code | **XX.XX:1** (on `background`) |
| `card` | `#000000` | Cards, composer, user prompts | — |
| `link` | `#000000` | Links | **XX.XX:1** (on `card`) |
| `success` / `warning` / `error` | `#000000` / `#000000` / `#000000` | Status tokens | Verified via `scripts/validate.py` |

### Syntax Highlighting (`syntax`)

- `comment`: `#000000`
- `keyword` / `operator`: `#000000` / `#000000`
- `function` / `className`: `#000000` / `#000000`
- `string` / `inserted`: `#000000`
- `number` / `constant` / `regex`: `#000000` / `#000000` / `#000000`
- `tag` / `deleted`: `#000000`

---

## Wallpaper Architecture

Describe any SVG or raster wallpapers under `themes/<slug>/assets/`, their opacity, scaling strategy (`preserveAspectRatio` / nested `<svg>` anchors for `chatColumn`), animation pacing, and `@media (prefers-reduced-motion: reduce)` handling.

---

## Origin & Design Decisions

Record key design decisions, inspiration, accessibility notes, and major version milestones here.
