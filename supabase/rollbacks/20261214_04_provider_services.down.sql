-- Rollback for 20261214_04_provider_services: back to the Phase 1 create_booking (price from the provider record).
-- Bookings keep their price snapshot; only the service link column is removed.
drop function if exists public.create_booking(text, text, text, text, text, uuid);
-- create_booking: the only way to make a booking. Price comes from the provider record.
create or replace function public.create_booking(p_client_ref text, p_provider_id text, p_scheduled_for text default null,
  p_visitor_name text default null, p_meeting_point text default null)
returns table (booking_id uuid, start_code text, total_egp int, status text, created boolean)
language plpgsql security definer set search_path = public, extensions as $$
declare me uuid := auth.uid(); p public.providers; b public.bookings; code text;
begin
  if me is null then raise exception 'sign_in_required' using errcode = '28000'; end if;
  if p_client_ref is null or char_length(p_client_ref) not between 6 and 64 then raise exception 'bad_client_ref' using errcode = '22023'; end if;
  -- same request sent twice (retry after a lost reply): return the first booking, no new code
  select * into b from public.bookings x where x.user_id = me and x.client_ref = p_client_ref;
  if found then
    return query select b.id, null::text, b.total_egp, b.status, false; return;
  end if;
  select * into p from public.providers x where x.id = p_provider_id;
  if not found or not p.active then raise exception 'provider_unavailable' using errcode = 'P0002'; end if;
  if p.is_demo then raise exception 'demo_provider' using errcode = 'P0001'; end if;
  if (select count(*) from public.bookings x where x.user_id = me and x.created_at > now() - interval '1 hour') >= 10 then
    raise exception 'too_many_bookings' using errcode = '54000';
  end if;
  insert into public.bookings (user_id, client_ref, kind, provider_id, title, subtitle, total_egp, unit_price_egp, price_snapshot,
      status, scheduled_for, visitor_name, meeting_point)
    values (me, p_client_ref, 'guide', p.id, left(p.service_en, 200), left(p.name || ' · ' || array_to_string(p.languages, ', '), 300),
      p.price_egp, p.price_egp,
      jsonb_build_object('provider_id', p.id, 'price_egp', p.price_egp, 'service_en', p.service_en, 'currency', 'EGP', 'priced_at', now()),
      'confirmed', left(p_scheduled_for, 60), left(p_visitor_name, 80), left(p_meeting_point, 200))
    returning * into b;
  code := public.new_start_code();
  insert into public.booking_secrets (booking_id, code_hash, expires_at)
    values (b.id, extensions.crypt(code, extensions.gen_salt('bf', 8)), now() + interval '30 days');
  perform public.audit('visitor', 'booking.create', 'bookings', b.id::text, jsonb_build_object('provider', p.id, 'total_egp', b.total_egp));
  return query select b.id, code, b.total_egp, b.status, true;
end $$;
revoke all on function public.create_booking(text, text, text, text, text) from public, anon;
grant execute on function public.create_booking(text, text, text, text, text) to authenticated;
alter table public.bookings drop column if exists service_id;
drop function if exists public.provider_save_service(uuid, text, text, int, int, boolean, int);
drop table if exists public.provider_services;
delete from public.schema_migrations where version = '20261214_04_provider_services';
