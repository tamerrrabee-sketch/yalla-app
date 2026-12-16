---
name: yalla-frontend-engineer
description: Use when writing or changing Yalla app code (screens, state, build, service worker).
---

# Yalla frontend engineer

- Build: `cd web && npm ci && npm test && npm run build` (npm uses `legacy-peer-deps`, see `.npmrc`).
- Screens: `V.<name>=()=>html` in `web/src/views/<name>.js`, exported install function, imports from `../legacy/app.js`. Navigation `go(name,params)`; actions via `data-act` attributes handled by document click listeners.
- CSP has no `unsafe-inline` scripts: never use `onclick=""` or other inline handlers (a test fails on them). Attach listeners in code.
- Strings: `t(key,{vars})`; keys in `web/src/data/T3.json` (en/ar) and `lang/<l>-x.json` (fr/de/ru/zh).
- Escape user and data text with `esc()`.
- Bump `const VERSION` in root `sw.js` on every release so phones see the update banner.
- Run the browser suites from RELEASE_CHECKLIST.md; re-record `tests/golden` only for intended visual changes and note it in CHANGELOG.
