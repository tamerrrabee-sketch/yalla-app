# Migration verification report

| Environment | Project | Applied (public.schema_migrations) | Verified |
|---|---|---|---|
| Staging | `xolejfzrlpvqruxwtojc` | 20261214_01 … 20261214_14 | 16 Dec 2026, SQL editor; all 11 SQL test files passed after test-only fixes (storage.protect_delete, now() vs clock_timestamp) |
| Production | `mvpwzobxuijvntcgvdru` | 20261214_01 … 20261214_14 | 16 Dec 2026, after snapshot schema `backup_20261216` (16 tables, 0 bookings, 5 providers) |

Each migration has a rollback in `supabase/rollbacks/`. No migration was added in Phase 8 (visual and client-only changes).
Live read-only checks after the production run: 15/15 pass (anon gets 401 on every private table; provider-docs bucket private; `create_booking` not callable by anon; example guides still `is_demo`).
