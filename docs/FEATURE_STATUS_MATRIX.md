# Feature status matrix — Phase 9 reconciliation (18 Dec 2026)

Replaces the 16 Dec version. Evidence was taken on 18 Dec 2026 from: the repository (`main` = 4001202), the live site
(service worker `yalla-v83`), GitHub Actions history, and read-only anonymous requests to Supabase production
(`mvpwzobxuijvntcgvdru`) using the public key that the app itself ships.

**Columns.** *Built* = code exists. *Tested* = automated tests pass. *Deployed* = in the live web app. *DB applied* =
its migration exists in production (all 19 migration tables answer "permission denied" rather than "not found" to an
anonymous request, which proves the table exists). *Real use* = used by real customers or staff. *Blocked by owner* =
cannot move forward without the owner.

**Headline: no feature is operational with real users.** Production has 5 providers, all `is_demo = true` and
`verified = false`; there are no real bookings, no named SOS rota and no payments.

| Feature | Built | Tested | Deployed | DB applied | Real use | Blocked by owner |
|---|---|---|---|---|---|---|
| Visitor app shell, 6 languages, RTL, light/dark, offline | Yes | Yes (smoke 6 langs, 642 golden screens, axe 0) | Yes (v83) | n/a | Public, no analytics to prove use | — |
| Premium design (Phase 8 + 8b) | Yes | Yes (premium8, premium8b) | Yes (v82, v83) | n/a | — | — |
| Destination content (places, cities, plans, phrases, tips) | Yes | Yes | Yes | n/a | — | Facts need periodic re-checking |
| Live info (weather, prayer times, holidays, rates) | Yes | Partly (labels tested; data comes from outside APIs) | Yes | n/a | — | — |
| City stamps, passport, fill-passport link | Yes | Yes (phase13, phase16) | Yes | n/a (phone only) | Owner test only | — |
| Guide listing | Yes | Yes | Yes | Yes | **No: 5 example profiles only** | Real vetted guides |
| Booking request + hashed start code (expiry, 5-try lock) | Yes | Yes (SQL tests, CI "Database security tests") | Yes | Yes (01) | No (0 real bookings) | Real providers |
| Cancellation | Yes | Yes | Yes | Yes | No | Policy decision (see risk M-02: 24 h rule is app-only) |
| Provider portal: application, documents, approval | Yes | Yes (provider_check, phase4 SQL tests) | Yes | Yes (04–07, 09) | No | Real providers |
| Provider services, prices, free time slots | Yes | Yes | Yes | Yes (04, 05) | No | Real providers |
| Commission records (calculated, not charged) | Yes | Yes | Yes | Yes (08) | No | Payments |
| Payments, refunds, settlements | **No** (plan only) | No | No | No | No | Paymob merchant account, legal entity |
| Reviews (completed bookings only) / place ratings | Yes | Yes (phase10) | Yes | Yes (01, 17_02) | No | — |
| SOS: GPS event stored, team alert (ntfy), escalation 3/8/15 min | Yes | Yes (SQL tests) | Yes | Yes (02) | **No rota; alert delivery to a staff phone not proven** | Named rota + subscribed phones |
| Safe ride check-in (WhatsApp to own contact, local timer) | Yes | Yes | Yes | n/a | — | — |
| Team chat, complaints, care requests, case owners, 24 h reply-by | Yes | Yes (phase10, phase11) | Yes | Yes (17_03, 17_05) | No staff assigned | Team names, hours |
| Team alerts to visitors | Yes | Yes | Yes | Yes (17_04) | No | Who may post |
| Inbox, memories backup | Yes | Yes | Yes | Yes (17_06) | — | Push notifications need a key |
| Loyalty points, journal backup, community tips | Yes | Yes | Yes | Yes (10–13) | No | — |
| Delete my data | Yes | Yes | Yes | Yes (14) | — | Retention periods (legal) |
| Team dashboard (admin.html) | Yes | Yes (admin_check) | Yes | Yes | Owner only | MFA not enforced (H-01) |
| AI concierge | No (plan only) | No | No ("Ask Yalla" is a rules-based answerer, labelled "not AI") | No | — | AI key + budget |
| Android build | Yes | CI builds | Unsigned APK/AAB artifacts only | n/a | No | Google Play account + upload key |
| iOS build | Yes | CI builds | Unsigned only | n/a | No | Apple developer account |
| Weekly encrypted DB backup | Workflow exists | **Never run** (0 runs in Actions history) | — | — | — | 2 GitHub secrets |
| Uptime check | Yes | Runs daily (5 successes) | — | — | — | — |
| Load test (k6) | Script + mock dry run in CI | Not run against staging | — | — | — | Staging key / browser access |
