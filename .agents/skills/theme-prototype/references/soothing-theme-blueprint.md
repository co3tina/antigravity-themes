# Soothing Theme Design Blueprint

Reference guide for prototyping calm, restorative Antigravity themes designed for long, low-fatigue coding sessions (as an alternative to dense high-saturation neon scenes).

---

## 1. Core Principles of a Visually Soothing Theme

The eye relaxes when a scene provides **negative space**, **low background luminance variance (`noiseStd <= 0.015`)**, and **slow, predictable rhythm**:

1. **Generous Breathing Room:** Keep 55–70% of the canvas calm atmospheric space (sky, mist, deep water, soft gradient) rather than filling every corner with detailed sprites.
2. **Desaturated, Natural Accents:** Replace harsh electric cyan/magenta (`#00ffff`, `#ff00ff`) with softened botanical, mineral, or twilight hues (sage, mist-blue, muted amber, slate-teal, warm sand, dusty lavender).
3. **Calm Figure-Ground Hierarchy:** In `chat.svg`, never place bright high-contrast subjects in the mid-left zone (where text shifts when `Toggle Overview Panel` is opened) or directly behind unbubbled center prose.
4. **Slow, Unhurried Rhythm:** Favor atmospheric motion (`30–90 s` loops, `ease-in-out`, coprime periods) over fast darting movement or rapid twinkling.

---

## 2. Four Proven Soothing Scenery Archetypes

| Archetype | Home Focus (Upper 55%) | Calm Chat Strategy | Suggested Motion (`30–90 s`) |
| :--- | :--- | :--- | :--- |
| **Misty Alpine Dusk / Lake** | Layered mountain ridges fading into mist, quiet twilight sky, still alpine lake reflection | Deep slate-indigo gradient, distant low-contrast ridge horizon near top/bottom, faint mist drift | Slow horizontal mist ribbons (`47–79 s`), subtle moon/star reflection shimmer, 1–2 distant soaring birds |
| **Zen Water / Rain / Koi** | Soft top-down tranquil pond or dark wet bamboo/slate with gentle rain ripples | Dark translucent pond tint, quiet edges with faint water caustics or soft falling rain streaks near outer margins | Slow expanding concentric ripples (`11–19 s`), 1–2 unhurried koi gliding near bottom edge, gentle bamboo sway |
| **Quiet Sanctuary Aquarium (Anti-Neon)** | Soft sunbeams (`god-rays`) through calm deep slate-teal water, sparse swaying kelp, 1 gentle focal creature | Muted deep ocean slate, soft bottom sand light, minimal peripheral seagrass far from prose | Ultra-slow volumetric light breathing (`37–53 s`), languid seagrass sway (`17–29 s`), sparse floating motes |
| **Forest Twilight / Fireflies** | Layered pine/cedar canopy silhouettes framing an open dusk clearing | Deep moss-charcoal backdrop, faint canopy silhouettes at far bottom corners | Warm amber fireflies drifting slowly with long fade-in/out (`29–61 s`), gentle evening mist |

---

## 3. Eye-Comfort Palette Heuristics

- **Dark soothing canvas:** Avoid pure `#000000` (causes halation with white text). Aim for deep organic bases around `#0b1116` – `#12181c` (deep slate, pine-charcoal, or midnight indigo).
- **Light soothing canvas:** Avoid harsh `#ffffff`. Aim for warm paper/mist bases around `#f3f5f2` – `#f7f4ee`.
- **Body text (`foreground`):** Soft off-white (`#d8e2e6` / `#e2dfd7`) targeting **11:1 – 14.5:1** contrast (crisp and legible without glaring 21:1 pure white).
- **Syntax separation without visual noise:** Keep `keyword`, `function`, `string`, `number`, and `comment` clearly distinct in hue while staying within a harmonious saturation band (typically 35–60% saturation in HSL) and keeping `syntax.comment >= 4.5:1` on `card`.

---

## 4. Choosing the Right Asset Format

| Direction | Best Format | Notes |
| :--- | :--- | :--- |
| Painterly misty mountains, water bokeh, soft organic wildlife + slow motion | **Hybrid Animated SVG** (Nano Banana 3 `.webp` backdrop/sprites embedded via `<defs>` + `<use>`) | Highest visual depth; keep total SVG `<= 450 KiB` (raw WebP sum `<= 330 KiB`) |
| Minimalist Japanese woodblock / layered atmospheric gradients / rain | **Pure Animated SVG** (`<= 120 KiB`) | Ultra-clean, zero compression artifacts, razor-sharp on HiDPI and ultrawide monitors |
| Pure contemplative photography with zero moving subjects | **Static `.webp`** (`home <= 700 KiB`, `chat <= 350 KiB`) + lightweight `.svg` `chatColumn` cushion | Zero GPU animation load; ideal if maximum serenity is preferred |
