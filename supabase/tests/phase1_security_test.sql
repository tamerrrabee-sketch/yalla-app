-- Phase 1 security tests. Each block runs as a real database role (anon / authenticated) with
-- PostgREST-style JWT claims, so row-level security and grants are actually exercised.
-- Run: supabase/tests/run_local.sh   (local throwaway Postgres)  — or paste into a STAGING SQL editor.
-- Any failed check raises an exception and stops the run.
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (as the database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-00000000000a', 'visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-00000000000b', 'other@test.local', now(), false),
  ('00000000-0000-0000-0000-00000000000c', 'guide@test.local', now(), false),
  ('00000000-0000-0000-0000-00000000000d', 'team@test.local', now(), false),
  ('00000000-0000-0000-0000-00000000000e', 'unconfirmed-guide@test.local', null, false),
  ('00000000-0000-0000-0000-00000000000f', null, null, true)
on conflict do nothing;
insert into public.admins (email) values ('team@test.local') on conflict do nothing;
insert into public.providers (id, name, kind, languages, price_egp, service_en, verified, active)
  values ('t_real', 'Test Guide', 'guide', '{EN}', 1200, 'Test tour', true, true) on conflict (id) do update set price_egp = 1200, active = true;
insert into public.provider_private (provider_id, login_email) values ('t_real', 'guide@test.local')
  on conflict (provider_id) do update set login_email = excluded.login_email;
create temp table t_state (k text primary key, v text);
grant all on t_state to anon, authenticated;

-- claims for each test user are prepared by the owner, because signed-in roles cannot read auth.users
create temp table t_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email, 'is_anonymous', is_anonymous)::text as claims from auth.users;
grant select on t_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t_claims where uid = p_uid), false)
$$;

-- Bookings need a free slot once Phase 4 step 2 (20261214_05) is applied. This helper books through the same
-- create_booking() either way: with a free slot of the provider when slots exist, without one before that.
do $$ begin
  if to_regclass('public.availability_slots') is not null then
    execute $q$insert into public.availability_slots (provider_id, starts_at, ends_at, capacity)
      select p, date_trunc('hour', now()) + interval '3 days', date_trunc('hour', now()) + interval '3 days 4 hours', 50
      from unnest(array['t_real']) p on conflict (provider_id, starts_at) do update set open = true, capacity = 50$q$;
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

-- ===== T1 schema: secrets and private fields are not columns the API can see =====
do $$ begin
  assert not exists (select 1 from information_schema.columns where table_schema='public' and table_name='providers' and column_name in ('login_email','ntfy_topic')), 'T1a providers still has private columns';
  assert not exists (select 1 from public.bookings where start_code is not null), 'T1b plain start codes remain';
  assert (select bool_and(is_demo and not verified and rating = 0 and reviews_count = 0) from public.providers where id in ('mona','salma','ahmed','hassan','youssef')), 'T1c sample providers not marked demo/honest';
  raise notice 'T1 ok';
end $$;

-- ===== T2 anon (not signed in) =====
set role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', false);
do $$ begin
  assert (select count(*) from public.providers) >= 1, 'T2a anon cannot list providers';
  begin perform * from public.bookings; assert false, 'T2b anon read bookings'; exception when insufficient_privilege then null; end;
  begin perform * from public.provider_private; assert false, 'T2c anon read provider_private'; exception when insufficient_privilege then null; end;
  begin perform * from public.booking_secrets; assert false, 'T2d anon read booking_secrets'; exception when insufficient_privilege then null; end;
  begin perform public.create_booking('anon-ref-1', 't_real'); assert false, 'T2e anon created booking'; exception when insufficient_privilege then null; end;
  begin perform * from public.audit_log; assert false, 'T2f anon read audit'; exception when insufficient_privilege then null; end;
  raise notice 'T2 ok';
end $$;
reset role;

-- ===== T3 visitor books: server sets price, code returned once, retry is idempotent =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000a');
do $$ declare r record; r2 record; begin
  -- direct insert is no longer possible (C2)
  begin
    insert into public.bookings (kind, provider_id, total_egp, status, start_code) values ('guide', 't_real', 1, 'completed', '1234');
    assert false, 'T3a direct insert allowed';
  exception when insufficient_privilege then null; end;
  select * into r from pg_temp.book('ref-visitor-001', 't_real', 'tomorrow 10:00', 'Ann', 'Gate 1');
  assert r.created and r.total_egp = 1200 and r.status = 'confirmed', 'T3b server price/status wrong';
  assert r.start_code ~ '^[0-9]{6}$', 'T3c code not 6 digits';
  insert into t_state values ('bid', r.booking_id::text), ('code', r.start_code);
  select * into r2 from public.create_booking('ref-visitor-001', 't_real');
  assert not r2.created and r2.booking_id = r.booking_id and r2.start_code is null, 'T3d retry created a duplicate or leaked code';
  assert (select count(*) from public.bookings where client_ref = 'ref-visitor-001') = 1, 'T3e duplicate rows';
  assert (select start_code from public.bookings where id = r.booking_id) is null, 'T3f plain code stored';
  begin perform * from public.booking_secrets; assert false, 'T3g visitor read secrets'; exception when insufficient_privilege then null; end;
  -- demo provider cannot be booked (C4)
  begin perform public.create_booking('ref-visitor-002', 'mona'); assert false, 'T3h demo booked'; exception when raise_exception then assert sqlerrm = 'demo_provider', 'T3h wrong error'; end;
  -- cannot change status directly
  update public.bookings set status = 'completed' where id = r.booking_id;
  assert (select status from public.bookings where id = r.booking_id) = 'confirmed', 'T3i visitor changed status directly';
  raise notice 'T3 ok';
end $$;
reset role;

-- ===== T4 another visitor sees nothing and cannot cancel or review it =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000b');
do $$ declare bid uuid := (select v from t_state where k='bid')::uuid; begin
  assert not exists (select 1 from public.bookings where id = bid), 'T4a other visitor sees booking';
  assert public.cancel_booking(bid) = 'not_found', 'T4b other visitor cancelled';
  assert public.renew_start_code(bid) is null, 'T4c other visitor renewed code';
  assert public.submit_review(bid, 1, 'x') = 'not_found', 'T4d other visitor reviewed';
  raise notice 'T4 ok';
end $$;
reset role;

-- ===== T5 provider: cannot read the code; wrong codes are counted and lock at 5 =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000c');
do $$ declare bid uuid := (select v from t_state where k='bid')::uuid; code text := (select v from t_state where k='code'); res text; i int; begin
  assert public.my_provider_id() = 't_real', 'T5a provider not recognised';
  assert (select start_code from public.bookings where id = bid) is null, 'T5b provider can read code';
  begin perform * from public.booking_secrets; assert false, 'T5c provider read secrets'; exception when insufficient_privilege then null; end;
  assert public.provider_set_status(bid, 'accepted') = 'ok', 'T5d accept failed';
  for i in 1..4 loop
    res := public.provider_set_status(bid, 'started', '000000');
    assert res = 'wrong_code' or code = '000000', 'T5e wrong code not rejected: ' || res;
  end loop;
  res := public.provider_set_status(bid, 'started', '999999');
  assert res = 'locked' or code = '999999', 'T5f not locked after 5 tries: ' || res;
  -- even the right code is refused while locked
  assert public.provider_set_status(bid, 'started', code) = 'locked', 'T5g right code accepted while locked';
  raise notice 'T5 ok';
end $$;
reset role;
do $$ declare bid uuid := (select v from t_state where k='bid')::uuid; begin
  assert (select count(*) from public.audit_log where entity_id = bid::text and action = 'code.wrong') = 5, 'T5h wrong attempts not all logged';
  assert exists (select 1 from public.audit_log where entity_id = bid::text and action = 'code.locked'), 'T5i lock not logged';
  raise notice 'T5 audit ok';
end $$;

-- ===== T6 visitor renews the code; provider starts with it; code is single use =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000a');
do $$ declare bid uuid := (select v from t_state where k='bid')::uuid; c text; begin
  c := public.renew_start_code(bid);
  assert c ~ '^[0-9]{6}$', 'T6a renew failed';
  update t_state set v = c where k = 'code';
  -- review before completion is refused
  assert public.submit_review(bid, 5, 'early') = 'not_eligible', 'T6b review before completion';
  raise notice 'T6 ok';
end $$;
reset role;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000c');
do $$ declare bid uuid := (select v from t_state where k='bid')::uuid; code text := (select v from t_state where k='code'); begin
  assert public.provider_set_status(bid, 'started', code) = 'ok', 'T6c right code refused';
  assert public.provider_set_status(bid, 'started', code) = 'not_allowed', 'T6d code reused';
  assert public.provider_set_status(bid, 'completed') = 'ok', 'T6e complete failed';
  raise notice 'T6 provider ok';
end $$;
reset role;

-- ===== T7 visitor: cancel only before start; one review per completed booking =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000a');
do $$ declare bid uuid := (select v from t_state where k='bid')::uuid; r record; begin
  assert public.cancel_booking(bid) = 'not_allowed', 'T7a cancelled a completed booking';
  assert public.submit_review(bid, 9, 'x') = 'bad_stars', 'T7b bad stars accepted';
  assert public.submit_review(bid, 4, 'Good tour') = 'ok', 'T7c genuine review refused';
  assert public.submit_review(bid, 1, 'again') = 'already_reviewed', 'T7d second review accepted';
  begin
    insert into public.reviews (provider_id, stars) values ('t_real', 5);
    assert false, 'T7e direct review insert allowed';
  exception when insufficient_privilege then null; end;
  assert (select rating from public.providers where id = 't_real') = 4.0 and (select reviews_count from public.providers where id = 't_real') = 1, 'T7f rating not from genuine review';
  select * into r from pg_temp.book('ref-visitor-003', 't_real');
  assert public.cancel_booking(r.booking_id) = 'ok', 'T7g cancel before start refused';
  raise notice 'T7 ok';
end $$;
reset role;

-- ===== T8 unconfirmed email and guests cannot act as provider or team =====
update public.provider_private set login_email = 'unconfirmed-guide@test.local' where provider_id = 't_real';
insert into public.admins (email) values ('unconfirmed-guide@test.local') on conflict do nothing;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000e');
do $$ begin
  assert public.my_provider_id() is null, 'T8a unconfirmed email acts as provider';
  assert not public.is_admin(), 'T8b unconfirmed email acts as team';
  raise notice 'T8 ok';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000f');
do $$ begin
  assert public.my_provider_id() is null and not public.is_admin(), 'T8c guest has powers';
  assert (select count(*) from public.provider_private) = 0, 'T8d guest reads provider_private';
  raise notice 'T8 guest ok';
end $$;
reset role;
update public.provider_private set login_email = 'guide@test.local' where provider_id = 't_real';
delete from public.admins where email = 'unconfirmed-guide@test.local';

-- ===== T9 team: reads audit and private fields, links email, acknowledges SOS, changes are logged =====
insert into public.sos_events (id, user_id, lat, lng) values ('00000000-0000-0000-0000-0000000005e5', '00000000-0000-0000-0000-00000000000a', 30.0, 31.2);
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000d');
do $$ begin
  assert public.is_admin(), 'T9a team not recognised';
  assert (select count(*) from public.audit_log) > 0, 'T9b team cannot read audit';
  assert (select count(*) from public.provider_private) >= 1, 'T9c team cannot read provider_private';
  assert public.admin_set_provider_email('t_real', 'not-an-email') = 'bad_email', 'T9d bad email accepted';
  assert public.ack_sos('00000000-0000-0000-0000-0000000005e5') = 'ok', 'T9e ack failed';
  update public.reviews set status = 'hidden' where provider_id = 't_real';
  raise notice 'T9 ok';
end $$;
reset role;
do $$ begin
  assert (select acknowledged_at is not null and status = 'contacted' from public.sos_events where id = '00000000-0000-0000-0000-0000000005e5'), 'T9f ack not stored';
  assert exists (select 1 from public.audit_log where action = 'reviews.update' and actor_kind = 'team'), 'T9g team edit not logged';
  assert (select rating = 0 and reviews_count = 0 from public.providers where id = 't_real'), 'T9h hidden review still counted';
  raise notice 'T9 audit ok';
end $$;

-- ===== T10 visitor cannot moderate reviews or read the audit log =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-00000000000a');
do $$ begin
  update public.reviews set status = 'published';
  assert (select bool_and(status = 'hidden') from public.reviews), 'T10a visitor changed review status';
  raise notice 'T10 ok';
end $$;
do $$ begin
  assert (select count(*) from public.audit_log) = 0, 'T10b visitor reads audit';
end $$;
reset role;

select 'ALL PHASE 1 SECURITY TESTS PASSED' as result;
