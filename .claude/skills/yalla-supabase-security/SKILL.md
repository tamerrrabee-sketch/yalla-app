---
name: yalla-supabase-security
description: Use for any Yalla database, RLS, RPC, storage or authentication change.
---

# Yalla Supabase security

- Every change = migration `supabase/migrations/2026MMDD_NN_name.sql` + rollback `supabase/rollbacks/…` + SQL test `supabase/tests/…_test.sql`. Run `supabase/tests/run_local.sh` locally, then on staging (SQL editor), then production only after a snapshot schema and owner approval.
- Private tables are reachable only through security-definer RPCs; anon must get 401. Start codes are bcrypt hashes, verified server-side with expiry and attempt limits; every verification is audited.
- Never read, print or use the service_role key or the database password. Only the anon/publishable key belongs in the browser.
- Real Supabase forbids direct deletes from storage tables (storage.protect_delete): tests must tolerate it.
- Record applied migrations in `public.schema_migrations` and in `docs/MIGRATION_VERIFICATION_REPORT.md`.
