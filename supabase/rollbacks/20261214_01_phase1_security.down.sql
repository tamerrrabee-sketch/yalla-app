-- Rollback for 20261214_01_phase1_security.sql: returns the database to the v7 behaviour.
-- Data kept: audit_log, provider_private, booking_secrets are left in place (renamed tables are not dropped)
-- so nothing is lost; drop them by hand only after confirming the rollback is final.
-- NOTE: start codes were hashed; the plain codes cannot be restored. Open bookings get a new 4-digit code.

-- providers: restore private columns from provider_private
alter table public.providers add column if not exists login_email text;
alter table public.providers add column if not exists ntfy_topic text;
update public.providers p set login_email = pp.login_email, ntfy_topic = pp.ntfy_topic from public.provider_private pp where pp.provider_id = p.id;
create unique index if not exists providers_login_email_key on public.providers (lower(login_email)) where login_email is not null;

create or replace function public.my_provider_id() returns text language sql stable security definer set search_path = public as $$
  select p.id from public.providers p
  where p.login_email is not null
    and lower(p.login_email) = lower(coalesce(auth.jwt() ->> 'email', ''))
    and coalesce((auth.jwt() ->> 'is_anonymous')::boolean, false) = false
  limit 1
$$;
drop function if exists public.my_provider();
create or replace function public.my_provider() returns setof public.providers language sql stable security definer set search_path = public as $$
  select * from public.providers where id = public.my_provider_id()
$$;
grant execute on function public.my_provider() to authenticated;
create or replace function public.provider_set_topic(p_topic text) returns text language plpgsql security definer set search_path = public as $$
declare me text := public.my_provider_id();
begin
  if me is null then return 'not_provider'; end if;
  if p_topic is not null and p_topic !~ '^[A-Za-z0-9_-]{12,64}$' then return 'bad_topic'; end if;
  update public.providers set ntfy_topic = p_topic where id = me;
  return 'ok';
end $$;
create or replace function public.notify_provider() returns trigger language plpgsql security definer set search_path = public, extensions as $$
declare topic text;
begin
  if new.provider_id is null then return new; end if;
  select ntfy_topic into topic from public.providers where id = new.provider_id;
  if topic is null or topic = '' then return new; end if;
  perform net.http_post(url := 'https://ntfy.sh', body := jsonb_build_object('topic', topic, 'title', 'Yalla · New booking',
    'message', 'New booking' || coalesce(' for ' || new.scheduled_for, '') || '. Open the Yalla provider app to accept it.', 'priority', 4,
    'tags', jsonb_build_array('calendar'), 'click', 'https://tamerrrabee-sketch.github.io/yalla-app/provider.html'), headers := '{"Content-Type":"application/json"}'::jsonb);
  return new;
exception when others then return new;
end $$;
drop function if exists public.admin_set_provider_email(text, text);

create or replace function public.is_admin() returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins a where lower(a.email) = lower(coalesce(auth.jwt() ->> 'email', '')))
$$;

-- bookings: plain codes and direct inserts again
update public.bookings b set start_code = lpad((floor(random() * 9000) + 1000)::int::text, 4, '0')
  where b.status in ('confirmed', 'accepted') and b.start_code is null;
create or replace function public.provider_set_status(p_booking uuid, p_status text, p_code text default null, p_note text default null)
returns text language plpgsql security definer set search_path = public as $$
declare b public.bookings; me text := public.my_provider_id();
begin
  if me is null then return 'not_provider'; end if;
  select * into b from public.bookings where id = p_booking for update;
  if not found or b.provider_id is distinct from me then return 'not_found'; end if;
  if p_status = 'accepted' and b.status = 'confirmed' then
    update public.bookings set status = 'accepted', accepted_at = now(), updated_at = now(), provider_note = left(p_note, 300) where id = b.id;
  elsif p_status = 'declined' and b.status in ('confirmed', 'accepted') then
    update public.bookings set status = 'declined', updated_at = now(), provider_note = left(p_note, 300) where id = b.id;
  elsif p_status = 'started' and b.status in ('confirmed', 'accepted') then
    if p_code is null or p_code <> b.start_code then return 'wrong_code'; end if;
    update public.bookings set status = 'started', started_at = now(), updated_at = now() where id = b.id;
  elsif p_status = 'completed' and b.status = 'started' then
    update public.bookings set status = 'completed', completed_at = now(), updated_at = now() where id = b.id;
  else
    return 'not_allowed';
  end if;
  return 'ok';
end $$;
drop function if exists public.create_booking(text, text, text, text, text);
drop function if exists public.renew_start_code(uuid);
drop function if exists public.cancel_booking(uuid);
drop function if exists public.new_start_code();
grant insert on public.bookings to authenticated;
drop policy if exists "own bookings insert" on public.bookings;
create policy "own bookings insert" on public.bookings for insert to authenticated with check (user_id = auth.uid() and status = 'confirmed');
drop policy if exists "own bookings cancel" on public.bookings;
create policy "own bookings cancel" on public.bookings for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid() and status = 'cancelled');

-- reviews: back to the v7 rules
drop function if exists public.submit_review(uuid, int, text);
drop policy if exists "own reviews read" on public.reviews;
drop policy if exists "team updates reviews" on public.reviews;
create policy "own reviews" on public.reviews for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
grant select, insert, update, delete on public.reviews to authenticated;
drop index if exists public.reviews_one_per_booking;
update public.reviews set status = 'published' where status = 'hidden';
create or replace function public.refresh_provider_rating() returns trigger language plpgsql security definer set search_path = public as $$
begin
  update public.providers p set
    rating = coalesce((select round(avg(stars)::numeric, 1) from public.reviews r where r.provider_id = p.id), p.rating),
    reviews_count = (select count(*) from public.reviews r where r.provider_id = p.id)
  where p.id = new.provider_id and exists (select 1 from public.reviews r where r.provider_id = p.id);
  return new;
end $$;
drop trigger if exists reviews_refresh_rating on public.reviews;
create trigger reviews_refresh_rating after insert on public.reviews for each row execute function public.refresh_provider_rating();

-- sample providers: bookable again (ratings stay at the honest 0; re-run schema.sql to restore the old sample numbers)
update public.providers set is_demo = false where is_demo;

-- SOS and audit triggers
drop function if exists public.ack_sos(uuid);
do $$ declare t text; begin
  foreach t in array array['bookings','reports','sos_events','provider_applications','care_requests','providers','reviews'] loop
    execute format('drop trigger if exists audit_team_%1$s on public.%1$I', t);
  end loop;
end $$;
drop function if exists public.audit_team_update();

-- anon grants as in v7
grant select, insert, update, delete on public.profiles, public.bookings, public.reports, public.sos_events, public.reviews to anon;
