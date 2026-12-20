# Preview Capture Guide (Linux / Wayland / GNOME)

This guide explains how to capture crisp screenshots and lightweight animated previews (GIF or animated WebP) for `previews/<slug>/` on Linux.

## Target Assets

Store previews in `previews/<slug>/` (never inside `themes/<slug>/`):

| File | Purpose | Recommended Format & Size |
| :--- | :--- | :--- |
| `palette.svg` | UI colors, syntax card, WCAG AA badges | Auto-generated (`python3 scripts/generate-previews.py`) |
| `home.png` | Home view with wallpaper and greeting | PNG, 1280×800 or 1600×900, `< 1 MiB` |
| `chat-empty.png` | Empty chat view showing `chat` + `chatColumn` wallpaper unobstructed | PNG, 1280×800 or 1600×900, `< 1 MiB` |
| `chat.png` | Active chat with prose, code block, and wallpaper | PNG, 1280×800 or 1600×900, `< 1 MiB` |
| `preview.gif` | Short loop showing animated SVG motion | GIF, 1200–1280px wide, 12–15 fps, `2–5 MiB` |
| `preview.webp` | Higher-quality, smaller alternative to GIF | Animated WebP, 1200–1280px wide, `1–3 MiB` |

> **Remember:** Hide personal projects, API keys, emails, and private prompts before capturing. Use a clean demo conversation and a neutral sample code block.

---

## 1. Taking Screenshots

### GNOME (Wayland / X11)
1. Press `Print` to open the built-in GNOME Screenshot overlay.
2. Choose **Window** (cleanest framing) or **Selection**.
3. Save the resulting PNG as:
   - `previews/<slug>/home.png` (New Chat / Home screen)
   - `previews/<slug>/chat-empty.png` (Empty conversation showing background wallpaper unobstructed)
   - `previews/<slug>/chat.png` (Conversation with assistant prose, user prompt, and code block visible)

### wlroots Compositors (Sway / Hyprland)
```bash
grim -g "$(slurp)" previews/<slug>/home.png
grim -g "$(slurp)" previews/<slug>/chat-empty.png
grim -g "$(slurp)" previews/<slug>/chat.png
```

---

## 2. Recording a Short Animation Clip

Aim for **6–12 seconds** so the motion loop feels smooth without producing oversized files.

### Option A: GNOME Built-in Recorder (Zero extra installs)
1. Press `Ctrl+Alt+Shift+R`, switch to **Screencast** mode, and select the Antigravity window.
2. Record 6–12 seconds (showing a jellyfish/ambient cycle or switching between Home and Chat).
3. Press `Ctrl+Alt+Shift+R` to stop. GNOME saves a `.webm` file to `~/Videos/Screencasts/`.

### Option B: Kooha (GUI, Wayland-friendly)
Install via your distro package manager (e.g., `sudo pacman -S kooha` on Arch/CachyOS or Flatpak) and export to `.webm` or `.mp4`.

### Option C: `wf-recorder` (CLI, wlroots)
```bash
wf-recorder -g "$(slurp)" -f /tmp/theme-capture.mp4
```

---

## 3. Converting to Optimized GIF or Animated WebP

Requires `ffmpeg` (on Arch/CachyOS: `sudo pacman -S ffmpeg`; Ubuntu/Debian: `sudo apt install ffmpeg`).

### High-Quality Two-Pass GIF (Bash / Zsh)
```bash
INPUT="$HOME/Videos/Screencasts/recording.webm"
OUTPUT="previews/<slug>/preview.gif"

ffmpeg -y -i "$INPUT" \
  -vf "fps=12,scale=1200:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3" \
  -loop 0 "$OUTPUT"
```

### High-Quality Two-Pass GIF (Fish)
```fish
set INPUT ~/Videos/Screencasts/recording.webm
set OUTPUT previews/<slug>/preview.gif

ffmpeg -y -i $INPUT \
  -vf "fps=12,scale=1200:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3" \
  -loop 0 $OUTPUT
```

### Smaller Animated WebP (Recommended for Dark Neon Gradients)
Dark themes with subtle glows often band in 128-color GIFs. Animated WebP preserves gradients cleanly at a fraction of the file size:

```bash
ffmpeg -y -i "$INPUT" \
  -vf "fps=15,scale=1280:-1:flags=lanczos" \
  -vcodec libwebp -lossless 0 -compression_level 6 -q:v 72 -loop 0 -an \
  "previews/<slug>/preview.webp"
```

### Trimming Size If Needed
- Lower `-vf "fps=10,scale=1000:-1..."` or trim duration with `-ss 0 -t 8`.
- Check file size: `ls -lh previews/<slug>/` (aim for `< 5 MiB` so GitHub renders it quickly).

---

## 4. AI-Assisted Optimization via `.tmp/`

If you prefer not to crop and optimize files manually:

1. Drop raw screenshots or recordings (`.png`, `.webm`, `.mp4`) into `.tmp/` at the repository root. `.tmp/` is listed in `.gitignore`, so raw captures are never committed or pushed.
2. Ask an AI agent to process them (see the copy-paste prompt in [docs/ai-agent-guide.md](./ai-agent-guide.md)). The agent will:
   - Check images for sensitive info (emails, API keys, private paths) and flag anything before proceeding.
   - Crop, resize, and optimize them using `ffmpeg`, `magick` / `optipng`, or Python into `previews/<slug>/`.
   - Wire the final assets into `docs/themes/<slug>.md` (and `README.md` if appropriate) and run `python3 scripts/validate.py`.

---

## 5. Linking Previews in Documentation

1. Add or update the preview images in `docs/themes/<slug>.md`:
   ```markdown
   ![Animated Preview](../../previews/<slug>/preview.gif)

   | Home | Empty Chat | Chat with Text & Code |
   | :---: | :---: | :---: |
   | ![Home View](../../previews/<slug>/home.png) | ![Empty Chat View](../../previews/<slug>/chat-empty.png) | ![Chat View](../../previews/<slug>/chat.png) |
   ```
2. Update the thumbnail cell in the **Theme Gallery** table in the root [README.md](../README.md) if you want the animated preview or screenshot featured there.
3. Run `python3 scripts/validate.py` and confirm everything passes before committing.
