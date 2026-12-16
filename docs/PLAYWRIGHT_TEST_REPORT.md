# Browser test report (Playwright) — 17 Dec 2026, build on branch phase-8-finish

| Test | What it does | Result |
|---|---|---|
| `tests/smoke.py` | every screen × 6 languages, booking flow with stand-in data, SOS honesty, CSP violations | All screens and flows OK |
| `tests/golden/snapshot.py check` | 630 screens hashed against the recorded render (re-recorded after the intended redesign) | identical |
| `tests/lazy_check.py` | 68 lazy screens, loading shell, offline after one visit | OK |
| `tests/ui_check.py axe` | accessibility, light/dark/Arabic | 0 violations |
| `tests/admin_check.py`, `tests/provider_check.py` | team and provider flows with stand-in database | OK |
| Update banner (manual script) | new service worker → banner → tap → reload | OK (old build failed: CSP-blocked onclick) |
| Layout | 390 / 768 / 1280 px screenshots; last control never under the bottom bar (Home, Help, Tools, Settings, My Trip) | OK |
| vitest | 273 unit tests | pass |

Not run: real-backend journeys on staging (needs staging keys in the browser and test providers), k6 load test.
