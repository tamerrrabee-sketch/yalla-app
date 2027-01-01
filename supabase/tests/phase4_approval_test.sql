-- Phase 4 step 4 tests: team approval flow (application → documents accepted → approve/reject; verified only with
-- accepted documents; every decision audit-logged).
-- Runs as the real roles (anon / authenticated) with PostgREST-style claims, like the other Phase 4 tests.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000441', 'apr-guide@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000442', 'apr-driver@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000443', 'apr-stranger@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000444', 'apr-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000445', null, null, true),
  ('00000000-0000-0000-0000-000000000446', 'apr-existing@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000447', 'apr-taken@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('apr-team@test.local') on conflict do nothing;
-- re-runnable: clear what an earlier run of this file left behind
select set_config('yalla.approval_flow', 'on', false);
delete from public.provider_documents where user_id::text like '00000000-0000-0000-0000-00000000044%';
do $cleanup2$ begin delete from public.user_badges where user_id::text like '00000000-0000-0000-0000-00000000044%'; exception when undefined_table then null; end $cleanup2$;
-- real Supabase forbids direct deletes from storage tables (storage.protect_delete); cleanup is best-effort there
do $cleanup$ begin delete from storage.objects where bucket_id = 'provider-docs' and name like '00000000-0000-0000-0000-00000000044%'; exception when insufficient_privilege then null; end $cleanup$;
delete from public.provider_applications where user_id::text like '00000000-0000-0000-0000-00000000044%';
delete from public.provider_private where provider_id in ('t_apr_new', 't_apr_old', 't_apr_taken');
delete from public.providers where id in ('t_apr_new', 't_apr_old', 't_apr_taken', 't_apr_direct');
select set_config('yalla.approval_flow', '', false);
insert into public.providers (id, name, kind, languages, price_egp, service_en, verified, active) values
  ('t_apr_old', 'Existing Guide', 'guide', '{EN}', 900, 'Old tour', true, true),
  ('t_apr_taken', 'Taken Email', 'guide', '{EN}', 900, 'Taken tour', true, false);
insert into public.provider_private (provider_id, login_email) values
  ('t_apr_old', 'apr-existing@test.local'), ('t_apr_taken', 'apr-taken@test.local');
insert into public.provider_applications (user_id, name, phone, kind, languages, status) values
  ('00000000-0000-0000-0000-000000000441', 'Apr Guide', '+201000000441', 'guide', 'en, de', 'new'),
  ('00000000-0000-0000-0000-000000000442', 'Apr Driver', '+201000000442', 'driver', 'ar', 'new'),
  ('00000000-0000-0000-0000-000000000445', 'Apr Guest', '+201000000445', 'guide', 'en', 'new'),
  ('00000000-0000-0000-0000-000000000447', 'Apr Taken', '+201000000447', 'camel', 'en', 'new');
create temp table t7 (k text primary key, v text);
grant all on t7 to anon, authenticated;
insert into t7 select 'app_' || right(user_id::text, 3), id::text from public.provider_applications
  where user_id::text like '00000000-0000-0000-0000-00000000044%';
create temp table t7_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email,
  'is_anonymous', coalesce(is_anonymous, false))::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000044%';
grant select on t7_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t7_claims where uid = p_uid), false) $$;
create or replace function pg_temp.app(p text) returns uuid language sql as $$ select v::uuid from t7 where k = 'app_' || p $$;
-- upload + register a document as the current user; returns the document id
create or replace function pg_temp.doc(p_kind text, p_file text) returns uuid language plpgsql as $$
declare r text; begin
  insert into storage.objects (bucket_id, name, owner_id, metadata)
    values ('provider-docs', auth.uid()::text || '/' || p_file, auth.uid()::text, '{"mimetype":"application/pdf","size":1000}');
  r := public.register_provider_document(p_kind, auth.uid()::text || '/' || p_file);
  if r not like 'ok:%' then raise exception 'register failed: %', r; end if;
  return substr(r, 4)::uuid;
end $$;

-- ===== A1 inserts: decision fields and verified cannot be smuggled in =====
do $$ begin
  assert (select not verified from public.providers where id = 't_apr_old'), 'A1a provider inserted as verified';
  assert (select bool_and(provider_id is null and decision_note is null and reviewed_by is null)
          from public.provider_applications where user_id::text like '00000000-0000-0000-0000-00000000044%'), 'A1b decision fields on insert';
end $$;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000443');
insert into public.provider_applications (user_id, name, phone, kind, status, provider_id, decision_note, reviewed_by)
  values (auth.uid(), 'Sneaky', '+201000000443', 'guide', 'approved', 't_apr_old', 'self-approved', 'me');
reset role;
do $$ begin
  assert (select status = 'new' and provider_id is null and decision_note is null and reviewed_by is null
          from public.provider_applications where user_id = '00000000-0000-0000-0000-000000000443'), 'A1c applicant set own decision';
  raise notice 'A1 ok';
end $$;

-- ===== A2 nobody but the team decides =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000441');
do $$ begin
  assert public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 1000, 'Tour') = 'not_team', 'A2a applicant approves self';
  assert public.reject_provider_application(pg_temp.app('442'), 'no thanks') = 'not_team', 'A2b applicant rejects other';
  assert public.admin_set_provider_verified('t_apr_old', true) = 'not_team', 'A2c applicant verifies';
  update public.provider_applications set status = 'approved' where id = pg_temp.app('441');
  assert not found, 'A2d applicant updated own application';
  update public.providers set verified = true where id = 't_apr_old';
  assert not found, 'A2e applicant verified a provider';
  raise notice 'A2 ok';
end $$;
reset role;
set role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', false);
do $$ begin
  begin perform public.approve_provider_application(gen_random_uuid(), 'x1', 1, 'xx'); assert false, 'A2f anon can approve';
  exception when insufficient_privilege then null; end;
  begin perform public.my_provider_application(); assert false, 'A2g anon can read applications';
  exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== A3 the team cannot bypass the flow from the dashboard =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000444');
do $$ begin
  update public.provider_applications set status = 'called' where id = pg_temp.app('441');
  assert found, 'A3a team cannot set a working state';
  update public.provider_applications set status = 'vetting', notes = 'met at office' where id = pg_temp.app('441');
  begin update public.provider_applications set status = 'approved' where id = pg_temp.app('441');
    assert false, 'A3b direct approve'; exception when others then assert sqlerrm = 'use_approval_flow', 'A3b ' || sqlerrm; end;
  begin update public.provider_applications set status = 'rejected' where id = pg_temp.app('442');
    assert false, 'A3c direct reject'; exception when others then assert sqlerrm = 'use_approval_flow', 'A3c ' || sqlerrm; end;
  begin update public.provider_applications set provider_id = 't_apr_old' where id = pg_temp.app('442');
    assert false, 'A3d direct link'; exception when others then assert sqlerrm = 'use_approval_flow', 'A3d ' || sqlerrm; end;
  begin update public.providers set verified = true where id = 't_apr_old';
    assert false, 'A3e direct verify'; exception when others then assert sqlerrm = 'use_verification_flow', 'A3e ' || sqlerrm; end;
  insert into public.providers (id, name, kind, price_egp, service_en, verified, active) values ('t_apr_direct', 'Direct', 'guide', 500, 'Direct tour', true, false);
  assert (select not verified from public.providers where id = 't_apr_direct'), 'A3f direct insert kept verified';
  update public.providers set active = false where id = 't_apr_old';
  assert found, 'A3g team cannot hide a provider';
  update public.providers set active = true where id = 't_apr_old';
  raise notice 'A3 ok';
end $$;
reset role;
delete from public.providers where id = 't_apr_direct';

-- ===== A4 approval needs accepted documents (identity + kind licence) =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000441');
do $$ declare j jsonb; begin
  insert into t7 values ('id441', pg_temp.doc('passport', 'passport.pdf')::text), ('lic441', pg_temp.doc('guide_licence', 'licence.pdf')::text);
  j := public.my_provider_application();
  assert j ->> 'status' = 'vetting', 'A4a own status not shown: ' || j::text;
  assert j -> 'missing' = (case when to_regclass('public.guide_checks') is null then '["identity","guide_licence"]' else '["identity","guide_licence","syndicate_card","profile_photo"]' end)::jsonb, 'A4b missing list wrong: ' || (j -> 'missing')::text;
  assert jsonb_array_length(j -> 'documents') = 2, 'A4c own documents not listed';
  assert j ->> 'reason' is null, 'A4d reason before decision';
end $$;
reset role;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000444');
do $$ declare r text; begin
  r := public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 1200, 'Giza & Saqqara day', 'يوم الجيزة وسقارة');
  assert r = 'documents_incomplete:identity,guide_licence' || (case when to_regclass('public.guide_checks') is null then '' else ',syndicate_card,profile_photo' end), 'A4e approved without documents: ' || r;
  assert public.review_provider_document((select v from t7 where k = 'id441')::uuid, 'accepted') = 'ok', 'A4f accept id';
  r := public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 1200, 'Giza & Saqqara day');
  assert r = 'documents_incomplete:guide_licence' || (case when to_regclass('public.guide_checks') is null then '' else ',syndicate_card,profile_photo' end), 'A4g approved without licence: ' || r;
  assert public.review_provider_document((select v from t7 where k = 'lic441')::uuid, 'rejected', 'Licence expired') = 'ok', 'A4h reject lic';
  r := public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 1200, 'Giza & Saqqara day');
  assert r = 'documents_incomplete:guide_licence' || (case when to_regclass('public.guide_checks') is null then '' else ',syndicate_card,profile_photo' end), 'A4i rejected licence counted: ' || r;
  raise notice 'A4 ok';
end $$;
reset role;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000441');
do $$ begin insert into t7 values ('lic441b', pg_temp.doc('guide_licence', 'licence-2026.pdf')::text);
  if to_regclass('public.guide_checks') is not null then
    insert into t7 values ('syn441', pg_temp.doc('syndicate_card', 'syndicate.pdf')::text), ('pho441', pg_temp.doc('profile_photo', 'photo.pdf')::text);
  end if; end $$;
reset role;

-- ===== A5 bad inputs, then a real approval =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000444');
do $$ declare r text; begin
  assert public.review_provider_document((select v from t7 where k = 'lic441b')::uuid, 'accepted') = 'ok', 'A5a accept new licence';
  if to_regclass('public.guide_checks') is not null then
    assert public.review_provider_document((select v from t7 where k = 'syn441')::uuid, 'accepted') = 'ok', 'A5a2 accept syndicate card';
    assert public.review_provider_document((select v from t7 where k = 'pho441')::uuid, 'accepted') = 'ok', 'A5a3 accept photo';
    -- Jan 2027: a guide cannot be approved until the team records the checks (licence number, video call, face matches ID)
    begin perform public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 1200, 'Giza & Saqqara day');
      assert false, 'A5a4 guide approved without checks'; exception when others then assert sqlerrm = 'guide_check_missing', 'A5a4 ' || sqlerrm; end;
    assert public.team_record_guide_check(pg_temp.app('441'), '', 'Ahmed', true) = 'bad_licence_no', 'A5a5 empty licence number';
    assert public.team_record_guide_check(pg_temp.app('441'), 'G-12345', 'Ahmed', false) = 'face_not_matched', 'A5a6 face not matched';
    assert public.team_record_guide_check(pg_temp.app('441'), 'G-12345', 'Ahmed Abdeldayem', true, true) = 'ok', 'A5a7 record checks';
  end if;
  assert public.approve_provider_application(gen_random_uuid(), 't_apr_new', 1200, 'Tour') = 'not_found', 'A5b unknown app';
  assert public.approve_provider_application(pg_temp.app('441'), 'Bad Id!', 1200, 'Tour') = 'bad_id', 'A5c bad id';
  assert public.approve_provider_application(pg_temp.app('441'), 't_apr_old', 1200, 'Tour') = 'id_taken', 'A5d id taken';
  assert public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 0, 'Tour') = 'bad_price', 'A5e zero price';
  assert public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 1200, ' ') = 'bad_service', 'A5f empty service';
  assert public.approve_provider_application(pg_temp.app('445'), 't_apr_guest', 1200, 'Tour') = 'account_unconfirmed', 'A5g guest account approved';
  assert public.approve_provider_application(pg_temp.app('447'), 't_apr_taken2', 600, 'Camel ride') = 'email_in_use', 'A5h email reused';
  r := public.approve_provider_application(pg_temp.app('441'), 't_apr_new', 1200, 'Giza & Saqqara day', 'يوم الجيزة وسقارة');
  assert r = 'ok:t_apr_new', 'A5i approval failed: ' || r;
  assert public.approve_provider_application(pg_temp.app('441'), 't_apr_new2', 1200, 'Again') = 'closed', 'A5j approved twice';
  assert public.reject_provider_application(pg_temp.app('441'), 'changed my mind') = 'closed', 'A5k rejected after approval';
  begin update public.provider_applications set status = 'vetting' where id = pg_temp.app('441');
    assert false, 'A5l reopened'; exception when others then assert sqlerrm = 'application_closed', 'A5l ' || sqlerrm; end;
  raise notice 'A5 ok';
end $$;
reset role;
do $$ declare v_ok boolean; begin
  assert (select verified and not active and not is_demo and kind = 'guide' and price_egp = 1200 and rating = 0 and reviews_count = 0
            and languages = '{EN,DE}' and name = 'Apr Guide' and service_ar = 'يوم الجيزة وسقارة'
          from public.providers where id = 't_apr_new'), 'A5m provider row wrong';
  assert (select login_email from public.provider_private where provider_id = 't_apr_new') = 'apr-guide@test.local', 'A5n not linked to applicant';
  assert (select status = 'approved' and provider_id = 't_apr_new' and reviewed_by = 'apr-team@test.local' and reviewed_at is not null
          from public.provider_applications where id = pg_temp.app('441')), 'A5o application not closed';
  assert (select count(*) from public.provider_documents where user_id = '00000000-0000-0000-0000-000000000441' and provider_id = 't_apr_new') = case when to_regclass('public.guide_checks') is null then 3 else 5 end,
    'A5p documents not linked to the provider';
  assert exists (select 1 from public.audit_log where action = 'application.approve' and entity_id = pg_temp.app('441')::text
                 and actor = '00000000-0000-0000-0000-000000000444'), 'A5q approval not audited';
  assert exists (select 1 from public.audit_log where action = 'provider.verify' and entity_id = 't_apr_new'
                 and detail -> 'documents' = (case when to_regclass('public.guide_checks') is null then '["guide_licence","passport"]' else '["guide_licence","passport","profile_photo","syndicate_card"]' end)::jsonb), 'A5r verification not audited with documents';
  if to_regclass('public.guide_checks') is null then return; end if;
  assert (select badge = 'licensed_guide' and label = 'Apr Guide · Licensed guide' from public.user_badges
          where user_id = '00000000-0000-0000-0000-000000000441'), 'A5r2 approved guide has no Licensed guide badge';
  execute 'select licence_no = ''G-12345'' and syndicate_confirmed from public.guide_checks where application_id = $1' into strict v_ok using pg_temp.app('441');
  assert v_ok, 'A5r3 checks not kept';
end $$;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000441');
do $$ declare j jsonb; begin
  assert public.my_provider_id() = 't_apr_new', 'A5s applicant is not the new provider';
  j := public.my_provider_application();
  assert j ->> 'status' = 'approved' and j ->> 'provider_id' = 't_apr_new' and j -> 'missing' = '[]'::jsonb, 'A5t own view after approval: ' || j::text;
  raise notice 'A5 ok';
end $$;
reset role;

-- ===== A6 rejection needs a reason the applicant reads; it is final =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000444');
do $$ begin
  assert public.reject_provider_application(pg_temp.app('442'), '  ') = 'note_required', 'A6a reject without reason';
  assert public.reject_provider_application(pg_temp.app('442'), 'We could not reach you by phone; apply again any time.') = 'ok', 'A6b reject';
  assert public.approve_provider_application(pg_temp.app('442'), 't_apr_drv', 800, 'Airport ride') = 'closed', 'A6c approve after reject';
  raise notice 'A6 ok';
end $$;
reset role;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000442');
do $$ declare j jsonb; begin
  j := public.my_provider_application();
  assert j ->> 'status' = 'rejected' and j ->> 'reason' like 'We could not reach you%', 'A6d reason not shown: ' || j::text;
  assert j -> 'missing' = '["identity","driving_licence"]'::jsonb, 'A6e driver needs driving licence';
  assert not public.can_upload_provider_docs(), 'A6f rejected applicant can still upload';
end $$;
reset role;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000443');
do $$ declare j jsonb; begin
  j := public.my_provider_application();
  assert j ->> 'status' = 'new' and j ->> 'reason' is null, 'A6g stranger sees another application: ' || j::text;
  assert (select count(*) from public.provider_applications) = 0, 'A6h applicant reads application table';
  raise notice 'A6 ok';
end $$;
reset role;
do $$ begin
  assert exists (select 1 from public.audit_log where action = 'application.reject' and entity_id = pg_temp.app('442')::text
                 and detail ->> 'note' like 'We could not reach you%'), 'A6i rejection not audited';
end $$;

-- ===== A7 verify / unverify an existing provider =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000444');
do $$ declare r text; begin
  assert public.admin_set_provider_verified('mona', true) = 'demo_provider', 'A7a sample provider verified';
  assert public.admin_set_provider_verified('nobody', true) = 'not_found', 'A7b unknown provider';
  r := public.admin_set_provider_verified('t_apr_old', true);
  assert r = 'documents_incomplete:identity,guide_licence' || (case when to_regclass('public.guide_checks') is null then '' else ',syndicate_card,profile_photo' end), 'A7c verified without documents: ' || r;
  assert public.admin_set_provider_verified('t_apr_new', false) = 'note_required', 'A7d unverify without reason';
  assert public.admin_set_provider_verified('t_apr_new', false, 'Licence under review by the ministry') = 'ok', 'A7e unverify';
  assert (select not verified from public.providers where id = 't_apr_new'), 'A7f still verified';
  assert public.admin_set_provider_verified('t_apr_new', true) = 'ok', 'A7g re-verify with accepted documents';
end $$;
reset role;
-- the existing provider uploads through its own sign-in; documents count once accepted
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000446');
do $$ begin
  insert into t7 values ('id446', pg_temp.doc('national_id', 'id.pdf')::text), ('lic446', pg_temp.doc('guide_licence', 'lic.pdf')::text),
    ('syn446', case when to_regclass('public.guide_checks') is null then pg_temp.doc('other', 'syn.pdf') else pg_temp.doc('syndicate_card', 'syn.pdf') end::text),
    ('pho446', case when to_regclass('public.guide_checks') is null then pg_temp.doc('other', 'pho.pdf') else pg_temp.doc('profile_photo', 'pho.pdf') end::text);
end $$;
reset role;
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000444');
do $$ begin
  assert public.admin_set_provider_verified('t_apr_old', true) like 'documents_incomplete:%', 'A7h verified on pending documents';
  perform public.review_provider_document((select v from t7 where k = 'id446')::uuid, 'accepted');
  perform public.review_provider_document((select v from t7 where k = 'lic446')::uuid, 'accepted');
  perform public.review_provider_document((select v from t7 where k = 'syn446')::uuid, 'accepted');
  perform public.review_provider_document((select v from t7 where k = 'pho446')::uuid, 'accepted');
  assert public.admin_set_provider_verified('t_apr_old', true) = 'ok', 'A7i verify existing provider';
  raise notice 'A7 ok';
end $$;
reset role;
do $$ begin
  assert (select verified from public.providers where id = 't_apr_old'), 'A7j not verified';
  assert (select verified from public.providers where id = 't_apr_new'), 'A7k not re-verified';
  assert exists (select 1 from public.audit_log where action = 'provider.unverify' and entity_id = 't_apr_new'
                 and detail ->> 'note' like 'Licence under review%'), 'A7l unverify not audited';
  assert (select bool_and(is_demo and not verified) from public.providers where id in ('mona','salma','ahmed','hassan','youssef')), 'A7m samples verified';
end $$;

-- ===== M7 grants and record =====
do $$ begin
  assert exists (select 1 from public.schema_migrations where version = '20261214_07_provider_approval'), 'M7 migration not recorded';
  assert not has_function_privilege('anon', 'public.approve_provider_application(uuid,text,integer,text,text)', 'execute'), 'M7b anon approve';
  assert not has_function_privilege('anon', 'public.admin_set_provider_verified(text,boolean,text)', 'execute'), 'M7c anon verify';
  assert not has_function_privilege('authenticated', 'public.missing_documents(uuid,text,text)', 'execute'), 'M7d internal helper exposed';
  assert not has_function_privilege('authenticated', 'public.provider_user_id(text)', 'execute'), 'M7e internal helper exposed';
  assert not has_table_privilege('anon', 'public.provider_applications', 'select'), 'M7f anon reads applications';
end $$;
select 'ALL PHASE 4 APPROVAL TESTS PASSED' as result;
