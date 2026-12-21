#!/usr/bin/env python3
"""Render Antigravity 2.0 desktop, split-pane, and mobile Remote views for visual audits."""

from __future__ import annotations

import argparse
import base64
import concurrent.futures
import html
import json
import mimetypes
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageChops, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
THEMES_DIR = REPO_ROOT / "themes"
PROTO_ROOT = REPO_ROOT / ".tmp" / "proto"
DEFAULT_AUDIT_ROOT = REPO_ROOT / ".tmp" / "visual-audit"

BROWSER_CANDIDATES = (
    "chromium",
    "google-chrome-stable",
    "google-chrome",
    "brave",
    "brave-browser",
)

DEFAULT_TOKENS = {
    "dark": {
        "background": "#0f172a",
        "sidebar": "#0b1220",
        "sidebarStrong": "#070d18",
        "card": "#162032",
        "cardStrong": "#1c2a42",
        "border": "#33415580",
        "borderStrong": "#47556999",
        "cardBorder": "#47556980",
        "cardBorderStrong": "#64748bb0",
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
        "sidebarStrong": "#e2e8f0",
        "card": "#f8fafc",
        "cardStrong": "#eef2f6",
        "border": "#cbd5e180",
        "borderStrong": "#94a3b8b0",
        "cardBorder": "#cbd5e1b0",
        "cardBorderStrong": "#94a3b8cc",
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

DEFAULT_SYNTAX = {
    "dark": {
        "comment": "#7c8fa6",
        "keyword": "#c084fc",
        "function": "#38bdf8",
        "string": "#4ade80",
        "number": "#fbbf24",
        "property": "#93c5fd",
        "operator": "#7dd3fc",
        "punctuation": "#94a3b8",
    },
    "light": {
        "comment": "#64748b",
        "keyword": "#7c3aed",
        "function": "#0284c7",
        "string": "#15803d",
        "number": "#b45309",
        "property": "#1d4ed8",
        "operator": "#0369a1",
        "punctuation": "#475569",
    },
}

MIME_OVERRIDES = {
    ".svg": "image/svg+xml",
    ".webp": "image/webp",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
}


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
    return json.loads(strip_jsonc(path.read_text(encoding="utf-8")))


def find_browser() -> str:
    for candidate in BROWSER_CANDIDATES:
        resolved = shutil.which(candidate)
        if resolved:
            return resolved
    raise SystemExit(
        "ERROR: No Chromium-based browser found. Install chromium, google-chrome, or brave."
    )


def parse_hex_rgb(value: str) -> tuple[int, int, int]:
    h = value.lstrip("#")
    if len(h) == 3:
        return (int(h[0] * 2, 16), int(h[1] * 2, 16), int(h[2] * 2, 16))
    if len(h) in (6, 8):
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    raise ValueError(f"Invalid hex color: {value}")


def hex_to_css_rgba(value: str, alpha: float) -> str:
    r, g, b = parse_hex_rgb(value)
    return f"rgba({r}, {g}, {b}, {alpha:.2f})"


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def ch(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    return 0.2126 * ch(rgb[0]) + 0.7152 * ch(rgb[1]) + 0.0722 * ch(rgb[2])


def contrast_ratio_lum(l1: float, l2: float) -> float:
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def asset_to_data_uri(plugin_dir: Path, cfg: dict[str, Any] | None) -> tuple[str, float, str] | None:
    if not isinstance(cfg, dict) or not cfg.get("src"):
        return None
    asset_path = (plugin_dir / cfg["src"]).resolve()
    if not asset_path.is_file() or not asset_path.is_relative_to(plugin_dir.resolve()):
        return None
    ext = asset_path.suffix.lower()
    mime = MIME_OVERRIDES.get(ext) or mimetypes.guess_type(asset_path.name)[0] or "application/octet-stream"
    b64 = base64.b64encode(asset_path.read_bytes()).decode("ascii")
    opacity = cfg.get("opacity", 1.0)
    try:
        opacity = float(opacity)
        if not (0 < opacity <= 1):
            opacity = 1.0
    except (TypeError, ValueError):
        opacity = 1.0
    rendering = "pixelated" if cfg.get("rendering") == "pixelated" else "auto"
    return f"data:{mime};base64,{b64}", opacity, rendering


def build_tokens(theme: dict[str, Any]) -> tuple[str, dict[str, str], dict[str, str]]:
    mode = str(theme.get("mode", "dark")).lower()
    if mode not in ("dark", "light"):
        mode = "dark"
    tokens = dict(DEFAULT_TOKENS[mode])
    seeds = theme.get("seeds", {}) if isinstance(theme.get("seeds"), dict) else {}
    for k, v in seeds.items():
        if isinstance(v, str) and v.startswith("#"):
            tokens[k] = v
    if "sidebarStrong" not in seeds:
        tokens["sidebarStrong"] = tokens["sidebar"]
    if "cardStrong" not in seeds:
        tokens["cardStrong"] = tokens["card"]
    if "borderStrong" not in seeds:
        tokens["borderStrong"] = tokens["border"]
    if "cardBorderStrong" not in seeds:
        tokens["cardBorderStrong"] = tokens["cardBorder"]

    syntax = dict(DEFAULT_SYNTAX[mode])
    raw_syntax = theme.get("syntax", {}) if isinstance(theme.get("syntax"), dict) else {}
    for k, v in raw_syntax.items():
        if isinstance(v, str) and v.startswith("#"):
            syntax[k] = v
    return mode, tokens, syntax


def render_html(
    *,
    browser: str,
    html_path: Path,
    out_png: Path,
    width: int,
    height: int,
    virtual_time_ms: int = 1800,
) -> None:
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        f"--virtual-time-budget={virtual_time_ms}",
        f"--window-size={width},{height}",
        f"--screenshot={out_png}",
        html_path.resolve().as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
    if res.returncode != 0 or not out_png.is_file():
        raise RuntimeError(
            f"Chromium failed rendering {out_png.name} (code {res.returncode}):\n{res.stderr.strip()}"
        )


def common_head(bg: str, fg: str) -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 100%; height: 100%; overflow: hidden;
    background: {bg}; color: {fg};
    font-family: "Inter", "Cantarell", "Noto Sans", system-ui, -apple-system, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  code, pre, .mono {{
    font-family: "JetBrains Mono", "Fira Code", "Adwaita Mono", ui-monospace, monospace;
  }}
</style>
</head>"""


def make_home_html(
    *,
    label: str,
    mode: str,
    t: dict[str, str],
    home_asset: tuple[str, float, str] | None,
    mobile: bool = False,
) -> str:
    pill_bg = hex_to_css_rgba(t["card"], 0.72 if mode == "dark" else 0.78)
    muted_fg = hex_to_css_rgba(t["foreground"], 0.62)
    wp_html = ""
    if home_asset:
        uri, op, rend = home_asset
        wp_html = f"""
  <img src="{uri}" alt="" style="
    position: fixed; inset: 0; width: 100%; height: 100%;
    object-fit: cover; object-position: center; opacity: {op};
    image-rendering: {rend}; pointer-events: none;
    -webkit-mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
    mask-image: linear-gradient(to bottom, rgba(0,0,0,1) 0%, rgba(0,0,0,1) 12%, rgba(0,0,0,0.60) 35%, rgba(0,0,0,0.25) 55%, rgba(0,0,0,0.07) 72%, rgba(0,0,0,0) 85%, rgba(0,0,0,0) 100%);
  " />"""

    if mobile:
        topbar = f"""
  <div style="position:fixed;top:0;left:0;right:0;z-index:5;display:flex;align-items:center;justify-content:space-between;padding:14px 16px;">
    <div style="display:flex;align-items:center;gap:8px;padding:6px 12px;border-radius:999px;background:{pill_bg};border:1px solid {t['border']};backdrop-filter:blur(10px);font-size:12px;font-weight:500;">
      <span style="width:7px;height:7px;border-radius:50%;background:{t['success']};display:inline-block;"></span>
      <span>Remote · Desktop</span>
    </div>
    <div style="padding:6px 10px;border-radius:999px;background:{pill_bg};border:1px solid {t['border']};font-size:11px;color:{muted_fg};">22:40</div>
  </div>"""
        content = f"""
  <div style="position:relative;z-index:3;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;padding:24px 16px 26px;gap:14px;">
    <div style="margin-bottom:24px;padding:10px 18px;border-radius:999px;background:{pill_bg};border:1px solid {t['cardBorder']};backdrop-filter:blur(14px);font-size:16px;font-weight:600;letter-spacing:-0.01em;">
      Good evening — {html.escape(label)}
    </div>
    <div style="width:100%;padding:14px 14px 14px 16px;border-radius:18px;background:{t['card']};border:1px solid {t['cardBorder']};box-shadow:0 8px 28px rgba(0,0,0,0.28);display:flex;align-items:center;justify-content:space-between;gap:10px;">
      <span style="font-size:14px;color:{muted_fg};">Message agent...</span>
      <span style="padding:9px 15px;border-radius:12px;background:{t['primary']};color:{t['primaryForeground']};font-size:13px;font-weight:600;">Send</span>
    </div>
    <div style="display:flex;gap:8px;width:100%;justify-content:center;font-size:11px;color:{muted_fg};">
      <span style="padding:5px 10px;border-radius:999px;background:{hex_to_css_rgba(t['card'], 0.7)};border:1px solid {t['border']};">/plan</span>
      <span style="padding:5px 10px;border-radius:999px;background:{hex_to_css_rgba(t['card'], 0.7)};border:1px solid {t['border']};">Attach</span>
      <span style="padding:5px 10px;border-radius:999px;background:{hex_to_css_rgba(t['card'], 0.7)};border:1px solid {t['border']};">Voice</span>
    </div>
  </div>"""
    else:
        topbar = ""
        content = f"""
  <div style="position:relative;z-index:3;height:100%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22px;padding:32px;">
    <div style="margin-top:42px;padding:11px 26px;border-radius:999px;background:{pill_bg};border:1px solid {t['cardBorder']};backdrop-filter:blur(14px);font-size:21px;font-weight:600;letter-spacing:-0.015em;box-shadow:0 10px 34px rgba(0,0,0,0.24);">
      Good evening — {html.escape(label)}
    </div>
    <div style="width:min(700px, 100%);padding:18px 20px;border-radius:18px;background:{t['card']};border:1px solid {t['cardBorder']};box-shadow:0 12px 38px rgba(0,0,0,0.28);display:flex;flex-direction:column;gap:16px;">
      <div style="font-size:14.5px;color:{muted_fg};">Ask Antigravity to plan, build, or inspect your workspace...</div>
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <div style="display:flex;gap:8px;font-size:12px;color:{muted_fg};">
          <span style="padding:5px 10px;border-radius:8px;border:1px solid {t['border']};">Gemini 4</span>
          <span style="padding:5px 10px;border-radius:8px;border:1px solid {t['border']};">@workspace</span>
        </div>
        <span style="padding:8px 18px;border-radius:10px;background:{t['primary']};color:{t['primaryForeground']};font-size:13px;font-weight:600;">Send</span>
      </div>
    </div>
  </div>"""

    return f"""{common_head(t['background'], t['foreground'])}
<body>
  {wp_html}
  {topbar}
  {content}
</body>
</html>
"""


def make_chat_html(
    *,
    label: str,
    mode: str,
    t: dict[str, str],
    syn: dict[str, str],
    chat_asset: tuple[str, float, str] | None,
    col_asset: tuple[str, float, str] | None,
    show_sidebar: bool = True,
    show_right_panel: bool = False,
    show_overview_panel: bool = False,
    strong_contrast: bool = False,
    mobile: bool = False,
    ui_free_probe: bool = False,
) -> str:
    sidebar_bg = t["sidebarStrong"] if strong_contrast else t["sidebar"]
    card_bg = t["cardStrong"] if strong_contrast else t["card"]
    border_c = t["borderStrong"] if strong_contrast else t["border"]
    card_border = t["cardBorderStrong"] if strong_contrast else t["cardBorder"]
    muted_fg = hex_to_css_rgba(t["foreground"], 0.65)
    code_bg = "rgba(255,255,255,0.045)" if mode == "dark" else "rgba(15,23,42,0.045)"
    code_border = hex_to_css_rgba(t["foreground"], 0.10)
    inline_bg = hex_to_css_rgba(t["codeForeground"], 0.10)

    chat_img = ""
    if chat_asset:
        uri, op, rend = chat_asset
        chat_img = (
            f'<img src="{uri}" alt="" style="position:absolute;inset:0;width:100%;height:100%;'
            f'object-fit:cover;object-position:center;opacity:{op};image-rendering:{rend};pointer-events:none;" />'
        )

    col_img = ""
    if col_asset:
        uri, op, rend = col_asset
        if mobile:
            col_style = (
                "position:absolute;top:0;bottom:0;left:50%;transform:translateX(-50%);"
                "width:100%;height:100%;"
            )
        elif show_overview_panel:
            # Floating Overview Panel overlays the right (~304px); reading column + chatColumn shift left together
            col_style = (
                "position:absolute;top:0;bottom:0;left:calc((100% - 304px) / 2);transform:translateX(-50%);"
                "width:min(calc(720px + 6rem), calc(100% - 312px));height:100%;"
            )
        else:
            col_style = (
                "position:absolute;top:0;bottom:0;left:50%;transform:translateX(-50%);"
                "width:min(calc(720px + 6rem), 96%);height:100%;"
            )
        col_img = (
            f'<img src="{uri}" alt="" style="{col_style}'
            f'object-fit:fill;opacity:{op};image-rendering:{rend};pointer-events:none;" />'
        )

    veil = ""
    if strong_contrast:
        veil = f'<div style="position:absolute;inset:0;background:{hex_to_css_rgba(t["background"], 0.55)};pointer-events:none;"></div>'

    if ui_free_probe:
        return f"""{common_head(t['background'], t['foreground'])}
<body>
  <div style="position:relative;width:100%;height:100%;overflow:hidden;">
    {chat_img}
    {col_img}
    {veil}
  </div>
</body>
</html>
"""

    sidebar_html = ""
    if show_sidebar and not mobile:
        sidebar_html = f"""
  <aside style="width:236px;flex:0 0 236px;height:100%;background:{sidebar_bg};border-right:1px solid {border_c};padding:18px 14px;display:flex;flex-direction:column;gap:14px;z-index:4;">
    <div style="font-size:13px;font-weight:700;letter-spacing:-0.01em;padding:4px 8px;">Antigravity</div>
    <div style="padding:8px 10px;border-radius:10px;background:{card_bg};border:1px solid {card_border};font-size:12.5px;font-weight:500;">{html.escape(label)} Audit</div>
    <div style="padding:6px 10px;font-size:12px;color:{muted_fg};">Theme gallery polish</div>
    <div style="padding:6px 10px;font-size:12px;color:{muted_fg};">Mobile Remote check</div>
    <div style="margin-top:auto;padding:8px 10px;border-radius:10px;border:1px solid {border_c};font-size:11.5px;color:{muted_fg};">Mode: {mode}</div>
  </aside>"""

    right_panel_html = ""
    if show_right_panel and not mobile:
        right_panel_html = f"""
  <aside style="width:320px;flex:0 0 320px;height:100%;background:{sidebar_bg};border-left:1px solid {border_c};padding:18px 16px;display:flex;flex-direction:column;gap:14px;z-index:4;">
    <div style="display:flex;align-items:center;justify-content:space-between;padding-bottom:10px;border-bottom:1px solid {border_c};">
      <span style="font-size:12.5px;font-weight:600;">Artifacts &amp; Files</span>
      <span style="font-size:11px;color:{muted_fg};">×</span>
    </div>
    <div style="padding:12px;border-radius:12px;background:{card_bg};border:1px solid {card_border};display:flex;flex-direction:column;gap:8px;font-size:12px;">
      <div style="font-weight:600;">Uploaded Media</div>
      <div style="color:{muted_fg};">media_reference_01.jpg</div>
      <div style="color:{muted_fg};">media_reference_02.png</div>
      <div style="color:{muted_fg};">media_reference_03.jpg</div>
      <div style="font-size:11px;color:{t['link']};">See all (10)</div>
    </div>
    <div style="padding:12px;border-radius:12px;background:{card_bg};border:1px solid {card_border};display:flex;flex-direction:column;gap:6px;font-size:12px;">
      <div style="font-weight:600;">Background Tasks</div>
      <div style="color:{muted_fg};display:flex;align-items:center;gap:6px;"><span style="width:6px;height:6px;border-radius:50%;background:{t['success']};"></span>visual-test.py ready</div>
    </div>
  </aside>"""

    overview_panel_html = ""
    if show_overview_panel and not mobile:
        ov_bg = hex_to_css_rgba(sidebar_bg, 0.94)
        overview_panel_html = f"""
    <aside style="position:absolute;top:14px;right:14px;width:276px;z-index:4;border-radius:14px;background:{ov_bg};border:1px solid {card_border};box-shadow:0 12px 34px rgba(0,0,0,0.34);backdrop-filter:blur(12px);padding:14px;display:flex;flex-direction:column;gap:8px;font-size:12.5px;">
      <div style="font-size:12px;font-weight:600;color:{muted_fg};padding:2px 6px;">Overview</div>
      <div style="padding:6px 8px;border-radius:8px;background:{card_bg};border:1px solid {card_border};font-weight:500;">Review</div>
      <div style="padding:5px 8px;color:{muted_fg};">Files</div>
      <div style="padding:5px 8px;color:{muted_fg};">Terminal</div>
      <div style="padding:5px 8px;color:{muted_fg};">Browser</div>
      <div style="padding:5px 8px;color:{muted_fg};">Plugins</div>
      <div style="border-top:1px solid {border_c};margin-top:4px;padding-top:8px;display:flex;justify-content:space-between;font-size:11.5px;color:{muted_fg};">
        <span>Subagents</span><span>2</span>
      </div>
      <div style="display:flex;justify-content:space-between;font-size:11.5px;color:{muted_fg};">
        <span>Background Tasks</span><span>4</span>
      </div>
    </aside>"""

    code_block = f"""
      <pre style="background:{code_bg};border:1px solid {code_border};border-radius:12px;padding:12px 14px;font-size:{'11.5px' if mobile else '12.5px'};line-height:1.55;overflow:hidden;"><code><span style="color:{syn['comment']}">// Verify wallpaper contrast on desktop &amp; mobile</span>
<span style="color:{syn['keyword']}">export function</span> <span style="color:{syn['function']}">auditTheme</span>(slug: <span style="color:{syn['property']}">string</span>) {{
  <span style="color:{syn['keyword']}">const</span> minContrast <span style="color:{syn['operator']}">=</span> <span style="color:{syn['number']}">4.5</span>;
  <span style="color:{syn['keyword']}">return</span> {{ slug, status: <span style="color:{syn['string']}">&quot;passed&quot;</span>, minContrast }};
}}</code></pre>"""

    if mobile:
        main_html = f"""
  <main style="position:relative;flex:1;height:100%;overflow:hidden;display:flex;flex-direction:column;">
    {chat_img}
    {col_img}
    {veil}
    <header style="position:relative;z-index:3;display:flex;align-items:center;justify-content:space-between;padding:12px 14px;border-bottom:1px solid {border_c};background:{hex_to_css_rgba(sidebar_bg, 0.78)};backdrop-filter:blur(10px);">
      <span style="font-size:13px;font-weight:600;">{html.escape(label)}</span>
      <span style="font-size:11px;color:{t['success']};display:flex;align-items:center;gap:5px;"><span style="width:6px;height:6px;border-radius:50%;background:{t['success']};"></span>Live</span>
    </header>
    <div style="position:relative;z-index:2;flex:1;padding:16px 14px;display:flex;flex-direction:column;gap:14px;overflow:hidden;">
      <div style="align-self:flex-end;max-width:86%;padding:10px 13px;border-radius:14px;background:{card_bg};border:1px solid {card_border};font-size:13px;line-height:1.45;">
        Check if this wallpaper stays calm and legible on my phone.
      </div>
      <div style="font-size:13.5px;line-height:1.58;">
        Assistant prose renders directly over the backdrop with no bubble. Inline <code style="color:{t['codeForeground']};background:{inline_bg};padding:1px 5px;border-radius:5px;font-size:12px;">chat.webp</code> and links like <span style="color:{t['link']};text-decoration:underline;">docs/themes</span> stay sharp.
      </div>
      {code_block}
      <div style="margin-top:auto;padding:12px;border-radius:14px;background:{card_bg};border:1px solid {card_border};display:flex;flex-direction:column;gap:10px;">
        <div style="font-size:12px;font-weight:600;">Run visual validation check?</div>
        <div style="display:flex;gap:8px;">
          <span style="flex:1;text-align:center;padding:9px;border-radius:10px;background:{t['primary']};color:{t['primaryForeground']};font-size:12.5px;font-weight:600;">Approve</span>
          <span style="flex:1;text-align:center;padding:9px;border-radius:10px;border:1px solid {border_c};font-size:12.5px;color:{muted_fg};">Reject</span>
        </div>
      </div>
      <div style="padding:11px 12px 11px 14px;border-radius:16px;background:{card_bg};border:1px solid {card_border};display:flex;align-items:center;justify-content:space-between;">
        <span style="font-size:13px;color:{muted_fg};">Reply...</span>
        <span style="padding:7px 13px;border-radius:10px;background:{t['primary']};color:{t['primaryForeground']};font-size:12px;font-weight:600;">Send</span>
      </div>
    </div>
  </main>"""
    else:
        col_pad = "24px" if not show_sidebar else "36px"
        stream_pad = f"34px 332px 22px 28px" if show_overview_panel else f"34px {col_pad} 22px"
        main_html = f"""
  <main style="position:relative;flex:1;height:100%;overflow:hidden;display:flex;flex-direction:column;">
    {chat_img}
    {col_img}
    {veil}
    {overview_panel_html}
    <div style="position:relative;z-index:2;flex:1;display:flex;flex-direction:column;align-items:center;padding:{stream_pad};overflow:hidden;">
      <div style="width:min(720px, 100%);display:flex;flex-direction:column;gap:20px;flex:1;">
        <div style="align-self:flex-end;max-width:78%;padding:12px 16px;border-radius:16px;background:{card_bg};border:1px solid {card_border};font-size:14px;line-height:1.5;">
          Can you audit contrast and layout spacing across desktop, split pane, and mobile Remote?
        </div>
        <div style="font-size:14.5px;line-height:1.68;">
          Assistant prose renders directly over the wallpaper stack without an opaque bubble. Checking inline code <code style="color:{t['codeForeground']};background:{inline_bg};padding:2px 6px;border-radius:6px;font-size:13px;">wallpapers.chat</code> and docs links such as <span style="color:{t['link']};text-decoration:underline;">docs/ai-agent-guide.md</span> ensures strong legibility even over ambient layers.
        </div>
        {code_block}
        <div style="display:flex;gap:10px;font-size:12px;font-weight:600;">
          <span style="padding:4px 10px;border-radius:999px;background:{hex_to_css_rgba(t['success'], 0.14)};color:{t['success']};border:1px solid {hex_to_css_rgba(t['success'], 0.32)};">PASS AA</span>
          <span style="padding:4px 10px;border-radius:999px;background:{hex_to_css_rgba(t['warning'], 0.14)};color:{t['warning']};border:1px solid {hex_to_css_rgba(t['warning'], 0.32)};">Review mobile</span>
          <span style="padding:4px 10px;border-radius:999px;background:{hex_to_css_rgba(t['error'], 0.14)};color:{t['error']};border:1px solid {hex_to_css_rgba(t['error'], 0.32)};">0 errors</span>
        </div>
        <div style="margin-top:auto;padding:15px 18px;border-radius:16px;background:{card_bg};border:1px solid {card_border};display:flex;align-items:center;justify-content:space-between;box-shadow:0 8px 28px rgba(0,0,0,0.22);">
          <span style="font-size:13.5px;color:{muted_fg};">Message Antigravity...</span>
          <span style="padding:8px 16px;border-radius:10px;background:{t['primary']};color:{t['primaryForeground']};font-size:12.5px;font-weight:600;">Send</span>
        </div>
      </div>
    </div>
  </main>"""

    return f"""{common_head(t['background'], t['foreground'])}
<body style="display:flex;flex-direction:row;">
  {sidebar_html}
  {main_html}
  {right_panel_html}
</body>
</html>
"""


def analyze_reading_zone(probe_png: Path, fg_hex: str, mode: str, box: tuple[float, float, float, float]) -> dict[str, float]:
    img = Image.open(probe_png).convert("RGB")
    w, h = img.size
    crop = img.crop((int(w * box[0]), int(h * box[1]), int(w * box[2]), int(h * box[3])))
    # Downsample for fast, representative statistics
    small = crop.resize((120, 120), Image.Resampling.BILINEAR)
    lums = [relative_luminance(px) for px in small.get_flattened_data()]
    lums_sorted = sorted(lums)
    avg_lum = statistics.fmean(lums)
    std_lum = statistics.pstdev(lums)
    p95 = lums_sorted[min(len(lums_sorted) - 1, int(len(lums_sorted) * 0.95))]
    p05 = lums_sorted[int(len(lums_sorted) * 0.05)]
    fg_lum = relative_luminance(parse_hex_rgb(fg_hex))
    worst_bg = p95 if mode == "dark" else p05
    return {
        "avg_lum": avg_lum,
        "std_lum": std_lum,
        "worst_bg_lum": worst_bg,
        "avg_contrast": contrast_ratio_lum(fg_lum, avg_lum),
        "worst_contrast": contrast_ratio_lum(fg_lum, worst_bg),
    }


def analyze_mobile_hero(mobile_home_png: Path) -> dict[str, float]:
    img = Image.open(mobile_home_png).convert("RGB")
    w, h = img.size
    hero = img.crop((0, int(h * 0.06), w, int(h * 0.42))).resize((96, 96), Image.Resampling.BILINEAR)
    lums = [relative_luminance(px) for px in hero.get_flattened_data()]
    return {
        "avg_lum": statistics.fmean(lums),
        "std_lum": statistics.pstdev(lums),
    }


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/noto/NotoSans-SemiBold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def build_contact_sheet(entries: list[tuple[str, Path]], out_path: Path, bg_hex: str) -> None:
    count = len(entries)
    if count <= 2:
        cols, rows = max(1, count), 1
        cell_w, cell_h = 760, 460
    elif count <= 6:
        cols = 3 if count > 4 else 2
        rows = (count + cols - 1) // cols
        cell_w, cell_h = 640, 390
    else:
        cols = 4
        rows = (count + cols - 1) // cols
        cell_w, cell_h = 560, 340
    pad = 20
    header_h = 34
    canvas_w = pad + cols * (cell_w + pad)
    canvas_h = pad + rows * (cell_h + header_h + pad)
    base_rgb = parse_hex_rgb(bg_hex)
    sheet_bg = (max(8, base_rgb[0] // 2 + 8), max(10, base_rgb[1] // 2 + 10), max(14, base_rgb[2] // 2 + 14))
    sheet = Image.new("RGB", (canvas_w, canvas_h), sheet_bg)
    draw = ImageDraw.Draw(sheet)
    font = load_font(16)

    for idx, (title, img_path) in enumerate(entries):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + header_h + pad)
        draw.text((x + 4, y + 6), title, fill=(226, 232, 240), font=font)
        frame_y = y + header_h
        draw.rectangle([x, frame_y, x + cell_w, frame_y + cell_h], fill=(12, 16, 22), outline=(64, 78, 96), width=1)
        im = Image.open(img_path).convert("RGB")
        im.thumbnail((cell_w - 8, cell_h - 8), Image.Resampling.LANCZOS)
        ox = x + (cell_w - im.width) // 2
        oy = frame_y + (cell_h - im.height) // 2
        sheet.paste(im, (ox, oy))

    sheet.save(out_path, optimize=True)


def scrub_svg_animation(svg_text: str, time_s: float) -> str:
    """Pause SVG CSS animations and shift animation-delay deterministically to time_s seconds."""
    time_re = re.compile(r"([+-]?(?:\d+\.?\d*|\.\d+))(ms|s)\b")

    def shift_delay_in_rule(block: str) -> str:
        # Handle explicit animation-delay declarations inside the rule
        def repl_delay(m: re.Match[str]) -> str:
            val_str = m.group(1)
            tm = time_re.search(val_str)
            if tm:
                num = float(tm.group(1))
                base = num / 1000.0 if tm.group(2) == "ms" else num
            else:
                base = 0.0
            return f"animation-delay: {base - time_s:.4f}s !important;"

        if re.search(r"\banimation-delay\s*:", block):
            return re.sub(r"\banimation-delay\s*:\s*([^;!}]+)(?:!important)?\s*;", repl_delay, block)

        # Handle shorthand animation: <name> <duration> [timing] [delay] ...
        def repl_anim(m: re.Match[str]) -> str:
            prefix = m.group(1)
            raw_val = m.group(2).strip()
            if raw_val.startswith("none"):
                return m.group(0)
            parts = raw_val.split(",")
            new_delays: list[str] = []
            for part in parts:
                times = list(time_re.finditer(part))
                # First time token is duration, second time token (if present) is delay
                if len(times) >= 2:
                    num = float(times[1].group(1))
                    base = num / 1000.0 if times[1].group(2) == "ms" else num
                else:
                    base = 0.0
                new_delays.append(f"{base - time_s:.4f}s")
            delay_decl = ", ".join(new_delays)
            return f"{prefix}{raw_val}; animation-delay: {delay_decl} !important;"

        return re.sub(r"(\banimation\s*:\s*)([^;!}]+)(?:!important)?\s*;", repl_anim, block)

    def transform_style(match: re.Match[str]) -> str:
        css = match.group(1)
        # Skip modifying rules inside @keyframes or @media (prefers-reduced-motion: reduce)
        out: list[str] = []
        i = 0
        n = len(css)
        while i < n:
            brace = css.find("{", i)
            if brace == -1:
                out.append(css[i:])
                break
            header = css[i:brace]
            # Find matching closing brace
            depth = 1
            j = brace + 1
            while j < n and depth > 0:
                if css[j] == "{":
                    depth += 1
                elif css[j] == "}":
                    depth -= 1
                j += 1
            body = css[brace + 1 : j - 1]
            hdr_lower = header.lower()
            if "@keyframes" in hdr_lower or "prefers-reduced-motion" in hdr_lower:
                out.append(css[i:j])
            elif "@media" in hdr_lower:
                # Recurse lightly into regular @media blocks
                inner_out: list[str] = []
                k = 0
                m_len = len(body)
                while k < m_len:
                    ib = body.find("{", k)
                    if ib == -1:
                        inner_out.append(body[k:])
                        break
                    id_depth = 1
                    p = ib + 1
                    while p < m_len and id_depth > 0:
                        if body[p] == "{":
                            id_depth += 1
                        elif body[p] == "}":
                            id_depth -= 1
                        p += 1
                    ibody = body[ib + 1 : p - 1]
                    inner_out.append(body[k : ib + 1] + shift_delay_in_rule(ibody) + "}")
                    k = p
                out.append(header + "{" + "".join(inner_out) + "}")
            else:
                out.append(header + "{" + shift_delay_in_rule(body) + "}")
            i = j

        pause_rule = "\n    * { animation-play-state: paused !important; }\n  "
        return f"<style>{''.join(out)}{pause_rule}</style>"

    return re.sub(r"<style>(.*?)</style>", transform_style, svg_text, count=1, flags=re.DOTALL)


def build_filmstrip(entries: list[tuple[str, Path]], out_path: Path, bg_hex: str) -> None:
    """Build a 4x2 timestamped filmstrip PNG from up to 8 animation frames."""
    cols, rows = 4, 2
    cell_w, cell_h = 440, 248
    pad = 16
    header_h = 28
    canvas_w = pad + cols * (cell_w + pad)
    canvas_h = pad + rows * (cell_h + header_h + pad)
    base_rgb = parse_hex_rgb(bg_hex)
    sheet_bg = (max(8, base_rgb[0] // 2 + 6), max(10, base_rgb[1] // 2 + 8), max(14, base_rgb[2] // 2 + 12))
    sheet = Image.new("RGB", (canvas_w, canvas_h), sheet_bg)
    draw = ImageDraw.Draw(sheet)
    font = load_font(14)

    for idx, (title, img_path) in enumerate(entries[: cols * rows]):
        r, c = divmod(idx, cols)
        x = pad + c * (cell_w + pad)
        y = pad + r * (cell_h + header_h + pad)
        draw.text((x + 4, y + 5), title, fill=(226, 232, 240), font=font)
        frame_y = y + header_h
        draw.rectangle([x, frame_y, x + cell_w, frame_y + cell_h], fill=(10, 14, 20), outline=(64, 78, 96), width=1)
        im = Image.open(img_path).convert("RGB")
        im.thumbnail((cell_w - 4, cell_h - 4), Image.Resampling.LANCZOS)
        ox = x + (cell_w - im.width) // 2
        oy = frame_y + (cell_h - im.height) // 2
        sheet.paste(im, (ox, oy))

    sheet.save(out_path, optimize=True)


def render_animation_audit(
    *,
    browser: str,
    slug: str,
    theme_id: str,
    label: str,
    mode: str,
    tokens: dict[str, str],
    syntax: dict[str, str],
    surface: str,
    svg_path: Path,
    opacity: float,
    rendering: str,
    col_asset: tuple[str, float, str] | None,
    out_dir: Path,
    prefix: str,
    duration_s: float,
    num_frames: int,
    keep_html: bool,
) -> list[str]:
    """Deterministically scrub CSS animations, capture frames in parallel, and build MP4 + filmstrip."""
    warnings: list[str] = []
    svg_text = svg_path.read_text(encoding="utf-8")
    if "@keyframes" not in svg_text:
        return warnings

    frames_dir = out_dir / f"{prefix}_anim_{surface}_frames"
    if frames_dir.exists():
        shutil.rmtree(frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)

    num_frames = max(8, num_frames)
    duration_s = max(1.0, duration_s)
    fps = max(4, round(num_frames / duration_s))
    step_s = duration_s / num_frames

    def render_one(idx: int) -> tuple[int, float, Path]:
        t_s = idx * step_s
        scrubbed = scrub_svg_animation(svg_text, t_s)
        b64 = base64.b64encode(scrubbed.encode("utf-8")).decode("ascii")
        uri = f"data:image/svg+xml;base64,{b64}"
        if surface == "chat":
            doc = make_chat_html(
                label=label,
                mode=mode,
                t=tokens,
                syn=syntax,
                chat_asset=(uri, opacity, rendering),
                col_asset=col_asset,
                show_sidebar=True,
                mobile=False,
            )
            w, h = 960, 600
        else:
            doc = make_home_html(
                label=label,
                mode=mode,
                t=tokens,
                home_asset=(uri, opacity, rendering),
                mobile=False,
            )
            w, h = 960, 540
        hp = frames_dir / f"frame_{idx:03d}.html"
        op = frames_dir / f"frame_{idx:03d}.png"
        hp.write_text(doc, encoding="utf-8")
        render_html(browser=browser, html_path=hp, out_png=op, width=w, height=h, virtual_time_ms=200)
        return idx, t_s, op

    print(f"  capturing {num_frames} '{surface}' animation frames over {duration_s:.1f}s ({fps} fps)...")
    results: list[tuple[int, float, Path]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(render_one, i) for i in range(num_frames)]
        for fut in concurrent.futures.as_completed(futs):
            results.append(fut.result())
    results.sort(key=lambda item: item[0])

    # Compute real frame-to-frame pixel deltas
    diffs: list[float] = []
    prev_im = Image.open(results[0][2]).convert("RGB").resize((320, 180), Image.Resampling.BILINEAR)
    for _, _, fp in results[1:]:
        cur_im = Image.open(fp).convert("RGB").resize((320, 180), Image.Resampling.BILINEAR)
        diff = ImageChops.difference(prev_im, cur_im)
        px = list(diff.get_flattened_data())
        diffs.append(sum((r + g + b) / 3.0 for r, g, b in px) / len(px))
        prev_im = cur_im

    mean_diff = statistics.fmean(diffs) if diffs else 0.0
    max_diff = max(diffs) if diffs else 0.0
    print(f"    Animation motion check ({surface}): meanFrameDiff={mean_diff:.3f}, maxFrameDiff={max_diff:.3f}")
    if max_diff < 0.05:
        warnings.append(
            f"[{slug}/{theme_id}] {surface} animation appears nearly frozen (maxFrameDiff={max_diff:.3f} < 0.05)"
        )

    # Assemble 4x2 filmstrip PNG using 8 evenly spaced frames
    strip_indices = [round(i * (num_frames - 1) / 7) for i in range(8)]
    strip_entries = [(f"t={results[idx][1]:.2f}s", results[idx][2]) for idx in strip_indices]
    filmstrip_path = out_dir / f"{prefix}animation-{surface}-filmstrip.png"
    build_filmstrip(strip_entries, filmstrip_path, tokens["background"])
    print(f"  saved {filmstrip_path.name}")

    # Encode MP4 via ffmpeg if available
    ffmpeg_bin = shutil.which("ffmpeg")
    if ffmpeg_bin:
        mp4_path = out_dir / f"{prefix}animation-{surface}.mp4"
        cmd = [
            ffmpeg_bin,
            "-y",
            "-loglevel",
            "error",
            "-framerate",
            str(fps),
            "-i",
            str(frames_dir / "frame_%03d.png"),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "22",
            "-movflags",
            "+faststart",
            str(mp4_path),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode == 0 and mp4_path.is_file():
            print(f"  saved {mp4_path.name} ({mp4_path.stat().st_size} B)")
        else:
            warnings.append(f"[{slug}/{theme_id}] ffmpeg failed encoding {surface} MP4: {res.stderr.strip()}")
    else:
        warnings.append(f"[{slug}/{theme_id}] ffmpeg not found; skipped MP4 encoding (filmstrip still generated)")

    if not keep_html:
        shutil.rmtree(frames_dir, ignore_errors=True)

    return warnings


def audit_theme_variant(
    *,
    browser: str,
    slug: str,
    plugin_dir: Path,
    theme_path: Path,
    out_dir: Path,
    multi_variant: bool,
    profile: str,
    frames: bool,
    animate: bool,
    anim_duration: float,
    anim_frames: int,
    anim_surface: str,
    keep_html: bool,
) -> list[str]:
    theme = load_jsonc(theme_path)
    theme_id = str(theme.get("id", theme_path.stem))
    label = str(theme.get("label", theme_id))
    mode, tokens, syntax = build_tokens(theme)
    wallpapers = theme.get("wallpapers", {}) if isinstance(theme.get("wallpapers"), dict) else {}

    home_asset = asset_to_data_uri(plugin_dir, wallpapers.get("home"))
    chat_asset = asset_to_data_uri(plugin_dir, wallpapers.get("chat"))
    col_asset = asset_to_data_uri(plugin_dir, wallpapers.get("chatColumn"))

    prefix = f"{theme_id}-" if multi_variant else ""
    html_dir = out_dir / "_html"
    html_dir.mkdir(parents=True, exist_ok=True)
    warnings: list[str] = []

    if profile == "prototype":
        views = [
            (
                f"{prefix}01-desktop-home",
                "Desktop Home (1600x900)",
                1600,
                900,
                make_home_html(label=label, mode=mode, t=tokens, home_asset=home_asset, mobile=False),
            ),
            (
                f"{prefix}02-desktop-chat",
                "Desktop Chat (1440x900)",
                1440,
                900,
                make_chat_html(label=label, mode=mode, t=tokens, syn=syntax, chat_asset=chat_asset, col_asset=col_asset),
            ),
        ]
        home_frame_stem = f"{prefix}01-desktop-home"
        mobile_home_stem: str | None = None
    elif profile == "responsive":
        views = [
            (
                f"{prefix}01-ultrawide-home",
                "Ultrawide Home (2560x1080)",
                2560,
                1080,
                make_home_html(label=label, mode=mode, t=tokens, home_asset=home_asset, mobile=False),
            ),
            (
                f"{prefix}02-ultrawide-chat",
                "Ultrawide Chat (2560x1080)",
                2560,
                1080,
                make_chat_html(label=label, mode=mode, t=tokens, syn=syntax, chat_asset=chat_asset, col_asset=col_asset),
            ),
            (
                f"{prefix}03-desktop-home",
                "Desktop Home (1600x900)",
                1600,
                900,
                make_home_html(label=label, mode=mode, t=tokens, home_asset=home_asset, mobile=False),
            ),
            (
                f"{prefix}04-desktop-chat",
                "Desktop Chat (1440x900)",
                1440,
                900,
                make_chat_html(label=label, mode=mode, t=tokens, syn=syntax, chat_asset=chat_asset, col_asset=col_asset),
            ),
            (
                f"{prefix}05-desktop-chat-overview",
                "Overview Panel Open (1440x900)",
                1440,
                900,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    show_overview_panel=True,
                ),
            ),
            (
                f"{prefix}06-laptop-chat",
                "Compact Laptop Chat (1280x800)",
                1280,
                800,
                make_chat_html(label=label, mode=mode, t=tokens, syn=syntax, chat_asset=chat_asset, col_asset=col_asset),
            ),
            (
                f"{prefix}07-split-chat-panel",
                "Split Chat + Side Panel (1120x900)",
                1120,
                900,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    show_sidebar=False,
                    show_right_panel=True,
                ),
            ),
            (
                f"{prefix}08-tablet-home",
                "Tablet / Narrow Home (768x1024)",
                768,
                1024,
                make_home_html(label=label, mode=mode, t=tokens, home_asset=home_asset, mobile=False),
            ),
            (
                f"{prefix}09-tablet-chat",
                "Tablet / Narrow Chat (768x1024)",
                768,
                1024,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    show_sidebar=False,
                ),
            ),
            (
                f"{prefix}10-desktop-chat-strong",
                "Strong Contrast Chat (1440x900)",
                1440,
                900,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    strong_contrast=True,
                ),
            ),
            (
                f"{prefix}11-mobile-home",
                "Mobile Remote Home (390x844)",
                390,
                844,
                make_home_html(label=label, mode=mode, t=tokens, home_asset=home_asset, mobile=True),
            ),
            (
                f"{prefix}12-mobile-chat",
                "Mobile Remote Chat (390x844)",
                390,
                844,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    show_sidebar=False,
                    mobile=True,
                ),
            ),
        ]
        home_frame_stem = f"{prefix}03-desktop-home"
        mobile_home_stem = f"{prefix}11-mobile-home"
    else:
        views = [
            (
                f"{prefix}01-desktop-home",
                "Desktop Home (1600x900)",
                1600,
                900,
                make_home_html(label=label, mode=mode, t=tokens, home_asset=home_asset, mobile=False),
            ),
            (
                f"{prefix}02-desktop-chat",
                "Desktop Chat (1440x900)",
                1440,
                900,
                make_chat_html(label=label, mode=mode, t=tokens, syn=syntax, chat_asset=chat_asset, col_asset=col_asset),
            ),
            (
                f"{prefix}03-desktop-chat-split",
                "Split Chat + Side Panel (1120x900)",
                1120,
                900,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    show_sidebar=False,
                    show_right_panel=True,
                ),
            ),
            (
                f"{prefix}04-desktop-chat-strong",
                "Strong Contrast Chat (1440x900)",
                1440,
                900,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    strong_contrast=True,
                ),
            ),
            (
                f"{prefix}05-mobile-home",
                "Mobile Remote Home (390x844)",
                390,
                844,
                make_home_html(label=label, mode=mode, t=tokens, home_asset=home_asset, mobile=True),
            ),
            (
                f"{prefix}06-mobile-chat",
                "Mobile Remote Chat (390x844)",
                390,
                844,
                make_chat_html(
                    label=label,
                    mode=mode,
                    t=tokens,
                    syn=syntax,
                    chat_asset=chat_asset,
                    col_asset=col_asset,
                    show_sidebar=False,
                    mobile=True,
                ),
            ),
        ]
        home_frame_stem = f"{prefix}01-desktop-home"
        mobile_home_stem = f"{prefix}05-mobile-home"

    print(f"Rendering {slug}/{theme_path.name} ({mode}, profile={profile}) -> {out_dir}")

    def render_view(idx_view: tuple[int, tuple[str, str, int, int, str]]) -> tuple[int, str, Path, int, int]:
        idx, (stem, title, w, h, doc) = idx_view
        hp = html_dir / f"{stem}.html"
        op = out_dir / f"{stem}.png"
        hp.write_text(doc, encoding="utf-8")
        render_html(browser=browser, html_path=hp, out_png=op, width=w, height=h)
        return idx, title, op, w, h

    rendered_indexed: list[tuple[int, str, Path, int, int]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(render_view, iv) for iv in enumerate(views)]
        for fut in concurrent.futures.as_completed(futs):
            rendered_indexed.append(fut.result())
    rendered_indexed.sort(key=lambda item: item[0])

    rendered: list[tuple[str, Path]] = []
    for _, title, op, w, h in rendered_indexed:
        rendered.append((title, op))
        print(f"  saved {op.name} ({w}x{h})")

    contact_path = out_dir / f"{prefix}contact-sheet.png"
    build_contact_sheet(rendered, contact_path, tokens["background"])
    print(f"  saved {contact_path.name}")

    # UI-free backdrop probes for reading-zone contrast and noise audit
    probe_specs: list[tuple[str, str, int, int, tuple[float, float, float, float], dict[str, Any]]] = [
        (
            "desk",
            "Desktop  chat reading zone",
            1440,
            900,
            (0.28, 0.14, 0.72, 0.78),
            {},
        ),
    ]
    if profile == "responsive":
        probe_specs.extend(
            [
                (
                    "overview",
                    "Overview chat reading zone",
                    1204,
                    900,
                    (0.08, 0.14, 0.67, 0.78),
                    {"show_overview_panel": True},
                ),
                (
                    "tablet",
                    "Tablet   chat reading zone",
                    768,
                    1024,
                    (0.08, 0.14, 0.92, 0.76),
                    {},
                ),
            ]
        )
    if profile in ("standard", "responsive"):
        probe_specs.append(
            (
                "mob",
                "Mobile   chat reading zone",
                390,
                844,
                (0.06, 0.14, 0.94, 0.72),
                {"mobile": True},
            )
        )

    probe_pngs: list[Path] = []

    def run_probe(spec: tuple[str, str, int, int, tuple[float, float, float, float], dict[str, Any]]) -> tuple[str, str, dict[str, float], Path]:
        key, desc, pw, ph, box, kwargs = spec
        p_html = html_dir / f"{prefix}_probe-chat-{key}.html"
        p_png = out_dir / f"{prefix}_probe-chat-{key}.png"
        p_html.write_text(
            make_chat_html(
                label=label,
                mode=mode,
                t=tokens,
                syn=syntax,
                chat_asset=chat_asset,
                col_asset=col_asset,
                ui_free_probe=True,
                **kwargs,
            ),
            encoding="utf-8",
        )
        render_html(browser=browser, html_path=p_html, out_png=p_png, width=pw, height=ph)
        stats = analyze_reading_zone(p_png, tokens["foreground"], mode, box)
        return key, desc, stats, p_png

    probe_results: dict[str, tuple[str, dict[str, float], Path]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futs = [pool.submit(run_probe, spec) for spec in probe_specs]
        for fut in concurrent.futures.as_completed(futs):
            key, desc, stats, p_png = fut.result()
            probe_results[key] = (desc, stats, p_png)
            probe_pngs.append(p_png)

    print("\n  Visual metrics:")
    for key, _, _, _, _, _ in probe_specs:
        desc, stats, _ = probe_results[key]
        print(
            f"    {desc}: avgContrast={stats['avg_contrast']:.2f}:1, "
            f"worstContrast(p95/p05)={stats['worst_contrast']:.2f}:1, noiseStd={stats['std_lum']:.4f}"
        )
        label_short = desc.strip()
        if stats["worst_contrast"] < 4.5:
            warnings.append(
                f"[{slug}/{theme_id}] {label_short} worst-case contrast is {stats['worst_contrast']:.2f}:1 (< 4.5:1)"
            )
        if stats["std_lum"] > 0.045:
            warnings.append(
                f"[{slug}/{theme_id}] {label_short} noiseStd={stats['std_lum']:.4f} is high (> 0.045); center may distract prose"
            )

    if mobile_home_stem:
        hero_stats = analyze_mobile_hero(out_dir / f"{mobile_home_stem}.png")
        print(
            f"    Mobile   home hero (y 6-42%): avgLum={hero_stats['avg_lum']:.4f}, detailStd={hero_stats['std_lum']:.4f}"
        )

    if frames and home_asset and wallpapers.get("home", {}).get("src", "").lower().endswith(".svg"):
        f0 = out_dir / f"{prefix}frame-t0.png"
        f1 = out_dir / f"{prefix}frame-t1.png"
        home_html = html_dir / f"{home_frame_stem}.html"
        render_html(browser=browser, html_path=home_html, out_png=f0, width=800, height=450, virtual_time_ms=500)
        render_html(browser=browser, html_path=home_html, out_png=f1, width=800, height=450, virtual_time_ms=4500)
        im0 = Image.open(f0).convert("RGB")
        im1 = Image.open(f1).convert("RGB")
        diff = ImageChops.difference(im0, im1)
        px = list(diff.get_flattened_data())
        mean_diff = sum((r + g + b) / 3.0 for r, g, b in px) / len(px)
        print(f"    SVG animation check (t=0.5s vs t=4.5s): meanPixelDiff={mean_diff:.3f}")
        if mean_diff < 0.02:
            print("    (note: headless --virtual-time-budget may advance CSS animations inside <img> SVGs minimally; use --animate for deterministic scrubbing)")

    if animate:
        target_surfaces = ("home", "chat") if anim_surface == "both" else (anim_surface,)
        for surf in target_surfaces:
            asset_tuple = home_asset if surf == "home" else chat_asset
            cfg = wallpapers.get(surf) if isinstance(wallpapers.get(surf), dict) else None
            if asset_tuple and cfg and str(cfg.get("src", "")).lower().endswith(".svg"):
                svg_path = (plugin_dir / cfg["src"]).resolve()
                if svg_path.is_file() and svg_path.is_relative_to(plugin_dir.resolve()):
                    warnings.extend(
                        render_animation_audit(
                            browser=browser,
                            slug=slug,
                            theme_id=theme_id,
                            label=label,
                            mode=mode,
                            tokens=tokens,
                            syntax=syntax,
                            surface=surf,
                            svg_path=svg_path,
                            opacity=asset_tuple[1],
                            rendering=asset_tuple[2],
                            col_asset=col_asset,
                            out_dir=out_dir,
                            prefix=prefix,
                            duration_s=anim_duration,
                            num_frames=anim_frames,
                            keep_html=keep_html,
                        )
                    )

    if not keep_html:
        shutil.rmtree(html_dir, ignore_errors=True)
        for p_png in probe_pngs:
            p_png.unlink(missing_ok=True)

    return warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Render Antigravity 2.0 desktop, Overview Panel, split-pane, tablet, and mobile Remote previews for visual auditing."
    )
    parser.add_argument("slug", nargs="?", help="Theme slug under themes/<slug>/ (or .tmp/proto/<slug>/ with --proto)")
    parser.add_argument("--all", action="store_true", help="Render all themes in themes/")
    parser.add_argument(
        "--profile",
        choices=["prototype", "standard", "responsive"],
        default="standard",
        help="Viewport matrix profile: prototype (2 fast desktop views), standard (6 views, default), responsive (12 fluid views incl. Overview Panel)",
    )
    parser.add_argument("--proto", action="store_true", help="Load theme from gitignored prototype sandbox .tmp/proto/<slug>/")
    parser.add_argument("--plugin-dir", type=Path, help="Explicit plugin directory path (overrides themes/<slug>/)")
    parser.add_argument("--frames", action="store_true", help="Capture t=0.5s and t=4.5s SVG animation frames")
    parser.add_argument("--animate", action="store_true", help="Deterministically scrub animated SVG Home wallpaper into MP4 + 4x2 filmstrip PNG")
    parser.add_argument("--anim-duration", type=float, default=6.0, help="Seconds of animation to sample with --animate (default: 6.0)")
    parser.add_argument("--anim-frames", type=int, default=24, help="Number of frames to capture with --animate (default: 24)")
    parser.add_argument("--anim-surface", choices=["home", "chat", "both"], default="home", help="Which animated SVG surface(s) to record with --animate (default: home)")
    parser.add_argument("--keep-html", action="store_true", help="Keep intermediate HTML files and probe PNGs")
    parser.add_argument("--output-dir", type=Path, help="Custom output directory (defaults to .tmp/visual-audit/<slug>)")
    args = parser.parse_args()

    if not args.all and not args.slug and not args.plugin_dir:
        parser.error("Provide a theme <slug>, --plugin-dir, or --all.")
    if args.all and (args.proto or args.plugin_dir):
        parser.error("Do not combine --all with --proto or --plugin-dir.")

    browser = find_browser()

    targets: list[tuple[str, Path, Path]] = []
    if args.plugin_dir:
        pdir = args.plugin_dir.resolve()
        slug = args.slug or pdir.name
        out_dir = args.output_dir or (DEFAULT_AUDIT_ROOT / slug)
        targets.append((slug, pdir, out_dir))
    elif args.proto:
        slug = args.slug
        pdir = PROTO_ROOT / slug
        out_dir = args.output_dir or (DEFAULT_AUDIT_ROOT / f"{slug}-proto")
        targets.append((slug, pdir, out_dir))
    elif args.all:
        for p in sorted(THEMES_DIR.iterdir()):
            if p.is_dir():
                targets.append((p.name, p, DEFAULT_AUDIT_ROOT / p.name))
    else:
        slug = args.slug
        pdir = THEMES_DIR / slug
        out_dir = args.output_dir or (DEFAULT_AUDIT_ROOT / slug)
        targets.append((slug, pdir, out_dir))

    all_warnings: list[str] = []
    for slug, plugin_dir, out_dir in targets:
        if not plugin_dir.is_dir():
            print(f"ERROR: Theme directory not found: {plugin_dir}", file=sys.stderr)
            return 1
        theme_files = sorted((plugin_dir / "themes").glob("*.json"))
        if not theme_files:
            print(f"ERROR: No theme JSON files found in {plugin_dir / 'themes'}", file=sys.stderr)
            return 1
        out_dir.mkdir(parents=True, exist_ok=True)
        multi = len(theme_files) > 1
        for tf in theme_files:
            all_warnings.extend(
                audit_theme_variant(
                    browser=browser,
                    slug=slug,
                    plugin_dir=plugin_dir,
                    theme_path=tf,
                    out_dir=out_dir,
                    multi_variant=multi,
                    profile=args.profile,
                    frames=args.frames,
                    animate=args.animate,
                    anim_duration=args.anim_duration,
                    anim_frames=args.anim_frames,
                    anim_surface=args.anim_surface,
                    keep_html=args.keep_html,
                )
            )
        print()

    if all_warnings:
        print("Visual audit warnings:")
        for w in all_warnings:
            print(f"  - {w}")
    else:
        print("Visual audit complete (0 warnings).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
