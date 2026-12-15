-- Rollback for 20261214_13_loyalty_team_lookup. Removes the team look-up functions and gives `authenticated` back
-- table-wide select on loyalty_ledger (RLS still limits rows to own rows / team), as after migration 10.
-- No data is changed; audit_log rows 'loyalty.lookup' are kept.
drop function if exists public.admin_loyalty_history(uuid);
drop function if exists public.admin_find_loyalty(text);
revoke select (id, user_id, booking_id, points, reason, note, created_at) on public.loyalty_ledger from authenticated;
grant select on public.loyalty_ledger to authenticated;
delete from public.schema_migrations where version = '20261214_13_loyalty_team_lookup';
