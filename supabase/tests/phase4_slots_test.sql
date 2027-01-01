-- Phase 4 step 2 tests: availability slots set by the provider; bookings only on a free slot.
-- Runs as the real roles (anon / authenticated) with PostgREST-style claims, like phase1_security_test.sql.
-- Run: supabase/tests/run_local.sh (after the services tests) — or paste into the STAGING SQL editor.
-- The two-visitor race is in phase4_slots_race.sh (needs two real sessions).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000421', 'slot-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000422', 'slot-guide@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000423', 'slot-guide2@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000424', 'slot-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000425', 'slot-visitor2@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('slot-team@test.local') on conflict do nothing;
insert into public.providers (id, name, kind, languages, price_egp, service_en, verified, active) values
  ('t_slot1', 'Slot Guide One', 'guide', '{EN}', 600, 'Slot tour', true, true),
  ('t_slot2', 'Slot Guide Two', 'guide', '{EN}', 500, 'Other slot tour', true, true)
on conflict (id) do update set price_egp = excluded.price_egp, active = true;
insert into public.provider_private (provider_id, login_email) values
  ('t_slot1', 'slot-guide@test.local'), ('t_slot2', 'slot-guide2@test.local')
on conflict (provider_id) do update set login_email = excluded.login_email;
-- re-runnable: clear what an earlier run of this file left behind
delete from public.bookings where user_id in ('00000000-0000-0000-0000-000000000421', '00000000-0000-0000-0000-000000000425');
delete from public.availability_slots where provider_id in ('t_slot1', 't_slot2', 'ahmed');
delete from public.provider_services where provider_id in ('t_slot1', 't_slot2');
create temp table t5 (k text primary key, v text);
grant all on t5 to anon, authenticated;
create temp table t5_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email)::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000042%';
grant select on t5_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t5_claims where uid = p_uid), false) $$;
-- a slot in the past and a slot for a demo provider, made by the owner (the provider function refuses both)
insert into public.availability_slots (provider_id, starts_at, ends_at, capacity) values
  ('t_slot1', now() - interval '2 hours', now() - interval '1 hour', 5),
  ('ahmed', date_trunc('hour', now()) + interval '2 days', date_trunc('hour', now()) + interval '2 days 2 hours', 5);
insert into t5 select 'past', id::text from public.availability_slots where provider_id = 't_slot1' and starts_at < now();
insert into t5 select 'demo', id::text from public.availability_slots where provider_id = 'ahmed';
insert into t5 values ('d1', (date_trunc('hour', now()) + interval '5 days')::text);

-- ===== L1 provider publishes own slots =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000422');
do $$ declare r text; d timestamptz := (select v from t5 where k = 'd1')::timestamptz; begin
  assert public.provider_save_slot(null, now() - interval '1 hour', now(), 1) = 'bad_time', 'L1a past slot accepted';
  assert public.provider_save_slot(null, d, d - interval '1 hour', 1) = 'bad_time', 'L1b end before start accepted';
  assert public.provider_save_slot(null, d, d + interval '25 hours', 1) = 'bad_time', 'L1c 25-hour slot accepted';
  assert public.provider_save_slot(null, now() + interval '200 days', now() + interval '200 days 1 hour', 1) = 'bad_time', 'L1d slot 200 days ahead accepted';
  assert public.provider_save_slot(null, d, d + interval '2 hours', 0) = 'bad_capacity', 'L1e zero places accepted';
  assert public.provider_save_slot(null, d, d + interval '2 hours', 51) = 'bad_capacity', 'L1f 51 places accepted';
  r := public.provider_save_slot(null, d, d + interval '2 hours', 1);           -- one place
  assert r like 'ok:%', 'L1g create failed: ' || r;  insert into t5 values ('one', substr(r, 4));
  assert public.provider_save_slot(null, d + interval '1 hour', d + interval '3 hours', 1) = 'overlap', 'L1h overlapping slot accepted';
  r := public.provider_save_slot(null, d + interval '3 hours', d + interval '7 hours', 2);   -- two places, 4 hours
  assert r like 'ok:%', 'L1i create failed: ' || r;  insert into t5 values ('two', substr(r, 4));
  r := public.provider_save_slot(null, d + interval '8 hours', d + interval '9 hours', 3, false);   -- closed
  assert r like 'ok:%', 'L1j create closed failed: ' || r;  insert into t5 values ('closed', substr(r, 4));
  r := public.provider_save_slot(null, d + interval '10 hours', d + interval '11 hours', 1);
  assert r like 'ok:%', 'L1k create failed: ' || r;  insert into t5 values ('spare', substr(r, 4));
  assert (select count(*) from public.availability_slots where provider_id = 't_slot1') = 5, 'L1l provider cannot see own slots';
  -- no direct table writes, only the functions
  begin insert into public.availability_slots (provider_id, starts_at, ends_at) values ('t_slot1', d + interval '20 hours', d + interval '21 hours');
    assert false, 'L1m direct insert allowed'; exception when insufficient_privilege then null; end;
  begin update public.availability_slots set capacity = 50 where provider_id = 't_slot1';
    assert false, 'L1n direct update allowed'; exception when insufficient_privilege then null; end;
  raise notice 'L1 ok';
end $$;
-- the second provider cannot touch or see the first provider's slots; a visitor is not a provider
select pg_temp.as_user('00000000-0000-0000-0000-000000000423');
do $$ declare d timestamptz := (select v from t5 where k = 'd1')::timestamptz; begin
  assert public.provider_save_slot((select v from t5 where k = 'one')::uuid, d, d + interval '2 hours', 50) = 'not_found', 'L1o other provider edited a slot';
  assert public.provider_delete_slot((select v from t5 where k = 'one')::uuid) = 'not_found', 'L1p other provider deleted a slot';
  assert (select count(*) from public.availability_slots where provider_id = 't_slot1') = 0, 'L1q other provider reads slots';
  assert public.provider_save_slot(null, d, d + interval '2 hours', 1) like 'ok:%', 'L1r same time for another provider refused';
  raise notice 'L1 cross-provider ok';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000421');
do $$ declare d timestamptz := (select v from t5 where k = 'd1')::timestamptz; begin
  assert public.provider_save_slot(null, d, d + interval '2 hours', 1) = 'not_provider', 'L1s visitor created a slot';
  assert (select count(*) from public.availability_slots) = 0, 'L1t visitor reads the slot table';
  raise notice 'L1 visitor ok';
end $$;
reset role;

-- ===== L2 anon sees only free, open, future places of real providers =====
set role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', false);
do $$ begin
  begin perform * from public.availability_slots; assert false, 'L2a anon read the slot table'; exception when insufficient_privilege then null; end;
  assert (select count(*) from public.list_free_slots('t_slot1')) = 3, 'L2b wrong number of free slots (past/closed shown?)';
  assert not exists (select 1 from public.list_free_slots('t_slot1') where slot_id::text in ((select v from t5 where k = 'past'), (select v from t5 where k = 'closed'))), 'L2c past or closed slot listed';
  assert (select count(*) from public.list_free_slots('ahmed')) = 0, 'L2d demo provider slot listed';
  assert (select places_left from public.list_free_slots('t_slot1') where slot_id = (select v from t5 where k = 'two')::uuid) = 2, 'L2e places wrong';
  begin perform public.provider_save_slot(null, now() + interval '1 day', now() + interval '25 hours', 1); assert false, 'L2f anon saved a slot';
    exception when insufficient_privilege then null; end;
  raise notice 'L2 ok';
end $$;
reset role;

-- ===== L3 booking needs a free slot of that provider =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000421');
do $$ declare r record; begin
  begin perform public.create_booking('slot-ref-001', 't_slot1'); assert false, 'L3a booked without a slot';
    exception when others then assert sqlerrm = 'slot_required', 'L3a ' || sqlerrm; end;
  begin perform public.create_booking('slot-ref-002', 't_slot1', p_slot_id => (select v from t5 where k = 'past')::uuid); assert false, 'L3b booked a past slot';
    exception when others then assert sqlerrm = 'slot_unavailable', 'L3b ' || sqlerrm; end;
  begin perform public.create_booking('slot-ref-003', 't_slot1', p_slot_id => (select v from t5 where k = 'closed')::uuid); assert false, 'L3c booked a closed slot';
    exception when others then assert sqlerrm = 'slot_unavailable', 'L3c ' || sqlerrm; end;
  begin perform public.create_booking('slot-ref-004', 't_slot2', p_slot_id => (select v from t5 where k = 'one')::uuid); assert false, 'L3d booked another provider''s slot';
    exception when others then assert sqlerrm = 'slot_unavailable', 'L3d ' || sqlerrm; end;
  begin perform public.create_booking('slot-ref-005', 'ahmed', p_slot_id => (select v from t5 where k = 'demo')::uuid); assert false, 'L3e demo provider booked';
    exception when others then assert sqlerrm = 'demo_provider', 'L3e ' || sqlerrm; end;
  select * into r from public.create_booking('slot-ref-006', 't_slot1', 'any time the app says', 'Ana', 'Hotel', p_slot_id => (select v from t5 where k = 'one')::uuid);
  assert r.created and r.total_egp = 600 and r.start_code ~ '^[0-9]{6}$', 'L3f booking on a free slot failed';
  insert into t5 values ('bk1', r.booking_id::text);
  assert (select slot_id::text = (select v from t5 where k = 'one') and scheduled_for like '% (Cairo)' and scheduled_for not like '%app says%'
          and price_snapshot ? 'starts_at' from public.bookings where id = r.booking_id), 'L3g slot/time not taken from the server';
  -- the one place is gone
  begin perform public.create_booking('slot-ref-007', 't_slot1', p_slot_id => (select v from t5 where k = 'one')::uuid); assert false, 'L3h full slot booked';
    exception when others then assert sqlerrm = 'slot_full', 'L3h ' || sqlerrm; end;
  -- retry of the first request: same booking, no error although the slot is now full
  select * into r from public.create_booking('slot-ref-006', 't_slot1', p_slot_id => (select v from t5 where k = 'one')::uuid);
  assert not r.created and r.start_code is null, 'L3i retry not idempotent';
  raise notice 'L3 ok';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000421');
do $$ begin
  assert not exists (select 1 from public.list_free_slots('t_slot1') where slot_id = (select v from t5 where k = 'one')::uuid), 'L3j full slot still listed';
  raise notice 'L3 listing ok';
end $$;
reset role;

-- ===== L4 cancel and decline free the place; capacity counts live bookings =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000421');
do $$ declare r record; begin
  assert public.cancel_booking((select v from t5 where k = 'bk1')::uuid) = 'ok', 'L4a cancel failed';
  assert exists (select 1 from public.list_free_slots('t_slot1') where slot_id = (select v from t5 where k = 'one')::uuid), 'L4b cancelled place not freed';
  select * into r from public.create_booking('slot-ref-008', 't_slot1', p_slot_id => (select v from t5 where k = 'two')::uuid);
  assert r.created, 'L4c first of two places failed';
  insert into t5 values ('bk2', r.booking_id::text);
  raise notice 'L4 visitor ok';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000425');
do $$ declare r record; begin
  select * into r from public.create_booking('slot-ref-101', 't_slot1', p_slot_id => (select v from t5 where k = 'two')::uuid);
  assert r.created, 'L4d second of two places failed';
  begin perform public.create_booking('slot-ref-102', 't_slot1', p_slot_id => (select v from t5 where k = 'two')::uuid); assert false, 'L4e third booking on a 2-place slot';
    exception when others then assert sqlerrm = 'slot_full', 'L4e ' || sqlerrm; end;
  raise notice 'L4 capacity ok';
end $$;
-- the provider declines the first visitor's booking: the place comes back
select pg_temp.as_user('00000000-0000-0000-0000-000000000422');
do $$ begin
  assert public.provider_set_status((select v from t5 where k = 'bk2')::uuid, 'declined', null, 'Sorry') = 'ok', 'L4f decline failed';
  raise notice 'L4 decline ok';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000425');
do $$ begin
  assert (select places_left from public.list_free_slots('t_slot1') where slot_id = (select v from t5 where k = 'two')::uuid) = 1, 'L4g declined place not freed';
  assert (select (public.create_booking('slot-ref-103', 't_slot1', p_slot_id => (select v from t5 where k = 'two')::uuid)).created), 'L4h freed place not bookable';
  raise notice 'L4 ok';
end $$;
reset role;

-- ===== L5 provider edits: booked slots keep their times and places; delete only when empty =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000422');
do $$ declare d timestamptz := (select v from t5 where k = 'd1')::timestamptz; s uuid := (select v from t5 where k = 'two')::uuid; begin
  assert public.provider_save_slot(s, d + interval '4 hours', d + interval '8 hours', 2) = 'has_bookings', 'L5a booked slot moved';
  assert public.provider_save_slot(s, d + interval '3 hours', d + interval '7 hours', 1) = 'has_bookings', 'L5b places cut below bookings';
  assert public.provider_save_slot(s, d + interval '3 hours', d + interval '7 hours', 4) like 'ok:%', 'L5c adding places refused';
  assert public.provider_save_slot(s, d + interval '3 hours', d + interval '7 hours', 4, false) like 'ok:%', 'L5d closing refused';
  assert public.provider_delete_slot(s) = 'has_bookings', 'L5e booked slot deleted';
  assert public.provider_delete_slot((select v from t5 where k = 'spare')::uuid) = 'ok', 'L5f empty slot not deleted';
  raise notice 'L5 provider ok';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000421');
do $$ begin
  begin perform public.create_booking('slot-ref-009', 't_slot1', p_slot_id => (select v from t5 where k = 'two')::uuid); assert false, 'L5g closed slot booked';
    exception when others then assert sqlerrm = 'slot_unavailable', 'L5g ' || sqlerrm; end;
  raise notice 'L5 ok';
end $$;
reset role;

-- ===== L6 a service longer than the slot cannot be booked into it =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000422');
do $$ declare r text; d timestamptz := (select v from t5 where k = 'd1')::timestamptz; begin
  r := public.provider_save_service(null, 'Long day trip', null, 300, 2000);
  assert r like 'ok:%', 'L6a service create failed';  insert into t5 values ('svc_long', substr(r, 4));
  r := public.provider_save_slot(null, d + interval '12 hours', d + interval '20 hours', 1);
  assert r like 'ok:%', 'L6b long slot failed';  insert into t5 values ('long', substr(r, 4));
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000421');
do $$ declare r record; begin
  begin perform public.create_booking('slot-ref-010', 't_slot1', p_service_id => (select v from t5 where k = 'svc_long')::uuid,
      p_slot_id => (select v from t5 where k = 'one')::uuid); assert false, 'L6c 5-hour service in a 2-hour slot';
    exception when others then assert sqlerrm = 'slot_too_short', 'L6c ' || sqlerrm; end;
  select * into r from public.create_booking('slot-ref-011', 't_slot1', p_service_id => (select v from t5 where k = 'svc_long')::uuid,
    p_slot_id => (select v from t5 where k = 'long')::uuid);
  assert r.created and r.total_egp = 2000, 'L6d service in a long-enough slot failed or wrong price';
  raise notice 'L6 ok';
end $$;
reset role;

-- ===== L7 team reads all slots; changes are audited; one create_booking only =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000424');
do $$ begin
  assert (select count(*) from public.availability_slots where provider_id = 't_slot1') = 5, 'L7a team cannot see all slots';
  assert (select count(*) from public.bookings where slot_id = (select v from t5 where k = 'two')::uuid and status not in ('cancelled', 'declined')) = 2, 'L7b live bookings on the 2-place slot wrong';
  assert (select count(*) from public.audit_log where action = 'slot.create' and detail ->> 'provider' = 't_slot1') >= 5, 'L7c slot create not audited';
  assert exists (select 1 from public.audit_log where action = 'slot.update' and (detail ->> 'capacity')::int = 4), 'L7d slot edit not audited';
  assert exists (select 1 from public.audit_log where action = 'slot.delete' and entity_id = (select v from t5 where k = 'spare')), 'L7e slot delete not audited';
  assert exists (select 1 from public.audit_log where action = 'booking.create' and detail ->> 'slot' = (select v from t5 where k = 'long')), 'L7f booking slot not audited';
  raise notice 'L7 ok';
end $$;
reset role;
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_05_availability_slots'), 'M5 migration not recorded';
  assert (select count(*) from pg_proc where proname = 'create_booking' and pronamespace = 'public'::regnamespace) = 1, 'M5b more than one create_booking';
  assert not has_function_privilege('anon', 'public.create_booking(text,text,text,text,text,uuid,uuid)', 'execute'), 'M5c anon can call create_booking';
  assert not has_function_privilege('authenticated', 'public.slot_taken(uuid)', 'execute'), 'M5d slot_taken callable by API roles';
  assert not has_table_privilege('anon', 'public.availability_slots', 'select'), 'M5e anon can select slots';
end $$;
select 'ALL PHASE 4 SLOTS TESTS PASSED' as result;
