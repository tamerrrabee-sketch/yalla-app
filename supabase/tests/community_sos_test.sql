-- Jan 2027 tests: SOS responders (numbers private; a visitor gets the on-duty contact only after recording SOS),
-- community questions and answers (checked before shown, no author identity in public lists, badges publish at once),
-- badges set only by a two-factor team session.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-00000000c9a1', 'cq-team@test.local', now(), false),
  ('00000000-0000-0000-0000-00000000c9a2', 'cq-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-00000000c9a3', 'cq-other@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('cq-team@test.local') on conflict do nothing;
delete from public.qa_posts where user_id::text like '00000000-0000-0000-0000-00000000c9a%';
delete from public.user_badges where user_id::text like '00000000-0000-0000-0000-00000000c9a%';
delete from public.sos_events where user_id::text like '00000000-0000-0000-0000-00000000c9a%';
delete from public.sos_responders where display_name like 'Test %';
create temp table cq_claims (k text primary key, claims text);
insert into cq_claims values
  ('team2', json_build_object('sub', '00000000-0000-0000-0000-00000000c9a1', 'role', 'authenticated', 'aal', 'aal2', 'email', 'cq-team@test.local', 'is_anonymous', false)::text),
  ('team1', json_build_object('sub', '00000000-0000-0000-0000-00000000c9a1', 'role', 'authenticated', 'aal', 'aal1', 'email', 'cq-team@test.local', 'is_anonymous', false)::text),
  ('vis',   json_build_object('sub', '00000000-0000-0000-0000-00000000c9a2', 'role', 'authenticated', 'aal', 'aal1', 'email', 'cq-visitor@test.local', 'is_anonymous', false)::text),
  ('oth',   json_build_object('sub', '00000000-0000-0000-0000-00000000c9a3', 'role', 'authenticated', 'aal', 'aal1', 'email', 'cq-other@test.local', 'is_anonymous', false)::text);
grant select on cq_claims to anon, authenticated;
create or replace function pg_temp.as_k(p text) returns void language sql as $$ select set_config('request.jwt.claims', (select claims from cq_claims where k = p), false) $$;
create temp table cq_ids (k text primary key, v bigint);
grant all on cq_ids to anon, authenticated;

-- ===== S: responders =====
set role authenticated;
select pg_temp.as_k('team1');
do $$ begin
  assert public.team_set_sos_responder('Test A', '+966500000001', 0, 12) = 'not_allowed', 'S1 aal1 team sets a responder';
end $$;
select pg_temp.as_k('team2');
do $$ begin
  assert public.team_set_sos_responder('Test A', '+966 50 000 0001', 0, 12) = 'ok', 'S2 set responder A';
  assert public.team_set_sos_responder('Test B', '+20 100 000 0002', 12, 24) = 'ok', 'S3 set responder B';
  assert public.team_set_sos_responder('Test C', '12345', 0, 4) = 'bad_phone', 'S4 bad phone accepted';
  assert public.team_set_sos_responder('Test C', '+966500000003', 8, 4) = 'bad_shift', 'S5 bad shift accepted';
  assert (select count(*) from public.team_sos_responders() where display_name like 'Test %') = 2, 'S6 team cannot list responders';
  assert (select count(*) from public.team_sos_responders() where on_duty) = 1, 'S7 exactly one responder on duty';
end $$;
select pg_temp.as_k('vis');
do $$ begin
  begin perform count(*) from public.sos_responders; assert false, 'S8 visitor reads responders';
  exception when insufficient_privilege then null; end;
  assert (select count(*) from public.team_sos_responders()) = 0, 'S9 visitor lists responders through the team function';
  assert (select count(*) from public.sos_contact()) = 0, 'S10 contact shown without an SOS event';
end $$;
insert into public.sos_events (user_id) values (auth.uid());
do $$ declare c record; begin
  select * into c from public.sos_contact();
  assert c.display_name in ('Test A', 'Test B') or c.display_name is not null, 'S11 no contact after recording SOS';
  assert c.whatsapp ~ '^[0-9]{8,15}$', 'S12 WhatsApp number not digits only: ' || coalesce(c.whatsapp, 'null');
end $$;
select pg_temp.as_k('oth');
do $$ begin
  assert (select count(*) from public.sos_contact()) = 0, 'S13 another visitor gets the contact without their own SOS';
end $$;
reset role;
do $$ begin
  assert not has_function_privilege('anon', 'public.sos_contact()', 'execute'), 'S14 anon can ask for the contact';
  assert not has_table_privilege('anon', 'public.sos_responders', 'select'), 'S15 anon can read responders';
  assert exists (select 1 from public.audit_log where action = 'sos.contact_shown'), 'S16 contact not audited';
  raise notice 'S ok';
end $$;

-- ===== Q: community questions and answers =====
set role authenticated;
select pg_temp.as_k('vis');
do $$ declare r text; begin
  assert public.submit_qa('pyramids', 'short', 'en') = 'too_short', 'Q1 too short accepted';
  assert public.submit_qa('pyramids', 'Is there a shuttle, see www.example.com for more?', 'en') = 'no_links', 'Q2 link accepted';
  assert public.submit_qa('Bad Place!', 'Is the Great Pyramid open inside today?', 'en') = 'bad_place', 'Q3 bad place accepted';
  r := public.submit_qa('pyramids', 'Can I buy the ticket for inside the Great Pyramid at the gate?', 'en');
  assert r like 'ok:%', 'Q4 question not accepted: ' || r;
  insert into cq_ids values ('q1', substr(r, 4)::bigint);
  assert (select count(*) from public.list_qa('pyramids') where id = (select v from cq_ids where k = 'q1')) = 0, 'Q5 pending question shown publicly';
  assert (select status from public.my_qa('pyramids') where id = (select v from cq_ids where k = 'q1')) = 'pending', 'Q6 author cannot see own pending post';
  assert public.submit_qa('pyramids', 'Answering my own pending question here.', 'en', (select v from cq_ids where k = 'q1')) = 'bad_parent', 'Q7 answer to pending question';
  begin perform count(*) from public.qa_posts; assert false, 'Q8 visitor reads the table'; exception when insufficient_privilege then null; end;
end $$;
select pg_temp.as_k('team1');
do $$ begin
  assert public.team_review_qa((select v from cq_ids where k = 'q1'), 'approve') = 'not_allowed', 'Q9 aal1 team approves';
  assert public.team_set_badge('cq-team@test.local', 'yalla_team', 'Tester · Yalla team') = 'not_allowed', 'Q10 aal1 team sets badge';
end $$;
select pg_temp.as_k('team2');
do $$ begin
  assert (select count(*) from public.team_list_qa() where id = (select v from cq_ids where k = 'q1')) = 1, 'Q11 not in the review queue';
  assert public.team_review_qa((select v from cq_ids where k = 'q1'), 'reject') = 'note_required', 'Q12 reject without a note';
  assert public.team_review_qa((select v from cq_ids where k = 'q1'), 'approve') = 'ok', 'Q13 approve';
  assert public.team_set_badge('cq-team@test.local', 'yalla_team', 'Tester · Yalla team') = 'ok', 'Q14 set team badge';
  assert public.team_set_badge('nobody@test.local', 'yalla_team', 'Nobody') = 'no_account', 'Q15 badge for unknown account';
  assert public.team_set_badge('cq-other@test.local', 'superuser', 'X') = 'bad_badge', 'Q16 unknown badge';
  assert (select count(*) from public.team_list_badges() where email = 'cq-team@test.local') = 1, 'Q17 badge not listed';
end $$;
-- the badged team account's answer is published at once and shows the badge, never the account
select pg_temp.as_k('team2');
do $$ declare r text; begin
  r := public.submit_qa('pyramids', 'Yes, inside tickets are sold at the main gate ticket office.', 'en', (select v from cq_ids where k = 'q1'));
  assert r like 'published:%', 'Q18 team answer not published at once: ' || r;
  insert into cq_ids values ('a1', substr(r, 11)::bigint);
end $$;
select pg_temp.as_k('oth');
do $$ declare n int; begin
  select count(*) into n from public.list_qa('pyramids') where id in (select v from cq_ids);
  assert n = 2, 'Q19 approved question and answer not both listed: ' || n;
  assert (select badge_label from public.list_qa('pyramids') where id = (select v from cq_ids where k = 'a1')) = 'Tester · Yalla team', 'Q20 badge label missing';
  assert (select badge from public.list_qa('pyramids') where id = (select v from cq_ids where k = 'q1')) is null, 'Q21 visitor question shows a badge';
  assert public.delete_my_qa((select v from cq_ids where k = 'q1')) = 'not_found', 'Q22 deletes someone else''s post';
end $$;
reset role;
set role anon;
do $$ begin
  assert (select count(*) from public.list_qa('pyramids') where id in (select v from cq_ids)) = 2, 'Q23 anon cannot read approved posts';
end $$;
reset role;
do $$ begin
  assert not has_function_privilege('anon', 'public.submit_qa(text,text,text,bigint)', 'execute'), 'Q24 anon can post';
  assert not has_function_privilege('anon', 'public.team_set_badge(text,text,text)', 'execute'), 'Q25 anon can set badges';
  assert exists (select 1 from public.audit_log where action = 'badge.set'), 'Q26 badge not audited';
  raise notice 'Q ok';
end $$;
select ' ALL COMMUNITY AND SOS RESPONDER TESTS PASSED';
