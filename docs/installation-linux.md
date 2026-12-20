# Installing & Managing Themes on Linux

This guide covers installing, enabling, applying, updating, disabling, and uninstalling Google Antigravity themes from this repository on Linux (Arch/CachyOS, Ubuntu/Debian, Fedora, and similar distributions).

Antigravity loads UI theme plugins from:

```text
~/.gemini/config/plugins/<theme-slug>/
```

---

## 1. Clone the Repository

```bash
git clone https://github.com/co3tina/antigravity-themes.git
cd antigravity-themes
```

*(Works identically in `bash`, `zsh`, and `fish`.)*

---

## 2. Install Themes

### Option A: Installer Script (Recommended)

`scripts/install.sh` requires only standard Bash (no third-party dependencies).

```bash
# List available themes and current installation status
./scripts/install.sh --list

# Install one theme using a symlink (recommended: updates automatically with git pull)
./scripts/install.sh --symlink abyssal-neon

# Install all themes in the repository using symlinks
./scripts/install.sh --symlink --all

# Or install as a standalone copy instead of a symlink
./scripts/install.sh abyssal-neon

# Overwrite an existing copy/symlink when switching modes or updating
./scripts/install.sh --force --symlink abyssal-neon
```

You can also override the destination directory with `--target <dir>` or the `ANTIGRAVITY_PLUGINS_DIR` environment variable.

### Option B: Manual Installation (`bash` / `zsh`)

**Symlink (recommended for easy updates via `git pull`):**
```bash
mkdir -p ~/.gemini/config/plugins
ln -s "$(pwd)/themes/abyssal-neon" ~/.gemini/config/plugins/abyssal-neon
```

**Standalone copy:**
```bash
mkdir -p ~/.gemini/config/plugins
cp -r themes/abyssal-neon ~/.gemini/config/plugins/abyssal-neon
```

### Option C: Manual Installation (`fish`)

**Symlink (recommended for easy updates via `git pull`):**
```fish
mkdir -p ~/.gemini/config/plugins
ln -s (pwd)/themes/abyssal-neon ~/.gemini/config/plugins/abyssal-neon
```

**Standalone copy:**
```fish
mkdir -p ~/.gemini/config/plugins
cp -r themes/abyssal-neon ~/.gemini/config/plugins/abyssal-neon
```

> **Tip:** Always install `themes/<slug>` (for example `themes/abyssal-neon`), **never** the repository root itself.

---

## 3. Enable, Apply, and Switch Themes in Antigravity

Installing files does not automatically switch your active theme. Activate it in the Antigravity UI:

1. Open **Customizations / Plugins** in Antigravity.
2. Find the theme plugin (for example **Abyssal Neon**) and make sure it is **enabled**.
   - If you just added a brand-new folder and it does not appear yet in the desktop UI cache, refresh the UI or restart Antigravity once.
3. Click **Apply** on the theme card under **Themes**, **or** select it under **Settings > Appearance > Preset**.
4. Open **New Chat / Home** and a conversation to see any `home`, `chat`, or `chatColumn` wallpapers.

> **Important:** Never hand-edit `~/.gemini/config/config.json` to enable or toggle plugins. Antigravity writes that file atomically; manual edits skip live reload and can clobber settings or permissions.

---

## 4. Disable or Revert to Default

To temporarily stop using a theme without deleting it:

1. Open **Settings > Appearance > Preset** and select **Default** (or any other preset).
2. Optionally open **Customizations / Plugins**, open the theme plugin page, and toggle it **off** (takes effect live, no restart required).

---

## 5. Update Installed Themes

- **If installed with `--symlink`:**
  ```bash
  cd /path/to/antigravity-themes
  git pull
  ```
  Antigravity automatically picks up edits to existing enabled theme plugins.
- **If installed as a copy:**
  ```bash
  cd /path/to/antigravity-themes
  git pull
  ./scripts/install.sh --force abyssal-neon
  ```

---

## 6. Uninstall a Theme

1. If the theme is currently active, switch to **Default** under **Settings > Appearance > Preset**.
2. Remove the plugin directory or symlink:
   ```bash
   # Using the installer script (only removes themes owned by this repository)
   ./scripts/install.sh --uninstall abyssal-neon
   ```
   Or manually:
   ```bash
   rm -rf ~/.gemini/config/plugins/abyssal-neon
   ```
3. *(Optional)* Remove all themes managed by this repository:
   ```bash
   ./scripts/install.sh --uninstall --all
   ```

---

## Troubleshooting

- **Theme does not appear under Plugins / Customizations:**
  - Verify `plugin.json` is directly inside `~/.gemini/config/plugins/<slug>/plugin.json` (not nested one level too deep).
  - If installed via symlink, confirm the link is not broken: `ls -la ~/.gemini/config/plugins/<slug>`.
  - Refresh the UI or restart Antigravity once after adding a new plugin directory.
- **Theme appears as enabled, but the preset name is missing:**
  - Check that the theme's `label` does not collide with a built-in Antigravity preset name (such as `Default`, `Dracula`, `Nord`, or `Tokyo Night`). Run `python3 scripts/validate.py` in the repository to verify.
- **Wallpaper does not render:**
  - Ensure `src` in `wallpapers` is a relative path pointing inside the plugin directory (no symlinks resolving outside the plugin folder, no `.gif` wallpapers, SVG `<= 512 KiB`, raster `<= 4 MiB`).
- **Low contrast or overly prominent chat wallpaper:**
  - Enable **Strong contrast** in Antigravity appearance settings (adds a `55% background` veil over the chat wallpaper stack).

---

<details>
<summary>macOS and Windows equivalents</summary>

This repository focuses on Linux, but the plugin format works everywhere Antigravity runs:

- **macOS:** Copy or symlink `themes/<slug>` into `~/.gemini/config/plugins/<slug>`. `./scripts/install.sh` also works on macOS.
- **Windows (PowerShell):** Copy `themes\<slug>` into `%USERPROFILE%\.gemini\config\plugins\<slug>`.

Activation and switching inside Antigravity (**Customizations / Plugins** and **Settings > Appearance > Preset**) are identical on all platforms.

</details>
