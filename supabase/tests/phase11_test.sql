-- Phase 11 tests: team alerts (20261217_04), case owners (05), memories backup + inbox count + delete (06).
\set ON_ERROR_STOP on
set client_min_messages = warning;
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000c01', 'p11-v@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000c02', null, null, true),
  ('00000000-0000-0000-0000-000000000c03', 'p11-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000c04', 'p11-unconf@test.local', null, false)
on conflict do nothing;
insert into public.admins (email) values ('p11-team@test.local') on conflict do nothing;
delete from public.team_alerts; delete from public.case_owners;
delete from public.user_memories where user_id::text like '00000000-0000-0000-0000-000000000c0%';
delete from public.support_messages where thread_user::text like '00000000-0000-0000-0000-000000000c0%';
create temp table p11_claims as select id::text as uid,
  json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email, 'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-000000000c0%';
grant select on p11_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from p11_claims where uid = p_uid), false) $$;

-- A1 team posts alerts; validation
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c03');
do $$ begin
  assert public.team_post_alert('closure', 'Egyptian Museum closed today', 'Closed for an official event. Open again tomorrow 9:00.', 12,
    'المتحف المصري مقفول النهارده', 'مقفول لحدث رسمي. يفتح بكرة الساعة ٩.', 'egyptianmuseum', 'cairo') like 'ok:%', 'A1a post';
  assert public.team_post_alert('info', 'Ring road traffic', 'Heavy traffic on the Ring Road towards Giza this evening.', 3) like 'ok:%', 'A1b post plain';
  assert public.team_post_alert('panic', 'xxx', 'yyy', 3) = 'bad_level', 'A1c level';
  assert public.team_post_alert('info', 'x', 'long enough body', 3) = 'bad_title', 'A1d title';
  assert public.team_post_alert('info', 'Title ok', 'yo', 3) = 'bad_body', 'A1e body';
  assert public.team_post_alert('info', 'Title ok', 'Body is ok', 0) = 'bad_hours', 'A1f hours low';
  assert public.team_post_alert('info', 'Title ok', 'Body is ok', 721) = 'bad_hours', 'A1g hours high';
  assert public.team_post_alert('info', 'Title ok', 'Body is ok', 2, null, null, 'Bad Place!') = 'bad_place', 'A1h place';
  assert (select count(*) from public.team_alerts_list()) = 2, 'A1i list';
  assert (select posted_by from public.team_alerts_list() limit 1) = 'p11-team@test.local', 'A1j posted_by';
end $$;
-- A2 guests and anon read active alerts only, without team names; cannot post or read the table
select pg_temp.as_user('00000000-0000-0000-0000-000000000c02');
do $$ begin
  assert (select count(*) from public.active_alerts()) = 2, 'A2a active';
  assert (select level from public.active_alerts() limit 1) = 'closure', 'A2b closure first';
  assert public.team_post_alert('info', 'Fake alert', 'Fake body text', 3) = 'not_allowed', 'A2c visitor post';
  assert not exists (select 1 from public.team_alerts_list()), 'A2d visitor list';
  begin perform 1 from public.team_alerts; assert false, 'A2e table read'; exception when insufficient_privilege then null; end;
end $$;
reset role; set role anon;
do $$ begin
  assert (select count(*) from public.active_alerts()) = 2, 'A2f anon active';
  begin perform public.team_post_alert('info', 'Fake alert', 'Fake body text', 3); assert false, 'A2g anon post';
    exception when insufficient_privilege then null; end;
end $$;
reset role;
-- A3 expired and withdrawn alerts disappear
update public.team_alerts set starts_at = now() - interval '3 hours', ends_at = now() - interval '1 minute' where title_en = 'Ring road traffic';
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c03');
do $$ declare i bigint; begin
  assert (select count(*) from public.active_alerts()) = 1, 'A3a expired hidden';
  select id into i from public.team_alerts_list() where title_en like 'Egyptian Museum%';
  assert public.team_withdraw_alert(i) = 'ok', 'A3b withdraw';
  assert public.team_withdraw_alert(i) = 'not_found', 'A3c twice';
  assert (select count(*) from public.active_alerts()) = 0, 'A3d withdrawn hidden';
  assert (select count(*) from public.team_alerts_list()) = 2, 'A3e team still sees history';
end $$;
reset role;
do $$ begin
  assert (select count(*) from public.audit_log where action in ('alert.post', 'alert.withdraw')) >= 3, 'A4 audited';
end $$;

-- O1 case owners: team only, case must exist
insert into public.care_requests (id, user_id, treatment, contact) values
  ('00000000-0000-0000-0000-0000000c0a01', '00000000-0000-0000-0000-000000000c01', 'Dental implants', 'p11-v@test.local');
insert into public.support_messages (thread_user, sender, topic, body) values ('00000000-0000-0000-0000-000000000c01', 'visitor', 'general', 'hello');
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c01');
do $$ begin
  assert public.team_assign_case('care', '00000000-0000-0000-0000-0000000c0a01', 'Me') = 'not_allowed', 'O1a visitor assign';
  assert not exists (select 1 from public.case_owners), 'O1b visitor reads owners';
  begin insert into public.case_owners (kind, ref, owner) values ('care', 'x', 'y'); assert false, 'O1c direct insert';
    exception when insufficient_privilege then null; end;
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c03');
do $$ begin
  assert public.team_assign_case('care', '00000000-0000-0000-0000-0000000c0a01', 'Mona') = 'ok', 'O2a assign care';
  assert public.team_assign_case('chat', '00000000-0000-0000-0000-000000000c01', 'Karim') = 'ok', 'O2b assign chat';
  assert public.team_assign_case('care', '00000000-0000-0000-0000-0000000c0a01', 'Salma') = 'ok', 'O2c reassign';
  assert (select owner from public.case_owners where kind = 'care') = 'Salma', 'O2d owner';
  assert public.team_assign_case('care', '00000000-0000-0000-0000-0000000c0a99', 'Mona') = 'not_found', 'O2e missing case';
  assert public.team_assign_case('sos', '00000000-0000-0000-0000-0000000c0a01', 'Mona') = 'bad_kind', 'O2f kind';
  assert public.team_assign_case('care', 'drop table x;', 'Mona') = 'bad_ref', 'O2g ref';
  assert public.team_assign_case('care', '00000000-0000-0000-0000-0000000c0a01', repeat('n', 41)) = 'bad_owner', 'O2h long';
  assert public.team_assign_case('chat', '00000000-0000-0000-0000-000000000c01', '') = 'ok', 'O2i clear';
  assert (select count(*) from public.case_owners) = 1, 'O2j cleared';
  assert public.team_assign_case('chat', '00000000-0000-0000-0000-000000000c01', 'Karim') = 'ok', 'O2k assign again';
end $$;

-- M1 memories: full accounts only; validation; own row only
select pg_temp.as_user('00000000-0000-0000-0000-000000000c02');
do $$ begin
  assert public.save_my_memories(array['giza'], array['luxor']) = 'full_account_required', 'M1a guest';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c04');
do $$ begin
  assert public.save_my_memories(array['giza'], array['luxor']) = 'full_account_required', 'M1b unconfirmed';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c01');
do $$ begin
  assert public.save_my_memories(array['giza', 'karnak', 'giza'], array['luxortemple']) = 'ok', 'M1c save';
  assert (select visited from public.my_memories()) = array['giza', 'karnak'], 'M1d dedup + sorted';
  assert public.save_my_memories(array['giza'], array['x']) = 'rate_limited', 'M1e rate limit';
end $$;
reset role;
update public.user_memories set updated_at = now() - interval '1 minute';
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c01');
do $$ begin
  assert public.save_my_memories(array['Giza!'], '{}') = 'bad_key', 'M1f key';
  assert public.save_my_memories(array_fill('a'::text, array[201]), '{}') = 'too_many', 'M1g size';
  begin update public.user_memories set visited = '{}'; assert false, 'M1h direct update';
    exception when insufficient_privilege then null; end;
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c03');
do $$ begin
  assert not exists (select 1 from public.my_memories()), 'M1i other user';
  assert (select count(*) from public.user_memories) = 0, 'M1j table other rows';
end $$;

-- U1 unread team replies are counted without marking them read
select pg_temp.as_user('00000000-0000-0000-0000-000000000c03');
do $$ begin
  assert public.team_reply('00000000-0000-0000-0000-000000000c01', 'Hello! How can we help?') like 'ok:%', 'U1a reply';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c01');
do $$ begin
  assert (select unread from public.my_unread_team()) = 1, 'U1b unread';
  assert (select unread from public.my_unread_team()) = 1, 'U1c still unread';
  perform public.my_team_messages();
  assert (select unread from public.my_unread_team()) = 0, 'U1d read after opening';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000c02');
do $$ begin
  assert (select unread from public.my_unread_team()) = 0, 'U1e other visitor';
end $$;

-- D1 delete my data removes memories, chat, care and their owners
select pg_temp.as_user('00000000-0000-0000-0000-000000000c01');
do $$ declare r jsonb; begin
  r := public.delete_my_data('DELETE');
  assert r->>'result' = 'ok', 'D1a ' || r::text;
  assert (r->>'memories')::int = 1 and (r->>'care_requests')::int = 1 and (r->>'team_messages')::int = 2, 'D1b counts ' || r::text;
end $$;
reset role;
do $$ begin
  assert not exists (select 1 from public.user_memories where user_id = '00000000-0000-0000-0000-000000000c01'), 'D1c memories';
  assert not exists (select 1 from public.case_owners), 'D1d owners';
end $$;
select 'phase11: ALL TESTS PASSED';
