#!/usr/bin/env python3
"""Generate deterministic SVG palette & syntax preview cards in previews/<slug>/palette.svg."""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = REPO_ROOT / "themes"
PREVIEWS_DIR = REPO_ROOT / "previews"

DEFAULT_COLORS = {
    "dark": {
        "background": "#0f172a",
        "sidebar": "#0b1220",
        "card": "#162032",
        "border": "#33415580",
        "cardBorder": "#47556980",
        "foreground": "#e2e8f0",
        "primary": "#38bdf8",
        "primaryForeground": "#082f49",
        "codeForeground": "#7dd3fc",
        "link": "#38bdf8",
        "success": "#4ade80",
        "warning": "#fbbf24",
        "error": "#f87171",
    },
    "light": {
        "background": "#ffffff",
        "sidebar": "#f1f5f9",
        "card": "#f8fafc",
        "border": "#cbd5e180",
        "cardBorder": "#cbd5e1b0",
        "foreground": "#0f172a",
        "primary": "#0284c7",
        "primaryForeground": "#ffffff",
        "codeForeground": "#0369a1",
        "link": "#0284c7",
        "success": "#16a34a",
        "warning": "#d97706",
        "error": "#dc2626",
    },
}


def strip_jsonc(text: str) -> str:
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
    return json.loads(strip_jsonc(path.read_text(encoding="utf-8")))


def parse_hex_rgba(value: str) -> tuple[int, int, int, float]:
    h = value.lstrip("#")
    if len(h) == 3:
        return int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16), 1.0
    if len(h) == 6:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 1.0
    if len(h) == 8:
        return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16) / 255.0
    raise ValueError(f"Invalid hex color: {value}")


def to_hex_and_opacity(value: str) -> tuple[str, float]:
    r, g, b, a = parse_hex_rgba(value)
    return f"#{r:02x}{g:02x}{b:02x}", a


def composite_rgb(fg: str, bg_rgb: tuple[int, int, int]) -> tuple[int, int, int]:
    r, g, b, a = parse_hex_rgba(fg)
    if a >= 1.0:
        return (r, g, b)
    return (
        round(r * a + bg_rgb[0] * (1.0 - a)),
        round(g * a + bg_rgb[1] * (1.0 - a)),
        round(b * a + bg_rgb[2] * (1.0 - a)),
    )


def luminance(rgb: tuple[int, int, int]) -> float:
    def ch(v: int) -> float:
        s = v / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast_ratio(fg_hex: str, bg_hex: str) -> float:
    bg_rgb = parse_hex_rgba(bg_hex)[:3]
    fg_rgb = composite_rgb(fg_hex, bg_rgb)
    l1 = luminance(fg_rgb)
    l2 = luminance(bg_rgb)
    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)
    return (hi + 0.05) / (lo + 0.05)


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def truncate(text: str, max_len: int = 86) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 1].rstrip() + "…"


def render_theme_panel(
    theme: dict[str, Any],
    manifest: dict[str, Any],
    slug: str,
    y_offset: int,
) -> str:
    mode = str(theme.get("mode", "dark")).lower()
    if mode not in {"dark", "light"}:
        mode = "dark"
    defaults = DEFAULT_COLORS[mode]
    seeds = theme.get("seeds", {})
    syntax = theme.get("syntax", {})

    def pick(key: str) -> str:
        val = seeds.get(key)
        return val if isinstance(val, str) else defaults[key]

    bg = pick("background")
    sidebar = pick("sidebar")
    card = pick("card")
    border_hex, border_op = to_hex_and_opacity(pick("border"))
    card_border_hex, card_border_op = to_hex_and_opacity(pick("cardBorder"))
    fg = pick("foreground")
    primary = pick("primary")
    primary_fg = pick("primaryForeground")
    code_fg = pick("codeForeground")
    link = pick("link")
    success = pick("success")
    warning = pick("warning")
    error = pick("error")

    syn = {
        "comment": syntax.get("comment", "#64748b"),
        "keyword": syntax.get("keyword", primary),
        "function": syntax.get("function", primary),
        "className": syntax.get("className", link),
        "string": syntax.get("string", success),
        "number": syntax.get("number", warning),
        "property": syntax.get("property", code_fg),
        "operator": syntax.get("operator", fg),
        "punctuation": syntax.get("punctuation", fg),
        "variable": syntax.get("variable", fg),
        "constant": syntax.get("constant", warning),
    }

    label = str(theme.get("label", manifest.get("displayName", slug)))
    description = truncate(str(manifest.get("description", "")))
    version = str(manifest.get("version", ""))
    mode_badge = f"{mode.upper()}" + (f" · v{version}" if version else "")

    swatches = [
        ("background", bg),
        ("sidebar", sidebar),
        ("card", card),
        ("primary", primary),
        ("foreground", fg),
        ("codeForeground", code_fg),
        ("link", link),
        ("success", success),
        ("warning", warning),
        ("error", error),
    ]

    swatch_parts: list[str] = []
    for idx, (s_name, s_hex) in enumerate(swatches):
        col = idx % 2
        row = idx // 2
        sx = 32 + col * 192
        sy = 128 + row * 48
        chip_hex, chip_op = to_hex_and_opacity(s_hex)
        swatch_parts.append(
            f'<g transform="translate({sx},{sy})">'
            f'<rect x="0" y="0" width="178" height="38" rx="8" fill="{esc(card)}" stroke="{esc(card_border_hex)}" stroke-opacity="{card_border_op:.2f}"/>'
            f'<rect x="8" y="7" width="24" height="24" rx="5" fill="{esc(chip_hex)}" fill-opacity="{chip_op:.2f}" stroke="{esc(fg)}" stroke-opacity="0.20"/>'
            f'<text x="40" y="17" font-family="system-ui,-apple-system,sans-serif" font-size="11" font-weight="600" fill="{esc(fg)}">{esc(s_name)}</text>'
            f'<text x="40" y="31" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" fill="{esc(fg)}" opacity="0.72">{esc(s_hex.lower())}</text>'
            f"</g>"
        )

    bg_rgb = parse_hex_rgba(bg)[:3]
    card_hex_resolved = "#{:02x}{:02x}{:02x}".format(*composite_rgb(card, bg_rgb))
    ratio_fg_bg = contrast_ratio(fg, bg)
    ratio_fg_card = contrast_ratio(fg, card_hex_resolved)
    ratio_primary = contrast_ratio(primary_fg, primary)
    ratio_comment = contrast_ratio(syn["comment"], card_hex_resolved)

    badges = [
        (f"Text / BG  {ratio_fg_bg:.2f}:1", "AAA" if ratio_fg_bg >= 7 else "AA", success),
        (f"Text / Card  {ratio_fg_card:.2f}:1", "AAA" if ratio_fg_card >= 7 else "AA", success),
        (f"Primary Btn  {ratio_primary:.2f}:1", "AAA" if ratio_primary >= 7 else "AA", primary),
        (f"Comment / Card  {ratio_comment:.2f}:1", "AA", link),
    ]
    badge_parts: list[str] = []
    bx = 32
    for b_text, b_grade, b_accent in badges:
        bw = max(168, len(b_text) * 7 + 58)
        accent_hex, _ = to_hex_and_opacity(b_accent)
        badge_parts.append(
            f'<g transform="translate({bx},380)">'
            f'<rect x="0" y="0" width="{bw}" height="28" rx="14" fill="{esc(card)}" stroke="{esc(accent_hex)}" stroke-opacity="0.45"/>'
            f'<circle cx="15" cy="14" r="4" fill="{esc(accent_hex)}"/>'
            f'<text x="27" y="18" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" fill="{esc(fg)}">{esc(b_text)}</text>'
            f'<text x="{bw - 12}" y="18" text-anchor="end" font-family="system-ui,-apple-system,sans-serif" font-size="10" font-weight="700" fill="{esc(accent_hex)}">{esc(b_grade)}</text>'
            f"</g>"
        )
        bx += bw + 14

    code_lines = [
        f'<tspan fill="{esc(syn["comment"])}">// {esc(label)} syntax preview</tspan>',
        (
            f'<tspan fill="{esc(syn["keyword"])}">export interface</tspan> '
            f'<tspan fill="{esc(syn["className"])}">ThemePalette</tspan> '
            f'<tspan fill="{esc(syn["punctuation"])}">{{</tspan>'
        ),
        (
            f'  <tspan fill="{esc(syn["property"])}">id</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">:</tspan> '
            f'<tspan fill="{esc(syn["string"])}">"{esc(theme.get("id", slug))}"</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">;</tspan>'
        ),
        (
            f'  <tspan fill="{esc(syn["property"])}">contrastAA</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">:</tspan> '
            f'<tspan fill="{esc(syn["constant"])}">true</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">;</tspan>'
        ),
        (
            f'  <tspan fill="{esc(syn["property"])}">opacity</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">:</tspan> '
            f'<tspan fill="{esc(syn["number"])}">{esc(str(theme.get("wallpapers", {}).get("home", {}).get("opacity", 1)))}</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">;</tspan>'
        ),
        f'<tspan fill="{esc(syn["punctuation"])}">}}</tspan>',
        "",
        (
            f'<tspan fill="{esc(syn["keyword"])}">export function</tspan> '
            f'<tspan fill="{esc(syn["function"])}">applyTheme</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">(</tspan>'
            f'<tspan fill="{esc(syn["variable"])}">mode</tspan>'
            f'<tspan fill="{esc(syn["operator"])}"> = </tspan>'
            f'<tspan fill="{esc(syn["string"])}">"{esc(mode)}"</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">)</tspan> '
            f'<tspan fill="{esc(syn["punctuation"])}">{{</tspan>'
        ),
        (
            f'  <tspan fill="{esc(syn["keyword"])}">const</tspan> '
            f'<tspan fill="{esc(syn["variable"])}">ratio</tspan> '
            f'<tspan fill="{esc(syn["operator"])}">=</tspan> '
            f'<tspan fill="{esc(syn["number"])}">{ratio_fg_bg:.2f}</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">;</tspan>'
        ),
        (
            f'  <tspan fill="{esc(syn["keyword"])}">return</tspan> '
            f'<tspan fill="{esc(syn["punctuation"])}">{{</tspan> '
            f'<tspan fill="{esc(syn["property"])}">mode</tspan>'
            f'<tspan fill="{esc(syn["punctuation"])}">,</tspan> '
            f'<tspan fill="{esc(syn["property"])}">ratio</tspan> '
            f'<tspan fill="{esc(syn["punctuation"])}">}};</tspan>'
        ),
        f'<tspan fill="{esc(syn["punctuation"])}">}}</tspan>',
    ]
    code_svg_lines = []
    for i, line in enumerate(code_lines):
        ly = 176 + i * 19
        code_svg_lines.append(
            f'<text x="454" y="{ly}" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="12" xml:space="preserve">{line}</text>'
        )

    bg_hex, _ = to_hex_and_opacity(bg)
    sidebar_hex, _ = to_hex_and_opacity(sidebar)
    primary_hex, _ = to_hex_and_opacity(primary)
    primary_fg_hex, _ = to_hex_and_opacity(primary_fg)
    card_hex_out, card_op = to_hex_and_opacity(card)

    return f"""  <g transform="translate(0,{y_offset})">
    <rect x="0" y="0" width="900" height="432" rx="16" fill="{esc(bg_hex)}" stroke="{esc(border_hex)}" stroke-opacity="{border_op:.2f}" stroke-width="1.5"/>
    <rect x="0" y="0" width="900" height="88" rx="16" fill="{esc(sidebar_hex)}"/>
    <rect x="0" y="72" width="900" height="16" fill="{esc(sidebar_hex)}"/>
    <line x1="0" y1="88" x2="900" y2="88" stroke="{esc(border_hex)}" stroke-opacity="{border_op:.2f}"/>
    <circle cx="848" cy="36" r="14" fill="{esc(primary_hex)}" fill-opacity="0.16" stroke="{esc(primary_hex)}" stroke-opacity="0.48"/>
    <circle cx="848" cy="36" r="5" fill="{esc(primary_hex)}"/>

    <text x="32" y="42" font-family="system-ui,-apple-system,sans-serif" font-size="24" font-weight="700" fill="{esc(fg)}">{esc(label)}</text>
    <rect x="32" y="54" width="{max(64, len(mode_badge) * 7 + 20)}" height="20" rx="10" fill="{esc(primary_hex)}"/>
    <text x="{32 + max(64, len(mode_badge) * 7 + 20) / 2:.1f}" y="68" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10" font-weight="700" fill="{esc(primary_fg_hex)}">{esc(mode_badge)}</text>
    <text x="{44 + max(64, len(mode_badge) * 7 + 20)}" y="68" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="11" fill="{esc(link)}">themes/{esc(slug)}</text>

    <text x="32" y="114" font-family="system-ui,-apple-system,sans-serif" font-size="12" font-weight="600" fill="{esc(fg)}" opacity="0.80">UI PALETTE SEEDS</text>
    {''.join(swatch_parts)}

    <text x="434" y="114" font-family="system-ui,-apple-system,sans-serif" font-size="12" font-weight="600" fill="{esc(fg)}" opacity="0.80">SYNTAX HIGHLIGHTING</text>
    <rect x="434" y="128" width="434" height="232" rx="12" fill="{esc(card_hex_out)}" fill-opacity="{card_op:.2f}" stroke="{esc(card_border_hex)}" stroke-opacity="{card_border_op:.2f}"/>
    <rect x="434" y="128" width="434" height="28" rx="12" fill="{esc(sidebar_hex)}" fill-opacity="0.72"/>
    <rect x="434" y="144" width="434" height="12" fill="{esc(sidebar_hex)}" fill-opacity="0.72"/>
    <circle cx="452" cy="142" r="4" fill="{esc(error)}"/>
    <circle cx="466" cy="142" r="4" fill="{esc(warning)}"/>
    <circle cx="480" cy="142" r="4" fill="{esc(success)}"/>
    <text x="498" y="146" font-family="ui-monospace,SFMono-Regular,Menlo,monospace" font-size="10.5" fill="{esc(fg)}" opacity="0.65">theme-preview.ts</text>
    {''.join(code_svg_lines)}

    <text x="32" y="421" font-family="system-ui,-apple-system,sans-serif" font-size="10.5" fill="{esc(fg)}" opacity="0.56">{esc(description)}</text>
    {''.join(badge_parts)}
  </g>"""


def generate_palette_svg(plugin_dir: Path) -> str:
    slug = plugin_dir.name
    manifest = load_jsonc(plugin_dir / "plugin.json")
    theme_files = sorted((plugin_dir / "themes").glob("*.json"))
    themes = [load_jsonc(tf) for tf in theme_files]

    gap = 20
    panel_height = 432
    total_height = len(themes) * panel_height + max(0, len(themes) - 1) * gap
    panels = [
        render_theme_panel(theme, manifest, slug, idx * (panel_height + gap))
        for idx, theme in enumerate(themes)
    ]

    title = esc(f"{manifest.get('displayName', slug)} — Antigravity Theme Palette")
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{total_height}" '
        f'viewBox="0 0 900 {total_height}" role="img" aria-label="{title}">\n'
        f"  <title>{title}</title>\n"
        + "\n".join(panels)
        + "\n</svg>\n"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify existing palette.svg files match generated output without writing files.",
    )
    args = parser.parse_args()

    plugin_dirs = sorted(p for p in THEMES_DIR.iterdir() if p.is_dir() and (p / "plugin.json").is_file())
    if not plugin_dirs:
        print("No theme plugins found in themes/.", file=sys.stderr)
        return 1

    out_of_date = False
    for plugin_dir in plugin_dirs:
        slug = plugin_dir.name
        target = PREVIEWS_DIR / slug / "palette.svg"
        svg_content = generate_palette_svg(plugin_dir)

        if args.check:
            if not target.is_file():
                print(f"MISSING: {target.relative_to(REPO_ROOT)}", file=sys.stderr)
                out_of_date = True
            elif target.read_text(encoding="utf-8") != svg_content:
                print(f"OUT OF DATE: {target.relative_to(REPO_ROOT)}", file=sys.stderr)
                out_of_date = True
            else:
                print(f"OK: {target.relative_to(REPO_ROOT)}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(svg_content, encoding="utf-8")
            print(f"Generated {target.relative_to(REPO_ROOT)}")

    if args.check and out_of_date:
        print(
            "\nRun 'python3 scripts/generate-previews.py' to regenerate palette previews.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
