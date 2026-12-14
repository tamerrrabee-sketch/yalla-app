-- Rollback for 20261214_06_provider_documents.
-- Removes the document register, its functions and the storage policies, so the app can no longer upload or read
-- onboarding files. The bucket itself and any files already in it are NOT deleted here (they are evidence the team
-- may still need): the bucket stays private and, without policies, no app user can read or write it.
-- To delete the files too, empty the bucket in the Supabase dashboard (Storage) first, then:
--   delete from storage.buckets where id = 'provider-docs';
drop function if exists public.review_provider_document(uuid, text, text);
drop function if exists public.withdraw_provider_document(uuid);
drop function if exists public.register_provider_document(text, text, text);
drop table if exists public.provider_documents;
drop policy if exists "provider docs: upload to own folder" on storage.objects;
drop policy if exists "provider docs: owner reads own" on storage.objects;
drop policy if exists "provider docs: team reads" on storage.objects;
drop function if exists public.can_upload_provider_docs();
update storage.buckets set public = false where id = 'provider-docs';
delete from public.schema_migrations where version = '20261214_06_provider_documents';
