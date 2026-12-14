-- Yalla Phase 4 step 3: onboarding documents (licence, ID, permits) in a PRIVATE storage bucket.
-- An applicant (someone who sent a "Join Yalla as a provider" application) or an existing provider uploads files
-- into their own folder of the private bucket `provider-docs` (<user id>/<file>), then registers each file with
-- register_provider_document(). The Yalla team reads every file and accepts or rejects it with
-- review_provider_document(). No public URLs: the bucket is private, files are read only with a signed URL that
-- the storage server issues to the owner or the team (both checked by the policies below). Every step is audit-logged.
-- The team approval of the provider itself (verified only after documents are accepted) is step 4, not here.
-- Apply AFTER 20261214_01..05. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_06_provider_documents.down.sql

-- ---------- private bucket: 10 MB per file, PDF or photo only ----------
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('provider-docs', 'provider-docs', false, 10485760, array['application/pdf', 'image/jpeg', 'image/png', 'image/webp'])
on conflict (id) do update set public = false, file_size_limit = excluded.file_size_limit, allowed_mime_types = excluded.allowed_mime_types;

-- Who may upload onboarding documents: a provider, or someone whose provider application is still open.
create or replace function public.can_upload_provider_docs() returns boolean language sql stable security definer set search_path = public as $$
  select auth.uid() is not null and (
    public.my_provider_id() is not null
    or exists (select 1 from public.provider_applications a where a.user_id = auth.uid() and coalesce(a.status, 'new') <> 'rejected'))
$$;
revoke all on function public.can_upload_provider_docs() from public, anon;
grant execute on function public.can_upload_provider_docs() to authenticated;

-- ---------- storage policies (only for this bucket; other buckets are not touched) ----------
drop policy if exists "provider docs: upload to own folder" on storage.objects;
create policy "provider docs: upload to own folder" on storage.objects for insert to authenticated
  with check (bucket_id = 'provider-docs' and (storage.foldername(name))[1] = auth.uid()::text
              and array_length(storage.foldername(name), 1) = 1 and public.can_upload_provider_docs());
drop policy if exists "provider docs: owner reads own" on storage.objects;
create policy "provider docs: owner reads own" on storage.objects for select to authenticated
  using (bucket_id = 'provider-docs' and (storage.foldername(name))[1] = auth.uid()::text);
drop policy if exists "provider docs: team reads" on storage.objects;
create policy "provider docs: team reads" on storage.objects for select to authenticated
  using (bucket_id = 'provider-docs' and public.is_admin());
-- no update or delete policy: an uploaded document cannot be replaced or removed through the app (kept as evidence);
-- the owner withdraws it with withdraw_provider_document() instead.

-- ---------- document register ----------
create table if not exists public.provider_documents (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  application_id uuid references public.provider_applications (id) on delete set null,
  provider_id text references public.providers (id) on delete set null,
  kind text not null,
  storage_path text not null unique,
  file_name text,
  mime_type text not null,
  size_bytes bigint not null,
  status text not null default 'pending',
  review_note text,
  reviewed_by text,
  reviewed_at timestamptz,
  created_at timestamptz not null default now(),
  constraint provider_documents_kind check (kind in ('national_id', 'passport', 'guide_licence', 'tourism_permit',
    'driving_licence', 'vehicle_licence', 'medical_licence', 'insurance', 'other')),
  constraint provider_documents_status check (status in ('pending', 'accepted', 'rejected', 'withdrawn')),
  constraint provider_documents_size check (size_bytes between 1 and 10485760),
  constraint provider_documents_name check (file_name is null or char_length(file_name) <= 200),
  constraint provider_documents_note check (review_note is null or char_length(review_note) <= 500)
);
create index if not exists provider_documents_user on public.provider_documents (user_id, created_at desc);
create index if not exists provider_documents_pending on public.provider_documents (created_at) where status = 'pending';
alter table public.provider_documents enable row level security;
revoke all on public.provider_documents from anon, authenticated;
grant select on public.provider_documents to authenticated;   -- rows filtered below; writes only through the functions
drop policy if exists "owner reads own documents" on public.provider_documents;
create policy "owner reads own documents" on public.provider_documents for select to authenticated using (user_id = auth.uid());
drop policy if exists "team reads documents" on public.provider_documents;
create policy "team reads documents" on public.provider_documents for select to authenticated using (public.is_admin());

-- Register an uploaded file. Size and type come from the stored object, never from the app.
-- Returns 'ok:<id>' or a reason: sign_in_required | not_applicant | bad_kind | bad_path | no_file | bad_type | too_big | duplicate | too_many
create or replace function public.register_provider_document(p_kind text, p_path text, p_file_name text default null)
returns text language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); o record; app uuid; d public.provider_documents; v_mime text; v_size bigint;
begin
  if me is null then return 'sign_in_required'; end if;
  if not public.can_upload_provider_docs() then return 'not_applicant'; end if;
  if p_kind is null or p_kind not in ('national_id', 'passport', 'guide_licence', 'tourism_permit', 'driving_licence',
      'vehicle_licence', 'medical_licence', 'insurance', 'other') then return 'bad_kind'; end if;
  if p_path is null or p_path !~ ('^' || me::text || '/[A-Za-z0-9._-]{1,120}$') then return 'bad_path'; end if;
  select x.owner_id, x.metadata into o from storage.objects x where x.bucket_id = 'provider-docs' and x.name = p_path;
  if not found or o.owner_id is distinct from me::text then return 'no_file'; end if;
  v_mime := lower(o.metadata ->> 'mimetype');
  v_size := nullif(o.metadata ->> 'size', '')::bigint;
  if v_mime is null or v_mime not in ('application/pdf', 'image/jpeg', 'image/png', 'image/webp') then return 'bad_type'; end if;
  if v_size is null or v_size < 1 or v_size > 10485760 then return 'too_big'; end if;
  if exists (select 1 from public.provider_documents x where x.storage_path = p_path) then return 'duplicate'; end if;
  if (select count(*) from public.provider_documents x where x.user_id = me and x.status in ('pending', 'accepted')) >= 20 then return 'too_many'; end if;
  select a.id into app from public.provider_applications a where a.user_id = me and coalesce(a.status, 'new') <> 'rejected'
    order by a.created_at desc limit 1;
  insert into public.provider_documents (user_id, application_id, provider_id, kind, storage_path, file_name, mime_type, size_bytes)
    values (me, app, public.my_provider_id(), p_kind, p_path, left(nullif(btrim(p_file_name), ''), 200), v_mime, v_size)
    returning * into d;
  perform public.audit(case when d.provider_id is null then 'applicant' else 'provider' end, 'document.submit', 'provider_documents',
    d.id::text, jsonb_build_object('kind', d.kind, 'application', d.application_id, 'provider', d.provider_id, 'size', d.size_bytes));
  return 'ok:' || d.id::text;
end $$;
revoke all on function public.register_provider_document(text, text, text) from public, anon;
grant execute on function public.register_provider_document(text, text, text) to authenticated;

-- The owner withdraws a document that is still pending (e.g. wrong file). Returns 'ok' or not_found | not_pending.
create or replace function public.withdraw_provider_document(p_id uuid) returns text language plpgsql security definer set search_path = public as $$
declare d public.provider_documents;
begin
  select * into d from public.provider_documents where id = p_id for update;
  if not found or d.user_id is distinct from auth.uid() then return 'not_found'; end if;
  if d.status <> 'pending' then return 'not_pending'; end if;
  update public.provider_documents set status = 'withdrawn' where id = p_id;
  perform public.audit(case when d.provider_id is null then 'applicant' else 'provider' end, 'document.withdraw', 'provider_documents', p_id::text,
    jsonb_build_object('kind', d.kind));
  return 'ok';
end $$;
revoke all on function public.withdraw_provider_document(uuid) from public, anon;
grant execute on function public.withdraw_provider_document(uuid) to authenticated;

-- The team accepts or rejects a pending document. A rejection needs a reason the applicant can read.
-- Returns 'ok' or not_team | not_found | not_pending | bad_decision | note_required
create or replace function public.review_provider_document(p_id uuid, p_decision text, p_note text default null)
returns text language plpgsql security definer set search_path = public as $$
declare d public.provider_documents; note text := nullif(btrim(p_note), '');
begin
  if not public.is_admin() then return 'not_team'; end if;
  if p_decision is null or p_decision not in ('accepted', 'rejected') then return 'bad_decision'; end if;
  if p_decision = 'rejected' and (note is null or char_length(note) < 3) then return 'note_required'; end if;
  select * into d from public.provider_documents where id = p_id for update;
  if not found then return 'not_found'; end if;
  if d.status <> 'pending' then return 'not_pending'; end if;
  update public.provider_documents set status = p_decision, review_note = left(note, 500),
    reviewed_by = coalesce(auth.jwt() ->> 'email', auth.uid()::text), reviewed_at = now() where id = p_id;
  perform public.audit('team', 'document.' || case p_decision when 'accepted' then 'accept' else 'reject' end, 'provider_documents', p_id::text,
    jsonb_build_object('kind', d.kind, 'user', d.user_id, 'application', d.application_id, 'provider', d.provider_id, 'note', left(note, 500)));
  return 'ok';
end $$;
revoke all on function public.review_provider_document(uuid, text, text) from public, anon;
grant execute on function public.review_provider_document(uuid, text, text) to authenticated;

insert into public.schema_migrations (version) values ('20261214_06_provider_documents') on conflict do nothing;
