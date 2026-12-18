# Phase 9 security and reliability audit (18 Dec 2026)

Read-only audit. Nothing in production was changed. Sources: the 19 migrations in `supabase/migrations`, the live
site's response headers, GitHub Actions history, and anonymous read-only requests to production with the public key.

## What was checked and what was found

| Area | Finding |
|---|---|
| Row-level security | Every private table refuses anonymous reads (17 tables checked: bookings, booking_secrets, sos_events, provider_documents, audit_log, user_memories, support_messages and others all return 401). Anonymous users can read only `providers` (public listing: name, languages, price, bio, `is_demo`, `verified`) and `provider_services`. No phone numbers or emails are exposed. |
| Security-definer functions | 69 security-definer functions, all with a fixed `search_path`. 63 revoke execute from `public`/`anon` or check the caller (`is_admin()`, `auth.uid()`). The 3 without either are trigger functions (`notify_provider`, `refresh_provider_rating`, `client_errors_limit`), which cannot be called through the API. 8 read-only functions are deliberately open to anonymous users (free slots, tips, rating summary, active alerts, required document kinds). |
| Admin authentication | `is_admin()` = confirmed email listed in `admins`, not anonymous. **MFA is not required** (no `aal2` check anywhere). |
| Provider permissions | Provider functions check `my_provider_id()`; a provider can change only its own bookings, services and slots. Documents sit in a private bucket opened by the team through 60-second signed links. |
| Booking integrity | Price is taken on the server; start codes are stored as a hash, expire, lock after 5 wrong tries for 1 hour, and every try is audited. **But** the "cancel up to 24 hours before" rule exists only in the app (`canCancel`); `cancel_booking()` accepts a cancellation at any time while the booking is confirmed or accepted. Commission rows are written on booking insert and not reversed on cancellation (no money moves today). |
| Personal data deletion | `delete_my_data()` exists, refuses team accounts, providers and open bookings, and is audited. No automatic retention except error reports (30 days). SOS events, care requests and rejected providers' documents are kept indefinitely. |
| SOS data | Location, accuracy, language and latest booking are stored in `sos_events`; the team alert topic lives in the database, not in the code. Whether any staff phone is subscribed to that topic and received a test alert is **not proven**. |
| Backups | Weekly encrypted backup workflow exists but **has never run** (no runs in Actions history). Supabase Free plan has no automatic backups and pauses after a week of inactivity. A restore has never been tested. |
| GitHub | Repository is **public**. `main` is **not protected** (API: "Branch not protected"). Any push to `main` deploys. Actions secrets and collaborator lists cannot be read from this environment. |
| Secrets | No secrets in the repository (snapshot scan, 18 Dec). `config.js` holds only the Supabase publishable key and the Turnstile site key, both public by design. |
| Hosting headers | GitHub Pages sends HSTS but no CSP header, X-Frame-Options, X-Content-Type-Options, Referrer-Policy or Permissions-Policy. CSP is a `<meta>` tag, which cannot set `frame-ancestors`, so the app can be framed (clickjacking). |
| Third-party scripts | CSP allows scripts from unpkg.com and esm.sh (outside CDNs). A compromised package version there would run inside the app. |
| Dependencies | `npm audit`: 0 vulnerabilities (17 Dec). |

## Prioritised risks

| ID | Risk | Priority | Fix | Who |
|---|---|---|---|---|
| C-01 | No backup exists and none has been restored; Free plan has no automatic backups | **Critical** | Add the 2 backup secrets and run the workflow once; move to Supabase Pro ($25/mo) before real customers; do one restore into staging | Owner (secrets, billing), Claude (restore test) |
| C-02 | Egypt's data protection law is now fully in force (regulations issued 1 Nov 2025, one-year grace period). Yalla stores visitors' data outside Egypt with no controller identity, no licence and no transfer permit | **Critical before launch** | Lawyer review; decide the legal entity; apply for the licences the lawyer confirms | Owner + lawyer |
| H-01 | Team dashboard has no MFA; one stolen password reads SOS events, care requests and provider documents | High | Turn on TOTP MFA in Supabase Auth and require `aal2` in `is_admin()` (new migration, needs approval) | Owner enables, Claude writes migration |
| H-02 | `main` unprotected in a public repo; one bad push deploys | High | Branch protection with required "Test app" check | Owner (needs GitHub email code) |
| H-03 | SOS alerts may reach nobody: no rota and no proof a phone receives them | High | Subscribe 2 staff phones to the topic, send a test SOS on staging, record the result; keep "we do not call the police" wording | Owner |
| H-04 | App can be framed (no frame-ancestors) and has no security headers | High → Medium after domain | Put a custom domain behind Cloudflare (free) and send headers there | Owner (domain ~$10/yr), Claude (config) |
| M-01 | Scripts loaded from unpkg/esm.sh | Medium | Bundle those libraries into the build and remove the CDNs from CSP | Claude |
| M-02 | 24-hour cancellation rule only in the app; commission not reversed on cancel | Medium (High once payments exist) | Enforce in `cancel_booking()`; mark commission rows void on cancel (migration, needs approval) | Claude, owner approves |
| M-03 | No retention limits for SOS events, care requests, rejected documents | Medium | Owner + lawyer choose periods; Claude adds pg_cron clean-up | Owner, then Claude |
| M-04 | Supabase Free plan pauses after 1 week of inactivity, taking SOS offline | Medium | Supabase Pro | Owner |
| M-05 | The owner's personal email is still in the public repository's git history (removed file `20261217_01_owner_admin.sql`, commits bbefd03…947ad95) | Medium | Accept, or rewrite history (needs owner approval: force-push, breaks clones); at minimum do not add more personal data | Owner decides |
| L-01 | Error reports keep the browser user agent (30 days) | Low | Acceptable; mention in privacy page (already done) | — |
| L-02 | Provider listing is readable by anyone | Low | By design; only public profile fields are exposed | — |
