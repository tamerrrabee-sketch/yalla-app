-- Rollback for 20261214_05_availability_slots: back to the step 1 create_booking (service price, no slot).
-- Bookings keep their price snapshot (which also records the slot times); only the slot link column is removed.
drop function if exists public.create_booking(text, text, text, text, text, uuid, uuid);
-- create_booking: same rules as Phase 1 (sign-in, idempotent client_ref, no demo providers, 10/hour, hashed code)
-- plus: when the provider lists active services the visitor must pick one, and the price comes from that row.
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
alter table public.bookings drop column if exists slot_id;
drop function if exists public.provider_delete_slot(uuid);
drop function if exists public.provider_save_slot(uuid, timestamptz, timestamptz, int, boolean);
drop function if exists public.list_free_slots(text, timestamptz, int);
drop function if exists public.slot_taken(uuid);
drop table if exists public.availability_slots;
delete from public.schema_migrations where version = '20261214_05_availability_slots';
