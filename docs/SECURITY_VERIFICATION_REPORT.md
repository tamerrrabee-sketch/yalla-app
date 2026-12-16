# Security verification report — Phase 8 (17 Dec 2026)

| Check | Result | Evidence |
|---|---|---|
| Row-level security on every private table | Pass | live anon requests → 401 (bookings, provider_private, booking_secrets, audit_log, provider_documents, loyalty_ledger, journal_entries, sos_events, admins) |
| Start codes stored as bcrypt hashes, server-verified, expiry + attempt limit | Pass | SQL tests (staging) |
| No secrets in the repository | Pass | scan of the full tree 16 Dec: only the word "service_role" in comments/tests; anon key and Turnstile site key are public by design |
| Content-Security-Policy | Pass (meta tag) | no `unsafe-inline` scripts; smoke test fails on any CSP violation; regression test bans inline event handlers (`web/test/no-inline-handlers.test.ts`) |
| Dependencies | Pass | `npm audit`: 0 vulnerabilities (vite 6.4.6, vitest 4.1.12, postcss 8.5.35); production bundle has no npm runtime deps |
| Bot protection on sign-in | Pass | Cloudflare Turnstile token on anonymous/email sign-in |
| Admin MFA | **Not enforced** | risk R-04; needs a migration + admin enrolment, planned with owner |
| Branch protection on `main` | **Missing** | GitHub API write is refused from this environment; owner action |
| HTTP security headers (HSTS, frame-ancestors) | **Limited** | GitHub Pages cannot set them (R-05) |
| Database backups | **Not running** | owner secrets (R-01) |
