-- Phase 6 step 4 tests: community tips with moderation. New tips are pending and private to author + team; only the
-- team approves; the public list shows approved tips only and never the author; rejection/hide need a reason; limits;
-- no direct writes; audit without the text.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000631', 'tp-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000632', 'tp-other@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000633', null, null, true),                       -- guest session
  ('00000000-0000-0000-0000-000000000634', 'tp-unconfirmed@test.local', null, false),
  ('00000000-0000-0000-0000-000000000635', 'tp-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000636', 'tp-busy@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('tp-team@test.local') on conflict do nothing;
delete from public.community_tips where user_id::text like '00000000-0000-0000-0000-00000000063%';
create temp table t12_claims as select id::text as uid,
  json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email, 'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000063%';
grant select on t12_claims to anon, authenticated;
create temp table t12_ids (k text primary key, id bigint);
create temp table t12_start as select now() as at;   -- audit rows of this run only; now() (not clock_timestamp()) so it also works when the whole file runs as one transaction (Supabase SQL editor)
grant select, insert on t12_ids to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t12_claims where uid = p_uid), false) $$;

-- ===== T1 author submits: pending, visible to self only =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000631');
do $$ declare r text; begin
  r := public.submit_tip('  Go at opening time to avoid the tour buses.  ', 'en', 'pyramids');
  assert r like 'ok:%', 'T1a submit: ' || r;
  insert into t12_ids values ('a', substr(r, 4)::bigint);
  r := public.submit_tip('اشترِ التذاكر من الموقع الرسمي قبل الزيارة', 'ar', null);
  assert r like 'ok:%', 'T1b Arabic, no place: ' || r;
  insert into t12_ids values ('b', substr(r, 4)::bigint);
  r := public.submit_tip('Bargain politely, start at half the first price.', 'en', 'khan');
  insert into t12_ids values ('c', substr(r, 4)::bigint);
  assert (select count(*) from public.community_tips) = 3, 'T1c author sees own';
  assert (select status from public.community_tips where id = (select id from t12_ids where k = 'a')) = 'pending', 'T1d not pending';
  assert (select body from public.community_tips where id = (select id from t12_ids where k = 'a')) = 'Go at opening time to avoid the tour buses.', 'T1e not trimmed';
  assert not exists (select 1 from public.list_tips() l join t12_ids i on i.id = l.id), 'T1f pending is public';
end $$;

-- ===== T2 validation =====
do $$ begin
  assert public.submit_tip('short', 'en') = 'too_short', 'T2a short';
  assert public.submit_tip(repeat('a', 501), 'en') = 'too_long', 'T2b long';
  assert public.submit_tip('A useful tip here', 'xx') = 'bad_lang', 'T2c lang';
  assert public.submit_tip('A useful tip here', 'en', '../etc') = 'bad_place', 'T2d place';
  assert public.submit_tip('Book cheap at https://spam.example now', 'en') = 'no_links', 'T2e http link';
  assert public.submit_tip('Book cheap at www.spam.example now', 'en') = 'no_links', 'T2f www link';
  assert public.submit_tip('Visit bestguide.com for deals today', 'en') = 'no_links', 'T2g bare domain';
  assert public.submit_tip('Carry small notes. Tipping 10% is normal.', 'en') like 'ok:%', 'T2h dots in text are fine';
end $$;

-- ===== T3 no direct writes =====
do $$ begin
  begin insert into public.community_tips (user_id, lang, body, status)
      values (auth.uid(), 'en', 'Approved by myself, honest', 'approved');
    assert false, 'T3a direct insert';
  exception when insufficient_privilege then null; end;
  begin update public.community_tips set status = 'approved' where user_id = auth.uid();
    assert false, 'T3b direct update';
  exception when insufficient_privilege then null; end;
  begin delete from public.community_tips where user_id = auth.uid();
    assert false, 'T3c direct delete';
  exception when insufficient_privilege then null; end;
end $$;

-- ===== T4 others, guests, unconfirmed =====
select pg_temp.as_user('00000000-0000-0000-0000-000000000632');
do $$ begin
  assert (select count(*) from public.community_tips) = 0, 'T4a other reads pending tips';
  assert public.delete_my_tip((select id from t12_ids where k = 'a')) = 'not_found', 'T4b other deletes';
  assert public.review_tip((select id from t12_ids where k = 'a'), 'approve') = 'not_team', 'T4c visitor approves';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000633');
do $$ begin assert public.submit_tip('Guest wants to post this', 'en') = 'sign_in_required', 'T4d guest'; end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000634');
do $$ begin assert public.submit_tip('Unconfirmed wants to post', 'en') = 'sign_in_required', 'T4e unconfirmed'; end $$;

-- ===== T5 team moderation =====
select pg_temp.as_user('00000000-0000-0000-0000-000000000635');
do $$ declare a bigint := (select id from t12_ids where k = 'a'); b bigint := (select id from t12_ids where k = 'b');
  c bigint := (select id from t12_ids where k = 'c'); begin
  assert (select count(*) from public.community_tips where user_id = '00000000-0000-0000-0000-000000000631') = 4, 'T5a team reads all';
  assert public.review_tip(a, 'maybe') = 'bad_decision', 'T5b decision';
  assert public.review_tip(b, 'reject') = 'note_required', 'T5c reject without reason';
  assert public.review_tip(a, 'hide', 'x') = 'not_approved', 'T5d hide pending';
  assert public.review_tip(a, 'approve') = 'ok', 'T5e approve';
  assert public.review_tip(a, 'approve') = 'not_pending', 'T5f approve twice';
  assert public.review_tip(b, 'reject', 'Duplicate of an existing tip') = 'ok', 'T5g reject';
  assert public.review_tip(b, 'approve') = 'not_pending', 'T5h rejected is final';
  assert public.review_tip(c, 'approve') = 'ok', 'T5i approve c';
  assert public.review_tip(c, 'hide', 'no') = 'note_required', 'T5j hide without reason';
  assert public.review_tip(c, 'hide', 'Out of date') = 'ok', 'T5k hide';
  assert public.review_tip(999999999, 'approve') = 'not_found', 'T5l missing';
end $$;
reset role;

-- ===== T6 public list: approved only, no author, filters, anon allowed =====
set role anon;
do $$ declare a bigint := (select id from t12_ids where k = 'a'); begin
  assert exists (select 1 from public.list_tips() where id = a), 'T6a approved not listed';
  assert not exists (select 1 from public.list_tips() l join t12_ids i on i.id = l.id where i.k in ('b', 'c')), 'T6b rejected/hidden listed';
  assert exists (select 1 from public.list_tips('pyramids', 'en') where id = a), 'T6c filter';
  assert not exists (select 1 from public.list_tips('khan', null) where id = a), 'T6d place filter';
  assert not exists (select 1 from public.list_tips(null, 'ar') where id = a), 'T6e lang filter';
  assert (select count(*) from public.list_tips(null, null, 100000)) <= 100, 'T6f limit cap';
  begin perform count(*) from public.community_tips; assert false, 'T6g anon reads table';
  exception when insufficient_privilege then null; end;
  begin perform public.submit_tip('Anon wants to post this', 'en'); assert false, 'T6h anon submits';
  exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== T7 author sees decision + reason; can delete own =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000631');
do $$ declare b bigint := (select id from t12_ids where k = 'b'); a bigint := (select id from t12_ids where k = 'a'); begin
  assert (select status || '|' || review_note from public.community_tips where id = b) = 'rejected|Duplicate of an existing tip', 'T7a reason';
  assert public.delete_my_tip(a) = 'ok', 'T7b delete own approved';
  assert public.delete_my_tip(a) = 'not_found', 'T7c delete twice';
end $$;
reset role;
set role anon;
do $$ begin assert not exists (select 1 from public.list_tips() where id = (select id from t12_ids where k = 'a')), 'T7d deleted still listed'; end $$;
reset role;

-- ===== T8 rate limit (5 per 24 h) =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000636');
do $$ declare i int; begin
  for i in 1..5 loop assert public.submit_tip('Practical tip number ' || i || ' here', 'en') like 'ok:%', 'T8a submit ' || i; end loop;
  assert public.submit_tip('Practical tip number 6 here', 'en') = 'rate_limited', 'T8b sixth';
end $$;
reset role;

-- ===== T9 audit without text; rows go with the account =====
do $$ begin
  assert (select count(*) from public.audit_log where at >= (select at from t12_start) and action = 'tip.submit'
    and entity_id in (select id::text from t12_ids)) = 3, 'T9a submit audited';
  assert exists (select 1 from public.audit_log where at >= (select at from t12_start) and action = 'tip.approve' and entity_id = (select id::text from t12_ids where k = 'a')), 'T9b approve audited';
  assert exists (select 1 from public.audit_log where at >= (select at from t12_start) and action = 'tip.reject' and entity_id = (select id::text from t12_ids where k = 'b')), 'T9c reject audited';
  assert exists (select 1 from public.audit_log where at >= (select at from t12_start) and action = 'tip.hide' and entity_id = (select id::text from t12_ids where k = 'c')), 'T9d hide audited';
  assert exists (select 1 from public.audit_log where at >= (select at from t12_start) and action = 'tip.delete' and entity_id = (select id::text from t12_ids where k = 'a')), 'T9e delete audited';
  assert not exists (select 1 from public.audit_log where detail::text like '%tour buses%'), 'T9f tip text in audit_log';
  delete from auth.users where id = '00000000-0000-0000-0000-000000000636';
  assert not exists (select 1 from public.community_tips where user_id = '00000000-0000-0000-0000-000000000636'), 'T9g rows kept after account deleted';
end $$;

-- ===== M12 grants and record =====
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_12_community_tips'), 'M12 migration not recorded';
  assert not has_table_privilege('anon', 'public.community_tips', 'select'), 'M12b anon select';
  assert not has_table_privilege('authenticated', 'public.community_tips', 'insert'), 'M12c insert grant';
  assert not has_table_privilege('authenticated', 'public.community_tips', 'update'), 'M12d update grant';
  assert not has_function_privilege('anon', 'public.submit_tip(text, text, text)', 'execute'), 'M12e anon submit';
  assert not has_function_privilege('anon', 'public.review_tip(bigint, text, text)', 'execute'), 'M12f anon review';
  assert has_function_privilege('anon', 'public.list_tips(text, text, int)', 'execute'), 'M12g anon list';
  assert (select relrowsecurity and relforcerowsecurity from pg_class where oid = 'public.community_tips'::regclass), 'M12h RLS not forced';
end $$;
select 'ALL PHASE 6 TIPS TESTS PASSED' as result;
