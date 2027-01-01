-- Jan 2027 tests: team access needs two-factor sign-in. is_admin() is true only for a team account at aal2;
-- is_admin_account() tells the dashboard the account is on the team list at any level; team-only reads and team
-- functions refuse a password-only (aal1) session; visitors are unaffected.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000a51', 'mfa-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000a52', 'mfa-visitor@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('mfa-team@test.local') on conflict do nothing;
insert into public.reports (user_id, case_no, type, details)
  select '00000000-0000-0000-0000-000000000a52', 'MFA-TEST-1', 'r_other', 'two-factor test row'
  where not exists (select 1 from public.reports where case_no = 'MFA-TEST-1');
create temp table mf_claims (k text primary key, claims text);
insert into mf_claims values
  ('team1', json_build_object('sub', '00000000-0000-0000-0000-000000000a51', 'role', 'authenticated', 'aal', 'aal1', 'email', 'mfa-team@test.local', 'is_anonymous', false)::text),
  ('team0', json_build_object('sub', '00000000-0000-0000-0000-000000000a51', 'role', 'authenticated', 'email', 'mfa-team@test.local', 'is_anonymous', false)::text),
  ('team2', json_build_object('sub', '00000000-0000-0000-0000-000000000a51', 'role', 'authenticated', 'aal', 'aal2', 'email', 'mfa-team@test.local', 'is_anonymous', false)::text),
  ('vis2',  json_build_object('sub', '00000000-0000-0000-0000-000000000a52', 'role', 'authenticated', 'aal', 'aal2', 'email', 'mfa-visitor@test.local', 'is_anonymous', false)::text),
  ('vis1',  json_build_object('sub', '00000000-0000-0000-0000-000000000a52', 'role', 'authenticated', 'aal', 'aal1', 'email', 'mfa-visitor@test.local', 'is_anonymous', false)::text);
grant select on mf_claims to anon, authenticated;
create or replace function pg_temp.as_k(p text) returns void language sql as $$ select set_config('request.jwt.claims', (select claims from mf_claims where k = p), false) $$;

set role authenticated;
-- M1 team account, password only (aal1 or no aal claim): on the list, but no team powers
select pg_temp.as_k('team1');
do $$ begin
  assert public.is_admin_account(), 'M1a team account is on the list at aal1';
  assert not public.is_admin(), 'M1b no team powers at aal1';
  assert (select count(*) from public.reports where case_no = 'MFA-TEST-1') = 0, 'M1c team-only read refused at aal1';
end $$;
select pg_temp.as_k('team0');
do $$ begin assert not public.is_admin(), 'M1d no aal claim counts as aal1'; end $$;
-- M2 team account after the second factor: team powers
select pg_temp.as_k('team2');
do $$ begin
  assert public.is_admin(), 'M2a team powers at aal2';
  assert (select count(*) from public.reports where case_no = 'MFA-TEST-1') = 1, 'M2b team-only read at aal2';
end $$;
-- M3 visitor: never team, at any level; own rows still readable at aal1
select pg_temp.as_k('vis2');
do $$ begin assert not public.is_admin() and not public.is_admin_account(), 'M3a visitor at aal2 is not team'; end $$;
select pg_temp.as_k('vis1');
do $$ begin assert (select count(*) from public.reports where case_no = 'MFA-TEST-1') = 1, 'M3b visitor reads own report at aal1'; end $$;
reset role;
-- M4 privileges
do $$ begin
  assert not has_function_privilege('anon', 'public.is_admin_account()', 'execute'), 'M4a anon cannot call is_admin_account';
  assert has_function_privilege('authenticated', 'public.is_admin_account()', 'execute'), 'M4b signed-in can call is_admin_account';
end $$;
delete from public.reports where case_no = 'MFA-TEST-1';
select 'ALL ADMIN TWO-FACTOR TESTS PASSED' as result;
