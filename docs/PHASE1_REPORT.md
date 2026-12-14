# Phase 1 report — Security & data integrity

**Date:** 14 Dec 2026 · **Status:** live in production · **Approved by owner:** "approve all" (14 Dec, 01:21 Riyadh), standing approval for later phases.

## What changed for people
| Who | Before | Now |
|---|---|---|
| Visitor | 4-digit code made on the phone; price set by the phone; could book the 5 sample guides | 6-digit code made by the server and shown once (or "Get a new code"); price set by the server; sample guides are clearly labelled examples, no Book button |
| Visitor (SOS) | "Sent to the Yalla team" even when offline | "Sending…" → "SOS received by Yalla" only when the server has it, otherwise "SOS not sent yet" (also after 12 s) |
| Provider | Could read the visitor's code from the database; unlimited guesses | Code stored only as a hash nobody can read; 5 wrong tries lock it for 1 hour; every try logged |
| Team | Edits not recorded; SOS had no "seen" step | Every edit and security event in `audit_log`; "I'm handling it" button on SOS; unacknowledged SOS re-alerts at 3, 8 and 15 minutes |
| Anyone | Could read providers' sign-in emails; post unlimited reviews; file a complaint already marked "refunded" | Private fields moved to a private table; reviews only for your own completed booking, once; new complaints/SOS/requests always start in their first status |

Removed claims with nothing behind them: "24/7 support", "refund within 48 hours", "every driver and operator is ID-checked", "Verified guides" title.

## Audit findings
| ID | Finding | Status |
|---|---|---|
| C1 | Start code readable by provider | **Fixed** |
| C2 | Price set by the phone | **Fixed** |
| C3 | Reviews not tied to bookings | **Fixed** |
| C4 | Bookable sample providers with invented ratings | **Fixed** (kept as labelled, non-bookable examples; ratings set to 0) |
| C5 | Provider private fields public | **Fixed** |
| C6 | No backups | **Partly**: in-database snapshot before each migration + restore drill passed on staging; weekly encrypted backup workflow ready but needs 2 secrets from the owner; daily managed backups need Supabase Pro ($25/month) |
| C7 | SOS overstates delivery, no acknowledgement or escalation | **Fixed** (escalation is repeat phone alerts to the team; no call/SMS escalation, no staffed rota yet) |
| C8 | Refund / 24/7 claims | **Fixed** (wording) |
| C9 | Identity based on email in token | **Fixed** (confirmed, non-guest email required; "Confirm email" is ON in production) |
| C10 | Duplicate bookings | **Fixed** |
| C11 | Cancel at any stage | **Fixed** |
| C12 | Status settable on insert | **Fixed** |
| C13 | No audit history | **Fixed** |
| C14 | Anonymous grants | **Fixed** |
| C15 | Unlimited error reports | **Fixed** (60/min, 30-day retention) |
| C16 | CSP needs unsafe-inline | Closed for scripts on the app page in Phase 3 step 10 (styles and provider/admin pages still open) |

## Evidence (everything below was actually run)
- Local Postgres 16 with a Supabase stand-in: migrations applied twice, security tests (T1–T10) and part-2 tests passed, rollback, re-apply, tests passed again. Negative control: the same tests fail on the pre-Phase-1 database.
- Real Supabase staging (`yalla-staging`): schema + migrations applied; both test files passed; restore drill passed; pg_cron jobs active.
- Staging API end-to-end (PostgREST + guest sign-in): 16/16 passed, plus status-on-insert check.
- Production: snapshot schema `backup_20261214` (12 tables) taken first; 3 migrations applied and recorded in `schema_migrations`; 12/12 read-only checks passed; pg_cron jobs active.
- App: smoke test across 102 screen states × 6 languages passed (new checks: example guide not bookable, real guide bookable, SOS not "sent" without the server); axe 0 violations on 15 screens in light, dark and Arabic; GitHub CI: "Database security tests", "Test app", Pages and APK builds green.

## Not tested / limits (honest list)
- The visitor app's cloud booking path was not clicked through in a browser against staging (needs a staging web host); the same server functions were tested through the API instead.
- Provider app and team dashboard UIs were syntax-checked, not clicked through with real accounts.
- No real providers exist yet, so no real booking has happened end to end in production.

## Needs the owner
1. **GitHub `main` protection**: GitHub asked for an identity code sent to your email. Open repository Settings → Branches → Add classic branch protection rule, pattern `main`, leave "Allow force pushes" and "Allow deletions" unticked, Create, and enter the code.
2. **Backups**: add repository secrets `SUPABASE_DB_URL` (Supabase → Connect → Session pooler) and `BACKUP_PASSPHRASE` (any long random phrase; keep a copy). Then Actions → "Weekly database backup" → Run.
3. Before real customers: Supabase Pro ($25/month) for daily managed backups; a staffed rota before advertising any support hours.

## Rollback
`supabase/rollbacks/*.down.sql` newest first (tested locally), and `backup_20261214` in production. App: revert the merge commit on `main`.
