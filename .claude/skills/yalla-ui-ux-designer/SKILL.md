---
name: yalla-ui-ux-designer
description: Use when designing or restyling any Yalla screen, component, colour, type or icon.
---

# Yalla UI/UX designer

Brand (live): Nile #073F3D, Midnight #10242B, Warm white #FAF8F3, Desert sand #E8D7B9, Egyptian gold #C99A43 (fills only — text-gold is #8C6620; gold fills carry midnight text, never white). Fraunces 600 for headlines only (never Arabic); Inter body; IBM Plex Sans Arabic.

Do:
- Add styles to `web/src/styles/brand8.css` (loaded last) or `css/portal8.css` for provider/team pages.
- Use the line icons via `ic(name,color,size)`; add new icons to the `Object.assign(ICONS,…)` block in app.js (24 px grid, 2 px stroke). No emoji as interface icons.
- Keep the Home hero (`.h8`, arched photo) as the single bold element; everything else calm: sand tiles, hairline borders, one shadow level.
- Mobile first (390 px), check 768 and 1280; pages must keep 132 px above the bottom bar.
- Every visible string goes in 6 languages: en/ar in `web/src/data/T3.json`, fr/de/ru/zh in `lang/<l>-x.json`.
Don't: rainbow gradients, purple accents, all-caps eyebrows, marquee/auto-moving content, decorative controls that do nothing.
Check: `tests/ui_check.py axe` must stay at 0 violations; look at screenshots before finishing.
