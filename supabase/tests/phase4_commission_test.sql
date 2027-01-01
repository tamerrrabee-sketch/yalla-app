-- Phase 4 step 5 tests: commission rate per provider (team-set), team-only per-booking record, nothing charged.
-- Runs as the real roles (anon / authenticated) with PostgREST-style claims, like the other Phase 4 tests.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000451', 'com-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000452', 'com-guide@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000454', 'com-team@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('com-team@test.local') on conflict do nothing;
delete from public.bookings where user_id = '00000000-0000-0000-0000-000000000451';
delete from public.availability_slots where provider_id in ('t_com1', 't_com2');
delete from public.provider_services where provider_id in ('t_com1', 't_com2');
insert into public.providers (id, name, kind, languages, price_egp, service_en, active) values
  ('t_com1', 'Com Guide One', 'guide', '{EN}', 1000, 'Com tour', true),
  ('t_com2', 'Com Guide Two', 'guide', '{EN}', 700, 'Other com tour', true)
on conflict (id) do update set price_egp = excluded.price_egp, active = true;
insert into public.provider_private (provider_id, login_email) values ('t_com1', 'com-guide@test.local')
on conflict (provider_id) do update set login_email = excluded.login_email, commission_pct = null;
update public.provider_private set commission_pct = null where provider_id = 't_com2';
insert into public.availability_slots (provider_id, starts_at, ends_at, capacity)
select pid, date_trunc('hour', now()) + interval '3 days' + (n || ' hours')::interval,
       date_trunc('hour', now()) + interval '3 days' + ((n + 1) || ' hours')::interval, 5
from (values ('t_com1'), ('t_com2')) v(pid), generate_series(0, 2) n;
create temp table t8_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email)::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000045%';
grant select on t8_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t8_claims where uid = p_uid), false) $$;
create temp table t8_slots as select provider_id, (row_number() over (partition by provider_id order by starts_at) - 1)::int as n, id
  from public.availability_slots where provider_id in ('t_com1', 't_com2');
grant select on t8_slots to anon, authenticated;
create or replace function pg_temp.slot(p_provider text, p_n int) returns uuid language sql as $$
  select id from t8_slots where provider_id = p_provider and n = p_n $$;

-- ===== C1 only the team sets a rate; bounds; audit =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000452');
do $$ begin
  assert public.admin_set_commission('t_com1', 0) = 'not_team', 'C1a provider sets own rate';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000454');
do $$ begin
  assert public.admin_set_commission('t_com1', 51) = 'bad_pct', 'C1b 51 % accepted';
  assert public.admin_set_commission('t_com1', -1) = 'bad_pct', 'C1c negative accepted';
  assert public.admin_set_commission('t_com1', 10.125) = 'bad_pct', 'C1d 3 decimals accepted';
  assert public.admin_set_commission('mona', 10) = 'demo_provider', 'C1e sample provider rate';
  assert public.admin_set_commission('nobody', 10) = 'not_found', 'C1f unknown provider';
  assert public.admin_set_commission('t_com1', 12.5) = 'ok', 'C1g set rate';
  assert (select commission_pct from public.provider_private where provider_id = 't_com1') = 12.5, 'C1h team cannot read rate';
  raise notice 'C1 ok';
end $$;
reset role;
do $$ begin
  assert exists (select 1 from public.audit_log where action = 'provider.commission' and entity_id = 't_com1'
                 and (detail ->> 'new_pct')::numeric = 12.5 and actor = '00000000-0000-0000-0000-000000000454'), 'C1i not audited';
  assert (select commission_set_by from public.provider_private where provider_id = 't_com1') = 'com-team@test.local', 'C1j setter not stored';
end $$;

-- ===== C2 bookings get a record only when the provider has a rate =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000451');
do $$ begin
  perform public.create_booking('com-ref-0001', 't_com1', p_slot_id => pg_temp.slot('t_com1', 0));
  perform public.create_booking('com-ref-0002', 't_com2', p_slot_id => pg_temp.slot('t_com2', 0));
end $$;
reset role;
do $$ begin
  assert (select commission_pct = 12.5 and base_egp = 1000 and commission_egp = 125 and not charged and c.provider_id = 't_com1'
          from public.booking_commissions c join public.bookings b on b.id = c.booking_id where b.client_ref = 'com-ref-0001'), 'C2a record wrong';
  assert not exists (select 1 from public.booking_commissions c join public.bookings b on b.id = c.booking_id
                     where b.client_ref = 'com-ref-0002'), 'C2b invented a commission for a provider without a rate';
  assert (select total_egp from public.bookings where client_ref = 'com-ref-0001') = 1000, 'C2c visitor price changed by commission';
  raise notice 'C2 ok';
end $$;

-- ===== C3 team only: visitor and provider never see it =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000451');
do $$ begin
  assert (select count(*) from public.booking_commissions) = 0, 'C3a visitor reads commissions';
  assert (select count(*) from public.provider_private) = 0, 'C3b visitor reads provider_private';
  assert (select bool_and(not (to_jsonb(b) ?| array['commission_pct', 'commission_egp']) and not (price_snapshot::text ~* 'commission'))
          from public.bookings b where client_ref like 'com-ref-%'), 'C3c commission in visitor booking';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000452');
do $$ declare j jsonb; begin
  assert (select count(*) from public.booking_commissions) = 0, 'C3d provider reads commissions';
  assert (select count(*) from public.provider_private) = 0, 'C3e provider reads provider_private';
  select x into j from public.my_provider() x;
  assert j ->> 'id' = 't_com1' and not (j ?| array['commission_pct', 'commission_set_by']), 'C3f my_provider shows commission: ' || j::text;
  assert (select count(*) from public.bookings where client_ref = 'com-ref-0001') = 1, 'C3g provider cannot see own booking';
  raise notice 'C3 ok';
end $$;
reset role;
set role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', false);
do $$ begin
  begin perform 1 from public.booking_commissions; assert false, 'C3h anon reads commissions';
  exception when insufficient_privilege then null; end;
  assert not exists (select 1 from information_schema.columns where table_schema = 'public' and table_name = 'providers'
                     and column_name like 'commission%'), 'C3i commission on the public providers table';
end $$;
reset role;

-- ===== C4 rate changes apply to new bookings only; clearing stops records =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000454');
do $$ begin assert public.admin_set_commission('t_com1', 20) = 'ok', 'C4a change rate'; end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000451');
do $$ begin perform public.create_booking('com-ref-0003', 't_com1', p_slot_id => pg_temp.slot('t_com1', 1)); end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000454');
do $$ begin assert public.admin_set_commission('t_com1', null) = 'ok', 'C4b clear rate'; end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000451');
do $$ begin perform public.create_booking('com-ref-0004', 't_com1', p_slot_id => pg_temp.slot('t_com1', 2)); end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000454');
do $$ begin
  assert (select commission_egp from public.booking_commissions c join public.bookings b on b.id = c.booking_id where b.client_ref = 'com-ref-0001') = 125, 'C4c old record changed';
  assert (select commission_egp from public.booking_commissions c join public.bookings b on b.id = c.booking_id where b.client_ref = 'com-ref-0003') = 200, 'C4d new rate not used';
  assert not exists (select 1 from public.booking_commissions c join public.bookings b on b.id = c.booking_id where b.client_ref = 'com-ref-0004'), 'C4e record after clearing';
  raise notice 'C4 ok';
end $$;
reset role;

-- ===== C5 nothing can be marked charged; no API writes =====
do $$ begin
  begin update public.booking_commissions set charged = true; assert false, 'C5a marked as charged';
  exception when check_violation then null; end;
end $$;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000454');
do $$ begin
  begin update public.booking_commissions set commission_egp = 0; assert false, 'C5b team edits a record directly';
  exception when insufficient_privilege then null; end;
  begin update public.provider_private set commission_pct = 40 where provider_id = 't_com1'; assert false, 'C5c team bypasses the audit';
  exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== M8 grants and record =====
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_08_commission'), 'M8 migration not recorded';
  assert not has_table_privilege('anon', 'public.booking_commissions', 'select'), 'M8b anon select';
  assert not has_table_privilege('authenticated', 'public.booking_commissions', 'insert'), 'M8c insert grant';
  assert not has_function_privilege('anon', 'public.admin_set_commission(text,numeric)', 'execute'), 'M8d anon sets rate';
  assert not has_function_privilege('authenticated', 'public.record_booking_commission()', 'execute'), 'M8e trigger function exposed';
end $$;
select 'ALL PHASE 4 COMMISSION TESTS PASSED' as result;
