-- Phase 6 step 2 tests: journal cloud backup. Own rows only (read/write/delete), confirmed non-guest accounts only,
-- no team access, no anon access, bounds on day and text, server-set updated_at, rows go with the account.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000621', 'jn-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000622', 'jn-other@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000623', null, null, true),                       -- guest session
  ('00000000-0000-0000-0000-000000000624', 'jn-unconfirmed@test.local', null, false),
  ('00000000-0000-0000-0000-000000000625', 'jn-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000626', 'jn-gone@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('jn-team@test.local') on conflict do nothing;
delete from public.journal_entries where user_id::text like '00000000-0000-0000-0000-00000000062%';
create temp table t11_claims as select id::text as uid,
  json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email, 'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000062%';
grant select on t11_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t11_claims where uid = p_uid), false) $$;

-- ===== J1 owner writes, upserts, reads and deletes own days =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000621');
do $$ begin
  insert into public.journal_entries (day_index, body) values (0, 'Pyramids at sunrise'), (1, 'Khan el-Khalili');
  insert into public.journal_entries (user_id, day_index, body, updated_at)
    values (auth.uid(), 2, 'Felucca', '2000-01-01')
    on conflict (user_id, day_index) do update set body = excluded.body;
  insert into public.journal_entries (user_id, day_index, body) values (auth.uid(), 1, 'Khan el-Khalili, bought tea')
    on conflict (user_id, day_index) do update set body = excluded.body;
  assert (select count(*) from public.journal_entries) = 3, 'J1a own rows';
  assert (select body from public.journal_entries where day_index = 1) = 'Khan el-Khalili, bought tea', 'J1b upsert';
  assert (select updated_at from public.journal_entries where day_index = 2) > now() - interval '1 minute', 'J1c client time kept';
  delete from public.journal_entries where day_index = 2;
  assert (select count(*) from public.journal_entries) = 2, 'J1d delete own';
end $$;

-- ===== J2 bounds =====
do $$ begin
  begin insert into public.journal_entries (day_index, body) values (200, 'x'); assert false, 'J2a day 200';
  exception when check_violation then null; end;
  begin insert into public.journal_entries (day_index, body) values (-1, 'x'); assert false, 'J2b day -1';
  exception when check_violation then null; end;
  begin insert into public.journal_entries (day_index, body) values (5, repeat('a', 2001)); assert false, 'J2c text over 2000';
  exception when check_violation then null; end;
  begin insert into public.journal_entries (day_index, body) values (5, ''); assert false, 'J2d empty text';
  exception when check_violation then null; end;
  insert into public.journal_entries (day_index, body) values (199, repeat('ب', 2000));   -- 2000 Arabic characters fit
  delete from public.journal_entries where day_index = 199;
end $$;

-- ===== J3 another visitor: cannot read, change, delete or write for the owner =====
select pg_temp.as_user('00000000-0000-0000-0000-000000000622');
do $$ declare n int; begin
  assert (select count(*) from public.journal_entries) = 0, 'J3a reads others';
  update public.journal_entries set body = 'hacked' where user_id = '00000000-0000-0000-0000-000000000621';
  get diagnostics n = row_count; assert n = 0, 'J3b edits others';
  delete from public.journal_entries where user_id = '00000000-0000-0000-0000-000000000621';
  get diagnostics n = row_count; assert n = 0, 'J3c deletes others';
  begin insert into public.journal_entries (user_id, day_index, body) values ('00000000-0000-0000-0000-000000000621', 9, 'planted');
    assert false, 'J3d writes for others';
  exception when insufficient_privilege then null; end;
  insert into public.journal_entries (day_index, body) values (0, 'My own day');
  begin update public.journal_entries set user_id = '00000000-0000-0000-0000-000000000621' where day_index = 0;
    assert false, 'J3e moves row to another owner';
  exception when insufficient_privilege then null; end;
end $$;

-- ===== J4 guest session and unconfirmed account cannot use the backup =====
select pg_temp.as_user('00000000-0000-0000-0000-000000000623');
do $$ begin
  begin insert into public.journal_entries (day_index, body) values (0, 'guest'); assert false, 'J4a guest writes';
  exception when insufficient_privilege then null; end;
  assert (select count(*) from public.journal_entries) = 0, 'J4b guest reads';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000624');
do $$ begin
  begin insert into public.journal_entries (day_index, body) values (0, 'unconfirmed'); assert false, 'J4c unconfirmed writes';
  exception when insufficient_privilege then null; end;
end $$;

-- ===== J5 the team cannot read journals (no team policy) =====
select pg_temp.as_user('00000000-0000-0000-0000-000000000625');
do $$ begin
  assert public.is_admin(), 'J5a fixture: team member';
  assert (select count(*) from public.journal_entries) = 0, 'J5b team reads journals';
end $$;
reset role;

-- ===== J6 anon has no access at all =====
set role anon;
do $$ begin
  begin perform count(*) from public.journal_entries; assert false, 'J6a anon reads';
  exception when insufficient_privilege then null; end;
  begin insert into public.journal_entries (user_id, day_index, body) values ('00000000-0000-0000-0000-000000000621', 3, 'x'); assert false, 'J6b anon writes';
  exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== J7 owner's rows intact; text never in audit_log; rows go with the account =====
do $$ begin
  assert (select count(*) from public.journal_entries where user_id = '00000000-0000-0000-0000-000000000621') = 2, 'J7a owner rows changed';
  assert (select body from public.journal_entries where user_id = '00000000-0000-0000-0000-000000000621' and day_index = 0) = 'Pyramids at sunrise', 'J7b owner text changed';
  assert not exists (select 1 from public.audit_log where detail::text like '%Pyramids at sunrise%'), 'J7c journal text in audit_log';
  insert into public.journal_entries (user_id, day_index, body) values ('00000000-0000-0000-0000-000000000626', 0, 'to be removed');
  delete from auth.users where id = '00000000-0000-0000-0000-000000000626';
  assert not exists (select 1 from public.journal_entries where user_id = '00000000-0000-0000-0000-000000000626'), 'J7d rows kept after account deleted';
end $$;

-- ===== M11 grants and record =====
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_11_journal_backup'), 'M11 migration not recorded';
  assert not has_table_privilege('anon', 'public.journal_entries', 'select'), 'M11b anon select';
  assert not has_table_privilege('anon', 'public.journal_entries', 'insert'), 'M11c anon insert';
  assert not has_function_privilege('anon', 'public.is_full_account()', 'execute'), 'M11d anon helper';
  assert not has_function_privilege('authenticated', 'public.journal_touch()', 'execute'), 'M11e trigger function exposed';
  assert (select relrowsecurity and relforcerowsecurity from pg_class where oid = 'public.journal_entries'::regclass), 'M11f RLS not forced';
  assert not exists (select 1 from pg_policies where tablename = 'journal_entries' and qual like '%is_admin%'), 'M11g team policy present';
end $$;
select 'ALL PHASE 6 JOURNAL TESTS PASSED' as result;
