-- Yalla Phase 4 step 2: availability slots set by the provider.
-- A provider publishes the times they can actually take visitors (start, end, how many bookings fit).
-- create_booking() now books ONLY a free, open, future slot of that provider, and locks the slot row in
-- the same transaction, so two visitors racing for the last place cannot both get it. No slot → not
-- bookable: the app never offers a time the provider did not publish. A cancelled or declined booking
-- frees its place automatically (places are counted from live bookings, nothing to keep in sync).
-- Apply AFTER 20261214_01..04. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_05_availability_slots.down.sql

create table if not exists public.availability_slots (
  id uuid primary key default gen_random_uuid(),
  provider_id text not null references public.providers (id) on delete cascade,
  starts_at timestamptz not null,
  ends_at timestamptz not null,
  capacity int not null default 1,
  open boolean not null default true,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint availability_slots_order check (ends_at > starts_at and ends_at - starts_at <= interval '24 hours'),
  constraint availability_slots_capacity check (capacity between 1 and 50),
  constraint availability_slots_unique unique (provider_id, starts_at)
);
create index if not exists availability_slots_provider_time on public.availability_slots (provider_id, starts_at);
alter table public.availability_slots enable row level security;
revoke all on public.availability_slots from anon, authenticated;
grant select on public.availability_slots to authenticated;   -- provider own rows + team; visitors use list_free_slots()
drop policy if exists "provider reads own slots" on public.availability_slots;
create policy "provider reads own slots" on public.availability_slots for select to authenticated
  using (provider_id = public.my_provider_id());
drop policy if exists "team reads slots" on public.availability_slots;
create policy "team reads slots" on public.availability_slots for select to authenticated using (public.is_admin());

alter table public.bookings add column if not exists slot_id uuid references public.availability_slots (id) on delete set null;
create index if not exists bookings_slot_live on public.bookings (slot_id) where slot_id is not null and status not in ('cancelled', 'declined');

-- places taken = live bookings on the slot (cancelled / declined ones do not count)
create or replace function public.slot_taken(p_slot uuid) returns int language sql stable security definer set search_path = public as $$
  select count(*)::int from public.bookings where slot_id = p_slot and status not in ('cancelled', 'declined') $$;
revoke all on function public.slot_taken(uuid) from public, anon, authenticated;

-- Visitors (signed in or not) see only free places: open, future, of an active real provider, within 60 days.
create or replace function public.list_free_slots(p_provider_id text, p_from timestamptz default null, p_days int default 30)
returns table (slot_id uuid, starts_at timestamptz, ends_at timestamptz, places_left int)
language sql stable security definer set search_path = public as $$
  select s.id, s.starts_at, s.ends_at, s.capacity - public.slot_taken(s.id)
  from public.availability_slots s join public.providers p on p.id = s.provider_id
  where s.provider_id = p_provider_id and p.active and not p.is_demo and s.open
    and s.starts_at > greatest(now(), coalesce(p_from, now()))
    and s.starts_at < greatest(now(), coalesce(p_from, now())) + make_interval(days => least(greatest(coalesce(p_days, 30), 1), 60))
    and s.capacity - public.slot_taken(s.id) > 0
  order by s.starts_at limit 200 $$;
revoke all on function public.list_free_slots(text, timestamptz, int) from public;
grant execute on function public.list_free_slots(text, timestamptz, int) to anon, authenticated;

-- Provider creates (p_id null) or edits (p_id = own slot). Returns 'ok:<id>' or a reason.
-- A slot with live bookings keeps its times and cannot drop below the places already taken; it can be closed.
create or replace function public.provider_save_slot(p_id uuid, p_starts_at timestamptz, p_ends_at timestamptz,
  p_capacity int default 1, p_open boolean default true)
returns text language plpgsql security definer set search_path = public as $$
declare me text := public.my_provider_id(); s public.availability_slots; taken int := 0;
begin
  if me is null then return 'not_provider'; end if;
  if p_starts_at is null or p_ends_at is null or p_ends_at <= p_starts_at or p_ends_at - p_starts_at > interval '24 hours'
     or p_starts_at <= now() or p_starts_at > now() + interval '180 days' then return 'bad_time'; end if;
  if p_capacity is null or p_capacity not between 1 and 50 then return 'bad_capacity'; end if;
  if p_id is not null then
    select * into s from public.availability_slots where id = p_id for update;
    if not found or s.provider_id is distinct from me then return 'not_found'; end if;
    taken := public.slot_taken(s.id);
    if taken > 0 and (p_starts_at <> s.starts_at or p_ends_at <> s.ends_at) then return 'has_bookings'; end if;
    if p_capacity < taken then return 'has_bookings'; end if;
  elsif (select count(*) from public.availability_slots where provider_id = me and starts_at > now()) >= 500 then
    return 'too_many';
  end if;
  if exists (select 1 from public.availability_slots x where x.provider_id = me and x.id is distinct from p_id
             and x.starts_at < p_ends_at and x.ends_at > p_starts_at) then return 'overlap'; end if;
  if p_id is null then
    insert into public.availability_slots (provider_id, starts_at, ends_at, capacity, open)
      values (me, p_starts_at, p_ends_at, p_capacity, coalesce(p_open, true)) returning * into s;
    perform public.audit('provider', 'slot.create', 'availability_slots', s.id::text,
      jsonb_build_object('provider', me, 'starts_at', s.starts_at, 'capacity', s.capacity));
  else
    update public.availability_slots set starts_at = p_starts_at, ends_at = p_ends_at, capacity = p_capacity,
      open = coalesce(p_open, true), updated_at = now() where id = p_id;
    perform public.audit('provider', 'slot.update', 'availability_slots', p_id::text,
      jsonb_build_object('provider', me, 'starts_at', p_starts_at, 'capacity', p_capacity, 'open', coalesce(p_open, true), 'taken', taken));
  end if;
  return 'ok:' || s.id::text;
end $$;
revoke all on function public.provider_save_slot(uuid, timestamptz, timestamptz, int, boolean) from public, anon;
grant execute on function public.provider_save_slot(uuid, timestamptz, timestamptz, int, boolean) to authenticated;

-- Provider deletes an own slot that has no live bookings (otherwise: close it instead).
create or replace function public.provider_delete_slot(p_id uuid) returns text
language plpgsql security definer set search_path = public as $$
declare me text := public.my_provider_id(); s public.availability_slots;
begin
  if me is null then return 'not_provider'; end if;
  select * into s from public.availability_slots where id = p_id for update;
  if not found or s.provider_id is distinct from me then return 'not_found'; end if;
  if public.slot_taken(s.id) > 0 then return 'has_bookings'; end if;
  delete from public.availability_slots where id = p_id;
  perform public.audit('provider', 'slot.delete', 'availability_slots', p_id::text, jsonb_build_object('provider', me, 'starts_at', s.starts_at));
  return 'ok';
end $$;
revoke all on function public.provider_delete_slot(uuid) from public, anon;
grant execute on function public.provider_delete_slot(uuid) to authenticated;

-- create_booking: Phase 1 + step 1 rules unchanged, plus a free slot of this provider is required.
-- The time on the booking comes from the slot (server), not from the app.
drop function if exists public.create_booking(text, text, text, text, text, uuid);
create or replace function public.create_booking(p_client_ref text, p_provider_id text, p_scheduled_for text default null,
  p_visitor_name text default null, p_meeting_point text default null, p_service_id uuid default null, p_slot_id uuid default null)
returns table (booking_id uuid, start_code text, total_egp int, status text, created boolean)
language plpgsql security definer set search_path = public, extensions as $$
declare me uuid := auth.uid(); p public.providers; sv public.provider_services; sl public.availability_slots; b public.bookings; code text;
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
  if p_slot_id is null then raise exception 'slot_required' using errcode = '22023'; end if;
  if (select count(*) from public.bookings x where x.user_id = me and x.created_at > now() - interval '1 hour') >= 10 then
    raise exception 'too_many_bookings' using errcode = '54000';
  end if;
  -- lock the slot: a second visitor booking the same slot waits here, then sees the first booking
  select * into sl from public.availability_slots x where x.id = p_slot_id for update;
  if not found or sl.provider_id <> p.id or not sl.open or sl.starts_at <= now() then
    raise exception 'slot_unavailable' using errcode = 'P0002';
  end if;
  if public.slot_taken(sl.id) >= sl.capacity then raise exception 'slot_full' using errcode = 'P0002'; end if;
  if sv.id is not null and sl.ends_at - sl.starts_at < make_interval(mins => sv.duration_min) then
    raise exception 'slot_too_short' using errcode = '22023';
  end if;
  if sv.id is not null then
    v_price := sv.price_egp; v_title := sv.title_en;
    v_snap := jsonb_build_object('provider_id', p.id, 'service_id', sv.id, 'service_en', sv.title_en, 'service_ar', sv.title_ar,
      'duration_min', sv.duration_min, 'price_egp', sv.price_egp, 'currency', 'EGP', 'priced_at', now());
  else
    v_price := p.price_egp; v_title := p.service_en;
    v_snap := jsonb_build_object('provider_id', p.id, 'price_egp', p.price_egp, 'service_en', p.service_en, 'currency', 'EGP', 'priced_at', now());
  end if;
  v_snap := v_snap || jsonb_build_object('slot_id', sl.id, 'starts_at', sl.starts_at, 'ends_at', sl.ends_at);
  if v_price is null or v_price < 1 then raise exception 'provider_unavailable' using errcode = 'P0002'; end if;
  insert into public.bookings (user_id, client_ref, kind, provider_id, service_id, slot_id, title, subtitle, total_egp, unit_price_egp, price_snapshot,
      status, scheduled_for, visitor_name, meeting_point)
    values (me, p_client_ref, 'guide', p.id, sv.id, sl.id, left(v_title, 200), left(p.name || ' · ' || array_to_string(p.languages, ', '), 300),
      v_price, v_price, v_snap, 'confirmed',
      to_char(sl.starts_at at time zone 'Africa/Cairo', 'YYYY-MM-DD HH24:MI') || ' (Cairo)',
      left(p_visitor_name, 80), left(p_meeting_point, 200))
    returning * into b;
  code := public.new_start_code();
  insert into public.booking_secrets (booking_id, code_hash, expires_at)
    values (b.id, extensions.crypt(code, extensions.gen_salt('bf', 8)), greatest(now() + interval '30 days', sl.ends_at + interval '1 day'));
  perform public.audit('visitor', 'booking.create', 'bookings', b.id::text,
    jsonb_build_object('provider', p.id, 'service', sv.id, 'slot', sl.id, 'total_egp', b.total_egp));
  return query select b.id, code, b.total_egp, b.status, true;
end $$;
revoke all on function public.create_booking(text, text, text, text, text, uuid, uuid) from public, anon;
grant execute on function public.create_booking(text, text, text, text, text, uuid, uuid) to authenticated;

insert into public.schema_migrations (version) values ('20261214_05_availability_slots') on conflict do nothing;
