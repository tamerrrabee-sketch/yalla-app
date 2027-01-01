-- Phase 7 step 2a tests: delete_my_data() / my_data_summary(). Own rows only; bookings and closed reports kept but
-- anonymised; refusals for open bookings/reports/recent SOS, team and provider accounts, missing confirmation; other
-- visitors' rows untouched; provider rating recomputed; audit row with counts and no deleted text; anon blocked.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000701', 'del-visitor@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000702', 'del-other@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000703', null, null, true),                         -- guest session
  ('00000000-0000-0000-0000-000000000704', 'del-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000705', 'del-guide@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000706', 'del-applicant@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('del-team@test.local') on conflict do nothing;
-- clean rows of an earlier run (the test can be run again on the same database)
do $$ declare t text; begin
  foreach t in array array['loyalty_ledger','reviews','reports','care_requests','sos_events','community_tips','journal_entries','provider_applications','bookings'] loop
    execute format('delete from public.%I where user_id::text like %L', t, '00000000-0000-0000-0000-00000000070%');
  end loop;
  delete from public.profiles where id::text like '00000000-0000-0000-0000-00000000070%';
end $$;
insert into public.providers (id, name, kind, languages, price_egp, service_en, active) values
  ('t_del1', 'Delete Test Guide', 'guide', '{EN}', 500, 'Delete test tour', true)
on conflict (id) do update set active = true;
insert into public.provider_private (provider_id, login_email) values ('t_del1', 'del-guide@test.local')
on conflict (provider_id) do update set login_email = excluded.login_email;
create temp table t14_claims as select id::text as uid,
  json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email, 'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000070%';
grant select on t14_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t14_claims where uid = p_uid), false) $$;

-- visitor 701 and other visitor 702 each get one row of everything
do $$ declare u uuid; b uuid; begin
  foreach u in array array['00000000-0000-0000-0000-000000000701'::uuid, '00000000-0000-0000-0000-000000000702'::uuid] loop
    insert into public.profiles (id, name, nationality) values (u, 'Visitor ' || right(u::text, 3), 'DE')
      on conflict (id) do update set name = excluded.name;
    insert into public.journal_entries (user_id, day_index, body) values (u, 0, 'Secret diary ' || right(u::text, 3))
      on conflict (user_id, day_index) do update set body = excluded.body;
    insert into public.community_tips (user_id, place_id, lang, body, status) values (u, 'giza', 'en', 'Go early before the buses', 'approved');
    insert into public.bookings (user_id, kind, provider_id, title, total_egp, status, visitor_name, meeting_point, local_id, client_ref)
      values (u, 'guide', 't_del1', 'Delete test tour', 500, 'completed', 'Hans Muster', 'Mena House lobby', 'loc-' || right(u::text, 3), 'ref-' || right(u::text, 3) || '-abc')
      returning id into b;
    insert into public.reviews (user_id, provider_id, booking_id, stars, comment, status) values (u, 't_del1', b, case when right(u::text,1) = '1' then 1 else 5 end, 'Review text ' || right(u::text, 3), 'published');
    insert into public.reports (user_id, case_no, booking_id, type, details, status) values (u, 'DEL-' || right(u::text, 3), b, 'r_other', 'Report details ' || right(u::text, 3), 'resolved');
    insert into public.care_requests (user_id, hospital, treatment, contact, status) values (u, 'Test hospital', 'Dental implant consult', '+49 151 000000', 'new');
    insert into public.sos_events (user_id, lat, lng, status, created_at) values (u, 30.0, 31.2, 'closed', now() - interval '2 days');
    insert into public.loyalty_ledger (user_id, booking_id, points, reason, created_by) values (u, b, 50, 'booking_completed', 'system');
  end loop;
end $$;
-- the provider's rating now counts both reviews (1 and 5 stars → 3.0)
do $$ begin assert (select reviews_count from public.providers where id = 't_del1') = 2, 'F1 fixture rating'; end $$;

-- ===== D1 summary: own counts only; guest and anon =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000701');
do $$ declare s jsonb := public.my_data_summary(); begin
  assert s ->> 'result' = 'ok', 'D1a result';
  assert (s ->> 'profile')::int = 1 and (s ->> 'journal')::int = 1 and (s ->> 'tips')::int = 1 and (s ->> 'reviews')::int = 1, 'D1b counts ' || s::text;
  assert (s ->> 'care_requests')::int = 1 and (s ->> 'sos')::int = 1 and (s ->> 'points_rows')::int = 1, 'D1c counts ' || s::text;
  assert (s ->> 'bookings')::int = 1 and (s ->> 'reports')::int = 1, 'D1d counts ' || s::text;
  assert jsonb_array_length(s -> 'blockers') = 0, 'D1e blockers ' || s::text;
end $$;
reset role;
set role anon;
do $$ begin
  begin perform public.my_data_summary(); assert false, 'D1f anon summary';
  exception when insufficient_privilege then null; end;
  begin perform public.delete_my_data('DELETE'); assert false, 'D1g anon delete';
  exception when insufficient_privilege then null; end;
  begin perform public.my_data_blockers('00000000-0000-0000-0000-000000000701'); assert false, 'D1h anon blockers';
  exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== D2 confirmation word required; nothing changes =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000701');
do $$ begin
  assert public.delete_my_data(null) ->> 'result' = 'confirm_required', 'D2a null';
  assert public.delete_my_data('delete') ->> 'result' = 'confirm_required', 'D2b lower case';
  assert public.delete_my_data('') ->> 'result' = 'confirm_required', 'D2c empty';
  assert (public.my_data_summary() ->> 'profile')::int = 1, 'D2d changed';
  begin perform public.my_data_blockers(auth.uid()); assert false, 'D2e helper callable';
  exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== D3 refusals: open booking, open report, recent open SOS =====
insert into public.bookings (id, user_id, kind, provider_id, title, total_egp, status, visitor_name)
  values ('00000000-0000-0000-0000-0000000007b1', '00000000-0000-0000-0000-000000000701', 'guide', 't_del1', 'Upcoming tour', 500, 'accepted', 'Hans Muster');
insert into public.reports (id, user_id, case_no, type, details, status)
  values ('00000000-0000-0000-0000-0000000007c1', '00000000-0000-0000-0000-000000000701', 'DEL-701-OPEN', 'r_noshow', 'Guide did not come', 'open');
insert into public.sos_events (id, user_id, lat, lng, status)
  values ('00000000-0000-0000-0000-0000000007d1', '00000000-0000-0000-0000-000000000701', 30.0, 31.2, 'new');
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000701');
do $$ declare r jsonb := public.delete_my_data('DELETE'); begin
  assert r ->> 'result' = 'refused', 'D3a not refused ' || r::text;
  assert r -> 'blockers' ? 'open_booking' and r -> 'blockers' ? 'open_report' and r -> 'blockers' ? 'open_sos', 'D3b blockers ' || r::text;
  assert (public.my_data_summary() -> 'blockers') = r -> 'blockers', 'D3c summary blockers differ';
  assert (public.my_data_summary() ->> 'journal')::int = 1, 'D3d deleted while refused';
end $$;
reset role;
-- an SOS older than 24 h that the team forgot to close does not block for ever; finished/cancelled bookings don't block
update public.sos_events set created_at = now() - interval '25 hours' where id = '00000000-0000-0000-0000-0000000007d1';
update public.bookings set status = 'cancelled' where id = '00000000-0000-0000-0000-0000000007b1';
update public.reports set status = 'resolved' where id = '00000000-0000-0000-0000-0000000007c1';
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000701');
do $$ begin assert jsonb_array_length(public.my_data_summary() -> 'blockers') = 0, 'D3e still blocked'; end $$;
reset role;

-- ===== D4 team, provider and applicant accounts are refused =====
insert into public.provider_applications (user_id, name, phone, kind) values ('00000000-0000-0000-0000-000000000706', 'Del Applicant', '+201000000706', 'guide');
set role authenticated;
do $$ begin
  perform pg_temp.as_user('00000000-0000-0000-0000-000000000704');
  assert public.delete_my_data('DELETE') -> 'blockers' ? 'team_account', 'D4a team';
  perform pg_temp.as_user('00000000-0000-0000-0000-000000000705');
  assert public.delete_my_data('DELETE') -> 'blockers' ? 'provider_data', 'D4b provider';
  perform pg_temp.as_user('00000000-0000-0000-0000-000000000706');
  assert public.delete_my_data('DELETE') -> 'blockers' ? 'provider_data', 'D4c applicant';
end $$;
reset role;

-- ===== D5 delete: own rows gone, bookings and reports anonymised, others untouched =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000701');
do $$ declare r jsonb := public.delete_my_data('DELETE'); s jsonb; begin
  assert r ->> 'result' = 'ok', 'D5a result ' || r::text;
  assert (r ->> 'profile')::int = 1 and (r ->> 'journal')::int = 1 and (r ->> 'tips')::int = 1 and (r ->> 'reviews')::int = 1, 'D5b counts ' || r::text;
  assert (r ->> 'care_requests')::int = 1 and (r ->> 'sos')::int = 2 and (r ->> 'points_rows')::int = 1, 'D5c counts ' || r::text;
  assert (r ->> 'bookings_anonymised')::int = 2 and (r ->> 'reports_anonymised')::int = 2, 'D5d counts ' || r::text;
  s := public.my_data_summary();
  assert (s ->> 'profile')::int = 0 and (s ->> 'journal')::int = 0 and (s ->> 'tips')::int = 0 and (s ->> 'reviews')::int = 0
     and (s ->> 'care_requests')::int = 0 and (s ->> 'sos')::int = 0 and (s ->> 'points_rows')::int = 0, 'D5e left ' || s::text;
  assert (s ->> 'bookings')::int = 2 and (s ->> 'reports')::int = 2, 'D5f bookings/reports should stay ' || s::text;
  assert public.delete_my_data('DELETE') ->> 'result' = 'ok', 'D5g second run';
end $$;
reset role;
do $$ begin
  -- bookings kept for the provider, personal fields cleared, business fields intact
  assert not exists (select 1 from public.bookings where user_id = '00000000-0000-0000-0000-000000000701'
    and (visitor_name is not null or meeting_point is not null or local_id is not null or client_ref is not null)), 'D5h booking not anonymised';
  assert (select count(*) from public.bookings where user_id = '00000000-0000-0000-0000-000000000701' and provider_id = 't_del1' and total_egp = 500) = 2, 'D5i booking facts lost';
  assert (select status from public.bookings where user_id = '00000000-0000-0000-0000-000000000701' and title = 'Delete test tour') = 'completed', 'D5j status changed';
  assert not exists (select 1 from public.reports where user_id = '00000000-0000-0000-0000-000000000701' and details is not null), 'D5k report details kept';
  assert (select type from public.reports where case_no = 'DEL-701-OPEN') = 'r_noshow', 'D5l report type lost';
  -- the other visitor's rows untouched
  assert (select name from public.profiles where id = '00000000-0000-0000-0000-000000000702') = 'Visitor 702', 'D5m other profile';
  assert (select body from public.journal_entries where user_id = '00000000-0000-0000-0000-000000000702') = 'Secret diary 702', 'D5n other journal';
  assert exists (select 1 from public.community_tips where user_id = '00000000-0000-0000-0000-000000000702'), 'D5o other tip';
  assert exists (select 1 from public.care_requests where user_id = '00000000-0000-0000-0000-000000000702'), 'D5p other care';
  assert (select visitor_name from public.bookings where user_id = '00000000-0000-0000-0000-000000000702') = 'Hans Muster', 'D5q other booking';
  assert (select details from public.reports where user_id = '00000000-0000-0000-0000-000000000702') = 'Report details 702', 'D5r other report';
  assert exists (select 1 from public.loyalty_ledger where user_id = '00000000-0000-0000-0000-000000000702'), 'D5s other points';
  -- provider rating recomputed from the remaining review (5 stars)
  assert (select reviews_count from public.providers where id = 't_del1') = 1 and (select rating from public.providers where id = 't_del1') = 5.0, 'D5t rating not recomputed';
  -- sign-in account kept; audit row with counts, never the deleted text
  assert exists (select 1 from auth.users where id = '00000000-0000-0000-0000-000000000701'), 'D5u account removed';
  assert exists (select 1 from public.audit_log where action = 'account.delete_data' and entity_id = '00000000-0000-0000-0000-000000000701'
    and actor_kind = 'visitor' and (detail ->> 'journal')::int = 1), 'D5v audit row';
  assert not exists (select 1 from public.audit_log where detail::text like '%Secret diary 701%' or detail::text like '%Hans Muster%'
    or detail::text like '%Dental implant%' or detail::text like '%Report details 701%'), 'D5w deleted text in audit_log';
end $$;

-- ===== D6 guest session: works on its own (empty) rows =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000703');
do $$ declare r jsonb := public.delete_my_data('DELETE'); begin
  assert r ->> 'result' = 'ok' and (r ->> 'profile')::int = 0, 'D6 guest ' || r::text;
end $$;
reset role;

-- ===== M14 grants and record =====
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_14_delete_my_data'), 'M14 migration not recorded';
  assert not has_function_privilege('anon', 'public.delete_my_data(text)', 'execute'), 'M14b anon delete';
  assert not has_function_privilege('anon', 'public.my_data_summary()', 'execute'), 'M14c anon summary';
  assert not has_function_privilege('authenticated', 'public.my_data_blockers(uuid)', 'execute'), 'M14d helper exposed';
  assert has_function_privilege('authenticated', 'public.delete_my_data(text)', 'execute'), 'M14e visitors cannot delete';
end $$;
select 'ALL PHASE 7 DELETE TESTS PASSED' as result;
