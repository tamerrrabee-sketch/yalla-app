---
name: yalla-browser-qa
description: Use when testing Yalla in a browser: screens, flows, accessibility, layout, update banner.
---

# Yalla browser QA

Serve the build: `(cd web/dist && python3 -m http.server 8765 &)` then run:
- `python3 tests/smoke.py` — every screen × 6 languages, booking flow, SOS honesty, CSP violations.
- `python3 tests/golden/snapshot.py check` — 630 screens; a difference is either a bug or an intended change (then `record`).
- `python3 tests/lazy_check.py`, `python3 tests/ui_check.py axe` (must be 0), `tests/admin_check.py`, `tests/provider_check.py`.
- Screenshots at 390 / 768 / 1280, light, dark, Arabic. Scroll to the bottom: the last control must sit above the bottom bar.
- Never claim a test passed unless it ran. Never test against production data with fake bookings.
