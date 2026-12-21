#!/usr/bin/env python3
"""Validate all Antigravity theme plugins, WCAG AA contrast, SVGs, and docs."""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = REPO_ROOT / "themes"
DOCS_THEMES_DIR = REPO_ROOT / "docs" / "themes"
PREVIEWS_DIR = REPO_ROOT / "previews"
README_PATH = REPO_ROOT / "README.md"

MAX_THEME_JSON_BYTES = 64 * 1024
MAX_SVG_BYTES = 512 * 1024
MAX_RASTER_BYTES = 4 * 1024 * 1024
MAX_THEMES_PER_PLUGIN = 32

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEX_OPAQUE_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
HEX_ANY_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")

ALLOWED_PLUGIN_FIELDS = {
    "name",
    "description",
    "logo",
    "suggestedPrompts",
    "displayName",
    "version",
    "author",
    "homepage",
    "repository",
    "disabled",
}
ALLOWED_LOGO_EXTS = {".png", ".svg", ".jpg", ".jpeg", ".webp"}
ALLOWED_WALLPAPER_EXTS = {".svg", ".webp", ".png", ".jpg", ".jpeg"}
ALLOWED_WALLPAPER_SURFACES = {"home", "chat", "chatColumn"}
ALLOWED_RENDERING_MODES = {"auto", "pixelated"}

CORE_SEEDS = {
    "background",
    "foreground",
    "primary",
    "primaryForeground",
    "codeForeground",
}
EXTRA_SEEDS = {
    "sidebar",
    "card",
    "homeGlow",
    "border",
    "cardBorder",
    "link",
    "success",
    "warning",
    "error",
    "sidebarStrong",
    "cardStrong",
    "borderStrong",
    "cardBorderStrong",
}
SYNTAX_KEYS = {
    "comment",
    "punctuation",
    "property",
    "deleted",
    "inserted",
    "tag",
    "constant",
    "number",
    "string",
    "attrName",
    "builtin",
    "operator",
    "variable",
    "attrValue",
    "keyword",
    "function",
    "className",
    "regex",
}

RESERVED_BOTH = {"Default", "Catppuccin", "Everforest", "Gruvbox Material"}
RESERVED_LIGHT = {"Default Light", "Legacy Light", "One Light", "Solarized Light"}
RESERVED_DARK = {
    "Default Dark",
    "Legacy Dark",
    "Dracula",
    "Monokai",
    "Nord",
    "One Dark Pro",
    "Solarized Dark",
    "Tokyo Night",
    "Vesper",
}

SVG_NS = "http://www.w3.org/2000/svg"
DEFAULT_BG = {"dark": "#111827", "light": "#ffffff"}


def strip_jsonc(text: str) -> str:
    """Remove // and /* */ comments outside strings and trailing commas."""
    out: list[str] = []
    i = 0
    n = len(text)
    in_str = False
    escape = False
    while i < n:
        ch = text[i]
        if in_str:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            i += 1
            continue
        if ch == '"':
            in_str = True
            out.append(ch)
            i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "/":
            i += 2
            while i < n and text[i] != "\n":
                i += 1
        elif ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
        else:
            out.append(ch)
            i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def load_jsonc(path: Path) -> Any:
    raw = path.read_text(encoding="utf-8")
    return json.loads(strip_jsonc(raw))


def parse_hex_rgba(value: str) -> tuple[int, int, int, float]:
    h = value.lstrip("#")
    if len(h) == 3:
        r, g, b = (int(c * 2, 16) for c in h)
        a = 1.0
    elif len(h) == 6:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = 1.0
    elif len(h) == 8:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        a = int(h[6:8], 16) / 255.0
    else:
        raise ValueError(f"Invalid hex color: {value}")
    return r, g, b, a


def composite_rgb(fg: str, bg_rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    r, g, b, a = parse_hex_rgba(fg)
    if a >= 1.0:
        return (r, g, b)
    br, bg, bb = bg_rgb
    return (
        round(r * a + br * (1.0 - a)),
        round(g * a + bg * (1.0 - a)),
        round(b * a + bb * (1.0 - a)),
    )


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg_rgb: tuple[int, int, int], bg_rgb: tuple[int, int, int]) -> float:
    l1 = relative_luminance(fg_rgb)
    l2 = relative_luminance(bg_rgb)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def is_reserved_label(label: str, mode: str) -> bool:
    if label in RESERVED_BOTH:
        return True
    if mode == "light" and label in RESERVED_LIGHT:
        return True
    if mode == "dark" and label in RESERVED_DARK:
        return True
    return False


def validate_svg_file(
    path: Path,
    *,
    require_reduced_motion: bool,
    errors: list[str],
    ctx: str,
    warnings: list[str] | None = None,
    is_wallpaper: bool = False,
) -> None:
    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"{ctx}: SVG is not valid UTF-8 ({exc})")
        return

    if re.search(r"<!DOCTYPE\b", content, re.IGNORECASE):
        errors.append(f"{ctx}: SVG must not contain <!DOCTYPE> / DTD internal subset")

    try:
        root = ET.fromstring(content)
    except ET.ParseError as exc:
        errors.append(f"{ctx}: Invalid XML ({exc})")
        return

    if root.tag != f"{{{SVG_NS}}}svg":
        errors.append(f'{ctx}: SVG root must be <svg xmlns="{SVG_NS}">, got {root.tag}')

    smil_tags = {"animate", "animatetransform", "animatemotion", "set"}
    href_attrs = {"href", "{http://www.w3.org/1999/xlink}href"}
    has_fe_turbulence = False
    animates_turbulence = False
    css_chunks: list[str] = []
    reported_script = False

    for elem in root.iter():
        local_name = elem.tag.split("}", 1)[-1].lower()
        if local_name == "script" and not reported_script:
            errors.append(f"{ctx}: SVG must not contain <script> elements")
            reported_script = True
        if is_wallpaper and local_name == "foreignobject":
            errors.append(
                f"{ctx}: Wallpaper SVG must not contain <foreignObject> elements"
            )
        if local_name == "feturbulence":
            has_fe_turbulence = True
        if local_name == "style":
            css_chunks.append("".join(elem.itertext()))

        for attr_name, attr_val in elem.attrib.items():
            local_attr = attr_name.split("}", 1)[-1].lower()
            if re.match(r"^on[a-z]+$", local_attr):
                errors.append(
                    f"{ctx}: SVG must not contain inline event handler attribute '{local_attr}'"
                )
            if is_wallpaper and attr_name in href_attrs:
                stripped = attr_val.strip()
                if re.match(r"^(?:https?:|//)", stripped, re.IGNORECASE):
                    errors.append(
                        f"{ctx}: Wallpaper SVG must not reference external URL ({stripped})"
                    )
            if is_wallpaper and local_name in smil_tags and local_attr in {"begin", "end"}:
                if re.search(
                    r"\b(?:click|mouseover|mouseout|mousedown|mouseup|mousemove|focusin|focusout|accesskey)\b",
                    attr_val,
                    re.IGNORECASE,
                ):
                    errors.append(
                        f"{ctx}: Wallpaper SVG SMIL '{local_attr}' trigger '{attr_val}' does not fire in secure image mode"
                    )

        if is_wallpaper and local_name == "animate":
            attr_target = elem.attrib.get("attributeName", "").strip().lower()
            if attr_target in {"basefrequency", "numoctaves"}:
                animates_turbulence = True

    if is_wallpaper and css_chunks:
        clean_css = re.sub(r"/\*.*?\*/", "", "\n".join(css_chunks), flags=re.DOTALL)
        if re.search(r"@import\b|url\(\s*['\"]?(?:https?:|//)", clean_css, re.IGNORECASE):
            errors.append(
                f"{ctx}: Wallpaper SVG CSS must not use @import or external url(...) subresources"
            )
        pseudo_match = re.search(
            r":(?:hover|active|focus|focus-within|focus-visible)\b",
            clean_css,
            re.IGNORECASE,
        )
        if pseudo_match:
            errors.append(
                f"{ctx}: Wallpaper SVG CSS uses '{pseudo_match.group(0)}', which does not fire in secure image mode"
            )

    if is_wallpaper and warnings is not None and has_fe_turbulence and animates_turbulence:
        warnings.append(
            f"{ctx}: Animating <feTurbulence> baseFrequency/numOctaves causes heavy CPU usage in Chromium; "
            "prefer layered gradients with transform/opacity animations"
        )

    if require_reduced_motion and ("@keyframes" in content or "<animate" in content):
        if "prefers-reduced-motion" not in content:
            errors.append(
                f"{ctx}: Animated SVG must include @media (prefers-reduced-motion: reduce)"
            )


def resolve_plugin_asset(plugin_dir: Path, rel_src: str, errors: list[str], ctx: str) -> Path | None:
    if not rel_src or not isinstance(rel_src, str):
        errors.append(f"{ctx}: src must be a non-empty relative path string")
        return None
    if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", rel_src) or rel_src.startswith("data:"):
        errors.append(f"{ctx}: src must be a relative path inside the plugin, not a URL ({rel_src})")
        return None
    if rel_src.startswith("/") or Path(rel_src).is_absolute():
        errors.append(f"{ctx}: src must be relative, not absolute ({rel_src})")
        return None

    candidate = plugin_dir / rel_src
    try:
        resolved = candidate.resolve(strict=True)
    except FileNotFoundError:
        errors.append(f"{ctx}: referenced file does not exist ({rel_src})")
        return None

    plugin_resolved = plugin_dir.resolve()
    if not resolved.is_relative_to(plugin_resolved):
        errors.append(f"{ctx}: src escapes plugin directory ({rel_src})")
        return None
    if not resolved.is_file():
        errors.append(f"{ctx}: src is not a regular file ({rel_src})")
        return None
    return resolved


def validate_plugin(
    plugin_dir: Path,
    seen_plugin_names: dict[str, Path],
    seen_presets: dict[tuple[str, str], str],
    readme_text: str,
    errors: list[str],
    warnings: list[str],
) -> list[str]:
    slug = plugin_dir.name
    notes: list[str] = []

    if not SLUG_RE.match(slug):
        errors.append(f"[{slug}] Directory name must be lowercase kebab-case")

    manifest_path = plugin_dir / "plugin.json"
    if not manifest_path.is_file():
        errors.append(f"[{slug}] Missing plugin.json")
        return notes

    try:
        manifest = load_jsonc(manifest_path)
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"[{slug}] plugin.json parse error: {exc}")
        return notes

    if not isinstance(manifest, dict):
        errors.append(f"[{slug}] plugin.json must be a JSON object")
        return notes

    unknown_fields = set(manifest.keys()) - ALLOWED_PLUGIN_FIELDS
    if unknown_fields:
        errors.append(
            f"[{slug}] plugin.json contains unsupported top-level fields: {sorted(unknown_fields)}"
        )

    name = manifest.get("name")
    if not isinstance(name, str) or not name.strip():
        errors.append(f"[{slug}] plugin.json requires a non-empty string 'name'")
    else:
        if name != slug:
            errors.append(f"[{slug}] plugin.json 'name' ({name!r}) must match directory slug ({slug!r})")
        if name in seen_plugin_names:
            errors.append(
                f"[{slug}] Duplicate plugin name '{name}' (already declared in {seen_plugin_names[name]})"
            )
        else:
            seen_plugin_names[name] = plugin_dir

    description = manifest.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"[{slug}] plugin.json requires a non-empty string 'description'")

    if "logo" in manifest:
        logo_src = manifest["logo"]
        logo_path = resolve_plugin_asset(plugin_dir, logo_src, errors, f"[{slug}] plugin.json logo")
        if logo_path is not None and logo_path.suffix.lower() not in ALLOWED_LOGO_EXTS:
            errors.append(
                f"[{slug}] plugin.json logo has unsupported extension '{logo_path.suffix}'"
            )

    if "suggestedPrompts" in manifest:
        prompts = manifest["suggestedPrompts"]
        if not isinstance(prompts, list) or not all(isinstance(p, str) for p in prompts):
            errors.append(f"[{slug}] plugin.json 'suggestedPrompts' must be a list of strings")

    # Theme JSON files
    plugin_themes_dir = plugin_dir / "themes"
    if not plugin_themes_dir.is_dir():
        errors.append(f"[{slug}] Missing themes/ subdirectory inside plugin")
        return notes

    theme_files = sorted(plugin_themes_dir.glob("*.json"))
    if not theme_files:
        errors.append(f"[{slug}] themes/ directory contains no .json theme files")
        return notes
    if len(theme_files) > MAX_THEMES_PER_PLUGIN:
        errors.append(
            f"[{slug}] Exceeds Antigravity limit of {MAX_THEMES_PER_PLUGIN} themes per plugin "
            f"(found {len(theme_files)})"
        )

    seen_ids: set[str] = set()
    for tf in theme_files:
        ctx = f"[{slug}/{tf.name}]"
        size = tf.stat().st_size
        if size > MAX_THEME_JSON_BYTES:
            errors.append(f"{ctx} File size {size} bytes exceeds 64 KiB limit ({MAX_THEME_JSON_BYTES})")
        try:
            theme = load_jsonc(tf)
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{ctx} JSONC parse error: {exc}")
            continue
        if not isinstance(theme, dict):
            errors.append(f"{ctx} Theme definition must be a JSON object")
            continue

        theme_id = theme.get("id", tf.stem)
        if not isinstance(theme_id, str) or not theme_id.strip():
            errors.append(f"{ctx} 'id' must be a non-empty string")
            theme_id = tf.stem
        if theme_id in seen_ids:
            errors.append(f"{ctx} Duplicate theme id '{theme_id}' in plugin")
        seen_ids.add(theme_id)

        label = theme.get("label", theme_id)
        if not isinstance(label, str) or not label.strip():
            errors.append(f"{ctx} 'label' must be a non-empty string")
            label = theme_id

        raw_mode = theme.get("mode", "dark")
        if not isinstance(raw_mode, str) or raw_mode.lower() not in {"dark", "light"}:
            errors.append(f"{ctx} 'mode' must be 'dark' or 'light' (got {raw_mode!r})")
            mode = "dark"
        else:
            mode = raw_mode.lower()

        if is_reserved_label(label, mode):
            errors.append(f"{ctx} Label '{label}' is reserved by Antigravity for '{mode}' mode")

        preset_key = (mode, label)
        if preset_key in seen_presets:
            errors.append(
                f"{ctx} Duplicate preset ({mode}, '{label}') — already defined by {seen_presets[preset_key]}"
            )
        else:
            seen_presets[preset_key] = f"{slug}/{tf.name}"

        seeds = theme.get("seeds", {})
        if not isinstance(seeds, dict):
            errors.append(f"{ctx} 'seeds' must be a JSON object")
            seeds = {}

        for req in ("background", "foreground", "primary"):
            if req not in seeds:
                errors.append(f"{ctx} Missing required core seed '{req}'")

        for key, val in seeds.items():
            if not isinstance(val, str):
                errors.append(f"{ctx} Seed '{key}' must be a hex color string")
                continue
            if key in CORE_SEEDS:
                if not HEX_OPAQUE_RE.match(val):
                    errors.append(
                        f"{ctx} Core seed '{key}' ({val!r}) must be opaque #rgb or #rrggbb"
                    )
            elif key in EXTRA_SEEDS:
                if not HEX_ANY_RE.match(val):
                    errors.append(
                        f"{ctx} Extra seed '{key}' ({val!r}) must be #rgb, #rrggbb, or #rrggbbaa"
                    )
            else:
                warnings.append(f"{ctx} Unknown seed key '{key}' (ignored by Antigravity)")

        syntax = theme.get("syntax", {})
        if not isinstance(syntax, dict):
            errors.append(f"{ctx} 'syntax' must be a JSON object")
            syntax = {}
        for key, val in syntax.items():
            if key not in SYNTAX_KEYS:
                warnings.append(f"{ctx} Unknown syntax token '{key}' (ignored by Antigravity)")
            if not isinstance(val, str) or not HEX_ANY_RE.match(val):
                errors.append(f"{ctx} Syntax token '{key}' ({val!r}) must be a valid hex color")

        # WCAG 2.1 AA contrast checks
        bg_hex = seeds.get("background", DEFAULT_BG[mode])
        if isinstance(bg_hex, str) and HEX_OPAQUE_RE.match(bg_hex):
            bg_rgb = parse_hex_rgba(bg_hex)[:3]
            card_hex = seeds.get("card")
            card_rgb = (
                composite_rgb(card_hex, bg_rgb)
                if isinstance(card_hex, str) and HEX_ANY_RE.match(card_hex)
                else None
            )

            ratios_summary: list[str] = []

            def check_pair(name_label: str, fg_val: str | None, surface_name: str, surface_rgb: tuple[int, int, int], threshold: float, record: bool = False) -> None:
                if not isinstance(fg_val, str) or not HEX_ANY_RE.match(fg_val):
                    return
                fg_rgb = composite_rgb(fg_val, surface_rgb)
                ratio = contrast_ratio(fg_rgb, surface_rgb)
                if record:
                    ratios_summary.append(f"{name_label}={ratio:.2f}:1")
                if ratio < threshold:
                    errors.append(
                        f"{ctx} WCAG AA failure: {name_label} ({fg_val}) on {surface_name} "
                        f"is {ratio:.2f}:1 (required >= {threshold:.1f}:1)"
                    )

            check_pair("fg/bg", seeds.get("foreground"), "background", bg_rgb, 4.5, record=True)
            if card_rgb is not None:
                check_pair("fg/card", seeds.get("foreground"), "card", card_rgb, 4.5, record=True)
            if "primaryForeground" in seeds and "primary" in seeds:
                p_val = seeds["primary"]
                if isinstance(p_val, str) and HEX_OPAQUE_RE.match(p_val):
                    check_pair(
                        "primaryFg/primary",
                        seeds["primaryForeground"],
                        "primary",
                        parse_hex_rgba(p_val)[:3],
                        4.5,
                        record=True,
                    )

            accent_checks = [
                ("codeForeground", seeds.get("codeForeground")),
                ("link", seeds.get("link")),
                ("success", seeds.get("success")),
                ("warning", seeds.get("warning")),
                ("error", seeds.get("error")),
                ("syntax.comment", syntax.get("comment")),
            ]
            for token_name, token_val in accent_checks:
                if token_val is None:
                    continue
                check_pair(
                    f"{token_name}/bg",
                    token_val,
                    "background",
                    bg_rgb,
                    3.0,
                    record=False,
                )
                if card_rgb is not None:
                    check_pair(
                        f"{token_name}/card",
                        token_val,
                        "card",
                        card_rgb,
                        3.0,
                        record=(token_name == "syntax.comment"),
                    )

            notes.append(f"  {label} ({mode}, {size} B): " + ", ".join(ratios_summary))

        # Wallpapers
        wallpapers = theme.get("wallpapers", {})
        if not isinstance(wallpapers, dict):
            errors.append(f"{ctx} 'wallpapers' must be a JSON object")
            wallpapers = {}

        for surface, cfg in wallpapers.items():
            w_ctx = f"{ctx} wallpapers.{surface}"
            if surface not in ALLOWED_WALLPAPER_SURFACES:
                warnings.append(f"{w_ctx}: unknown surface (expected one of {sorted(ALLOWED_WALLPAPER_SURFACES)})")
                continue
            if not isinstance(cfg, dict):
                errors.append(f"{w_ctx}: must be a JSON object")
                continue
            if "rendering" in cfg and cfg["rendering"] not in ALLOWED_RENDERING_MODES:
                errors.append(f"{w_ctx}: rendering must be 'auto' or 'pixelated' (got {cfg['rendering']!r})")
            if "opacity" in cfg:
                op = cfg["opacity"]
                if isinstance(op, bool) or not isinstance(op, (int, float)) or not (0 < op <= 1):
                    errors.append(f"{w_ctx}: opacity must be a number in (0, 1] (got {op!r})")

            w_path = resolve_plugin_asset(plugin_dir, cfg.get("src", ""), errors, w_ctx)
            if w_path is None:
                continue

            ext = w_path.suffix.lower()
            if ext == ".gif":
                errors.append(
                    f"{w_ctx}: .gif wallpapers are not supported by Antigravity "
                    f"(use animated .webp or .svg; store preview GIFs in previews/{slug}/)"
                )
                continue
            if ext not in ALLOWED_WALLPAPER_EXTS:
                errors.append(
                    f"{w_ctx}: unsupported wallpaper format '{ext}' "
                    f"(allowed: {sorted(ALLOWED_WALLPAPER_EXTS)})"
                )
                continue

            asset_size = w_path.stat().st_size
            if ext == ".svg":
                if asset_size > MAX_SVG_BYTES:
                    errors.append(
                        f"{w_ctx}: SVG size {asset_size} bytes exceeds 512 KiB limit ({MAX_SVG_BYTES})"
                    )
                validate_svg_file(
                    w_path,
                    require_reduced_motion=True,
                    errors=errors,
                    ctx=w_ctx,
                    warnings=warnings,
                    is_wallpaper=True,
                )
                notes.append(f"  wallpaper {surface}: {cfg['src']} ({asset_size} B, SVG OK)")
            else:
                if asset_size > MAX_RASTER_BYTES:
                    errors.append(
                        f"{w_ctx}: raster size {asset_size} bytes exceeds 4 MiB limit ({MAX_RASTER_BYTES})"
                    )
                notes.append(f"  wallpaper {surface}: {cfg['src']} ({asset_size} B, raster OK)")

    # Repository documentation & preview consistency
    doc_path = DOCS_THEMES_DIR / f"{slug}.md"
    if not doc_path.is_file():
        errors.append(f"[{slug}] Missing theme documentation: docs/themes/{slug}.md")

    palette_svg = PREVIEWS_DIR / slug / "palette.svg"
    if not palette_svg.is_file():
        errors.append(
            f"[{slug}] Missing generated preview card: previews/{slug}/palette.svg "
            f"(run: python3 scripts/generate-previews.py)"
        )
    else:
        validate_svg_file(
            palette_svg,
            require_reduced_motion=False,
            errors=errors,
            ctx=f"[{slug}] previews/{slug}/palette.svg",
        )

    if slug not in readme_text:
        errors.append(f"[{slug}] Theme slug '{slug}' is not referenced in root README.md")

    return notes


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []

    if not THEMES_DIR.is_dir():
        print(f"ERROR: Missing themes directory: {THEMES_DIR}", file=sys.stderr)
        return 1

    readme_text = README_PATH.read_text(encoding="utf-8") if README_PATH.is_file() else ""
    if not README_PATH.is_file():
        errors.append("Missing root README.md")

    plugin_dirs = sorted(p for p in THEMES_DIR.iterdir() if p.is_dir())
    if not plugin_dirs:
        errors.append("No theme plugin directories found in themes/")

    seen_plugin_names: dict[str, Path] = {}
    seen_presets: dict[tuple[str, str], str] = {}

    print(f"Validating {len(plugin_dirs)} theme plugin(s) in themes/...\n")
    for plugin_dir in plugin_dirs:
        before_errs = len(errors)
        notes = validate_plugin(
            plugin_dir,
            seen_plugin_names,
            seen_presets,
            readme_text,
            errors,
            warnings,
        )
        status = "PASS" if len(errors) == before_errs else "FAIL"
        print(f"[{status}] {plugin_dir.name}")
        for line in notes:
            print(line)

    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print(f"  - {w}")

    if errors:
        print(f"\nValidation FAILED with {len(errors)} error(s):", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print(f"\nValidation PASSED ({len(plugin_dirs)} plugin(s), {len(warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
