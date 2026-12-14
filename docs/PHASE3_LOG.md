# Phase 3 log — architecture (Vite + TypeScript, D-001)

Branch: `phase-3-build`. Merged to `main` only when the full gate passes (smoke, axe, screenshots, Lighthouse, unit tests, Actions).

| Date | Step | What changed | Tests run (results) | Merged |
|---|---|---|---|---|
| 14 Dec 2026 | 1 Golden snapshot | Confirmed `python3 tools/build_index.py` reproduces the committed `index.html` byte-for-byte. Added `tests/golden/snapshot.py`: renders all 102 smoke screens × 6 languages (612) with frozen clock (2026-12-14 10:00 Cairo), seeded `Math.random`, no network, no cloud config, service worker blocked; stores SHA-256 of normalised `#app` HTML in `tests/golden/render.json` and the HTML itself in `render.html.json.gz` for diffs. Only normalisation: reveal-on-scroll class `in` (timing). Added `tests/golden/build.sha256` (index.html, lang/*.json, admin, provider, sw.js, js/*). CI `test.yml` now also runs on `phase-*` branches and runs the golden check. | build reproducible (sha256 identical); golden record then 2 consecutive checks: 612/612 identical; `python3 tests/smoke.py` → "All screens and flows OK in 6 languages." GitHub Actions `Test app` on phase-3-build: success (smoke + golden in CI). | no (phase branch) |
