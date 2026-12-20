#!/usr/bin/env bash
set -euo pipefail

# Antigravity Themes installer (Linux-first, works with Bash/Zsh/Fish users).
# Never reads or modifies ~/.gemini/config/config.json.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
THEMES_DIR="${REPO_ROOT}/themes"
TARGET_DIR="${ANTIGRAVITY_PLUGINS_DIR:-${HOME}/.gemini/config/plugins}"

ACTION="install"
INSTALL_ALL=false
USE_SYMLINK=false
FORCE=false
SLUGS=()

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [OPTIONS] [THEME_SLUG...]

Install, symlink, list, or uninstall Google Antigravity UI themes from this repository.

Options:
  -l, --list            List available themes and their installation status
  -a, --all             Select all themes in themes/
  -s, --symlink         Install using symlinks (recommended for git pull updates)
  -u, --uninstall       Remove selected theme(s) from the plugins directory
  -f, --force           Overwrite existing theme directory or symlink when installing
  -t, --target <dir>    Override plugins directory (default: ~/.gemini/config/plugins)
  -h, --help            Show this help message

Environment:
  ANTIGRAVITY_PLUGINS_DIR   Default target directory when --target is omitted

Examples (Bash/Zsh/Fish):
  ./scripts/install.sh --list
  ./scripts/install.sh abyssal-neon
  ./scripts/install.sh --symlink abyssal-neon
  ./scripts/install.sh --symlink --all
  ./scripts/install.sh --force --symlink abyssal-neon
  ./scripts/install.sh --uninstall abyssal-neon
  ./scripts/install.sh --target /tmp/test-plugins abyssal-neon
EOF
}

die() {
  printf 'Error: %s\n' "$*" >&2
  exit 1
}

get_available_slugs() {
  local dir
  for dir in "${THEMES_DIR}"/*/; do
    [[ -d "${dir}" && -f "${dir}/plugin.json" ]] || continue
    basename "${dir}"
  done | sort
}

slug_exists_in_repo() {
  local slug="$1"
  [[ -d "${THEMES_DIR}/${slug}" && -f "${THEMES_DIR}/${slug}/plugin.json" ]]
}

read_plugin_meta() {
  local plugin_json="$1"
  if command -v python3 >/dev/null 2>&1; then
    python3 - "$plugin_json" <<'PY'
import json
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text(encoding="utf-8")
# Strip JSONC comments outside strings and trailing commas.
out = []
i = 0
in_str = False
escape = False
n = len(text)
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
cleaned = re.sub(r",(\s*[}\]])", r"\1", "".join(out))
data = json.loads(cleaned)
display = data.get("displayName") or data.get("name") or ""
version = data.get("version") or ""
desc = data.get("description") or ""
print(f"{display}\t{version}\t{desc}")
PY
  else
    local name desc
    name="$(sed -nE 's/.*"displayName"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/p' "$plugin_json" | head -n1)"
    if [[ -z "${name}" ]]; then
      name="$(sed -nE 's/.*"name"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/p' "$plugin_json" | head -n1)"
    fi
    desc="$(sed -nE 's/.*"description"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/p' "$plugin_json" | head -n1)"
    printf '%s\t\t%s\n' "${name}" "${desc}"
  fi
}

list_themes() {
  local available
  mapfile -t available < <(get_available_slugs)
  if [[ ${#available[@]} -eq 0 ]]; then
    printf 'No themes found in %s\n' "${THEMES_DIR}"
    return 0
  fi

  printf 'Target directory: %s\n\n' "${TARGET_DIR}"
  local slug dest status meta display version desc label
  for slug in "${available[@]}"; do
    dest="${TARGET_DIR}/${slug}"
    if [[ -L "${dest}" ]]; then
      status="[symlink -> $(readlink "${dest}")]"
    elif [[ -d "${dest}" ]]; then
      status="[installed]"
    else
      status="[not installed]"
    fi

    meta="$(read_plugin_meta "${THEMES_DIR}/${slug}/plugin.json")"
    IFS=$'\t' read -r display version desc <<< "${meta}"
    label="${display:-$slug}"
    if [[ -n "${version}" ]]; then
      label="${label} v${version}"
    fi
    printf '  %-24s %s  %s\n' "${slug}" "${label}" "${status}"
    if [[ -n "${desc}" ]]; then
      printf '    %s\n' "${desc}"
    fi
  done
}

install_one() {
  local slug="$1"
  local src="${THEMES_DIR}/${slug}"
  local dest="${TARGET_DIR}/${slug}"

  slug_exists_in_repo "${slug}" || die "Unknown theme '${slug}'. Run './scripts/install.sh --list' to see available themes."

  mkdir -p "${TARGET_DIR}"

  if [[ -e "${dest}" || -L "${dest}" ]]; then
    if [[ "${FORCE}" != true ]]; then
      die "'${dest}' already exists. Use --force to overwrite it."
    fi
    rm -rf "${dest}"
  fi

  if [[ "${USE_SYMLINK}" == true ]]; then
    ln -s "${src}" "${dest}"
    printf 'Linked %s -> %s\n' "${dest}" "${src}"
  else
    cp -r "${src}" "${dest}"
    printf 'Copied %s -> %s\n' "${src}" "${dest}"
  fi
}

uninstall_one() {
  local slug="$1"
  local dest="${TARGET_DIR}/${slug}"

  # Safety guardrail: only allow removing themes owned by this repository.
  slug_exists_in_repo "${slug}" || die "Refusing to uninstall '${slug}': not a theme managed by this repository."

  if [[ -e "${dest}" || -L "${dest}" ]]; then
    rm -rf "${dest}"
    printf 'Removed %s\n' "${dest}"
  else
    printf 'Not installed: %s (skipped)\n' "${dest}"
  fi
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -l|--list)
      ACTION="list"
      shift
      ;;
    -a|--all)
      INSTALL_ALL=true
      shift
      ;;
    -s|--symlink)
      USE_SYMLINK=true
      shift
      ;;
    -u|--uninstall)
      ACTION="uninstall"
      shift
      ;;
    -f|--force)
      FORCE=true
      shift
      ;;
    -t|--target)
      [[ $# -ge 2 ]] || die "Option $1 requires a directory argument."
      TARGET_DIR="$2"
      shift 2
      ;;
    --target=*)
      TARGET_DIR="${1#*=}"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    --)
      shift
      while [[ $# -gt 0 ]]; do
        SLUGS+=("$1")
        shift
      done
      ;;
    -*)
      die "Unknown option: $1 (try --help)"
      ;;
    *)
      SLUGS+=("$1")
      shift
      ;;
  esac
done

[[ -d "${THEMES_DIR}" ]] || die "Themes directory not found: ${THEMES_DIR}"

if [[ "${ACTION}" == "list" ]]; then
  list_themes
  exit 0
fi

if [[ "${INSTALL_ALL}" == true ]]; then
  if [[ ${#SLUGS[@]} -gt 0 ]]; then
    die "Do not combine --all with explicit theme slugs."
  fi
  mapfile -t SLUGS < <(get_available_slugs)
fi

if [[ ${#SLUGS[@]} -eq 0 ]]; then
  usage >&2
  exit 1
fi

for slug in "${SLUGS[@]}"; do
  if [[ "${ACTION}" == "uninstall" ]]; then
    uninstall_one "${slug}"
  else
    install_one "${slug}"
  fi
done

printf '\n'
if [[ "${ACTION}" == "install" ]]; then
  cat <<'EOF'
Next steps in Google Antigravity:
  1. Open Customizations / Plugins and make sure the theme plugin is enabled
     (refresh the UI or restart Antigravity if a newly added folder does not appear yet).
  2. Click Apply on the theme card under Themes, or choose it in
     Settings > Appearance > Preset.
EOF
else
  cat <<'EOF'
If an uninstalled theme was active, switch back to Default (or another preset) under
Settings > Appearance > Preset.
EOF
fi
