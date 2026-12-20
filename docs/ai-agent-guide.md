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
- **`wallpapers.chat`:** covers the full conversation pane (`object-cover`, centered). Aspect ratio swings widely from ultra-wide landscape to narrow portrait when sidebars/panels open, so keep focal objects subtle and away from hard edges. Assistant prose, thinking rows, and tool rows sit directly over the wallpaper with **no opaque bubble**; fenced code blocks use translucent `bg-muted` (~4% tint). Keep the center dark/calm (or bright/calm in light mode).
- **`wallpapers.chatColumn`:** layered above `chat`, anchored to the reading column (`3rem` wider than text on each side). SVGs render with `object-fill`, so use **nested `<svg>` anchors pinned to the left and right edges** to prevent horizontal stretching of decorative motifs.
- **Mobile & narrow-viewport safe-zone:** Because `home` and `chat` render with `object-cover` centered, portrait/mobile screens (`9:16`) crop far left and right edges (on a `1600×900` canvas, roughly only the central third `x ≈ 550–1050` remains visible). Keep at least one focal subject or ambient anchor inside this central safe-zone so mobile views still look intentional, and consider `@media` rules in `chatColumn` SVGs so outer margin motifs stay subtle or scale gracefully on very narrow panes.
- **SVG `transform` attribute vs. CSS `transform` animation:** Never place an SVG `transform="..."` attribute and a CSS `transform` animation on the same `<g>` element — CSS `transform` overrides the SVG attribute and snaps elements to `(0, 0)`. Instead, wrap a static positioning `<g transform="...">` around an inner animated `<g class="...">`.
- **Strong contrast mode:** adds a `55% background` veil over the chat wallpaper stack.

---

## 4. Recipes for Improving Existing Themes

1. **Contrast & Eye-Strain Tuning:**
   - Run `python3 scripts/validate.py` first to measure exact ratios.
   - Aim for `>= 10:1` on primary body copy when possible (never below `4.5:1`), `>= 4.5:1` for `syntax.comment` on `card` even though AA accent minimum is `3.0:1`, and soften saturated neons slightly so long sessions remain comfortable.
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
