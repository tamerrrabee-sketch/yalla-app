-- Yalla v7: provider accounts, booking status flow, limits, error log.
-- Safe to run more than once. Run in Supabase → SQL Editor after schema.sql.

-- ========== provider accounts ==========
-- The team links a provider to the email they sign in with (dashboard → Providers).
alter table public.providers add column if not exists login_email text;
alter table public.providers add column if not exists ntfy_topic text;
create unique index if not exists providers_login_email_key on public.providers (lower(login_email)) where login_email is not null;

-- Which provider is the signed-in user? Only real (confirmed, non-guest) accounts count.
create or replace function public.my_provider_id() returns text language sql stable security definer set search_path = public as $$
  select p.id from public.providers p
  where p.login_email is not null
    and lower(p.login_email) = lower(coalesce(auth.jwt() ->> 'email', ''))
    and coalesce((auth.jwt() ->> 'is_anonymous')::boolean, false) = false
  limit 1
$$;
grant execute on function public.my_provider_id() to authenticated;

-- ========== booking status flow ==========
-- confirmed (waiting for the provider) → accepted | declined → started (visitor's 4-digit code) → completed
-- The visitor can cancel; the team can set any status from the dashboard.
alter table public.bookings add column if not exists visitor_name text;
alter table public.bookings add column if not exists meeting_point text;
alter table public.bookings add column if not exists provider_note text;
alter table public.bookings add column if not exists updated_at timestamptz default now();
alter table public.bookings add column if not exists accepted_at timestamptz;
alter table public.bookings add column if not exists started_at timestamptz;
alter table public.bookings add column if not exists completed_at timestamptz;

-- Providers see only the bookings made with them
drop policy if exists "provider reads own bookings" on public.bookings;
create policy "provider reads own bookings" on public.bookings for select to authenticated
  using (provider_id is not null and provider_id = public.my_provider_id());

-- Providers change a booking only through this function, which checks every step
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
revoke all on function public.provider_set_status(uuid, text, text, text) from public, anon;
grant execute on function public.provider_set_status(uuid, text, text, text) to authenticated;

-- Providers set their own phone-alert topic (ntfy app)
create or replace function public.provider_set_topic(p_topic text) returns text language plpgsql security definer set search_path = public as $$
declare me text := public.my_provider_id();
begin
  if me is null then return 'not_provider'; end if;
  if p_topic is not null and p_topic !~ '^[A-Za-z0-9_-]{12,64}$' then return 'bad_topic'; end if;
  update public.providers set ntfy_topic = p_topic where id = me;
  return 'ok';
end $$;
revoke all on function public.provider_set_topic(text) from public, anon;
grant execute on function public.provider_set_topic(text) to authenticated;

-- The provider's own row (also when the team has hidden it from the app)
create or replace function public.my_provider() returns setof public.providers language sql stable security definer set search_path = public as $$
  select * from public.providers where id = public.my_provider_id()
$$;
grant execute on function public.my_provider() to authenticated;

-- Phone alert to the provider for each new booking: no names, phones or places, just the time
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
drop trigger if exists notify_provider_booking on public.bookings;
create trigger notify_provider_booking after insert on public.bookings for each row execute function public.notify_provider();

-- Visitors only create new bookings in the "confirmed" state
drop policy if exists "own bookings insert" on public.bookings;
create policy "own bookings insert" on public.bookings for insert to authenticated with check (user_id = auth.uid() and status = 'confirmed');

-- Live status updates for visitors and providers (rows are still filtered by the rules above)
do $$ begin alter publication supabase_realtime add table public.bookings; exception when others then null; end $$;

-- ========== limits on what the app can store ==========
do $$ begin
  begin alter table public.bookings add constraint bookings_lengths check (char_length(coalesce(title,'')) <= 200 and char_length(coalesce(subtitle,'')) <= 300 and char_length(coalesce(visitor_name,'')) <= 80 and char_length(coalesce(meeting_point,'')) <= 200) not valid; exception when duplicate_object then null; end;
  begin alter table public.bookings add constraint bookings_code check (start_code is null or start_code ~ '^[0-9]{4}$') not valid; exception when duplicate_object then null; end;
  begin alter table public.bookings add constraint bookings_status check (status in ('confirmed','accepted','declined','started','completed','reported','cancelled')) not valid; exception when duplicate_object then null; end;
  begin alter table public.bookings add constraint bookings_total check (total_egp is null or total_egp between 0 and 1000000) not valid; exception when duplicate_object then null; end;
  begin alter table public.reports add constraint reports_details_len check (char_length(coalesce(details,'')) <= 2000) not valid; exception when duplicate_object then null; end;
  begin alter table public.reviews add constraint reviews_comment_len check (char_length(coalesce(comment,'')) <= 1000) not valid; exception when duplicate_object then null; end;
  begin alter table public.profiles add constraint profiles_name_len check (char_length(coalesce(name,'')) <= 80) not valid; exception when duplicate_object then null; end;
  begin alter table public.sos_events add constraint sos_coords check ((lat is null or lat between -90 and 90) and (lng is null or lng between -180 and 180)) not valid; exception when duplicate_object then null; end;
end $$;

-- ========== app error log (helps the team fix problems; no personal data) ==========
create table if not exists public.client_errors (
  id bigint generated always as identity primary key,
  msg text check (char_length(msg) <= 500),
  src text check (char_length(src) <= 300),
  version text check (char_length(version) <= 40),
  view text check (char_length(view) <= 40),
  ua text check (char_length(ua) <= 300),
  created_at timestamptz default now()
);
alter table public.client_errors enable row level security;
drop policy if exists "anyone can report an error" on public.client_errors;
create policy "anyone can report an error" on public.client_errors for insert to anon, authenticated with check (true);
drop policy if exists "team reads errors" on public.client_errors;
create policy "team reads errors" on public.client_errors for select to authenticated using (public.is_admin());
grant insert on public.client_errors to anon, authenticated;
grant select on public.client_errors to authenticated;
