#!/usr/bin/env python3
"""Manage gitignored prototype sandboxes (.tmp/proto/<slug>) and responsive-preservation snapshots."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
THEMES_DIR = REPO_ROOT / "themes"
PROTO_ROOT = REPO_ROOT / ".tmp" / "proto"
SNAPSHOT_ROOT = PROTO_ROOT / "_snapshots"
DEFAULT_PLUGINS_DIR = Path(
    os.environ.get("ANTIGRAVITY_PLUGINS_DIR", str(Path.home() / ".gemini" / "config" / "plugins"))
)

SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
RESPONSIVE_HOOKS = (
    ".mobile-only",
    ".wide-only",
    ".col-ambient",
    ".reading-veil",
    ".desktop-only",
    ".tablet-only",
    ".ultrawide-only",
    "edge-mask-l",
    "edge-mask-r",
)


def validate_slug(slug: str) -> str:
    if not SLUG_RE.match(slug):
        raise SystemExit(f"ERROR: Invalid slug '{slug}'. Use lowercase kebab-case (a-z, 0-9, '-').")
    return slug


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


def slug_to_title(slug: str) -> str:
    return " ".join(part.capitalize() for part in slug.split("-"))


def rewrite_manifest_for_proto(plugin_dir: Path, slug: str) -> None:
    manifest_path = plugin_dir / "plugin.json"
    data = load_jsonc(manifest_path)
    data["name"] = f"{slug}-proto"
    display = str(data.get("displayName") or slug_to_title(slug))
    if not display.endswith("(Proto)"):
        data["displayName"] = f"{display} (Proto)"
    manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    themes_dir = plugin_dir / "themes"
    if themes_dir.is_dir():
        for tf in sorted(themes_dir.glob("*.json")):
            tdata = load_jsonc(tf)
            tid = str(tdata.get("id") or tf.stem)
            if not tid.endswith("-proto"):
                tdata["id"] = f"{tid}-proto"
            tlabel = str(tdata.get("label") or slug_to_title(slug))
            if not tlabel.endswith("(Proto)"):
                tdata["label"] = f"{tlabel} (Proto)"
            tf.write_text(json.dumps(tdata, indent=2) + "\n", encoding="utf-8")


def rewrite_manifest_for_release(plugin_dir: Path, slug: str) -> None:
    manifest_path = plugin_dir / "plugin.json"
    data = load_jsonc(manifest_path)
    data["name"] = slug
    display = str(data.get("displayName") or slug_to_title(slug))
    data["displayName"] = re.sub(r"\s*\(Proto\)$", "", display)
    manifest_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    themes_dir = plugin_dir / "themes"
    if themes_dir.is_dir():
        for tf in sorted(themes_dir.glob("*.json")):
            tdata = load_jsonc(tf)
            tid = str(tdata.get("id") or tf.stem)
            tdata["id"] = re.sub(r"-proto$", "", tid)
            tlabel = str(tdata.get("label") or slug_to_title(slug))
            tdata["label"] = re.sub(r"\s*\(Proto\)$", "", tlabel)
            tf.write_text(json.dumps(tdata, indent=2) + "\n", encoding="utf-8")


def scaffold_new_proto(dest: Path, slug: str, mode: str) -> None:
    title = slug_to_title(slug)
    (dest / "themes").mkdir(parents=True, exist_ok=True)
    (dest / "assets").mkdir(parents=True, exist_ok=True)

    manifest = {
        "name": f"{slug}-proto",
        "displayName": f"{title} (Proto)",
        "version": "0.1.0",
        "description": f"Desktop prototype for {title}.",
    }
    (dest / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if mode == "light":
        seeds = {
            "background": "#f4f6f4",
            "foreground": "#1e2924",
            "primary": "#3a7d6c",
            "primaryForeground": "#ffffff",
            "codeForeground": "#275d50",
            "sidebar": "#ebf0ec",
            "card": "#ffffff",
            "border": "#3a7d6c26",
            "cardBorder": "#3a7d6c30",
            "link": "#2c6e5e",
            "success": "#2e7d57",
            "warning": "#9a6b1f",
            "error": "#b54848",
        }
    else:
        seeds = {
            "background": "#0c1419",
            "foreground": "#dce6ea",
            "primary": "#64a8a3",
            "primaryForeground": "#071418",
            "codeForeground": "#8ec5c0",
            "sidebar": "#091014",
            "card": "#121e25",
            "border": "#64a8a324",
            "cardBorder": "#64a8a330",
            "link": "#7dc2bc",
            "success": "#6ec29c",
            "warning": "#d8b473",
            "error": "#d97a7a",
        }

    theme_json = {
        "id": f"{slug}-proto",
        "label": f"{title} (Proto)",
        "mode": mode,
        "seeds": seeds,
        "syntax": {},
        "wallpapers": {},
    }
    (dest / "themes" / f"{slug}.json").write_text(json.dumps(theme_json, indent=2) + "\n", encoding="utf-8")


def cmd_init(args: argparse.Namespace) -> int:
    slug = validate_slug(args.slug)
    src = THEMES_DIR / slug
    dest = PROTO_ROOT / slug

    if dest.exists():
        if not args.force:
            print(f"ERROR: Prototype sandbox already exists: {dest} (use --force to recreate)", file=sys.stderr)
            return 1
        shutil.rmtree(dest)

    PROTO_ROOT.mkdir(parents=True, exist_ok=True)
    if args.new:
        if src.exists() and not args.force:
            print(
                f"ERROR: themes/{slug} already exists. Omit --new to clone it safely, or pick a new slug.",
                file=sys.stderr,
            )
            return 1
        scaffold_new_proto(dest, slug, args.mode)
        print(f"Scaffolded new desktop prototype sandbox: {dest}")
    else:
        if not src.is_dir():
            print(f"ERROR: Source theme not found: {src} (use --new to scaffold a brand-new theme)", file=sys.stderr)
            return 1
        shutil.copytree(src, dest)
        rewrite_manifest_for_proto(dest, slug)
        print(f"Cloned themes/{slug} -> {dest} (original theme untouched)")

    print(f"Next: python3 scripts/visual-test.py {slug} --profile prototype --proto")
    return 0


def cmd_link(args: argparse.Namespace) -> int:
    slug = validate_slug(args.slug)
    src = (PROTO_ROOT / slug).resolve()
    if not src.is_dir():
        print(f"ERROR: Prototype sandbox not found: {src}", file=sys.stderr)
        return 1
    target_dir = Path(args.target).expanduser().resolve()
    target_dir.mkdir(parents=True, exist_ok=True)
    link_path = target_dir / f"{slug}-proto"
    if link_path.exists() or link_path.is_symlink():
        if not args.force:
            print(f"ERROR: Destination already exists: {link_path} (use --force to replace)", file=sys.stderr)
            return 1
        if link_path.is_symlink() or link_path.is_file():
            link_path.unlink()
        else:
            shutil.rmtree(link_path)
    link_path.symlink_to(src)
    print(f"Linked {link_path} -> {src}")
    return 0


def cmd_unlink(args: argparse.Namespace) -> int:
    slug = validate_slug(args.slug)
    target_dir = Path(args.target).expanduser().resolve()
    link_path = target_dir / f"{slug}-proto"
    if link_path.is_symlink():
        link_path.unlink()
        print(f"Removed symlink: {link_path}")
    elif link_path.exists():
        print(f"ERROR: Refusing to remove non-symlink directory: {link_path}", file=sys.stderr)
        return 1
    else:
        print(f"Not linked: {link_path} (skipped)")
    return 0


def extract_svg_responsive_fingerprint(svg_path: Path) -> dict[str, Any]:
    text = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(text)
    root_has_viewbox = "viewBox" in root.attrib

    media_queries: list[str] = []
    for m in re.finditer(r"@media\s*([^{]+)\{", text, flags=re.IGNORECASE):
        normalized = re.sub(r"\s+", " ", m.group(1)).strip()
        if normalized not in media_queries:
            media_queries.append(normalized)
    media_queries.sort()

    hooks = sorted(h for h in RESPONSIVE_HOOKS if h in text)
    nested_svgs = sum(
        1 for elem in list(root) if elem.tag.endswith("}svg") or elem.tag == "svg"
    )
    return {
        "root_has_viewbox": root_has_viewbox,
        "nested_svgs": nested_svgs,
        "media_queries": media_queries,
        "hooks": hooks,
    }


def collect_theme_fingerprint(slug: str) -> dict[str, Any]:
    theme_dir = THEMES_DIR / slug
    if not theme_dir.is_dir():
        raise SystemExit(f"ERROR: Theme directory not found: {theme_dir}")
    assets_dir = theme_dir / "assets"
    svgs: dict[str, Any] = {}
    if assets_dir.is_dir():
        for svg_file in sorted(assets_dir.glob("*.svg")):
            svgs[svg_file.name] = extract_svg_responsive_fingerprint(svg_file)
    return {"slug": slug, "svgs": svgs}


def cmd_snapshot(args: argparse.Namespace) -> int:
    slug = validate_slug(args.slug)
    fp = collect_theme_fingerprint(slug)
    SNAPSHOT_ROOT.mkdir(parents=True, exist_ok=True)
    snap_path = SNAPSHOT_ROOT / f"{slug}.json"
    snap_path.write_text(json.dumps(fp, indent=2) + "\n", encoding="utf-8")
    print(f"Saved responsive preservation snapshot: {snap_path} ({len(fp['svgs'])} SVGs)")
    return 0


def cmd_verify_preserved(args: argparse.Namespace) -> int:
    slug = validate_slug(args.slug)
    snap_path = SNAPSHOT_ROOT / f"{slug}.json"
    if not snap_path.is_file():
        print(f"ERROR: No snapshot found at {snap_path}. Run 'snapshot {slug}' before editing.", file=sys.stderr)
        return 1

    before = json.loads(snap_path.read_text(encoding="utf-8"))
    after = collect_theme_fingerprint(slug)
    regressions: list[str] = []

    for name, b_info in before.get("svgs", {}).items():
        if name not in after["svgs"]:
            regressions.append(f"{name}: SVG asset was deleted")
            continue
        a_info = after["svgs"][name]
        if not b_info["root_has_viewbox"] and a_info["root_has_viewbox"]:
            regressions.append(
                f"{name}: root <svg> gained a viewBox (breaks Chromium @media evaluation inside <img>)"
            )
        if b_info["nested_svgs"] > 0 and a_info["nested_svgs"] == 0:
            regressions.append(f"{name}: nested <svg> wrappers were removed")
        missing_media = sorted(set(b_info["media_queries"]) - set(a_info["media_queries"]))
        if missing_media:
            regressions.append(f"{name}: missing @media rules: {', '.join(missing_media)}")
        missing_hooks = sorted(set(b_info["hooks"]) - set(a_info["hooks"]))
        if missing_hooks:
            regressions.append(f"{name}: missing responsive hooks/masks: {', '.join(missing_hooks)}")

    if regressions:
        print("Responsive preservation check FAILED:", file=sys.stderr)
        for item in regressions:
            print(f"  - {item}", file=sys.stderr)
        return 1

    print(f"Responsive preservation check PASSED for themes/{slug}/ (all @media rules, hooks, and SVG wrappers intact).")
    return 0


def cmd_promote(args: argparse.Namespace) -> int:
    slug = validate_slug(args.slug)
    src = PROTO_ROOT / slug
    dest = THEMES_DIR / slug
    if not src.is_dir():
        print(f"ERROR: Prototype sandbox not found: {src}", file=sys.stderr)
        return 1
    if dest.exists() and not args.force:
        print(
            f"ERROR: themes/{slug} already exists. Merge approved edits carefully or pass --force after confirming responsive layers are intact.",
            file=sys.stderr,
        )
        return 1
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    rewrite_manifest_for_release(dest, slug)
    print(f"Promoted {src} -> {dest} (stripped -proto / (Proto) metadata)")
    print(f"Next: run theme-responsive workflow -> python3 scripts/visual-test.py {slug} --profile responsive")
    return 0


def cmd_clean(args: argparse.Namespace) -> int:
    slug = validate_slug(args.slug)
    target_dir = Path(args.target).expanduser().resolve()
    link_path = target_dir / f"{slug}-proto"
    if link_path.is_symlink():
        link_path.unlink()
        print(f"Removed symlink: {link_path}")

    proto_dir = PROTO_ROOT / slug
    if proto_dir.exists():
        shutil.rmtree(proto_dir)
        print(f"Removed prototype sandbox: {proto_dir}")
    else:
        print(f"No prototype sandbox at {proto_dir} (skipped)")

    snap_path = SNAPSHOT_ROOT / f"{slug}.json"
    if snap_path.is_file():
        snap_path.unlink()
        print(f"Removed snapshot: {snap_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Manage gitignored theme prototype sandboxes (.tmp/proto/<slug>) and responsive preservation guards."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Clone an existing theme or scaffold a new theme into .tmp/proto/<slug>/")
    p_init.add_argument("slug", help="Theme slug (lowercase kebab-case)")
    p_init.add_argument("--new", action="store_true", help="Scaffold a brand-new blank desktop prototype instead of cloning themes/<slug>/")
    p_init.add_argument("--mode", choices=["dark", "light"], default="dark", help="Color mode when using --new (default: dark)")
    p_init.add_argument("--force", action="store_true", help="Overwrite an existing sandbox")
    p_init.set_defaults(func=cmd_init)

    p_link = sub.add_parser("link", help="Symlink .tmp/proto/<slug>/ as <slug>-proto into Antigravity plugins dir")
    p_link.add_argument("slug")
    p_link.add_argument("--target", default=str(DEFAULT_PLUGINS_DIR), help="Plugins directory (default: ~/.gemini/config/plugins)")
    p_link.add_argument("--force", action="store_true", help="Replace existing symlink/path")
    p_link.set_defaults(func=cmd_link)

    p_unlink = sub.add_parser("unlink", help="Remove <slug>-proto symlink from Antigravity plugins dir")
    p_unlink.add_argument("slug")
    p_unlink.add_argument("--target", default=str(DEFAULT_PLUGINS_DIR), help="Plugins directory (default: ~/.gemini/config/plugins)")
    p_unlink.set_defaults(func=cmd_unlink)

    p_snap = sub.add_parser("snapshot", help="Record responsive rules/hooks of themes/<slug>/ before a surgical in-place tweak")
    p_snap.add_argument("slug")
    p_snap.set_defaults(func=cmd_snapshot)

    p_verify = sub.add_parser("verify-preserved", help="Verify zero responsive rules/hooks were lost during an in-place tweak")
    p_verify.add_argument("slug")
    p_verify.set_defaults(func=cmd_verify_preserved)

    p_promote = sub.add_parser("promote", help="Copy approved .tmp/proto/<slug>/ into themes/<slug>/ and strip (Proto) metadata")
    p_promote.add_argument("slug")
    p_promote.add_argument("--force", action="store_true", help="Overwrite existing themes/<slug>/")
    p_promote.set_defaults(func=cmd_promote)

    p_clean = sub.add_parser("clean", help="Delete .tmp/proto/<slug>/, its snapshot, and any <slug>-proto symlink")
    p_clean.add_argument("slug")
    p_clean.add_argument("--target", default=str(DEFAULT_PLUGINS_DIR), help="Plugins directory (default: ~/.gemini/config/plugins)")
    p_clean.set_defaults(func=cmd_clean)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
