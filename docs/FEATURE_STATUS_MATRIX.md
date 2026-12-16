# Feature status matrix — Phase 8 audit (16 Dec 2026)

One status per feature, using the Phase 8 scale. "Production" means code is live at the GitHub Pages site and its database
migration is applied to Supabase production. **No feature is OPERATIONAL WITH REAL USERS**: there are no real providers,
no real bookings (production has 0 bookings) and no SOS rota.

| Feature | Status | Evidence |
|---|---|---|
| Visitor app shell, 6 languages, RTL, light/dark, offline service worker | DEPLOYED TO PRODUCTION | sw `yalla-v65` live; smoke test passes all screens × 6 languages |
| Destination guide content (26 places, 5 cities, plans, tips, phrases) | DEPLOYED TO PRODUCTION | static data in `web/src/data` |
| Live info (weather, prayer times, holidays, exchange rates) | DEPLOYED TO PRODUCTION | public APIs in CSP `connect-src`; values are labelled live |
| Guide listing | DEMO ONLY | 5 providers in production, all `is_demo`, rating 0, cannot be booked |
| Booking request + server start code (hashed, expiry, attempt limit) | DEPLOYED TO PRODUCTION | migration 01; SQL tests pass on staging; 0 real bookings |
| Provider portal (services, availability slots, documents, approval) | DEPLOYED TO PRODUCTION | migrations 04–07; staging tests pass |
| Commission records | DEPLOYED TO PRODUCTION | migration 08 |
| Reviews (completed bookings only, one per booking) | DEPLOYED TO PRODUCTION | `submit_review` RPC; no real reviews |
| Payments (Paymob) | NOT IMPLEMENTED | plan only (`PAYMENTS_PLAN.md`); needs owner's Paymob account |
| SOS — store GPS event, team alert via ntfy, escalation | DEPLOYED TO PRODUCTION | migration 02; app says honestly that no 24/7 rota exists |
| SOS — real human response coverage | BLOCKED | needs a staffed rota (owner) |
| Loyalty points, journal backup, community tips, delete-my-data | DEPLOYED TO PRODUCTION | migrations 10–14; staging tests pass |
| Admin dashboard | DEPLOYED TO PRODUCTION | `admin.html`; MFA not enforced (risk R-04) |
| AI concierge | NOT IMPLEMENTED | architecture only (`AI_PLAN.md`); needs AI key + budget |
| Android/iOS builds | BUILT | CI builds APK/AAB and unsigned iOS; not in stores (needs $25 / $99 accounts) |
| Encrypted weekly DB backup | BLOCKED | workflow exists; needs `SUPABASE_DB_URL` + `BACKUP_PASSPHRASE` secrets |
| Load test (k6) | NOT IMPLEMENTED | script exists; not run against staging |
| Phase 8 brand layer + "More of Egypt" photo rail | TESTED | branch `phase-8-visual`; vitest 184/184, smoke 6 langs, axe 0 violations; **not deployed** |
