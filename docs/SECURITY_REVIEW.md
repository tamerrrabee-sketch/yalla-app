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
