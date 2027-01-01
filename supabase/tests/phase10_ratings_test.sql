-- Phase 10 tests: Yalla's own place ratings. One rating per confirmed account per place; guests cannot rate;
-- no direct writes; public summary only from 3 ratings, never who rated; rate limit; remove; audit without user data.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (only *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000a01', 'rt-1@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000a02', 'rt-2@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000a03', 'rt-3@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000a04', null, null, true),
  ('00000000-0000-0000-0000-000000000a05', 'rt-unconf@test.local', null, false)
on conflict do nothing;
delete from public.place_ratings where user_id::text like '00000000-0000-0000-0000-000000000a0%';
delete from public.rating_events where user_id::text like '00000000-0000-0000-0000-000000000a0%';
create temp table r10_claims as select id::text as uid,
  json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email, 'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-000000000a0%';
grant select on r10_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from r10_claims where uid = p_uid), false) $$;
set role authenticated;

-- R1 a confirmed account rates; changing replaces (one per place)
select pg_temp.as_user('00000000-0000-0000-0000-000000000a01');
do $$ begin
  assert public.rate_place('zz_test_place', 5) = 'ok', 'R1a rate';
  assert public.rate_place('zz_test_place', 4) = 'ok', 'R1b change';
  assert (select count(*) from public.place_ratings where place_id = 'zz_test_place') = 1, 'R1c one row per account';
  assert (select stars from public.place_ratings where place_id = 'zz_test_place') = 4, 'R1d changed value';
end $$;
-- R2 validation
do $$ begin
  assert public.rate_place('zz_test_place', 0) = 'bad_stars', 'R2a zero';
  assert public.rate_place('zz_test_place', 6) = 'bad_stars', 'R2b six';
  assert public.rate_place('../x', 3) = 'bad_place', 'R2c place';
end $$;
-- R3 no direct writes
do $$ begin
  begin insert into public.place_ratings (user_id, place_id, stars) values ('00000000-0000-0000-0000-000000000a01', 'zz_x', 5);
    assert false, 'R3a direct insert allowed'; exception when insufficient_privilege then null; end;
  begin update public.place_ratings set stars = 1; assert false, 'R3b direct update allowed'; exception when insufficient_privilege then null; end;
end $$;
-- R4 fewer than 3 ratings: no public summary
do $$ begin assert not exists (select 1 from public.place_rating_summary('zz_test_place')), 'R4 summary shown with 1 rating'; end $$;
-- R5 guests and unconfirmed accounts cannot rate
select pg_temp.as_user('00000000-0000-0000-0000-000000000a04');
do $$ begin assert public.rate_place('zz_test_place', 1) = 'sign_in_required', 'R5a guest rated'; end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000a05');
do $$ begin assert public.rate_place('zz_test_place', 1) = 'sign_in_required', 'R5b unconfirmed rated'; end $$;
-- R6 three accounts: summary appears, average rounded, no user ids; others cannot see individual rows
select pg_temp.as_user('00000000-0000-0000-0000-000000000a02');
do $$ begin assert public.rate_place('zz_test_place', 3) = 'ok', 'R6a';
  assert (select count(*) from public.place_ratings) = 1, 'R6b sees others'' ratings'; end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000a03');
do $$ declare s record; begin assert public.rate_place('zz_test_place', 4) = 'ok', 'R6c';
  select * into s from public.place_rating_summary('zz_test_place');
  assert s.n = 3, 'R6d count ' || s.n; assert s.avg_stars = 3.7, 'R6e avg ' || s.avg_stars; end $$;
-- R7 anonymous visitors can read the summary but not the table
reset role; set role anon;
do $$ begin assert (select n from public.place_rating_summary('zz_test_place')) = 3, 'R7a anon summary';
  begin perform 1 from public.place_ratings; assert false, 'R7b anon reads table'; exception when insufficient_privilege then null; end; end $$;
reset role; set role authenticated;
-- R8 remove own; summary disappears below 3
select pg_temp.as_user('00000000-0000-0000-0000-000000000a03');
do $$ begin assert public.remove_my_rating('zz_test_place') = 'ok', 'R8a remove';
  assert public.remove_my_rating('zz_test_place') = 'not_found', 'R8b twice';
  assert not exists (select 1 from public.place_rating_summary('zz_test_place')), 'R8c summary with 2'; end $$;
-- R9 rate limit: 30 changes per 24 h
select pg_temp.as_user('00000000-0000-0000-0000-000000000a02');
do $$ declare i int; r text; begin
  for i in 1..40 loop r := public.rate_place('zz_test_place', 1 + i % 5); exit when r <> 'ok'; end loop;
  assert r = 'rate_limited', 'R9 no rate limit: ' || r; end $$;
reset role;
-- R10 audit has the place and stars only
do $$ begin assert exists (select 1 from public.audit_log where action = 'rating.set' and entity_id = 'zz_test_place'), 'R10a no audit';
  assert not exists (select 1 from public.audit_log where action like 'rating.%' and detail::text like '%@test.local%'), 'R10b email in audit'; end $$;
delete from public.place_ratings where user_id::text like '00000000-0000-0000-0000-000000000a0%';
delete from public.rating_events where user_id::text like '00000000-0000-0000-0000-000000000a0%';
select 'phase10 ratings: ALL TESTS PASSED' as result;
