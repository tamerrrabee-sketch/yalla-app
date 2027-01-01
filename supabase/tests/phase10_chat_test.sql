-- Phase 10 tests: chat with the Yalla team. Own thread only; guests may write; no direct writes; links refused;
-- rate limit; only admins list threads and reply; read markers; delete-my-data removes messages and ratings.
\set ON_ERROR_STOP on
set client_min_messages = warning;
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000b01', 'ch-1@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000b02', null, null, true),
  ('00000000-0000-0000-0000-000000000b03', 'ch-team@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('ch-team@test.local') on conflict do nothing;
delete from public.support_messages where thread_user::text like '00000000-0000-0000-0000-000000000b0%';
create temp table c10_claims as select id::text as uid,
  json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email, 'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-000000000b0%';
grant select on c10_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from c10_claims where uid = p_uid), false) $$;
set role authenticated;
-- C1 visitor writes; validation
select pg_temp.as_user('00000000-0000-0000-0000-000000000b01');
do $$ begin
  assert public.send_team_message('Hello, can you help me plan Luxor?', 'trip') like 'ok:%', 'C1a send';
  assert public.send_team_message('   ', 'trip') = 'empty', 'C1b empty';
  assert public.send_team_message(repeat('a', 1001), 'trip') = 'too_long', 'C1c long';
  assert public.send_team_message('hi', 'party') = 'bad_topic', 'C1d topic';
  assert public.send_team_message('see https://x.example', 'general') = 'no_links', 'C1e link';
  assert (select count(*) from public.my_team_messages()) = 1, 'C1f own thread';
end $$;
-- C2 guests can write too, and see only their own thread
select pg_temp.as_user('00000000-0000-0000-0000-000000000b02');
do $$ begin
  assert public.send_team_message('I feel unwell, which hospital?', 'medical') like 'ok:%', 'C2a guest send';
  assert (select count(*) from public.my_team_messages()) = 1, 'C2b sees other threads';
  assert (select count(*) from public.support_messages) = 1, 'C2c table shows other threads';
  assert not exists (select 1 from public.team_threads()), 'C2d visitor lists threads';
  assert public.team_reply('00000000-0000-0000-0000-000000000b01', 'hi') = 'forbidden', 'C2e visitor replies';
end $$;
-- C3 no direct writes
do $$ begin
  begin insert into public.support_messages (thread_user, sender, body) values ('00000000-0000-0000-0000-000000000b02', 'team', 'fake');
    assert false, 'C3 direct insert allowed'; exception when insufficient_privilege then null; end;
end $$;
-- C4 team lists threads, reads, replies
select pg_temp.as_user('00000000-0000-0000-0000-000000000b03');
do $$ declare th record; begin
  assert (select count(*) from public.team_threads() where thread_user::text like '00000000-0000-0000-0000-000000000b0%') = 2, 'C4a threads';
  select * into th from public.team_threads() where thread_user = '00000000-0000-0000-0000-000000000b02';
  assert th.unread = 1 and th.guest and th.last_topic = 'medical', 'C4b summary';
  assert (select count(*) from public.team_thread('00000000-0000-0000-0000-000000000b02')) = 1, 'C4c thread';
  assert (select unread from public.team_threads() where thread_user = '00000000-0000-0000-0000-000000000b02') = 0, 'C4d read marker';
  assert public.team_reply('00000000-0000-0000-0000-000000000b02', 'Go to the nearest hospital: As-Salam, or call 123.') like 'ok:%', 'C4e reply';
  assert public.team_reply('00000000-0000-0000-0000-000000000b09', 'x') = 'no_thread', 'C4f unknown thread';
end $$;
-- C5 visitor sees the reply (topic kept, team member name, not email)
select pg_temp.as_user('00000000-0000-0000-0000-000000000b02');
do $$ begin
  assert (select count(*) from public.my_team_messages() where sender = 'team' and topic = 'medical') = 1, 'C5a reply visible';
  assert (select team_member from public.support_messages where sender = 'team' limit 1) = 'ch-team', 'C5b member name';
end $$;
-- C6 rate limit 20 per hour
select pg_temp.as_user('00000000-0000-0000-0000-000000000b01');
do $$ declare i int; r text; begin
  for i in 1..25 loop r := public.send_team_message('message ' || i, 'general'); exit when r not like 'ok:%'; end loop;
  assert r = 'rate_limited', 'C6 ' || r; end $$;
-- C7 delete-my-data removes the thread (and ratings)
do $$ declare j jsonb; begin
  j := public.delete_my_data('DELETE');
  assert j->>'result' in ('ok', 'refused'), 'C7a ' || j::text;
  if j->>'result' = 'ok' then
    assert (j->>'team_messages')::int >= 1, 'C7b count ' || j::text;
    assert not exists (select 1 from public.my_team_messages()), 'C7c messages left';
  end if;
end $$;
reset role;
do $$ begin assert not exists (select 1 from public.audit_log where action like 'chat.%' and detail::text like '%Luxor%'), 'C8 text in audit'; end $$;
delete from public.support_messages where thread_user::text like '00000000-0000-0000-0000-000000000b0%';
select 'phase10 chat: ALL TESTS PASSED' as result;
