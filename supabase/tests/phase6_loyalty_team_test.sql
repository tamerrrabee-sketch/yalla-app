-- Phase 6 step 6b tests (migration 13): visitors cannot read who made a correction (created_by); the team looks up one
-- account by exact id or email, reads its history with created_by, and every successful look-up is audit-logged.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000661', 'Loy6b-Visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000662', 'loy6b-other@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000664', 'loy6b-team@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('loy6b-team@test.local') on conflict do nothing;
delete from public.loyalty_ledger where user_id::text like '00000000-0000-0000-0000-00000000066%';
insert into public.loyalty_ledger (user_id, points, reason, note, created_by, created_at) values
  ('00000000-0000-0000-0000-000000000661', 40, 'team_adjust', 'welcome correction', 'loy6b-team@test.local', now() - interval '2 days'),
  ('00000000-0000-0000-0000-000000000661', -15, 'team_adjust', 'double entry removed', 'loy6b-team@test.local', now() - interval '1 day');
create temp table t13_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email)::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000066%';
grant select on t13_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t13_claims where uid = p_uid), false) $$;

-- ===== T1 visitor reads own rows but never created_by =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000661');
do $$ begin
  assert (select count(*) from public.loyalty_ledger) = 2, 'T1a own rows';
  assert (select sum(points) from public.loyalty_ledger) = 25, 'T1b own points';
  assert (select string_agg(note, ',' order by created_at) from public.loyalty_ledger) = 'welcome correction,double entry removed', 'T1c notes readable';
  begin perform created_by from public.loyalty_ledger; assert false, 'T1d visitor reads created_by';
  exception when insufficient_privilege then null; end;
  begin perform * from public.loyalty_ledger; assert false, 'T1e select * reaches created_by';
  exception when insufficient_privilege then null; end;
  assert (select balance from public.my_loyalty()) = 25, 'T1f my_loyalty still works';
  -- team functions give a visitor nothing
  assert (select count(*) from public.admin_find_loyalty('loy6b-other@test.local')) = 0, 'T1g visitor finds accounts';
  assert (select count(*) from public.admin_find_loyalty('00000000-0000-0000-0000-000000000661')) = 0, 'T1h visitor finds by id';
  assert (select count(*) from public.admin_loyalty_history('00000000-0000-0000-0000-000000000661')) = 0, 'T1i visitor reads history';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000662');
do $$ begin
  assert (select count(*) from public.loyalty_ledger where user_id = '00000000-0000-0000-0000-000000000661') = 0, 'T1j other user reads rows';
  assert (select count(*) from public.admin_loyalty_history('00000000-0000-0000-0000-000000000661')) = 0, 'T1k other user reads history';
end $$;
reset role;

-- ===== T2 team: exact look-up only, history with who, audit =====
delete from public.audit_log where action = 'loyalty.lookup' and entity_id like '00000000-0000-0000-0000-00000000066%';
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000664');
do $$ declare r record; begin
  select * into r from public.admin_find_loyalty('  loy6b-visitor@TEST.local ');
  assert r.user_id = '00000000-0000-0000-0000-000000000661', 'T2a find by email (case, spaces)';
  assert r.email = 'Loy6b-Visitor@test.local' and r.balance = 25 and r.earned = 0 and r.rows_count = 2, 'T2b balance';
  assert (select count(*) from public.admin_find_loyalty('00000000-0000-0000-0000-000000000662')) = 1, 'T2c find by id';
  assert (select balance from public.admin_find_loyalty('00000000-0000-0000-0000-000000000662')) = 0, 'T2d no points = 0';
  assert (select count(*) from public.admin_find_loyalty('loy6b')) = 0, 'T2e partial email lists accounts';
  assert (select count(*) from public.admin_find_loyalty('%@test.local')) = 0, 'T2f wildcard lists accounts';
  assert (select count(*) from public.admin_find_loyalty('')) = 0, 'T2g empty';
  assert (select count(*) from public.admin_find_loyalty(null)) = 0, 'T2h null';
  assert (select count(*) from public.admin_find_loyalty('00000000-0000-0000-0000-0000000009ff')) = 0, 'T2i unknown id';
  assert (select count(*) from public.admin_loyalty_history('00000000-0000-0000-0000-000000000661')) = 2, 'T2j history rows';
  select * into r from public.admin_loyalty_history('00000000-0000-0000-0000-000000000661') limit 1;
  assert r.points = -15 and r.note = 'double entry removed' and r.created_by = 'loy6b-team@test.local', 'T2k newest first with who';
  -- the team does not read created_by through the table either (only through the function)
  begin perform created_by from public.loyalty_ledger; assert false, 'T2l team reads created_by directly';
  exception when insufficient_privilege then null; end;
  -- corrections still work and show up in the history
  assert public.admin_adjust_loyalty('00000000-0000-0000-0000-000000000661', 5, 'goodwill after complaint') = 'ok', 'T2m adjust';
  assert (select balance from public.admin_find_loyalty('00000000-0000-0000-0000-000000000661')) = 30, 'T2n new balance';
  assert (select created_by from public.admin_loyalty_history('00000000-0000-0000-0000-000000000661') limit 1) = 'loy6b-team@test.local', 'T2o who on new row';
end $$;
reset role;
do $$ begin
  assert (select count(*) from public.audit_log where action = 'loyalty.lookup' and entity_id = '00000000-0000-0000-0000-000000000661'
          and actor = '00000000-0000-0000-0000-000000000664') = 2, 'T2p look-ups not audited';
  assert not exists (select 1 from public.audit_log where action = 'loyalty.lookup' and detail is not null), 'T2q typed text kept in audit';
end $$;

-- ===== T3 anon and grants =====
set role anon;
do $$ begin
  begin perform * from public.admin_find_loyalty('loy6b-other@test.local'); assert false, 'T3a anon finds';
  exception when insufficient_privilege then null; end;
  begin perform * from public.admin_loyalty_history('00000000-0000-0000-0000-000000000661'); assert false, 'T3b anon history';
  exception when insufficient_privilege then null; end;
end $$;
reset role;
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_13_loyalty_team_lookup'), 'M13 not recorded';
  assert not has_column_privilege('authenticated', 'public.loyalty_ledger', 'created_by', 'select'), 'M13b created_by readable';
  assert has_column_privilege('authenticated', 'public.loyalty_ledger', 'note', 'select'), 'M13c note not readable';
  assert not has_table_privilege('authenticated', 'public.loyalty_ledger', 'insert'), 'M13d insert grant';
  assert not has_table_privilege('anon', 'public.loyalty_ledger', 'select'), 'M13e anon select';
end $$;
select 'ALL PHASE 6 LOYALTY TEAM TESTS PASSED' as result;
