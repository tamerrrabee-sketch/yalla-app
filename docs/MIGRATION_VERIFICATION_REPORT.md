# Migration verification report

| Environment | Project | Applied (public.schema_migrations) | Verified |
|---|---|---|---|
| Staging | `xolejfzrlpvqruxwtojc` | 20261214_01 … 20261214_14 | 16 Dec 2026, SQL editor; all 11 SQL test files passed after test-only fixes (storage.protect_delete, now() vs clock_timestamp) |
| Production | `mvpwzobxuijvntcgvdru` | 20261214_01 … 20261214_14 | 16 Dec 2026, after snapshot schema `backup_20261216` (16 tables, 0 bookings, 5 providers) |

Each migration has a rollback in `supabase/rollbacks/`. No migration was added in Phase 8 (visual and client-only changes).
Live read-only checks after the production run: 15/15 pass (anon gets 401 on every private table; provider-docs bucket private; `create_booking` not callable by anon; example guides still `is_demo`).

## Phase 9 reconciliation (18 Dec 2026)
- The repository now has **19** migrations: `20261214_01`–`_14` and `20261217_02`–`_06` (Phases 10–11), each with a rollback. `20261217_01_owner_admin.sql` was added on 17 Dec and removed in commit 947ad95; whether it was ever run in production is not recorded (the owner can check that his email is in `public.admins`).
- Production check, read-only, anonymous public key, 18 Dec: every table those 19 migrations create answers 401 "permission denied" (exists, protected), never "not found". This proves the tables exist; it does not prove each function version. A full check needs `select * from public.schema_migrations` in the Supabase SQL editor (owner).
- Staging: last full SQL test run as recorded in the Phase 10–11 logs; the CI job "Database security tests" runs the SQL tests on a fresh Postgres whenever `supabase/` changes (21 successful runs, last 17 Dec).
