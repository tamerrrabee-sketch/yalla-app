# Phase 3 report — architecture (Vite + TypeScript, D-001)

**Date:** 14 Dec 2026 · **Status:** live from the Vite build (service worker `yalla-v54`) · Branch: `phase-3-build` · Run-by-run evidence: `docs/PHASE3_LOG.md`

## What changed
1. **Golden snapshot** (`tests/golden/`): 102 screen states × 6 languages (612) rendered with a frozen clock and seeded randomness; every later step had to reproduce them exactly.
2. **Vite 6 + TypeScript 5.8 (strict) in `web/`**, generated from the legacy single file by `tools/extract_web.py` (`--check` in CI so the two cannot drift while the legacy build still exists). `config.js` and `js/cloud.js` are plain files copied unchanged (cloud behaviour unchanged).
3. **Modules:** 16 data modules (`web/src/data/*.json`: translations, places, guides, icons, photos, hospitals) and 84 screens in `web/src/views/` (one ES module each); `app.js` 270 KB → 159 KB of code.
4. **Lazy-loaded screens:** 65 of 84 screens are separate chunks with an accessible "Loading…" shell; every chunk is precached by the service worker, so offline still works after one visit. First-load JS 365 KB → 318 KB (123 → 113 KB gzip).
5. **CSS:** `tokens.css` (all custom properties) + `base.css`, `iterations.css`, `calm.css`, `lang-sheet.css` in the original cascade order; computed styles proved identical.
6. **Unit tests:** vitest + jsdom, 52 tests on the real app code (helpers, 6-language texts, no 24/7 or refund promises, sample guides cannot be booked, lazy screens).
7. **Deploy:** GitHub Pages and the Android build now run `npm ci → extract check → npm test → tsc + Vite build` and publish `web/dist`.
8. **CSP without script `'unsafe-inline'` (C16 closed for the app page):** the only inline script left (the web-font `onload`) moved to `web/src/fonts.ts`; `extract_web.py` refuses to produce a page with an inline script or handler; `tests/smoke.py` now fails on any CSP refusal.

## Evidence (final build, `web/dist` served on port 8765, 14 Dec 2026)
- `python3 tests/smoke.py` → "All screens and flows OK in 6 languages." (now also: 0 CSP refusals, web fonts applied).
- `python3 tests/golden/snapshot.py check` → "Golden render identical: 612 screens in 6 languages."
- `python3 tests/lazy_check.py` → "Lazy screens OK: 65 screens load on first use; Loading shell accessible; offline after one visit: 60 opened, 66 chunks cached."
- `python3 tests/ui_check.py axe` → "axe-core: 0 violations on 51 screen checks (15 standard + checkout + confirmation; light, dark, Arabic)."
- `python3 tests/ui_check.py styles` against the step-9 build → "Computed styles identical: 136 screen checks (17 screens x light/dark/Arabic/high contrast x 390/1280)."
- CSP probe: a copy of the build with an inline `<script>` and an `onload=` attribute added → both refused (`script-src-elem`, `script-src-attr`); the real build → 0 refusals, app starts, Inter/Space Grotesk loaded and applied.
- `npm test` → 52 passed; `tsc` clean.
- Screenshots 390/1280 (light, dark, Arabic) taken; looked at Arabic home 390 and dark home 1280 for this step.
- Lighthouse 12.8.2 mobile, 3 runs each: this build performance 0.76 / 0.79 / 0.81, previous build 0.70 / 0.80 / 0.76; accessibility 1.00 on all. (Step 9 against the legacy single file: mean 0.75 vs 0.73.)
- GitHub Actions results per step are in the log.

## Limits / not done
- `app.js` is still the legacy code split into modules, not rewritten into typed components; TypeScript is strict for new code (`fonts.ts`, tests), the legacy modules are JavaScript.
- The legacy string-patch build (`tools/build_index.py` + `enhance_v*.py`) still exists as the source that `web/` is extracted from. New features should now be written directly in `web/`; retiring the legacy source is a follow-up (it needs the extract check turned off in the same change).
- CSP keeps `style-src 'unsafe-inline'` (the app uses `style=""` attributes widely) and is still a `<meta>` tag, so `frame-ancestors` cannot be set on GitHub Pages; that needs a host with response headers (owner decision, see LAUNCH_CHECKLIST).
- `provider.html` and `admin.html` have their own inline module scripts and no CSP meta yet; they are unchanged by Phase 3.
- Lighthouse numbers are from this machine (throttled mobile profile) and vary ±0.06 between runs.
