-- Yalla Phase 6 step 6b: team look-up of a visitor's loyalty points, and the team member's email kept from visitors.
-- 1. loyalty_ledger.created_by holds the email of the team member who made a correction (migration 10). Visitors could
--    read it on their own rows through the API. Column grants now let `authenticated` read every column EXCEPT
--    created_by; nobody reads it through the table any more (the team too — they use admin_loyalty_history()).
-- 2. admin_find_loyalty(p_query): team only, EXACT match on an account id or an email (case-insensitive) — no partial
--    search, so it cannot be used to list accounts. Returns at most one row (id, email, balance, earned, rows).
--    Each look-up that finds someone is written to audit_log (who looked up which account; the typed text is not kept).
-- 3. admin_loyalty_history(p_user): team only, the account's ledger rows with created_by, newest first (≤ 200).
-- Non-team callers get no rows. Corrections still go only through admin_adjust_loyalty() (migration 10).
-- Apply AFTER 20261214_01..12. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_13_loyalty_team_lookup.down.sql

revoke select on public.loyalty_ledger from authenticated;
grant select (id, user_id, booking_id, points, reason, note, created_at) on public.loyalty_ledger to authenticated;

create or replace function public.admin_find_loyalty(p_query text)
returns table (user_id uuid, email text, balance int, earned int, rows_count int)
language plpgsql security definer set search_path = public as $$
declare v_q text := btrim(coalesce(p_query, '')); v_id uuid;
begin
  if not public.is_admin() or v_q = '' or char_length(v_q) > 320 then return; end if;
  if v_q ~* '^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' then
    select u.id into v_id from auth.users u where u.id = v_q::uuid;
  else
    select u.id into v_id from auth.users u where lower(u.email) = lower(v_q) limit 1;
  end if;
  if v_id is null then return; end if;
  perform public.audit('team', 'loyalty.lookup', 'auth.users', v_id::text, null);
  return query
    select u.id, u.email::text,
           coalesce((select sum(l.points) from public.loyalty_ledger l where l.user_id = u.id), 0)::int,
           coalesce((select sum(l.points) from public.loyalty_ledger l where l.user_id = u.id and l.reason = 'booking_completed'), 0)::int,
           (select count(*) from public.loyalty_ledger l where l.user_id = u.id)::int
    from auth.users u where u.id = v_id;
end $$;
revoke all on function public.admin_find_loyalty(text) from public, anon;
grant execute on function public.admin_find_loyalty(text) to authenticated;

create or replace function public.admin_loyalty_history(p_user uuid)
returns table (id bigint, booking_id uuid, points int, reason text, note text, created_by text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select l.id, l.booking_id, l.points, l.reason, l.note, l.created_by, l.created_at
  from public.loyalty_ledger l
  where public.is_admin() and l.user_id = p_user
  order by l.created_at desc, l.id desc
  limit 200 $$;
revoke all on function public.admin_loyalty_history(uuid) from public, anon;
grant execute on function public.admin_loyalty_history(uuid) to authenticated;

insert into public.schema_migrations (version) values ('20261214_13_loyalty_team_lookup') on conflict do nothing;
