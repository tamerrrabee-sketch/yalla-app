# Security review (OWASP Top 10, 14 Dec 2026)

Scope: visitor app, provider app, team dashboard, Supabase database. Evidence: Phase 1 SQL/API tests (see PHASE1_REPORT.md).

| OWASP 2021 | State | Notes / action |
|---|---|---|
| A01 Broken access control | **Good** | RLS on every table; bookings/reviews only via checked functions; anon revoked; tested with real roles (T1–T10). |
| A02 Cryptographic failures | Good | Start codes bcrypt-hashed, never readable; HTTPS everywhere (GitHub Pages, Supabase). No card data handled. |
| A03 Injection | Good | No SQL built from strings in the app; Postgres functions use parameters; UI escapes user text (`esc()`). |
| A04 Insecure design | Improved | Server-side price, idempotency, attempt lock, audit log. Payments not designed into code yet (see PAYMENTS_PLAN). |
| A05 Security misconfiguration | **Open items** | CSP is a meta tag (no `frame-ancestors` on Pages); script `'unsafe-inline'` removed from the app page in Phase 3 (C16), styles still need it; GitHub `main` not yet protected (owner code); no automated backups yet (owner secrets). |
| A06 Vulnerable components | Watch | supabase-js loaded from esm.sh, Leaflet from unpkg: pin versions + SRI hashes in the Phase 3 build. |
| A07 Identification & auth | Good | Supabase Auth, confirm email ON, Turnstile captcha, provider/team require confirmed non-guest email. Add: optional 2FA for team accounts. |
| A08 Software & data integrity | Improved | Migrations + rollbacks, CI DB tests. Add: protected `main` with required checks. |
| A09 Logging & monitoring | Partly | audit_log, client_errors (rate-limited), SOS escalation. Add: weekly error summary to the team (Phase 7 monitoring). |
| A10 SSRF | N/A | No server-side URL fetching from user input. |

## Next actions
1. Owner: protect `main`, add backup secrets (OWNER_TODO).
2. Phase 3: remove inline scripts, strict CSP, pin + SRI third-party scripts.
3. Phase 7: team 2FA guidance, error-summary report, load test on staging.

## Phase 4–7 review (15 Dec 2026, Phase 7 step 5, branch `phase-7-launch`)

Scope: migrations 04–14 (services, free times, documents bucket, approval, commission, application kinds, loyalty, journal backup, tips, team loyalty look-up, delete my data), `provider.html` + `js/provider-*.js`, `admin.html` + `js/admin-*.js`, the new visitor screens (checkout free times, journal backup, tips, points, delete my data), `js/cloud.js`.

How it was checked (not just read): all 14 migrations applied to a fresh local Postgres 16 with the Supabase stand-in, then the catalogue queried — which `public` functions `anon` can execute, which `SECURITY DEFINER` functions lack a fixed `search_path`, which tables lack RLS, what `anon`/`authenticated` may write and under which policies, and the Storage policies; plus a search of every `${…}` interpolation in the dashboard/provider pages and the new screens for text that reaches `innerHTML` unescaped; plus a browser probe of the built pages for CSP refusals.

| OWASP 2021 | Finding | Result |
|---|---|---|
| A01 Access control | Every `public` table has RLS on. `authenticated` writes are limited by policy to own rows (`user_id = auth.uid()`, plus `is_full_account()` for the journal) or to the team (`is_admin()`); bookings, slots, services, documents, approval, commission, points and tips change only through checked functions. Storage `provider-docs`: upload only into the caller's own folder and only while allowed to upload; read own files or team; no public read. `anon` can execute only read functions meant for visitors (`list_free_slots`, `list_tips`, `required_document_kinds`, `application_provider_kind`, `loyalty_points_for`, `is_admin`, `my_provider_id`) and trigger functions (Postgres refuses calling those directly). | No change needed. Note: trigger functions keep the default `EXECUTE` for `PUBLIC`; harmless, can be revoked in a later migration for tidiness. |
| A02 Crypto | No new secrets stored; signed document links last 60 s. | OK |
| A03 Injection | No SQL built from strings; every `SECURITY DEFINER` function in `public` sets `search_path` (catalogue query: 0 without). Dashboard/provider/visitor text from users goes through `esc()` (numbers and enum values printed raw come from typed columns). **Found:** the dashboard CSV export wrote cells as typed, so a name or note starting with `=`, `+`, `-`, `@` (applicant, visitor, tip or error text) would run as a formula when the team opens the file in Excel/Sheets (CSV injection). | **Fixed:** `csvCell()` in `js/admin-lib.js` prefixes such cells with `'` (plain numbers like `-50` unchanged); unit-tested. |
| A05 Misconfiguration | **Found:** `admin.html` and `provider.html` had no Content-Security-Policy at all (only the visitor app had one). | **Fixed:** both pages now carry a CSP before any script: `script-src 'self'` + esm.sh, Cloudflare Turnstile (+ unpkg for the team map), no `'unsafe-inline'`/`'unsafe-eval'`; `connect-src` only Supabase (production) and esm.sh; `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`. Browser probe: 0 refusals, sign-in renders, map library loads. Still open: `frame-ancestors` (needs a header, GitHub Pages cannot set one). |
| A06/A08 Components & integrity | **Found:** supabase-js was imported as `@supabase/supabase-js@2` — any future 2.x release would run on the team and provider pages with their session; Leaflet from unpkg had no integrity hash. | **Fixed:** exact `@2.120.0` (what `@2` served today; checked it loads from esm.sh), Leaflet CSS/JS with SRI (`sha256-…` computed from the npm 1.9.4 package; a wrong hash is refused, the right one loads). esm.sh sub-modules cannot carry SRI — pinning is the control. Unit tests fail if a floating version or a missing hash comes back. |
| A07 Auth | Provider/team pages require confirmed non-guest accounts (unchanged). Team 2FA still a recommendation (owner, Supabase MFA). | Open (owner) |
| A09 Logging | Approvals, verification, commission, document reviews, points corrections, team look-ups and data deletions are audit-logged; app health tab over `client_errors`. | OK |
| A10 SSRF | Still no server-side fetch of user-supplied URLs. | N/A |

Tests for this step: `web/test/security.test.ts` (8), full suite below in `docs/PHASE7_LOG.md`.

### Mobile apps (Phase 7 steps 6–7)
| Item | Finding | Status |
|---|---|---|
| Android device backup | The generated Capacitor project had `allowBackup="true"`, so the web view's stored journal, medical card and trip plan could be copied into a Google cloud backup, against the privacy page ("stays on your phone"). | **Fixed** (D-026): `allowBackup="false"` in debug and release. |
| Android cleartext | No HTTP is used; now stated explicitly with `usesCleartextTraffic="false"`. | **Fixed** |
| Release signing secrets | Signing reads only environment variables / GitHub secrets; `tools/android_release.py` refuses literal passwords in `build.gradle`; `android_check.sh` fails if a keystore is inside the bundle; the CI key file is deleted after the build. | OK |
| Release debuggable / permissions | Release is not debuggable; permissions INTERNET + location only (plus Capacitor's network-state and an androidx internal one), checked in CI. | OK |
| iOS | Purpose strings only for features used; no signing team committed (D-025). | OK |
