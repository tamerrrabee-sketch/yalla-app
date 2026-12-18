# Phase 9 readiness report (18 Dec 2026)

Audit and plan only. Nothing was deployed, no production data or settings were changed, no migration was applied, no
payment was activated and nothing was bought. Baseline: live version **yalla-v83** (`main` = 4001202), which contains
the owner-approved v82 snapshot (`88ba4f1`) plus Phase 8b. All v82 features are preserved.

## Overall assessment

| Use | Ready? |
|---|---|
| Free travel-information and planning app for visitors | **Yes.** Live, 6 languages, offline, accessible (Lighthouse accessibility 100, axe 0), honest about what it can and cannot do |
| Real bookings with real providers (pay on the day) | **No — 3–6 weeks away.** The software works with stand-in data; missing: real vetted providers, provider agreement, support rota, backups, MFA |
| Taking payments | **No — about 2 months away at best.** Needs a legal entity, Paymob account, payment code (not written) and staging tests |
| Emergency (SOS) as a service | **No.** It stores the event and alerts a topic; nobody is on a rota and delivery to a phone is unproven. The app correctly says Yalla does not call the police |
| Legal / privacy | **Not compliant yet.** Egypt's data protection regulations are in force; no controller identity, licence or retention policy |
| App stores | **No.** Builds are unsigned CI builds, not store-ready signed builds |

## Completed work (verified 18 Dec)
- Visitor app, premium design on every screen, 642 reference screens, 325 unit tests, browser checks for every phase, accessibility 0 violations.
- 19 database migrations in production (tables confirmed by read-only checks), each with a rollback; SQL security tests run in CI on every database change.
- Booking integrity: server prices, hashed start codes with expiry and attempt lock, audit log, one review per completed booking.
- Provider portal (application, documents, approval, services, prices, free times) and team dashboard (approvals, cases with owners and reply-by, alerts, chat, loyalty, app health).
- Privacy: in-app data deletion; the privacy page lists every data flow; error reports kept 30 days.
- Daily uptime check (running); Android and iOS CI builds (unsigned).

Details: `FEATURE_STATUS_MATRIX.md` (each feature: built / tested / deployed / database / real use / blocked).

## Outstanding blockers (all need the owner; steps and costs in `PHASE9_OWNER_ACTION_PLAN.md`)
1. Backups never run; Supabase Free plan (A2, A5).
2. No MFA on the team dashboard; `main` unprotected (A1, A3).
3. SOS alert delivery unproven; no rota or support hours (A4, B5).
4. No legal entity, privacy licence, retention periods or provider agreement (B1–B3).
5. No real providers (B4).
6. No Paymob account (C1).
7. No store accounts (C4, C5).

## Security risks (full list: `PHASE9_SECURITY_AUDIT.md`)
- **Critical:** C-01 no backup and no restore test; C-02 data protection law compliance.
- **High:** H-01 no admin MFA; H-02 unprotected `main` in a public repo; H-03 SOS may reach nobody; H-04 no security headers / framing protection.
- **Medium:** M-01 scripts from outside CDNs; M-02 24-hour cancellation enforced only in the app and commission not voided on cancel; M-03 no retention limits; M-04 Free plan pauses; M-05 owner's email in git history.
- **Good:** RLS blocks anonymous access to all 17 private tables tested; all 69 security-definer functions pin `search_path` and are revoked or guarded; no secrets in the repository; 0 dependency vulnerabilities.

## Commercial readiness
- **Marketplace:** steps 1–8 of the provider journey work; cancellation partly; refunds, settlements and payment-based commission are not built (`PHASE9_MARKETPLACE_AND_PAYMENTS.md`). Document checks are thin (one licence per kind; no commercial register, insurance or activity licences) and hotels/clinics cannot be listed yet.
- **Revenue model:** commission on bookings (rate not decided). Example: a EGP 1,400 guide booking at 12% earns about EGP 168 before VAT, about EGP 126 after card fees if Yalla pays them.
- **Recommended pilot:** Cairo/Giza, 8 vetted providers, pay on the day, 4 weeks, target 20 completed bookings with real reviews; payments only after that.

## Estimated operating costs (monthly, before staff)
| Item | Now | Pilot | With payments |
|---|---|---|---|
| Hosting (GitHub Pages) | $0 | $0 | $0 |
| Supabase | $0 (Free) | $25 (Pro, production) | $25–35 |
| Domain + Cloudflare | — | ~$1 ($10–15/year), Cloudflare free | same |
| Notifications (ntfy public) | $0 | $0 | $0–5 |
| Payment fees | — | — | 2.75% + EGP 3 per card payment (Paymob published rate) |
| Store accounts | — | — | Google $25 once; Apple $99/year (~$8/month) |
| AI (optional) | — | — | owner's cap, e.g. $20–50 |
| **Software total** | **$0** | **≈ $26** | **≈ $35–90 + payment fees** |
| Not included | Lawyer, accountant, data-protection licence fees, company registration, support staff, provider recruitment | | |

## Owner decisions required
1. Legal entity and who is the data controller (with a lawyer).
2. Retention periods for bookings, SOS events, care requests, chats and provider documents.
3. Commission rates, cancellation and no-show rules, refund policy.
4. Support hours and the people on the rota.
5. Which cities and provider types to pilot first.
6. Whether to rewrite git history to remove the old email (M-05) or accept it.
7. Whether to enable payments after the staging tests.

## Recommended next milestones
| Milestone | Contents | Gate |
|---|---|---|
| M1 Safe foundation (1 week) | A1–A5 done; Claude: restore test on staging, MFA migration, cancellation/commission fix migration, CDN bundling, mobile speed fixes | Owner approves each production change |
| M2 Legal and team (2–6 weeks) | B1–B3, B5; privacy page and terms updated with the real entity; support dashboard improvements | Lawyer sign-off |
| M3 Provider pilot (4 weeks) | B4, B6; 8 providers, 20 completed bookings, response times logged | Pilot review with the owner |
| M4 Payments (3–4 weeks) | C1–C3; Edge Functions, webhook, refunds, settlements, reconciliation, staging tests | Owner approves staging results |
| M5 Stores and scale | C4–C6; signed builds, load test, real-phone tests | Launch checklist signed |

## Tests run for this report (18 Dec)
- Lighthouse 12 on the live site (lab, cloud machine): mobile performance 81, desktop 88; accessibility, best practices and SEO 100. Mobile LCP 4.3 s needs work (`PERFORMANCE_REPORT.md`).
- Read-only anonymous checks against production: 19 tables, RPC exposure, provider listing fields.
- GitHub Actions history: Test app, Deploy, Database security tests, Android and iOS builds succeed on `main`; the backup workflow has never run.
- **Not run:** real mobile devices, field Core Web Vitals (no traffic data), staging load test, booking journey on staging with a real provider account, payment sandbox (no account), backup restore (no backup), signed Android/iOS releases (no accounts).
