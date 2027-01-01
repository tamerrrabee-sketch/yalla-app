-- Phase 6 step 1 tests: loyalty points ledger. Earned only from completed bookings (server price), once per booking,
-- audit-logged; visitors read only their own rows; no API writes; team corrections need a reason and cannot go below 0.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000611', 'loy-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000612', 'loy-guide@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000613', 'loy-other@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000614', 'loy-team@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('loy-team@test.local') on conflict do nothing;
delete from public.loyalty_ledger where user_id::text like '00000000-0000-0000-0000-00000000061%';
delete from public.bookings where user_id::text like '00000000-0000-0000-0000-00000000061%';
delete from public.availability_slots where provider_id = 't_loy1';
delete from public.provider_services where provider_id = 't_loy1';
insert into public.providers (id, name, kind, languages, price_egp, service_en, active) values
  ('t_loy1', 'Loyalty Guide', 'guide', '{EN}', 1234, 'Loyalty tour', true)
on conflict (id) do update set price_egp = excluded.price_egp, active = true;
insert into public.provider_private (provider_id, login_email) values ('t_loy1', 'loy-guide@test.local')
on conflict (provider_id) do update set login_email = excluded.login_email;
insert into public.availability_slots (provider_id, starts_at, ends_at, capacity)
select 't_loy1', date_trunc('hour', now()) + interval '4 days' + (n || ' hours')::interval,
       date_trunc('hour', now()) + interval '4 days' + ((n + 1) || ' hours')::interval, 5
from generate_series(0, 2) n;
create temp table t10_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email)::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000061%';
grant select on t10_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t10_claims where uid = p_uid), false) $$;
create temp table t10_slots as select (row_number() over (order by starts_at) - 1)::int as n, id
  from public.availability_slots where provider_id = 't_loy1';
create temp table t10_b (n int, id uuid, code text, total int);
grant select, insert on t10_slots, t10_b to anon, authenticated;

-- visitor books two times on free slots (server price)
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000611');
insert into t10_b select 1, b.booking_id, b.start_code, b.total_egp from public.create_booking('loy-ref-0001', 't_loy1', p_slot_id => (select id from t10_slots where n = 0)) b;
insert into t10_b select 2, b.booking_id, b.start_code, b.total_egp from public.create_booking('loy-ref-0002', 't_loy1', p_slot_id => (select id from t10_slots where n = 1)) b;
do $$ begin
  assert (select count(*) from t10_b where code is not null) = 2, 'L0 bookings not created';
  assert (select balance from public.my_loyalty()) = 0, 'L1a points before completion';
end $$;

-- ===== L2 provider completes booking 1 with the visitor's code → points = total/10, once =====
select pg_temp.as_user('00000000-0000-0000-0000-000000000612');
do $$ declare b record; begin
  select * into b from t10_b where n = 1;
  assert public.provider_set_status(b.id, 'accepted') = 'ok', 'L2a accept';
  assert public.provider_set_status(b.id, 'started', b.code) = 'ok', 'L2b start';
  assert public.provider_set_status(b.id, 'completed') = 'ok', 'L2c complete';
  assert public.provider_set_status(b.id, 'completed') = 'not_allowed', 'L2d completed twice';
end $$;
reset role;
do $$ declare b record; begin
  select * into b from t10_b where n = 1;
  assert (select count(*) from public.loyalty_ledger where booking_id = b.id) = 1, 'L2e not exactly one earn row';
  assert (select points from public.loyalty_ledger where booking_id = b.id) = b.total / 10, 'L2f points not total/10';
  assert b.total = 1234, 'L2g server price changed';
  assert exists (select 1 from public.audit_log where action = 'loyalty.earn' and entity_id = b.id::text and (detail ->> 'points')::int = 123), 'L2h earn not audited';
  -- a status flip-flop by the owner cannot earn twice
  update public.bookings set status = 'started' where id = b.id;
  update public.bookings set status = 'completed' where id = b.id;
  assert (select count(*) from public.loyalty_ledger where booking_id = b.id) = 1, 'L2i earned twice';
end $$;

-- ===== L3 cancelled / declined / not completed bookings earn nothing; sample providers earn nothing =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000611');
do $$ begin
  assert public.cancel_booking((select id from t10_b where n = 2)) = 'ok', 'L3a cancel';
end $$;
reset role;
do $$ begin
  assert not exists (select 1 from public.loyalty_ledger where booking_id = (select id from t10_b where n = 2)), 'L3b cancelled earned';
  update public.providers set is_demo = true where id = 't_loy1';
  insert into public.bookings (id, user_id, kind, provider_id, total_egp, status) values
    ('00000000-0000-0000-0000-0000000006b1', '00000000-0000-0000-0000-000000000611', 'guide', 't_loy1', 5000, 'started');
  update public.bookings set status = 'completed' where id = '00000000-0000-0000-0000-0000000006b1';
  assert not exists (select 1 from public.loyalty_ledger where booking_id = '00000000-0000-0000-0000-0000000006b1'), 'L3c sample provider earned';
  update public.providers set is_demo = false where id = 't_loy1';
  delete from public.bookings where id = '00000000-0000-0000-0000-0000000006b1';
end $$;

-- ===== L4 visitors see only their own rows; nobody writes through the API =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000611');
do $$ begin
  assert (select balance from public.my_loyalty()) = 123, 'L4a own balance';
  assert (select count(*) from public.loyalty_ledger) = 1, 'L4b own rows';
  begin insert into public.loyalty_ledger (user_id, points, reason) values (auth.uid(), 1000, 'booking_completed'); assert false, 'L4c visitor inserts points';
  exception when insufficient_privilege then null; end;
  begin update public.loyalty_ledger set points = 9999; assert false, 'L4d visitor edits points';
  exception when insufficient_privilege then null; end;
  assert public.admin_adjust_loyalty(auth.uid(), 500, 'gift to myself') = 'not_team', 'L4e visitor adjusts';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000613');
do $$ begin
  assert (select count(*) from public.loyalty_ledger) = 0, 'L4f other user reads rows';
  assert (select balance from public.my_loyalty()) = 0, 'L4g other user balance';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000612');
do $$ begin
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-000000000611', 10, 'provider bonus') = 'not_team', 'L4h provider adjusts';
end $$;
reset role;
set role anon;
do $$ begin
  begin perform count(*) from public.loyalty_ledger; assert false, 'L4i anon reads ledger';
  exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== L5 team corrections: reason, bounds, never below 0, audited =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000614');
do $$ begin
  assert (select count(*) from public.loyalty_ledger where user_id = '00000000-0000-0000-0000-000000000611') = 1, 'L5a team reads';
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-000000000611', 10, '') = 'note_required', 'L5b no reason';
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-000000000611', 0, 'zero') = 'bad_points', 'L5c zero';
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-000000000611', 200000, 'huge') = 'bad_points', 'L5d too many';
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-0000000009ff', 10, 'no such user') = 'not_found', 'L5e unknown user';
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-000000000611', -124, 'too much removed') = 'below_zero', 'L5f below zero';
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-000000000611', -23, 'duplicate visit corrected') = 'ok', 'L5g correction';
  begin delete from public.loyalty_ledger; assert false, 'L5h team deletes rows directly';
  exception when insufficient_privilege then null; end;
end $$;
reset role;
do $$ begin
  assert (select sum(points) from public.loyalty_ledger where user_id = '00000000-0000-0000-0000-000000000611') = 100, 'L5i balance';
  assert exists (select 1 from public.audit_log where action = 'loyalty.adjust' and (detail ->> 'points')::int = -23
                 and detail ->> 'note' = 'duplicate visit corrected' and actor = '00000000-0000-0000-0000-000000000614'), 'L5j not audited';
  assert (select created_by from public.loyalty_ledger where reason = 'team_adjust' and user_id = '00000000-0000-0000-0000-000000000611') = 'loy-team@test.local', 'L5k who';
  begin insert into public.loyalty_ledger (user_id, points, reason) values ('00000000-0000-0000-0000-000000000611', 5, 'team_adjust'); assert false, 'L5l adjust without note';
  exception when check_violation then null; end;
  begin insert into public.loyalty_ledger (user_id, points, reason) values ('00000000-0000-0000-0000-000000000611', 5, 'free_points'); assert false, 'L5m unknown reason';
  exception when check_violation then null; end;
end $$;

-- ===== M10 grants and record =====
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_10_loyalty_ledger'), 'M10 migration not recorded';
  assert not has_table_privilege('anon', 'public.loyalty_ledger', 'select'), 'M10b anon select';
  assert not has_table_privilege('authenticated', 'public.loyalty_ledger', 'insert'), 'M10c insert grant';
  assert not has_function_privilege('anon', 'public.my_loyalty()', 'execute'), 'M10d anon balance';
  assert not has_function_privilege('anon', 'public.admin_adjust_loyalty(uuid,integer,text)', 'execute'), 'M10e anon adjusts';
  assert not has_function_privilege('authenticated', 'public.loyalty_earn_on_complete()', 'execute'), 'M10f trigger function exposed';
end $$;
select 'ALL PHASE 6 LOYALTY TESTS PASSED' as result;
