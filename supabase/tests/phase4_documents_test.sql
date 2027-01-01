-- Phase 4 step 3 tests: onboarding documents in the private bucket `provider-docs` + the document register.
-- Runs as the real roles (anon / authenticated) with PostgREST-style claims, like phase1_security_test.sql.
-- Storage uploads are simulated as the storage server does them: an insert into storage.objects as the signed-in
-- user (RLS applies), with owner_id from the token and size/mimetype in metadata.
-- Run: supabase/tests/run_local.sh — or paste into the STAGING SQL editor (it only adds rows for *@test.local users).
\set ON_ERROR_STOP on
set client_min_messages = warning;

-- ---------- fixtures (database owner) ----------
insert into auth.users (id, email, email_confirmed_at, is_anonymous) values
  ('00000000-0000-0000-0000-000000000431', 'doc-applicant@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000432', 'doc-guide@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000433', 'doc-stranger@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000434', 'doc-team@test.local', now(), false),
  ('00000000-0000-0000-0000-000000000435', 'doc-rejected@test.local', now(), false)
on conflict do nothing;
insert into public.admins (email) values ('doc-team@test.local') on conflict do nothing;
insert into public.providers (id, name, kind, languages, price_egp, service_en, verified, active) values
  ('t_doc1', 'Doc Guide One', 'guide', '{EN}', 900, 'Doc tour', false, true)
on conflict (id) do update set active = true;
insert into public.provider_private (provider_id, login_email) values ('t_doc1', 'doc-guide@test.local')
on conflict (provider_id) do update set login_email = excluded.login_email;
-- re-runnable: clear what an earlier run of this file left behind
delete from public.provider_documents where user_id::text like '00000000-0000-0000-0000-00000000043%';
-- real Supabase forbids direct deletes from storage tables (storage.protect_delete); cleanup is best-effort there
do $cleanup$ begin delete from storage.objects where bucket_id = 'provider-docs' and name like '00000000-0000-0000-0000-00000000043%'; exception when insufficient_privilege then null; end $cleanup$;
delete from public.provider_applications where user_id::text like '00000000-0000-0000-0000-00000000043%';
insert into public.provider_applications (user_id, name, phone, kind, status) values
  ('00000000-0000-0000-0000-000000000431', 'Doc Applicant', '+201000000431', 'guide', 'new'),
  ('00000000-0000-0000-0000-000000000435', 'Doc Rejected', '+201000000435', 'guide', 'rejected');
create temp table t6 (k text primary key, v text);
grant all on t6 to anon, authenticated;
create temp table t6_claims as select id::text as uid, json_build_object('sub', id, 'role', 'authenticated', 'aal', 'aal2', 'email', email)::text as claims
  from auth.users where id::text like '00000000-0000-0000-0000-00000000043%';
grant select on t6_claims to anon, authenticated;
create or replace function pg_temp.as_user(p_uid text) returns void language sql as $$
  select set_config('request.jwt.claims', (select claims from t6_claims where uid = p_uid), false) $$;
-- an upload as the storage server does it (RLS applies to the current role)
create or replace function pg_temp.upload(p_name text, p_mime text, p_size bigint) returns void language sql as $$
  insert into storage.objects (bucket_id, name, owner_id, metadata)
  values ('provider-docs', p_name, auth.uid()::text, jsonb_build_object('mimetype', p_mime, 'size', p_size)) $$;

-- ===== D1 bucket is private with limits =====
do $$ begin
  assert (select not public from storage.buckets where id = 'provider-docs'), 'D1a provider-docs bucket is public';
  assert (select file_size_limit from storage.buckets where id = 'provider-docs') = 10485760, 'D1b no 10 MB limit';
  assert (select allowed_mime_types from storage.buckets where id = 'provider-docs') @> array['application/pdf'], 'D1c type list missing';
  assert not exists (select 1 from storage.buckets where id = 'provider-docs' and 'text/html' = any(allowed_mime_types)), 'D1d html allowed';
end $$;

-- ===== D2 applicant uploads into own folder only =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000431');
do $$ begin
  perform pg_temp.upload('00000000-0000-0000-0000-000000000431/licence.pdf', 'application/pdf', 250000);
  perform pg_temp.upload('00000000-0000-0000-0000-000000000431/id-front.jpg', 'image/jpeg', 900000);
  perform pg_temp.upload('00000000-0000-0000-0000-000000000431/page.html', 'text/html', 100);   -- bucket would refuse; register must too
  perform pg_temp.upload('00000000-0000-0000-0000-000000000431/huge.pdf', 'application/pdf', 20000000);
  begin perform pg_temp.upload('00000000-0000-0000-0000-000000000433/planted.pdf', 'application/pdf', 100);
    assert false, 'D2a upload into another user''s folder'; exception when insufficient_privilege then null; end;
  begin perform pg_temp.upload('loose.pdf', 'application/pdf', 100);
    assert false, 'D2b upload outside a folder'; exception when insufficient_privilege then null; end;
  begin perform pg_temp.upload('00000000-0000-0000-0000-000000000431/sub/deep.pdf', 'application/pdf', 100);
    assert false, 'D2c upload into a sub-folder'; exception when insufficient_privilege then null; end;
  begin update storage.objects set metadata = '{"mimetype":"application/pdf","size":1}' where name like '00000000-0000-0000-0000-000000000431/%';
    if found then assert false, 'D2d own file replaced/changed'; end if; end;
  begin delete from storage.objects where name like '00000000-0000-0000-0000-000000000431/%';
    if found then assert false, 'D2e own file deleted'; end if;
  exception when insufficient_privilege then null;  -- real Supabase refuses outright (storage.protect_delete): also protected
  end;
  assert (select count(*) from storage.objects where bucket_id = 'provider-docs') = 4, 'D2f applicant does not see exactly own 4 files';
  raise notice 'D2 ok';
end $$;
reset role;

-- ===== D3 no upload without an open application or provider account; anon nothing =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000433');
do $$ begin
  begin perform pg_temp.upload('00000000-0000-0000-0000-000000000433/x.pdf', 'application/pdf', 100);
    assert false, 'D3a upload without an application'; exception when insufficient_privilege then null; end;
  assert (select count(*) from storage.objects where bucket_id = 'provider-docs') = 0, 'D3b stranger sees documents';
  assert (select count(*) from public.provider_documents) = 0, 'D3c stranger sees document rows';
  assert public.register_provider_document('national_id', '00000000-0000-0000-0000-000000000431/licence.pdf') = 'not_applicant', 'D3d stranger registers';
end $$;
select pg_temp.as_user('00000000-0000-0000-0000-000000000435');
do $$ begin
  begin perform pg_temp.upload('00000000-0000-0000-0000-000000000435/x.pdf', 'application/pdf', 100);
    assert false, 'D3e upload with a rejected application'; exception when insufficient_privilege then null; end;
end $$;
reset role;
set role anon;
select set_config('request.jwt.claims', '{"role":"anon"}', false);
do $$ begin
  begin perform pg_temp.upload('anon/x.pdf', 'application/pdf', 100);
    assert false, 'D3f anon upload'; exception when insufficient_privilege or not_null_violation then null; end;
  assert (select count(*) from storage.objects where bucket_id = 'provider-docs') = 0, 'D3g anon sees documents';
  begin perform 1 from public.provider_documents; assert false, 'D3h anon reads register';
    exception when insufficient_privilege then null; end;
  begin perform public.register_provider_document('other', 'x/y.pdf'); assert false, 'D3i anon can register';
    exception when insufficient_privilege then null; end;
end $$;
reset role;

-- ===== D4 register: size and type from the stored file, own path only =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000431');
do $$ declare r text; begin
  assert public.register_provider_document('selfie', '00000000-0000-0000-0000-000000000431/licence.pdf') = 'bad_kind', 'D4a unknown kind';
  assert public.register_provider_document('guide_licence', '00000000-0000-0000-0000-000000000433/planted.pdf') = 'bad_path', 'D4b other folder';
  assert public.register_provider_document('guide_licence', '00000000-0000-0000-0000-000000000431/../x.pdf') = 'bad_path', 'D4c path traversal';
  assert public.register_provider_document('guide_licence', '00000000-0000-0000-0000-000000000431/missing.pdf') = 'no_file', 'D4d file not uploaded';
  assert public.register_provider_document('other', '00000000-0000-0000-0000-000000000431/page.html') = 'bad_type', 'D4e html registered';
  assert public.register_provider_document('other', '00000000-0000-0000-0000-000000000431/huge.pdf') = 'too_big', 'D4f 20 MB registered';
  r := public.register_provider_document('guide_licence', '00000000-0000-0000-0000-000000000431/licence.pdf', 'My licence.pdf');
  assert r like 'ok:%', 'D4g register failed: ' || r;  insert into t6 values ('lic', substr(r, 4));
  assert public.register_provider_document('guide_licence', '00000000-0000-0000-0000-000000000431/licence.pdf') = 'duplicate', 'D4h registered twice';
  r := public.register_provider_document('national_id', '00000000-0000-0000-0000-000000000431/id-front.jpg');
  assert r like 'ok:%', 'D4i register failed: ' || r;  insert into t6 values ('id', substr(r, 4));
  assert (select status from public.provider_documents where id = (select v from t6 where k = 'lic')::uuid) = 'pending', 'D4j not pending';
  assert (select size_bytes from public.provider_documents where id = (select v from t6 where k = 'lic')::uuid) = 250000, 'D4k size not from the file';
  assert (select application_id is not null and provider_id is null from public.provider_documents where id = (select v from t6 where k = 'lic')::uuid), 'D4l application link wrong';
  -- the register cannot be written directly
  begin insert into public.provider_documents (user_id, kind, storage_path, mime_type, size_bytes, status)
      values (auth.uid(), 'other', '00000000-0000-0000-0000-000000000431/z.pdf', 'application/pdf', 1, 'accepted');
    assert false, 'D4m direct insert allowed'; exception when insufficient_privilege then null; end;
  begin update public.provider_documents set status = 'accepted' where user_id = auth.uid();
    assert false, 'D4n self-accept allowed'; exception when insufficient_privilege then null; end;
  -- the applicant cannot review
  assert public.review_provider_document((select v from t6 where k = 'lic')::uuid, 'accepted') = 'not_team', 'D4o applicant reviews';
  raise notice 'D4 ok';
end $$;
reset role;

-- ===== D5 an existing provider uploads too; documents link to the provider; others see nothing =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000432');
do $$ declare r text; begin
  perform pg_temp.upload('00000000-0000-0000-0000-000000000432/permit.png', 'image/png', 50000);
  r := public.register_provider_document('tourism_permit', '00000000-0000-0000-0000-000000000432/permit.png');
  assert r like 'ok:%', 'D5a provider register failed: ' || r;  insert into t6 values ('permit', substr(r, 4));
  assert (select provider_id from public.provider_documents where id = substr(r, 4)::uuid) = 't_doc1', 'D5b not linked to provider';
  assert (select count(*) from public.provider_documents) = 1, 'D5c provider sees other people''s documents';
  assert (select count(*) from storage.objects where bucket_id = 'provider-docs') = 1, 'D5d provider sees other people''s files';
  assert public.withdraw_provider_document((select v from t6 where k = 'lic')::uuid) = 'not_found', 'D5e withdraws someone else''s';
  raise notice 'D5 ok';
end $$;
reset role;

-- ===== D6 team reviews: reads all, rejection needs a reason, decisions are final and audited =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000434');
do $$ begin
  assert (select count(*) from public.provider_documents where user_id::text like '00000000-0000-0000-0000-00000000043%') = 3, 'D6a team does not see all documents';
  assert (select count(*) from storage.objects where bucket_id = 'provider-docs' and name like '00000000-0000-0000-0000-00000000043%') = 5, 'D6b team does not see all files';
  assert public.review_provider_document((select v from t6 where k = 'lic')::uuid, 'approved') = 'bad_decision', 'D6c bad decision';
  assert public.review_provider_document((select v from t6 where k = 'id')::uuid, 'rejected') = 'note_required', 'D6d reject without reason';
  assert public.review_provider_document((select v from t6 where k = 'id')::uuid, 'rejected', '  ') = 'note_required', 'D6e blank reason';
  assert public.review_provider_document(gen_random_uuid(), 'accepted') = 'not_found', 'D6f unknown doc';
  assert public.review_provider_document((select v from t6 where k = 'lic')::uuid, 'accepted') = 'ok', 'D6g accept failed';
  assert public.review_provider_document((select v from t6 where k = 'id')::uuid, 'rejected', 'Photo is blurred, please upload again') = 'ok', 'D6h reject failed';
  assert public.review_provider_document((select v from t6 where k = 'lic')::uuid, 'rejected', 'changed my mind') = 'not_pending', 'D6i re-review allowed';
  assert (select reviewed_by from public.provider_documents where id = (select v from t6 where k = 'lic')::uuid) = 'doc-team@test.local', 'D6j reviewer not stored';
  assert exists (select 1 from public.audit_log where action = 'document.accept' and entity_id = (select v from t6 where k = 'lic')), 'D6k accept not audited';
  assert exists (select 1 from public.audit_log where action = 'document.reject' and entity_id = (select v from t6 where k = 'id')
                 and detail ->> 'note' like 'Photo is blurred%'), 'D6l reject not audited';
  assert exists (select 1 from public.audit_log where action = 'document.submit' and entity_id = (select v from t6 where k = 'permit')
                 and actor_kind = 'provider'), 'D6m provider submit not audited';
  -- the team cannot change files either
  begin update storage.objects set name = name || '.x' where bucket_id = 'provider-docs';
    if found then assert false, 'D6n team renamed a file'; end if; end;
  raise notice 'D6 ok';
end $$;
reset role;

-- ===== D7 applicant sees the decision and reason; withdraw only while pending =====
set role authenticated;
select pg_temp.as_user('00000000-0000-0000-0000-000000000431');
do $$ declare r text; begin
  assert (select status from public.provider_documents where id = (select v from t6 where k = 'id')::uuid) = 'rejected', 'D7a applicant cannot see decision';
  assert (select review_note from public.provider_documents where id = (select v from t6 where k = 'id')::uuid) like 'Photo is blurred%', 'D7b reason hidden';
  assert public.withdraw_provider_document((select v from t6 where k = 'lic')::uuid) = 'not_pending', 'D7c withdrew accepted doc';
  perform pg_temp.upload('00000000-0000-0000-0000-000000000431/id-front-2.jpg', 'image/jpeg', 800000);
  r := public.register_provider_document('national_id', '00000000-0000-0000-0000-000000000431/id-front-2.jpg');
  assert r like 'ok:%', 'D7d re-upload failed: ' || r;
  assert public.withdraw_provider_document(substr(r, 4)::uuid) = 'ok', 'D7e withdraw pending failed';
  assert (select status from public.provider_documents where id = substr(r, 4)::uuid) = 'withdrawn', 'D7f not withdrawn';
  assert public.review_provider_document(substr(r, 4)::uuid, 'accepted') = 'not_team', 'D7g applicant accepts own';
  raise notice 'D7 ok';
end $$;
reset role;
do $$ begin
  assert exists (select 1 from public.audit_log where action = 'document.withdraw'), 'D7h withdraw not audited';
  assert exists (select 1 from public.schema_migrations where version = '20261214_06_provider_documents'), 'M6 migration not recorded';
  assert not has_table_privilege('anon', 'public.provider_documents', 'select'), 'M6b anon can select documents';
  assert not has_table_privilege('authenticated', 'public.provider_documents', 'insert'), 'M6c direct insert grant';
  assert not has_function_privilege('anon', 'public.review_provider_document(uuid,text,text)', 'execute'), 'M6d anon can review';
  assert not exists (select 1 from pg_policies where schemaname = 'storage' and tablename = 'objects'
                     and policyname like 'provider docs:%' and cmd in ('UPDATE', 'DELETE', 'ALL')), 'M6e update/delete policy on files';
  assert not exists (select 1 from pg_policies where schemaname = 'storage' and tablename = 'objects'
                     and policyname like 'provider docs:%' and 'anon' = any(roles)), 'M6f anon policy on files';
end $$;
select 'ALL PHASE 4 DOCUMENTS TESTS PASSED' as result;
