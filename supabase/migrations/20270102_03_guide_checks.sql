-- Jan 2027: guide verification, ready for the first real guides.
-- A guide now uploads: Ministry guide licence (front and back), Tourist Guides Syndicate card, national ID or passport,
-- and a profile photo. Before approval the team records the checks: licence number, video call done (and by whom),
-- syndicate confirmation when in doubt. Approving a guide without a recorded check is refused by the database.
-- An approved guide gets the 'licensed_guide' badge (label "<name> · Licensed guide"), used by the community answers.
-- Apply after 20270102_02. Safe to run more than once.
-- Rollback: supabase/rollbacks/20270102_03_guide_checks.down.sql
begin;

alter table public.provider_documents drop constraint if exists provider_documents_kind;
alter table public.provider_documents add constraint provider_documents_kind check (kind in ('national_id', 'passport',
  'guide_licence', 'syndicate_card', 'profile_photo', 'tourism_permit', 'driving_licence', 'vehicle_licence',
  'medical_licence', 'insurance', 'other'));

-- same as 20261214_06 except the two new kinds
create or replace function public.register_provider_document(p_kind text, p_path text, p_file_name text default null)
returns text language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); o record; app uuid; d public.provider_documents; v_mime text; v_size bigint;
begin
  if me is null then return 'sign_in_required'; end if;
  if not public.can_upload_provider_docs() then return 'not_applicant'; end if;
  if p_kind is null or p_kind not in ('national_id', 'passport', 'guide_licence', 'syndicate_card', 'profile_photo', 'tourism_permit',
      'driving_licence', 'vehicle_licence', 'medical_licence', 'insurance', 'other') then return 'bad_kind'; end if;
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
  select case p_kind when 'guide' then array['guide_licence', 'syndicate_card', 'profile_photo']
    when 'driver' then array['driving_licence'] when 'clinic' then array['medical_licence'] else array[]::text[] end
$$;
grant execute on function public.required_document_kinds(text) to anon, authenticated;

create table if not exists public.guide_checks (
  application_id uuid primary key references public.provider_applications (id) on delete cascade,
  licence_no text not null check (char_length(btrim(licence_no)) between 3 and 40),
  video_call_by text not null check (char_length(btrim(video_call_by)) between 2 and 60),
  face_matches_id boolean not null,
  syndicate_confirmed boolean not null default false,
  recheck_due date not null default (current_date + interval '1 year')::date,
  note text check (note is null or char_length(note) <= 300),
  recorded_by text,
  recorded_at timestamptz not null default now(),
  check (face_matches_id)
);
alter table public.guide_checks enable row level security;
alter table public.guide_checks force row level security;
revoke all on public.guide_checks from public, anon, authenticated;

create or replace function public.team_record_guide_check(p_app uuid, p_licence_no text, p_video_call_by text,
  p_face_matches boolean, p_syndicate_confirmed boolean default false, p_note text default null) returns text
language plpgsql security definer set search_path = public as $$
declare a public.provider_applications;
begin
  if not public.is_admin() then return 'not_team'; end if;
  select * into a from public.provider_applications where id = p_app;
  if not found then return 'not_found'; end if;
  if public.application_provider_kind(a.kind) <> 'guide' then return 'not_a_guide'; end if;
  if char_length(btrim(coalesce(p_licence_no, ''))) not between 3 and 40 then return 'bad_licence_no'; end if;
  if char_length(btrim(coalesce(p_video_call_by, ''))) not between 2 and 60 then return 'bad_reviewer'; end if;
  if not coalesce(p_face_matches, false) then return 'face_not_matched'; end if;
  insert into public.guide_checks (application_id, licence_no, video_call_by, face_matches_id, syndicate_confirmed, note, recorded_by)
    values (p_app, btrim(p_licence_no), btrim(p_video_call_by), true, coalesce(p_syndicate_confirmed, false),
            nullif(btrim(coalesce(p_note, '')), ''), coalesce(auth.jwt() ->> 'email', 'team'))
    on conflict (application_id) do update set licence_no = excluded.licence_no, video_call_by = excluded.video_call_by,
      face_matches_id = true, syndicate_confirmed = excluded.syndicate_confirmed, note = excluded.note,
      recorded_by = excluded.recorded_by, recorded_at = now(), recheck_due = (current_date + interval '1 year')::date;
  update public.provider_applications set licence_no = btrim(p_licence_no) where id = p_app;
  perform public.audit('team', 'guide.check', 'provider_applications', p_app::text,
    jsonb_build_object('syndicate_confirmed', coalesce(p_syndicate_confirmed, false)));
  return 'ok';
end $$;
revoke all on function public.team_record_guide_check(uuid, text, text, boolean, boolean, text) from public, anon;
grant execute on function public.team_record_guide_check(uuid, text, text, boolean, boolean, text) to authenticated;

create or replace function public.team_guide_check(p_app uuid)
returns table (licence_no text, video_call_by text, syndicate_confirmed boolean, recheck_due date, recorded_by text, recorded_at timestamptz)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_admin() then return; end if;
  return query select g.licence_no, g.video_call_by, g.syndicate_confirmed, g.recheck_due, g.recorded_by, g.recorded_at
    from public.guide_checks g where g.application_id = p_app;
end $$;
revoke all on function public.team_guide_check(uuid) from public, anon;
grant execute on function public.team_guide_check(uuid) to authenticated;

-- the database refuses to approve a guide whose checks were not recorded, and badges an approved guide
create or replace function public.guide_approval_gate() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if new.status = 'approved' and coalesce(old.status, '') <> 'approved'
     and public.application_provider_kind(new.kind) = 'guide' then
    if not exists (select 1 from public.guide_checks g where g.application_id = new.id) then
      raise exception 'guide_check_missing' using errcode = 'P0001';
    end if;
    if new.user_id is not null then
      insert into public.user_badges (user_id, badge, label, granted_by)
        values (new.user_id, 'licensed_guide', left(btrim(new.name), 40) || ' · Licensed guide', 'guide approval')
        on conflict (user_id) do nothing;
    end if;
  end if;
  return new;
end $$;
drop trigger if exists provider_applications_guide_gate on public.provider_applications;
create trigger provider_applications_guide_gate before update of status on public.provider_applications
  for each row execute function public.guide_approval_gate();

insert into public.schema_migrations (version) values ('20270102_03_guide_checks') on conflict do nothing;
commit;
notify pgrst, 'reload schema';
