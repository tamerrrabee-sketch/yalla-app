-- Phase 4 step 9a tests: application kinds are kept (hotel / clinic / other are not turned into guides), a clinic
-- needs a medical licence, unknown kinds still get the guide rule, and hotel / clinic / other providers cannot be
-- listed in the visitor app.
-- Runs as the real roles (anon / authenticated) with PostgREST-style claims, like the other Phase 4 tests.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000491', 'knd-hotel@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000492', 'knd-clinic@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000493', 'knd-other@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000494', 'knd-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000495', 'knd-unknown@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000496', 'knd-camel@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('knd-team@test.local') on conflict do nothing;
-- re-runnable: clear what an earlier run of this file left behind
select set_config('yalla.approval_flow', 'on', false);
delete from public.provider_documents where user_id::text like '00000000-0000-0000-0000-00000000049%';
-- real Supabase forbids direct deletes from storage tables (storage.protect_delete); cleanup is best-effort there
do $cleanup$ begin delete from storage.objects where bucket_id = 'provider-docs' and name like '00000000-0000-0000-0000-00000000049%'; exception when insufficient_privilege then null; end $cleanup$;
delete from public.provider_applications where user_id::text like '00000000-0000-0000-0000-00000000049%';
delete from public.provider_private where provider_id like 't_knd_%';
delete from public.providers where id like 't_knd_%';
select set_config('yalla.approval_flow', '', false);
insert into public.provider_applications (user_id, name, phone, kind, languages, status) values
  ('00000000-0000-0000-0000-000000000491', 'Knd Hotel', '+201000000491', 'hotel', 'en', 'new'),
  ('00000000-0000-0000-0000-000000000492', 'Knd Clinic', '+201000000492', 'Clinic', 'en, ar', 'new'),
  ('00000000-0000-0000-0000-000000000493', 'Knd Other', '+201000000493', 'other', 'en', 'new'),
  ('00000000-0000-0000-0000-000000000495', 'Knd Unknown', '+201000000495', 'tour leader', 'en', 'new'),
  ('00000000-0000-0000-0000-000000000496', 'Knd Camel', '+201000000496', 'camel', 'en', 'new');
create temp table t9 (k text primary key, v text);
grant all on t9 to anon, authenticated;
insert into t9 select 'app_' || right(user_id::text, 3), id::text from public.provider_applications
  where user_id::text like '00000000-0000-0000-0000-00000000049%';
create temp table t9_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email,
  'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000049%';
grant select on t9_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t9_claims where uid = p_uid), false) $$;
create or replace function pg_temp.app(p text) returns uuid language sql as $$ select v::uuid from t9 where k = 'app_' || p $$;
create or replace function pg_temp.doc(p_kind text, p_file text) returns uuid language plpgsql as $$
declare r text; begin
  insert into storage.objects (bucket_id, name, owner_id, metadata)
    values ('provider-docs', auth.uid()::text || '/' || p_file, auth.uid()::text, '{"mimetype":"application/pdf","size":1000}');
  r := public.register_provider_document(p_kind, auth.uid()::text || '/' || p_file);
  if r not like 'ok:%' then raise exception 'register failed: %', r; end if;
  return substr(r, 4)::uuid;
end $$;

-- ===== K1 the kind mapping =====
do $$ begin
  assert public.application_provider_kind('hotel') = 'hotel', 'K1a hotel';
  assert public.application_provider_kind(' Clinic ') = 'clinic', 'K1b clinic (case/space)';
  assert public.application_provider_kind('other') = 'other', 'K1c other';
  assert public.application_provider_kind('driver') = 'driver', 'K1d driver';
  assert public.application_provider_kind('tour leader') = 'guide', 'K1e unknown kind not treated as guide';
  assert public.application_provider_kind(null) = 'guide', 'K1f empty kind not treated as guide';
  assert public.required_document_kinds('clinic') = array['medical_licence'], 'K1g clinic needs a medical licence';
  assert public.required_document_kinds('hotel') = array[]::text[], 'K1h hotel needs identity only';
  assert public.required_document_kinds('guide') = case when to_regclass('public.guide_checks') is null then array['guide_licence'] else array['guide_licence', 'syndicate_card', 'profile_photo'] end, 'K1i guide rule changed';
  assert public.required_document_kinds('driver') = array['driving_licence'], 'K1j driver rule changed';
  raise notice 'K1 ok';
end $$;

-- ===== K2 the applicant sees the documents their own kind needs =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000491');
do $$ declare j jsonb; begin
  j := public.my_provider_application();
  assert j ->> 'kind' = 'hotel', 'K2a hotel shown as ' || (j ->> 'kind');
  assert j -> 'required' = '["identity"]'::jsonb, 'K2b hotel asked for ' || (j -> 'required')::text;
  assert j -> 'missing' = '["identity"]'::jsonb, 'K2c hotel missing ' || (j -> 'missing')::text;
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000492');
do $$ declare j jsonb; begin
  j := public.my_provider_application();
  assert j ->> 'kind' = 'clinic', 'K2d clinic shown as ' || (j ->> 'kind');
  assert j -> 'required' = '["identity","medical_licence"]'::jsonb, 'K2e clinic asked for ' || (j -> 'required')::text;
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000495');
do $$ declare j jsonb; begin
  j := public.my_provider_application();
  assert j ->> 'kind' = 'guide' and j -> 'required' = (case when to_regclass('public.guide_checks') is null then '["identity","guide_licence"]' else '["identity","guide_licence","syndicate_card","profile_photo"]' end)::jsonb, 'K2f unknown kind ' || j::text;
  raise notice 'K2 ok';
end $$;
-- documents: hotel passport; clinic passport + medical licence; camel national id
select pg_temp.as_user('00000000-0000-0000-0000-000000000491');
do $$ begin insert into t9 values ('id491', pg_temp.doc('passport', 'p.pdf')::text); end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000492');
do $$ begin insert into t9 values ('id492', pg_temp.doc('passport', 'p.pdf')::text); end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000496');
do $$ begin insert into t9 values ('id496', pg_temp.doc('national_id', 'n.pdf')::text); end $$;
reset role;

-- ===== K3 approval keeps the kind and checks that kind's documents =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000494');
do $$ declare r text; begin
  perform public.review_provider_document((select v from t9 where k = 'id491')::uuid, 'accepted');
  perform public.review_provider_document((select v from t9 where k = 'id492')::uuid, 'accepted');
  perform public.review_provider_document((select v from t9 where k = 'id496')::uuid, 'accepted');
  r := public.approve_provider_application(pg_temp.app('491'), 't_knd_hotel', 2500, 'Nile view room night');
  assert r = 'ok:t_knd_hotel', 'K3a hotel with identity only not approved: ' || r;
  r := public.approve_provider_application(pg_temp.app('492'), 't_knd_clinic', 800, 'Dental check-up');
  assert r = 'documents_incomplete:medical_licence', 'K3b clinic approved without a medical licence: ' || r;
  r := public.approve_provider_application(pg_temp.app('496'), 't_knd_camel', 400, 'Camel ride at the pyramids');
  assert r = 'ok:t_knd_camel', 'K3c camel not approved: ' || r;
  r := public.approve_provider_application(pg_temp.app('495'), 't_knd_unknown', 900, 'Tour');
  assert r = 'documents_incomplete:identity,guide_licence' || (case when to_regclass('public.guide_checks') is null then '' else ',syndicate_card,profile_photo' end), 'K3d unknown kind skipped the guide rule: ' || r;
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000492');
do $$ begin insert into t9 values ('ml492', pg_temp.doc('medical_licence', 'm.pdf')::text); end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000494');
do $$ declare r text; begin
  perform public.review_provider_document((select v from t9 where k = 'ml492')::uuid, 'accepted');
  r := public.approve_provider_application(pg_temp.app('492'), 't_knd_clinic', 800, 'Dental check-up');
  assert r = 'ok:t_knd_clinic', 'K3e clinic with medical licence not approved: ' || r;
  raise notice 'K3 ok';
end $$;
reset role;
do $$ begin
  assert (select kind = 'hotel' and verified and not active from public.providers where id = 't_knd_hotel'), 'K3f hotel stored wrong';
  assert (select kind = 'clinic' and verified and not active from public.providers where id = 't_knd_clinic'), 'K3g clinic stored wrong';
  assert (select kind = 'camel' from public.providers where id = 't_knd_camel'), 'K3h camel stored wrong';
  assert exists (select 1 from public.audit_log where action = 'application.approve' and detail ->> 'provider' = 't_knd_hotel'
                 and detail ->> 'kind' = 'hotel'), 'K3i approval audit lacks the kind';
end $$;

-- ===== K4 hotel / clinic / other cannot be listed in the visitor app; others can =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000494');
do $$ begin
  begin update public.providers set active = true where id = 't_knd_hotel';
    assert false, 'K4a hotel listed'; exception when others then assert sqlerrm = 'kind_not_listable', 'K4a ' || sqlerrm; end;
  begin update public.providers set active = true where id = 't_knd_clinic';
    assert false, 'K4b clinic listed'; exception when others then assert sqlerrm = 'kind_not_listable', 'K4b ' || sqlerrm; end;
  begin insert into public.providers (id, name, kind, price_egp, service_en, active) values ('t_knd_direct', 'Direct', 'other', 100, 'Thing', true);
    assert false, 'K4c listed other inserted'; exception when others then assert sqlerrm = 'kind_not_listable', 'K4c ' || sqlerrm; end;
  update public.providers set active = true where id = 't_knd_camel';
  assert found, 'K4d camel cannot be listed';
  begin update public.providers set kind = 'hotel' where id = 't_knd_camel';
    assert false, 'K4e listed provider changed to hotel'; exception when others then assert sqlerrm = 'kind_not_listable', 'K4e ' || sqlerrm; end;
  update public.providers set active = false where id = 't_knd_camel';
  update public.providers set service_en = 'Nile view room, one night' where id = 't_knd_hotel';
  assert found, 'K4f unlisted hotel cannot be edited';
  raise notice 'K4 ok';
end $$;
reset role;
do $$ begin
  assert not (select active from public.providers where id = 't_knd_hotel'), 'K4g hotel became listed';
  assert (select bool_and(active) from public.providers where id in ('mona','salma','ahmed','hassan','youssef')), 'K4h samples unlisted';
end $$;

-- ===== M9 grants and record =====
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_09_application_kinds'), 'M9 migration not recorded';
  assert not has_function_privilege('anon', 'public.approve_provider_application(uuid,text,integer,text,text)', 'execute'), 'M9b anon approve';
  assert not has_function_privilege('anon', 'public.my_provider_application()', 'execute'), 'M9c anon own application';
  assert not has_function_privilege('authenticated', 'public.missing_documents(uuid,text,text)', 'execute'), 'M9d internal helper exposed';
end $$;
select 'ALL PHASE 4 KINDS TESTS PASSED' as result;
