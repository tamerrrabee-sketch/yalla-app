# Launch checklist (Phase 7)

Tick only with evidence (link to a test run, report or screenshot).

**Status 15 Dec 2026 (Phase 7 step 8):** checked item by item against everything built (docs/PHASE7_REPORT.md). Every remaining box needs the owner (docs/OWNER_TODO.md); items marked *branch* are built and tested on `phase-7-launch` but go live only after migrations 04–14 are on staging and production (OWNER_TODO 10).

## Product truthfulness
- [x] No fake ratings, reviews, availability or prices (Phase 1)
- [x] No 24/7 or refund promises (Phase 1)
- [ ] At least 5 real, vetted providers live (licence + ID checked, `provider_vetting` filled)
- [ ] Privacy policy and terms match what the app collects (location for SOS, account email, bookings, error logs; medical ID stays on the phone) — texts rewritten and tied to the code by unit tests (Phase 7 step 1, docs/LEGAL_REVIEW.md, on branch); still needs owner's controller identity, privacy contact, retention and a lawyer (OWNER_TODO 11–12)

## Security & data
- [x] Phase 1 security tests green (local, staging, CI)
- [ ] `main` protected (owner)
- [ ] Weekly encrypted backup running + one restore tested from a real dump (owner secrets)
- [ ] Supabase Pro for daily backups before real customers ($25/month, owner)
- [ ] Strict CSP without unsafe-inline (Phase 3) — scripts done for the app (Phase 3 step 10, live) and for the team and provider pages (Phase 7 step 5, branch); styles still need `'unsafe-inline'` (style attributes)
- [x] OWASP review of the Phase 4–7 code with fixes (`docs/SECURITY_REVIEW.md`, Phase 7 step 5, branch) — live after the Phase 4–7 branches reach `main`

## Operations
- [ ] Named people on an SOS rota with hours written down (owner) — only then mention support hours in the app
- [ ] Team members installed ntfy and acknowledged a test SOS within 3 minutes
- [ ] Error monitoring summary reviewed weekly (team dashboard → **App errors**: last hour/24 h/7/14 days, errors per day, “more than usual” warning, problems grouped by message and file, by app version / screen / browser — built in Phase 7 step 3 on `phase-7-launch`, live only after the Phase 4–7 branches reach `main`)
- [ ] Load test on staging (50 concurrent visitors) passed (owner: OWNER_TODO 10) — script, thresholds and staging test slot ready (`tests/load/README.md`, Phase 7 step 4); not run yet: needs migrations 04–14 on staging first (OWNER_TODO 10)

## Stores
- [x] Android release build config: Play-ready AAB + APK in CI (`android-release.yml`), target SDK 35, not debuggable, no device backup, no cleartext, location only, signing from secrets only (D-026, Phase 7 step 7)
- [ ] Google Play developer account ($25 one-off, owner) → upload key secrets, signed AAB upload, store listing, data-safety form
- [x] iOS project committed (`ios/`, Capacitor 7 with Swift Package Manager, bundle id `app.yalla.egypt`, unsigned): purpose strings for location / camera / photos / microphone / speech in 6 languages, Yalla icon and splash; CI `Build iOS (unsigned)` builds it for the simulator (Phase 7 step 6, branch `phase-7-launch`)
- [ ] Apple developer account ($99/year, owner) → set the signing team in Xcode, TestFlight, App Store listing, privacy labels (location, photos, diagnostics from `client_errors`)

## Data rights (Phase 7 step 2, branch)
- [x] Visitor can see what the database holds about them and delete it (`delete_my_data`, migration 14; screen *Delete my data*; SQL tests 41 × passed locally, CI green) — live after OWNER_TODO 10

## Merge gate for the Phase 4–7 branches (run 15 Dec 2026 on `phase-7-launch`)
- [x] Local: smoke 6 languages OK; axe 0 violations on 96 checks (light, dark, Arabic); golden 630 identical; lazy/provider/admin checks OK; 184 unit tests; 41 × SQL TESTS PASSED; Lighthouse accessibility 1.00, performance 0.78 vs main 0.75 (mean of 3)
- [ ] Migrations 04–14 on staging + SQL tests there, production snapshot + apply, merge to `main`, Actions green, live smoke (OWNER_TODO 10)

## Money (when Phase 4 payments start)
- [ ] Paymob merchant account, test mode verified on staging, webhook HMAC tests passed
