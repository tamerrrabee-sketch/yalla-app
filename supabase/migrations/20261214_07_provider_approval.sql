-- Yalla Phase 4 step 4: team approval flow for providers.
-- "Join Yalla as a provider" application → onboarding documents reviewed by the team (step 3) → the team approves
-- (creates the provider, linked to the applicant's own sign-in, verified) or rejects with a reason the applicant reads.
-- Rules enforced in the database, not only in the dashboard:
--   * `providers.verified` becomes true only through approve_provider_application() or admin_set_provider_verified(),
--     and only when the required documents are ACCEPTED: an identity document (national ID or passport) plus, for a
--     guide, a guide licence and, for a driver, a driving licence. Sample (demo) providers are never verified.
--     A direct insert with verified = true is stored as false; a direct update to true is refused.
--   * An application becomes approved/rejected only through those functions, and is final once decided.
--     The team can still set the working states new / called / vetting directly from the dashboard.
--   * The approved provider starts hidden from the app (active = false): the team lists it once the provider has
--     set services and free times (steps 1, 2). Nothing is charged; no rating, reviews or availability are invented.
--   * Every decision is audit-logged (application.approve / application.reject / provider.verify / provider.unverify).
-- The SQL editor (database owner) is bound by the same guards; to bypass deliberately, run
--   select set_config('yalla.approval_flow', 'on', true);  in the same transaction (and say why in the audit log).
-- Apply AFTER 20261214_01..06. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_07_provider_approval.down.sql

-- ---------- decision fields on applications ----------
alter table public.provider_applications add column if not exists provider_id text references public.providers (id) on delete set null;
alter table public.provider_applications add column if not exists decision_note text;   -- rejection reason, shown to the applicant
alter table public.provider_applications add column if not exists reviewed_by text;
alter table public.provider_applications add column if not exists reviewed_at timestamptz;
do $$ begin
  alter table public.provider_applications add constraint provider_applications_decision_note check (decision_note is null or char_length(decision_note) <= 500);
exception when duplicate_object then null; end $$;

-- ---------- which documents a provider kind needs ----------
create or replace function public.required_document_kinds(p_kind text) returns text[] language sql immutable as $$
  select case p_kind when 'guide' then array['guide_licence'] when 'driver' then array['driving_licence'] else array[]::text[] end
$$;
grant execute on function public.required_document_kinds(text) to anon, authenticated;

-- Required documents still missing (not accepted) for a person (user id) offering a kind of service.
-- 'identity' stands for "national ID or passport". Empty array = complete.
create or replace function public.missing_documents(p_user uuid, p_provider text, p_kind text) returns text[]
language sql stable security definer set search_path = public as $$
  with acc as (
    select d.kind from public.provider_documents d
    where d.status = 'accepted' and ((p_user is not null and d.user_id = p_user) or (p_provider is not null and d.provider_id = p_provider)))
  select array(
    select 'identity' where not exists (select 1 from acc where kind in ('national_id', 'passport'))
    union all
    select k from unnest(public.required_document_kinds(p_kind)) k where not exists (select 1 from acc where acc.kind = k))
$$;
revoke all on function public.missing_documents(uuid, text, text) from public, anon, authenticated;

-- The sign-in user of an existing provider (through the team-linked email), if any.
create or replace function public.provider_user_id(p_provider text) returns uuid language sql stable security definer set search_path = public as $$
  select u.id from public.provider_private pp join auth.users u on lower(u.email) = lower(pp.login_email)
  where pp.provider_id = p_provider limit 1
$$;
revoke all on function public.provider_user_id(text) from public, anon, authenticated;

-- ---------- guards ----------
create or replace function public.providers_verified_guard() returns trigger language plpgsql set search_path = public as $$
begin
  if coalesce(current_setting('yalla.approval_flow', true), '') = 'on' then return new; end if;
  if tg_op = 'INSERT' then
    new.verified := false;           -- a new provider is verified only through the approval flow
  elsif new.verified and not coalesce(old.verified, false) then
    raise exception 'use_verification_flow' using errcode = 'P0001',
      hint = 'Verify a provider with admin_set_provider_verified() once the required documents are accepted.';
  end if;
  return new;
end $$;
drop trigger if exists providers_verified_guard on public.providers;
create trigger providers_verified_guard before insert or update of verified on public.providers
  for each row execute function public.providers_verified_guard();

create or replace function public.applications_decision_guard() returns trigger language plpgsql set search_path = public as $$
begin
  if coalesce(current_setting('yalla.approval_flow', true), '') = 'on' then return new; end if;
  if coalesce(old.status, 'new') in ('approved', 'rejected') and new.status is distinct from old.status then
    raise exception 'application_closed' using errcode = 'P0001';
  end if;
  if new.status in ('approved', 'rejected') and new.status is distinct from old.status then
    raise exception 'use_approval_flow' using errcode = 'P0001',
      hint = 'Approve with approve_provider_application() or reject with reject_provider_application().';
  end if;
  if new.provider_id is distinct from old.provider_id or new.decision_note is distinct from old.decision_note
     or new.reviewed_by is distinct from old.reviewed_by or new.reviewed_at is distinct from old.reviewed_at then
    raise exception 'use_approval_flow' using errcode = 'P0001';
  end if;
  return new;
end $$;
drop trigger if exists applications_decision_guard on public.provider_applications;
create trigger applications_decision_guard before update on public.provider_applications
  for each row execute function public.applications_decision_guard();

-- New applications never arrive with decision fields filled in by the app.
create or replace function public.applications_clean_insert() returns trigger language plpgsql set search_path = public as $$
begin
  if coalesce(current_setting('yalla.approval_flow', true), '') = 'on' then return new; end if;
  new.provider_id := null; new.decision_note := null; new.reviewed_by := null; new.reviewed_at := null;
  return new;
end $$;
drop trigger if exists applications_clean_insert on public.provider_applications;
create trigger applications_clean_insert before insert on public.provider_applications
  for each row execute function public.applications_clean_insert();

-- ---------- approve ----------
-- Creates the provider from the application, linked to the applicant's own confirmed sign-in, verified, hidden
-- (active = false) until the team lists it. Returns 'ok:<provider id>' or a reason:
-- not_team | not_found | closed | no_account | account_unconfirmed | email_in_use | bad_id | id_taken | bad_price |
-- bad_service | documents_incomplete:<missing,...>
create or replace function public.approve_provider_application(p_app uuid, p_provider_id text, p_price_egp int,
  p_service_en text, p_service_ar text default null)
returns text language plpgsql security definer set search_path = public as $$
declare a public.provider_applications; u auth.users; v_kind text; v_missing text[]; v_langs text[];
  v_svc text := nullif(btrim(p_service_en), ''); v_svc_ar text := nullif(btrim(p_service_ar), '');
  who text := coalesce(auth.jwt() ->> 'email', auth.uid()::text);
begin
  if not public.is_admin() then return 'not_team'; end if;
  select * into a from public.provider_applications where id = p_app for update;
  if not found then return 'not_found'; end if;
  if coalesce(a.status, 'new') in ('approved', 'rejected') then return 'closed'; end if;
  if a.user_id is null then return 'no_account'; end if;
  select * into u from auth.users where id = a.user_id;
  if not found then return 'no_account'; end if;
  if u.email is null or u.email_confirmed_at is null or coalesce(u.is_anonymous, false) then return 'account_unconfirmed'; end if;
  if exists (select 1 from public.provider_private pp where lower(pp.login_email) = lower(u.email)) then return 'email_in_use'; end if;
  if p_provider_id is null or p_provider_id !~ '^[a-z0-9][a-z0-9_-]{1,39}$' then return 'bad_id'; end if;
  if exists (select 1 from public.providers where id = p_provider_id) then return 'id_taken'; end if;
  if p_price_egp is null or p_price_egp not between 1 and 1000000 then return 'bad_price'; end if;
  if v_svc is null or char_length(v_svc) not between 2 and 120 or (v_svc_ar is not null and char_length(v_svc_ar) > 120) then return 'bad_service'; end if;
  v_kind := case lower(coalesce(a.kind, '')) when 'driver' then 'driver' when 'camel' then 'camel' when 'felucca' then 'felucca' else 'guide' end;
  v_missing := public.missing_documents(a.user_id, null, v_kind);
  if cardinality(v_missing) > 0 then return 'documents_incomplete:' || array_to_string(v_missing, ','); end if;
  v_langs := array(select upper(x) from regexp_split_to_table(coalesce(a.languages, ''), '[,\s/]+') x
                   where x ~ '^[A-Za-z]{2,3}$' limit 6);

  perform set_config('yalla.approval_flow', 'on', true);
  insert into public.providers (id, name, kind, languages, price_egp, service_en, service_ar, verified, active, is_demo, rating, reviews_count)
    values (p_provider_id, a.name, v_kind, v_langs, p_price_egp, v_svc, v_svc_ar, true, false, false, 0, 0);
  insert into public.provider_private (provider_id, login_email) values (p_provider_id, u.email);
  update public.provider_documents set provider_id = p_provider_id where user_id = a.user_id and provider_id is null;
  update public.provider_applications set status = 'approved', provider_id = p_provider_id, decision_note = null,
    reviewed_by = who, reviewed_at = now() where id = a.id;
  perform set_config('yalla.approval_flow', '', true);

  perform public.audit('team', 'application.approve', 'provider_applications', a.id::text,
    jsonb_build_object('provider', p_provider_id, 'kind', v_kind, 'price_egp', p_price_egp));
  perform public.audit('team', 'provider.verify', 'providers', p_provider_id,
    jsonb_build_object('application', a.id, 'documents', (select jsonb_agg(d.kind order by d.kind) from public.provider_documents d
      where d.provider_id = p_provider_id and d.status = 'accepted')));
  return 'ok:' || p_provider_id;
end $$;
revoke all on function public.approve_provider_application(uuid, text, int, text, text) from public, anon;
grant execute on function public.approve_provider_application(uuid, text, int, text, text) to authenticated;

-- ---------- reject ----------
-- The reason is shown to the applicant. Returns 'ok' or not_team | note_required | not_found | closed
create or replace function public.reject_provider_application(p_app uuid, p_reason text)
returns text language plpgsql security definer set search_path = public as $$
declare a public.provider_applications; note text := nullif(btrim(p_reason), '');
begin
  if not public.is_admin() then return 'not_team'; end if;
  if note is null or char_length(note) < 3 then return 'note_required'; end if;
  select * into a from public.provider_applications where id = p_app for update;
  if not found then return 'not_found'; end if;
  if coalesce(a.status, 'new') in ('approved', 'rejected') then return 'closed'; end if;
  perform set_config('yalla.approval_flow', 'on', true);
  update public.provider_applications set status = 'rejected', decision_note = left(note, 500),
    reviewed_by = coalesce(auth.jwt() ->> 'email', auth.uid()::text), reviewed_at = now() where id = a.id;
  perform set_config('yalla.approval_flow', '', true);
  perform public.audit('team', 'application.reject', 'provider_applications', a.id::text, jsonb_build_object('note', left(note, 500)));
  return 'ok';
end $$;
revoke all on function public.reject_provider_application(uuid, text) from public, anon;
grant execute on function public.reject_provider_application(uuid, text) to authenticated;

-- ---------- verify / unverify an existing provider ----------
-- Verifying needs the required documents accepted (linked to the provider or to its sign-in user); unverifying
-- needs a reason. Returns 'ok' or not_team | not_found | demo_provider | note_required | documents_incomplete:<...>
create or replace function public.admin_set_provider_verified(p_provider text, p_verified boolean, p_note text default null)
returns text language plpgsql security definer set search_path = public as $$
declare p public.providers; note text := nullif(btrim(p_note), ''); v_missing text[];
begin
  if not public.is_admin() then return 'not_team'; end if;
  if p_verified is null then return 'bad_decision'; end if;
  select * into p from public.providers where id = p_provider for update;
  if not found then return 'not_found'; end if;
  if p_verified then
    if p.is_demo then return 'demo_provider'; end if;
    v_missing := public.missing_documents(public.provider_user_id(p.id), p.id, p.kind);
    if cardinality(v_missing) > 0 then return 'documents_incomplete:' || array_to_string(v_missing, ','); end if;
  elsif note is null or char_length(note) < 3 then
    return 'note_required';
  end if;
  if p.verified = p_verified then return 'ok'; end if;
  perform set_config('yalla.approval_flow', 'on', true);
  update public.providers set verified = p_verified where id = p.id;
  perform set_config('yalla.approval_flow', '', true);
  perform public.audit('team', case when p_verified then 'provider.verify' else 'provider.unverify' end, 'providers', p.id,
    jsonb_build_object('note', left(note, 500)));
  return 'ok';
end $$;
revoke all on function public.admin_set_provider_verified(text, boolean, text) from public, anon;
grant execute on function public.admin_set_provider_verified(text, boolean, text) to authenticated;

-- ---------- the applicant's own view ----------
-- Latest own application with its status, the rejection reason (if any), own documents and what is still missing.
-- Returns null when the caller has no application. Nobody else's data is reachable.
create or replace function public.my_provider_application() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare me uuid := auth.uid(); a public.provider_applications; v_kind text;
begin
  if me is null then return null; end if;
  select * into a from public.provider_applications x where x.user_id = me order by x.created_at desc limit 1;
  if not found then return null; end if;
  v_kind := case lower(coalesce(a.kind, '')) when 'driver' then 'driver' when 'camel' then 'camel' when 'felucca' then 'felucca' else 'guide' end;
  return jsonb_build_object(
    'id', a.id, 'status', coalesce(a.status, 'new'), 'kind', v_kind, 'created_at', a.created_at,
    'reason', case when a.status = 'rejected' then a.decision_note end,
    'provider_id', a.provider_id, 'decided_at', a.reviewed_at,
    'required', to_jsonb(array['identity'] || public.required_document_kinds(v_kind)),
    'missing', to_jsonb(public.missing_documents(me, a.provider_id, v_kind)),
    'documents', coalesce((select jsonb_agg(jsonb_build_object('id', d.id, 'kind', d.kind, 'status', d.status,
        'note', d.review_note, 'file_name', d.file_name, 'created_at', d.created_at) order by d.created_at desc)
      from public.provider_documents d where d.user_id = me), '[]'::jsonb));
end $$;
revoke all on function public.my_provider_application() from public, anon;
grant execute on function public.my_provider_application() to authenticated;

insert into public.schema_migrations (version) values ('20261214_07_provider_approval') on conflict do nothing;
