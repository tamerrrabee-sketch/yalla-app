# Phase 7 report — launch readiness (no-account parts) — DRAFT, NOT LIVE

**Status (15 Dec 2026, 14:50 UTC run):** every Phase 7 part that needs no owner account is **built and tested on branch `phase-7-launch`** (locally and in GitHub Actions). It is **not on staging, not on production and not merged to `main`**, because the branch carries Phases 4 and 6, whose database migrations 04–14 must first be applied to staging, tested there, snapshotted and applied to production. That needs the Supabase SQL editor through the owner's browser, which the cloud scheduled runs do not have (docs/OWNER_TODO.md item 10). Phase 7 is therefore **not complete**: the staging load test and the merge gate on `main` are still open. Store publishing waits for the owner's Google Play and Apple accounts.

## What was built (every run in PHASE7_LOG.md)

| Step | Change | Decision / doc |
|---|---|---|
| 1 | Privacy page and terms rewritten against what the code really does (data inventory, outside services, 10 findings), tied to the code by `legal.test.ts` in 6 languages | docs/LEGAL_REVIEW.md, D-022 |
| 2a | `my_data_summary()` and `delete_my_data('DELETE')`: own rows deleted, own bookings anonymised (provider keeps service/date/price), audit-logged — migration 14 + rollback | D-023 |
| 2b | Visitor screen *Delete my data in the database* (summary, blockers, typed confirmation, guest/offline/failure states, 6 languages) | — |
| 3 | Team dashboard *App health* from `client_errors` (1 h / 24 h / 7 / 14 days, per day, "more than usual", grouped by message/file, version, screen, browser) | — |
| 4 | k6 load test for **staging only** (refuses the production project), 50 visitors browse + a race of booking attempts on one free time; fixture SQL | tests/load/README.md |
| 5 | OWASP review of Phase 4–7 code: CSV-injection fix in dashboard exports, CSP added to `admin.html` and `provider.html` (no script `'unsafe-inline'`), catalogue check that every `SECURITY DEFINER` function sets `search_path`; third-party code pinned | docs/SECURITY_REVIEW.md, D-024 |
| 6 | Capacitor iOS project committed (`ios/`, SPM, bundle id `app.yalla.egypt`, purpose strings in 6 languages, icon/splash), CI unsigned simulator build; no signing team | D-025 |
| 7 | Android release config: Play-ready AAB + APK in CI (target SDK 35, not debuggable, no backup, no cleartext, location only), signing only from owner secrets | D-026 |
| 8 | Launch checklist completed against everything built; this report; OWNER_TODO rewritten as the final list of what only the owner can provide | docs/LAUNCH_CHECKLIST.md |

## Evidence from this run (branch `phase-7-launch`, final build `web/dist` served on port 8765)

- `npm test` → 184 passed (13 files); `npm run build` OK (tsc clean).
- `python3 tests/smoke.py` → "All screens and flows OK in 6 languages."
- `python3 tests/ui_check.py axe` → "axe-core: 0 violations on 96 screen checks (15 standard + checkout (offline, no free times, free times) + confirmation + journal backup + visitor tips + points + delete my data + privacy + terms; light, dark, Arabic)."
- `python3 tests/golden/snapshot.py check` → "Golden render identical: 630 screens in 6 languages."
- `python3 tests/lazy_check.py` → "Lazy screens OK: 68 screens load on first use; Loading shell accessible; offline after one visit: 63 opened, 69 chunks cached."
- `python3 tests/provider_check.py` → OK in 6 languages, axe 0 on 48 checks; `python3 tests/admin_check.py` → OK, axe 0 on 37 checks.
- SQL: `supabase/tests/run_local.sh` on local Postgres 16 → 41 × "TESTS PASSED" (migrate 01–14, test, roll back, re-apply, test).
- Lighthouse 12.8.2 (mobile, 3 runs each, same machine): this branch performance 0.78 / 0.79 / 0.76 (mean 0.78), current `main` 0.80 / 0.71 / 0.73 (mean 0.75); accessibility 1.00 on all 6 runs.
- Screenshots at 390 and 1280 px (192) taken; looked at Arabic *Delete my data* form at 390 px (RTL correct, counts and typed-confirmation field readable) and dark home at 1280 px.
- Earlier CI on the branch: `Test app`, `Database security tests`, `Build iOS (unsigned)` and `Build Android release (Play-ready)` all green (run numbers in PHASE7_LOG.md).

So the branch already passes every local part of the merge gate; what is missing is the database on staging/production.

## Not done, and why

| Open item | Waiting for |
|---|---|
| Apply migrations 04–14 to staging, run the SQL tests there, snapshot + apply to production, merge `phase-4-market` → `phase-6-eco` → `phase-7-launch` into `main`, deploy | Browser access to the Supabase dashboard (OWNER_TODO 10) |
| Staging load test (50 visitors) | Same, plus the staging publishable key read from the dashboard |
| Privacy controller identity, privacy email, retention periods, lawyer's check | Owner (OWNER_TODO 11–12) |
| Signed Android upload, Play listing, data-safety form | Google Play account + upload key (OWNER_TODO 6) |
| iOS signing, TestFlight, App Store privacy labels | Apple developer account (OWNER_TODO 7) |
| `main` branch protection, encrypted weekly backup, Supabase Pro | Owner (OWNER_TODO 1–3) |
| Real vetted providers, SOS rota (needed before any support hours are shown) | Owner (OWNER_TODO 8) |
| `frame-ancestors` and style `'unsafe-inline'` | A host that can send headers (GitHub Pages cannot); style attributes still used |

## Known limits

- Nothing in Phases 4, 6 or 7 is visible to visitors yet; the live site is still the Phase 3 build (sw `yalla-v54`).
- The iOS and Android builds were built in CI only; neither was installed on a real device.
- Online payments, refunds, settlements (Phase 4) and Yalla AI (Phase 5) are not built: they wait for the payment-provider account and the AI key (PAYMENTS_PLAN.md, AI_PLAN.md).
