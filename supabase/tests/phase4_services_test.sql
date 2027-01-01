-- Phase 4 step 1 tests: provider services and server-side service prices.
-- Runs as the real roles (anon / authenticated) with PostgREST-style claims, like phase1_security_test.sql.
-- Run: supabase/tests/run_local.sh (after the Phase 1 tests) — or paste into the STAGING SQL editor.
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000411', 'svc-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000412', 'svc-guide@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000413', 'svc-guide2@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000414', 'svc-team@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('svc-team@test.local') on conflict do nothing;
insert into public.providers (id, name, kind, languages, price_egp, service_en, verified, active) values
  ('t_svc1', 'Service Guide One', 'guide', '{EN}', 1000, 'Base tour', true, true),
  ('t_svc2', 'Service Guide Two', 'guide', '{EN}', 700, 'Other tour', true, true)
on conflict (id) do update set price_egp = excluded.price_egp, active = true;
insert into public.provider_private (provider_id, login_email) values
  ('t_svc1', 'svc-guide@test.local'), ('t_svc2', 'svc-guide2@test.local')
on conflict (provider_id) do update set login_email = excluded.login_email;
-- re-runnable: clear what an earlier run of this file left behind
delete from public.bookings where user_id = '00000000-0000-0000-0000-000000000411';
delete from public.provider_services where provider_id in ('t_svc1', 't_svc2');
create temp table t4 (k text primary key, v text);
grant all on t4 to anon, authenticated;
create temp table t4_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email)::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000041%';
grant select on t4_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t4_claims where uid = p_uid), false) $$;

-- Bookings need a free slot once Phase 4 step 2 (20261214_05) is applied. This helper books through the same
-- create_booking() either way: with a free slot of the provider when slots exist, without one before that.
do $$ begin
  if to_regclass('public.availability_slots') is not null then
    execute $q$insert into public.availability_slots (provider_id, starts_at, ends_at, capacity)
      select p, date_trunc('hour', now()) + interval '3 days', date_trunc('hour', now()) + interval '3 days 4 hours', 50
      from unnest(array['t_svc1','t_svc2']) p on conflict (provider_id, starts_at) do update set open = true, capacity = 50$q$;
  end if;
end $$;
create or replace function pg_temp.book(p_ref text, p_pid text, p_sched text default null, p_name text default null,
  p_meet text default null, p_svc uuid default null)
returns table (booking_id uuid, start_code text, total_egp int, status text, created boolean) language plpgsql as $$
declare fn text[] := (select proargnames from pg_proc where proname = 'create_booking' and pronamespace = 'public'::regnamespace limit 1);
begin
  if 'p_slot_id' = any(fn) then
    return query execute 'select * from public.create_booking($1, $2, $3, $4, $5, p_service_id => $6,
      p_slot_id => (select f.slot_id from public.list_free_slots($2) f order by f.starts_at limit 1))' using p_ref, p_pid, p_sched, p_name, p_meet, p_svc;
  elsif 'p_service_id' = any(fn) then
    return query execute 'select * from public.create_booking($1, $2, $3, $4, $5, p_service_id => $6)' using p_ref, p_pid, p_sched, p_name, p_meet, p_svc;
  else
    return query execute 'select * from public.create_booking($1, $2, $3, $4, $5)' using p_ref, p_pid, p_sched, p_name, p_meet;
  end if;
end $$;

-- ===== S1 provider manages own services =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000412');
do $$ declare r text; begin
  assert public.provider_save_service(null, 'x', null, 60, 500) = 'bad_title', 'S1a short title accepted';
  assert public.provider_save_service(null, 'Pyramids walk', null, 5, 500) = 'bad_duration', 'S1b 5-minute service accepted';
  assert public.provider_save_service(null, 'Pyramids walk', null, 60, 0) = 'bad_price', 'S1c zero price accepted';
  assert public.provider_save_service(null, 'Pyramids walk', null, 60, -10) = 'bad_price', 'S1d negative price accepted';
  r := public.provider_save_service(null, 'Pyramids walk', 'جولة الأهرامات', 180, 850, true, 1);
  assert r like 'ok:%', 'S1e create failed: ' || r;
  insert into t4 values ('svc_a', substr(r, 4));
  r := public.provider_save_service(null, 'Night market', null, 120, 400, false, 2);   -- inactive from the start
  assert r like 'ok:%', 'S1f create inactive failed: ' || r;
  insert into t4 values ('svc_off', substr(r, 4));
  assert (select count(*) from public.provider_services where provider_id = 't_svc1') = 2, 'S1g provider cannot see own inactive service';
  -- no direct table writes, only the function
  begin insert into public.provider_services (provider_id, title_en, duration_min, price_egp) values ('t_svc1', 'Direct', 60, 1);
    assert false, 'S1h direct insert allowed'; exception when insufficient_privilege then null; end;
  begin update public.provider_services set price_egp = 1 where provider_id = 't_svc1';
    assert false, 'S1i direct update allowed'; exception when insufficient_privilege then null; end;
  raise notice 'S1 ok';
end $$;
-- the second provider cannot touch the first provider's service
select pg_temp.as_user('00000000-0000-0000-0000-000000000413');
do $$ declare r text; begin
  assert public.provider_save_service((select v from t4 where k = 'svc_a')::uuid, 'Hijacked', null, 60, 1) = 'not_found', 'S1j other provider edited a service';
  assert (select count(*) from public.provider_services where title_en = 'Night market') = 0, 'S1k other provider sees inactive service';
  r := public.provider_save_service(null, 'Felucca ride', null, 60, 300);
  assert r like 'ok:%', 'S1l second provider create failed';
  insert into t4 values ('svc_b', substr(r, 4));
  raise notice 'S1 cross-provider ok';
end $$;
-- a visitor is not a provider
select pg_temp.as_user('00000000-0000-0000-0000-000000000411');
do $$ begin
  assert public.provider_save_service(null, 'Fake service', null, 60, 1) = 'not_provider', 'S1m visitor created a service';
  raise notice 'S1 visitor ok';
end $$;
reset role;

-- ===== S2 anon reads only active services of active, real providers =====
set role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', false);
do $$ begin
  assert (select count(*) from public.provider_services where provider_id = 't_svc1') = 1, 'S2a anon sees inactive service or none';
  assert (select price_egp from public.provider_services where provider_id = 't_svc1') = 850, 'S2b wrong price shown';
  begin perform public.provider_save_service(null, 'Anon', null, 60, 1); assert false, 'S2c anon saved a service';
    exception when insufficient_privilege then null; end;
  raise notice 'S2 ok';
end $$;
reset role;

-- ===== S3 booking uses the server price of the chosen service =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000411');
do $$ declare r record; begin
  begin perform pg_temp.book('svc-ref-0001', 't_svc1'); assert false, 'S3a booked without choosing a service';
    exception when others then assert sqlerrm = 'service_required', 'S3a wrong error ' || sqlerrm; end;
  begin perform pg_temp.book('svc-ref-0002', 't_svc1', p_svc => (select v from t4 where k = 'svc_b')::uuid);
    assert false, 'S3b booked another provider''s service'; exception when others then assert sqlerrm = 'service_unavailable', 'S3b ' || sqlerrm; end;
  begin perform pg_temp.book('svc-ref-0003', 't_svc1', p_svc => (select v from t4 where k = 'svc_off')::uuid);
    assert false, 'S3c booked an inactive service'; exception when others then assert sqlerrm = 'service_unavailable', 'S3c ' || sqlerrm; end;
  select * into r from pg_temp.book('svc-ref-0004', 't_svc1', 'Sat 10:00', 'Ana', 'Hotel', (select v from t4 where k = 'svc_a')::uuid);
  assert r.created and r.total_egp = 850 and r.start_code ~ '^[0-9]{6}$', 'S3d booking not priced from the service';
  insert into t4 values ('bk', r.booking_id::text);
  assert (select service_id::text from public.bookings where id = r.booking_id) = (select v from t4 where k = 'svc_a'), 'S3e service not stored';
  assert (select (price_snapshot ->> 'price_egp')::int = 850 and price_snapshot ->> 'service_en' = 'Pyramids walk' and (price_snapshot ->> 'duration_min')::int = 180
    from public.bookings where id = r.booking_id), 'S3f snapshot wrong';
  -- same request again: same booking, no second code
  select * into r from pg_temp.book('svc-ref-0004', 't_svc1', p_svc => (select v from t4 where k = 'svc_a')::uuid);
  assert not r.created and r.start_code is null and r.total_egp = 850, 'S3g retry not idempotent';
  raise notice 'S3 ok';
end $$;
-- the provider raises the price later: the existing booking keeps its price
select pg_temp.as_user('00000000-0000-0000-0000-000000000412');
do $$ begin
  assert public.provider_save_service((select v from t4 where k = 'svc_a')::uuid, 'Pyramids walk', 'جولة الأهرامات', 180, 990, true, 1) like 'ok:%', 'S3h edit failed';
  raise notice 'S3 price edit ok';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000411');
do $$ declare r record; begin
  assert (select total_egp from public.bookings where id = (select v from t4 where k = 'bk')::uuid) = 850, 'S3i old booking repriced';
  select * into r from pg_temp.book('svc-ref-0005', 't_svc1', p_svc => (select v from t4 where k = 'svc_a')::uuid);
  assert r.total_egp = 990, 'S3j new booking not at the new price';
  raise notice 'S3 snapshot ok';
end $$;
reset role;

-- ===== S4 provider with no services: Phase 1 behaviour (provider price) =====
delete from public.provider_services where provider_id = 't_svc2';
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000411');
do $$ declare r record; begin
  select * into r from pg_temp.book('svc-ref-0006', 't_svc2');
  assert r.created and r.total_egp = 700, 'S4a provider price not used';
  assert (select service_id is null from public.bookings where id = r.booking_id), 'S4b service set without one';
  -- demo providers stay unbookable
  begin perform public.create_booking('svc-ref-0007', 'ahmed'); assert false, 'S4c demo provider booked';
    exception when others then assert sqlerrm = 'demo_provider', 'S4c ' || sqlerrm; end;
  raise notice 'S4 ok';
end $$;
reset role;

-- ===== S5 team reads everything; changes are in the audit log =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000414');
do $$ begin
  assert (select count(*) from public.provider_services where provider_id = 't_svc1') = 2, 'S5a team cannot see all services';
  assert (select count(*) from public.audit_log where action = 'service.create' and detail ->> 'provider' = 't_svc1') >= 2, 'S5b create not audited';
  assert exists (select 1 from public.audit_log where action = 'service.update' and (detail ->> 'price_to')::int = 990), 'S5c price change not audited';
  raise notice 'S5 ok';
end $$;
reset role;
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_04_provider_services'), 'M4 migration not recorded';
  -- the old five-argument create_booking is gone (one entry point only)
  assert (select count(*) from pg_proc where proname = 'create_booking' and pronamespace = 'public'::regnamespace) = 1, 'M4b more than one create_booking';
  assert not has_function_privilege('anon', (select oid from pg_proc where proname = 'create_booking' and pronamespace = 'public'::regnamespace), 'execute'), 'M4c anon can call create_booking';
end $$;
select 'ALL PHASE 4 SERVICES TESTS PASSED' as result;
