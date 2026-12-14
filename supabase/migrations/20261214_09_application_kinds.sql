-- Phase 4 step 9a: provider kinds from applications are kept as the applicant chose them (D-017).
-- Before: approve_provider_application() and my_provider_application() turned every kind other than
-- driver / camel / felucca into 'guide', so a hotel, clinic or "other" applicant was asked for a guide licence and
-- would have been approved as a guide.
-- Now:
--   * application_provider_kind(): guide | driver | camel | felucca | hotel | clinic | other are kept; an empty or
--     unknown kind is still treated as 'guide' (the strictest document rule, as before).
--   * required_document_kinds(): a clinic also needs an accepted medical licence (identity for everyone, guide
--     licence for guides, driving licence for drivers as before).
--   * hotel, clinic and other providers cannot be listed in the visitor app (active = true) yet: the app shows every
--     listed provider as a bookable guide, so listing them would show them as something they are not. Refused with
--     'kind_not_listable' until the app has a place for them.
-- Safe to run more than once. Rollback: supabase/rollbacks/20261214_09_application_kinds.down.sql

create or replace function public.application_provider_kind(p_kind text) returns text language sql immutable as $$
  select case when lower(btrim(coalesce(p_kind, ''))) in ('guide', 'driver', 'camel', 'felucca', 'hotel', 'clinic', 'other')
    then lower(btrim(p_kind)) else 'guide' end
$$;
grant execute on function public.application_provider_kind(text) to anon, authenticated;

create or replace function public.required_document_kinds(p_kind text) returns text[] language sql immutable as $$
  select case p_kind when 'guide' then array['guide_licence'] when 'driver' then array['driving_licence']
    when 'clinic' then array['medical_licence'] else array[]::text[] end
$$;
grant execute on function public.required_document_kinds(text) to anon, authenticated;

-- ---------- approve (same as 07 except the kind) ----------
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
  v_kind := public.application_provider_kind(a.kind);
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

-- ---------- the applicant's own view (same as 07 except the kind) ----------
create or replace function public.my_provider_application() returns jsonb language plpgsql stable security definer set search_path = public as $$
declare me uuid := auth.uid(); a public.provider_applications; v_kind text;
begin
  if me is null then return null; end if;
  select * into a from public.provider_applications x where x.user_id = me order by x.created_at desc limit 1;
  if not found then return null; end if;
  v_kind := public.application_provider_kind(a.kind);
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

-- ---------- hotel / clinic / other providers cannot be listed in the visitor app yet ----------
create or replace function public.providers_listable_guard() returns trigger language plpgsql set search_path = public as $$
begin
  if new.active and lower(coalesce(new.kind, '')) in ('hotel', 'clinic', 'other')
     and (tg_op = 'INSERT' or not coalesce(old.active, false) or new.kind is distinct from old.kind) then
    raise exception 'kind_not_listable' using errcode = 'P0001',
      hint = 'The visitor app can list guides, drivers, camel and felucca providers only.';
  end if;
  return new;
end $$;
drop trigger if exists providers_listable_guard on public.providers;
create trigger providers_listable_guard before insert or update of active, kind on public.providers
  for each row execute function public.providers_listable_guard();

insert into public.schema_migrations (version) values ('20261214_09_application_kinds') on conflict do nothing;
