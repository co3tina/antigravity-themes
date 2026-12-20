## Summary

Describe the theme addition, improvement, script change, or documentation update.

## Type of Change

- [ ] New theme (`themes/<slug>/`)
- [ ] Theme improvement / fix (version bumped in `plugin.json`)
- [ ] Visual previews added/updated (`previews/<slug>/`)
- [ ] Tooling / CI change (`scripts/` or `.github/`)
- [ ] Documentation / AI agent instructions (`README.md`, `docs/`, `AGENTS.md`)

## Checklist

- [ ] All repository text, comments, and docs are in English.
- [ ] `python3 scripts/validate.py` passes (schema, WCAG AA, SVG XML, `prefers-reduced-motion`).
- [ ] `python3 scripts/generate-previews.py --check` passes (`palette.svg` is up to date).
- [ ] `bash -n scripts/install.sh` passes (if `scripts/install.sh` was changed, tested with `--target`).
- [ ] No preview PNGs/GIFs or non-runtime files were placed inside `themes/<slug>/`.
- [ ] Relevant docs updated (`README.md`, `docs/themes/<slug>.md`, and `AGENTS.md` / `docs/ai-agent-guide.md` if new rules or quirks were discovered).

## Screenshots / Animated Preview (optional)

Attach or link updated `home.png`, `chat.png`, or `preview.gif` / `preview.webp` if applicable.
