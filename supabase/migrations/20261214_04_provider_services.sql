-- Yalla Phase 4 step 1: provider services with their own prices.
-- A provider lists what they offer (title en/ar, duration, price in EGP) and edits it only through
-- provider_save_service(). Visitors read active services of active providers. create_booking() now
-- takes the service id and prices the booking from the server row (snapshot kept on the booking),
-- never from the app. Commission and payments are NOT part of this step.
-- Apply AFTER 20261214_01..03. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_04_provider_services.down.sql

create table if not exists public.provider_services (
  id uuid primary key default gen_random_uuid(),
  provider_id text not null references public.providers (id) on delete cascade,
  title_en text not null,
  title_ar text,
  duration_min int not null,
  price_egp int not null,
  active boolean not null default true,
  sort int not null default 0,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint provider_services_title_len check (char_length(btrim(title_en)) between 2 and 120 and (title_ar is null or char_length(title_ar) <= 120)),
  constraint provider_services_duration check (duration_min between 15 and 1440),
  constraint provider_services_price check (price_egp between 1 and 1000000)
);
create index if not exists provider_services_provider on public.provider_services (provider_id, sort);
alter table public.provider_services enable row level security;
revoke all on public.provider_services from anon, authenticated;
grant select on public.provider_services to anon, authenticated;   -- rows filtered by the policies below; no direct writes

drop policy if exists "public reads active services" on public.provider_services;
create policy "public reads active services" on public.provider_services for select to anon, authenticated
  using (active and exists (select 1 from public.providers p where p.id = provider_id and p.active and not p.is_demo));
drop policy if exists "provider reads own services" on public.provider_services;
create policy "provider reads own services" on public.provider_services for select to authenticated
  using (provider_id = public.my_provider_id());
drop policy if exists "team reads services" on public.provider_services;
create policy "team reads services" on public.provider_services for select to authenticated using (public.is_admin());

-- Provider creates (p_id null) or edits (p_id = own service) one service. Returns 'ok:<id>' or a reason.
create or replace function public.provider_save_service(p_id uuid, p_title_en text, p_title_ar text, p_duration_min int,
  p_price_egp int, p_active boolean default true, p_sort int default 0)
returns text language plpgsql security definer set search_path = public as $$
declare me text := public.my_provider_id(); s public.provider_services; t_en text := btrim(p_title_en); t_ar text := nullif(btrim(p_title_ar), '');
begin
  if me is null then return 'not_provider'; end if;
  if t_en is null or char_length(t_en) not between 2 and 120 or (t_ar is not null and char_length(t_ar) > 120) then return 'bad_title'; end if;
  if p_duration_min is null or p_duration_min not between 15 and 1440 then return 'bad_duration'; end if;
  if p_price_egp is null or p_price_egp not between 1 and 1000000 then return 'bad_price'; end if;
  if p_id is null then
    if (select count(*) from public.provider_services where provider_id = me) >= 20 then return 'too_many'; end if;
    insert into public.provider_services (provider_id, title_en, title_ar, duration_min, price_egp, active, sort)
      values (me, t_en, t_ar, p_duration_min, p_price_egp, coalesce(p_active, true), coalesce(p_sort, 0)) returning * into s;
    perform public.audit('provider', 'service.create', 'provider_services', s.id::text,
      jsonb_build_object('provider', me, 'price_egp', s.price_egp, 'duration_min', s.duration_min));
  else
    select * into s from public.provider_services where id = p_id for update;
    if not found or s.provider_id is distinct from me then return 'not_found'; end if;
    update public.provider_services set title_en = t_en, title_ar = t_ar, duration_min = p_duration_min, price_egp = p_price_egp,
      active = coalesce(p_active, true), sort = coalesce(p_sort, 0), updated_at = now() where id = p_id;
    perform public.audit('provider', 'service.update', 'provider_services', p_id::text,
      jsonb_build_object('provider', me, 'price_from', s.price_egp, 'price_to', p_price_egp, 'active', coalesce(p_active, true)));
  end if;
  return 'ok:' || s.id::text;
end $$;
revoke all on function public.provider_save_service(uuid, text, text, int, int, boolean, int) from public, anon;
grant execute on function public.provider_save_service(uuid, text, text, int, int, boolean, int) to authenticated;

-- Bookings remember which service was booked (the price itself is in price_snapshot / unit_price_egp)
alter table public.bookings add column if not exists service_id uuid references public.provider_services (id) on delete set null;

-- create_booking: same rules as Phase 1 (sign-in, idempotent client_ref, no demo providers, 10/hour, hashed code)
-- plus: when the provider lists active services the visitor must pick one, and the price comes from that row.
drop function if exists public.create_booking(text, text, text, text, text);
create or replace function public.create_booking(p_client_ref text, p_provider_id text, p_scheduled_for text default null,
  p_visitor_name text default null, p_meeting_point text default null, p_service_id uuid default null)
returns table (booking_id uuid, start_code text, total_egp int, status text, created boolean)
language plpgsql security definer set search_path = public, extensions as $$
declare me uuid := auth.uid(); p public.providers; sv public.provider_services; b public.bookings; code text;
  v_price int; v_title text; v_snap jsonb;
begin
  if me is null then raise exception 'sign_in_required' using errcode = '28000'; end if;
  if p_client_ref is null or char_length(p_client_ref) not between 6 and 64 then raise exception 'bad_client_ref' using errcode = '22023'; end if;
  select * into b from public.bookings x where x.user_id = me and x.client_ref = p_client_ref;
  if found then
    return query select b.id, null::text, b.total_egp, b.status, false; return;
  end if;
  select * into p from public.providers x where x.id = p_provider_id;
  if not found or not p.active then raise exception 'provider_unavailable' using errcode = 'P0002'; end if;
  if p.is_demo then raise exception 'demo_provider' using errcode = 'P0001'; end if;
  if p_service_id is not null then
    select * into sv from public.provider_services x where x.id = p_service_id;
    if not found or sv.provider_id <> p.id or not sv.active then raise exception 'service_unavailable' using errcode = 'P0002'; end if;
  elsif exists (select 1 from public.provider_services x where x.provider_id = p.id and x.active) then
    raise exception 'service_required' using errcode = '22023';
  end if;
  if (select count(*) from public.bookings x where x.user_id = me and x.created_at > now() - interval '1 hour') >= 10 then
    raise exception 'too_many_bookings' using errcode = '54000';
  end if;
  if sv.id is not null then
    v_price := sv.price_egp; v_title := sv.title_en;
    v_snap := jsonb_build_object('provider_id', p.id, 'service_id', sv.id, 'service_en', sv.title_en, 'service_ar', sv.title_ar,
      'duration_min', sv.duration_min, 'price_egp', sv.price_egp, 'currency', 'EGP', 'priced_at', now());
  else
    v_price := p.price_egp; v_title := p.service_en;
    v_snap := jsonb_build_object('provider_id', p.id, 'price_egp', p.price_egp, 'service_en', p.service_en, 'currency', 'EGP', 'priced_at', now());
  end if;
  if v_price is null or v_price < 1 then raise exception 'provider_unavailable' using errcode = 'P0002'; end if;
  insert into public.bookings (user_id, client_ref, kind, provider_id, service_id, title, subtitle, total_egp, unit_price_egp, price_snapshot,
      status, scheduled_for, visitor_name, meeting_point)
    values (me, p_client_ref, 'guide', p.id, sv.id, left(v_title, 200), left(p.name || ' · ' || array_to_string(p.languages, ', '), 300),
      v_price, v_price, v_snap, 'confirmed', left(p_scheduled_for, 60), left(p_visitor_name, 80), left(p_meeting_point, 200))
    returning * into b;
  code := public.new_start_code();
  insert into public.booking_secrets (booking_id, code_hash, expires_at)
    values (b.id, extensions.crypt(code, extensions.gen_salt('bf', 8)), now() + interval '30 days');
  perform public.audit('visitor', 'booking.create', 'bookings', b.id::text,
    jsonb_build_object('provider', p.id, 'service', sv.id, 'total_egp', b.total_egp));
  return query select b.id, code, b.total_egp, b.status, true;
end $$;
revoke all on function public.create_booking(text, text, text, text, text, uuid) from public, anon;
grant execute on function public.create_booking(text, text, text, text, text, uuid) to authenticated;

insert into public.schema_migrations (version) values ('20261214_04_provider_services') on conflict do nothing;
