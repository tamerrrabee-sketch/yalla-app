-- Rollback of 20270102_03_guide_checks.sql. Guides again need only the licence (plus ID); recorded checks are removed.
-- Documents already uploaded as syndicate_card or profile_photo are kept and relabelled 'other'.
begin;
drop trigger if exists provider_applications_guide_gate on public.provider_applications;
drop function if exists public.guide_approval_gate();
drop function if exists public.team_guide_check(uuid);
drop function if exists public.team_record_guide_check(uuid, text, text, boolean, boolean, text);
drop table if exists public.guide_checks;
update public.provider_documents set kind = 'other' where kind in ('syndicate_card', 'profile_photo');
alter table public.provider_documents drop constraint if exists provider_documents_kind;
alter table public.provider_documents add constraint provider_documents_kind check (kind in ('national_id', 'passport',
  'guide_licence', 'tourism_permit', 'driving_licence', 'vehicle_licence', 'medical_licence', 'insurance', 'other'));
-- restore the 20261214_06 document registration (old kinds)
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

create or replace function public.required_document_kinds(p_kind text) returns text[] language sql immutable as $$
  select case p_kind when 'guide' then array['guide_licence'] when 'driver' then array['driving_licence']
    when 'clinic' then array['medical_licence'] else array[]::text[] end
$$;
delete from public.schema_migrations where version = '20270102_03_guide_checks';
commit;
notify pgrst, 'reload schema';
