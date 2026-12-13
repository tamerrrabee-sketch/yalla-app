-- Yalla Phase 1: booking, review and data-access security.
-- Apply AFTER schema.sql and v7_providers.sql. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_01_phase1_security.down.sql
-- Findings fixed (docs/AUDIT_REPORT.md): C1 start code, C2 client price, C3 reviews,
-- C4 demo providers, C5 provider private fields, anon grants, status on insert, cancel rules, audit log.

create extension if not exists pgcrypto with schema extensions;

-- ======================================================================
-- 1. Audit log: every team, provider and security-relevant action
-- ======================================================================
create table if not exists public.audit_log (
  id bigint generated always as identity primary key,
  at timestamptz not null default now(),
  actor uuid default auth.uid(),
  actor_kind text,                 -- visitor | provider | team | system
  action text not null,            -- e.g. booking.status, code.wrong, review.create
  entity text,                     -- bookings | reviews | providers | ...
  entity_id text,
  detail jsonb
);
alter table public.audit_log enable row level security;
revoke all on public.audit_log from anon, authenticated;
grant select on public.audit_log to authenticated;
drop policy if exists "team reads audit" on public.audit_log;
create policy "team reads audit" on public.audit_log for select to authenticated using (public.is_admin());

create or replace function public.audit(p_kind text, p_action text, p_entity text, p_id text, p_detail jsonb default null)
returns void language sql security definer set search_path = public as $$
  insert into public.audit_log (actor_kind, action, entity, entity_id, detail) values (p_kind, p_action, p_entity, p_id, p_detail)
$$;
revoke all on function public.audit(text, text, text, text, jsonb) from public, anon, authenticated;

-- ======================================================================
-- 2. Identity checks: team and providers must be confirmed, non-guest accounts
-- ======================================================================
create or replace function public.is_admin() returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.admins a join auth.users u on lower(u.email) = lower(a.email)
    where u.id = auth.uid() and u.email_confirmed_at is not null and coalesce(u.is_anonymous, false) = false)
$$;
grant execute on function public.is_admin() to authenticated;

-- ======================================================================
-- 3. Provider private fields move out of the public providers table (C5)
-- ======================================================================
create table if not exists public.provider_private (
  provider_id text primary key references public.providers (id) on delete cascade,
  login_email text,
  ntfy_topic text,
  updated_at timestamptz default now()
);
create unique index if not exists provider_private_email_key on public.provider_private (lower(login_email)) where login_email is not null;
alter table public.provider_private enable row level security;
revoke all on public.provider_private from anon, authenticated;
grant select on public.provider_private to authenticated;
drop policy if exists "team reads provider_private" on public.provider_private;
create policy "team reads provider_private" on public.provider_private for select to authenticated using (public.is_admin());

do $$ begin
  if exists (select 1 from information_schema.columns where table_schema = 'public' and table_name = 'providers' and column_name = 'login_email') then
    insert into public.provider_private (provider_id, login_email, ntfy_topic)
      select id, login_email, ntfy_topic from public.providers where login_email is not null or ntfy_topic is not null
      on conflict (provider_id) do update set login_email = excluded.login_email, ntfy_topic = excluded.ntfy_topic;
    alter table public.providers drop column login_email;
    alter table public.providers drop column ntfy_topic;
  end if;
end $$;
drop index if exists public.providers_login_email_key;

create or replace function public.my_provider_id() returns text language sql stable security definer set search_path = public as $$
  select pp.provider_id from public.provider_private pp join auth.users u on lower(u.email) = lower(pp.login_email)
  where u.id = auth.uid() and u.email_confirmed_at is not null and coalesce(u.is_anonymous, false) = false
  limit 1
$$;
grant execute on function public.my_provider_id() to authenticated;

drop function if exists public.my_provider();
create or replace function public.my_provider() returns setof jsonb language sql stable security definer set search_path = public as $$
  select to_jsonb(p) || jsonb_build_object('ntfy_topic', pp.ntfy_topic)
  from public.providers p left join public.provider_private pp on pp.provider_id = p.id
  where p.id = public.my_provider_id()
$$;
revoke all on function public.my_provider() from public, anon;
grant execute on function public.my_provider() to authenticated;

create or replace function public.provider_set_topic(p_topic text) returns text language plpgsql security definer set search_path = public as $$
declare me text := public.my_provider_id();
begin
  if me is null then return 'not_provider'; end if;
  if p_topic is not null and p_topic !~ '^[A-Za-z0-9_-]{12,64}$' then return 'bad_topic'; end if;
  insert into public.provider_private (provider_id, ntfy_topic) values (me, p_topic)
    on conflict (provider_id) do update set ntfy_topic = excluded.ntfy_topic, updated_at = now();
  perform public.audit('provider', 'provider.topic', 'providers', me, jsonb_build_object('on', p_topic is not null));
  return 'ok';
end $$;
revoke all on function public.provider_set_topic(text) from public, anon;
grant execute on function public.provider_set_topic(text) to authenticated;

-- Team links a provider to the email they sign in with
create or replace function public.admin_set_provider_email(p_provider text, p_email text) returns text language plpgsql security definer set search_path = public as $$
declare e text := nullif(lower(trim(p_email)), '');
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  if e is not null and e !~ '^[^@\s]+@[^@\s]+\.[^@\s]+$' then return 'bad_email'; end if;
  if not exists (select 1 from public.providers where id = p_provider) then return 'not_found'; end if;
  insert into public.provider_private (provider_id, login_email) values (p_provider, e)
    on conflict (provider_id) do update set login_email = excluded.login_email, updated_at = now();
  perform public.audit('team', 'provider.email', 'providers', p_provider, jsonb_build_object('linked', e is not null));
  return 'ok';
exception when unique_violation then return 'email_in_use';
end $$;
revoke all on function public.admin_set_provider_email(text, text) from public, anon;
grant execute on function public.admin_set_provider_email(text, text) to authenticated;

create or replace function public.notify_provider() returns trigger language plpgsql security definer set search_path = public, extensions as $$
declare topic text;
begin
  if new.provider_id is null then return new; end if;
  select ntfy_topic into topic from public.provider_private where provider_id = new.provider_id;
  if topic is null or topic = '' then return new; end if;
  perform net.http_post(url := 'https://ntfy.sh', body := jsonb_build_object('topic', topic, 'title', 'Yalla · New booking',
    'message', 'New booking' || coalesce(' for ' || new.scheduled_for, '') || '. Open the Yalla provider app to accept it.', 'priority', 4,
    'tags', jsonb_build_array('calendar'), 'click', 'https://tamerrrabee-sketch.github.io/yalla-app/provider.html'), headers := '{"Content-Type":"application/json"}'::jsonb);
  return new;
exception when others then return new;
end $$;

-- ======================================================================
-- 4. Sample providers are examples: not bookable, no invented ratings (C4)
-- ======================================================================
alter table public.providers add column if not exists is_demo boolean not null default false;
update public.providers set is_demo = true, verified = false, rating = 0, reviews_count = 0
  where id in ('mona', 'salma', 'ahmed', 'hassan', 'youssef')
    and not exists (select 1 from public.reviews r where r.provider_id = providers.id and r.booking_id is not null);

-- ======================================================================
-- 5. Bookings: server price, idempotency, hashed start code (C1, C2)
-- ======================================================================
alter table public.bookings add column if not exists client_ref text;
alter table public.bookings add column if not exists unit_price_egp int;
alter table public.bookings add column if not exists price_snapshot jsonb;
alter table public.bookings add column if not exists cancelled_at timestamptz;
create unique index if not exists bookings_user_client_ref on public.bookings (user_id, client_ref) where client_ref is not null;
do $$ begin
  begin alter table public.bookings add constraint bookings_client_ref_len check (client_ref is null or char_length(client_ref) between 6 and 64); exception when duplicate_object then null; end;
end $$;

-- The code itself is never stored. Only a bcrypt hash, unreadable by visitors, providers and the API.
create table if not exists public.booking_secrets (
  booking_id uuid primary key references public.bookings (id) on delete cascade,
  code_hash text not null,
  attempts int not null default 0,
  locked_until timestamptz,
  expires_at timestamptz not null,
  created_at timestamptz not null default now()
);
alter table public.booking_secrets enable row level security;   -- no policies: nobody reads it through the API
revoke all on public.booking_secrets from anon, authenticated;

create or replace function public.new_start_code() returns text language sql volatile set search_path = public, extensions as $$
  select lpad(((('x' || encode(extensions.gen_random_bytes(4), 'hex'))::bit(32)::bigint) % 1000000)::text, 6, '0')
$$;
revoke all on function public.new_start_code() from public, anon, authenticated;

-- Move existing plain codes into hashes, then erase them (C1)
insert into public.booking_secrets (booking_id, code_hash, expires_at)
  select id, extensions.crypt(start_code, extensions.gen_salt('bf', 8)), now() + interval '30 days'
  from public.bookings where start_code is not null and status in ('confirmed', 'accepted')
  on conflict (booking_id) do nothing;
update public.bookings set start_code = null where start_code is not null;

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

-- The visitor gets a fresh code (lost phone, retried request, or after a lock). Old code stops working.
create or replace function public.renew_start_code(p_booking uuid) returns text
language plpgsql security definer set search_path = public, extensions as $$
declare b public.bookings; code text;
begin
  select * into b from public.bookings where id = p_booking for update;
  if not found or b.user_id is distinct from auth.uid() then return null; end if;
  if b.status not in ('confirmed', 'accepted') then return null; end if;
  code := public.new_start_code();
  insert into public.booking_secrets (booking_id, code_hash, expires_at) values (b.id, extensions.crypt(code, extensions.gen_salt('bf', 8)), now() + interval '30 days')
    on conflict (booking_id) do update set code_hash = excluded.code_hash, attempts = 0, locked_until = null, expires_at = excluded.expires_at, created_at = now();
  perform public.audit('visitor', 'code.renew', 'bookings', b.id::text, null);
  return code;
end $$;
revoke all on function public.renew_start_code(uuid) from public, anon;
grant execute on function public.renew_start_code(uuid) to authenticated;

-- Cancel: only the visitor's own booking, only before it starts
create or replace function public.cancel_booking(p_booking uuid) returns text
language plpgsql security definer set search_path = public as $$
declare b public.bookings;
begin
  select * into b from public.bookings where id = p_booking for update;
  if not found or b.user_id is distinct from auth.uid() then return 'not_found'; end if;
  if b.status = 'cancelled' then return 'ok'; end if;
  if b.status not in ('confirmed', 'accepted') then return 'not_allowed'; end if;
  update public.bookings set status = 'cancelled', cancelled_at = now(), updated_at = now() where id = b.id;
  delete from public.booking_secrets where booking_id = b.id;
  perform public.audit('visitor', 'booking.cancel', 'bookings', b.id::text, jsonb_build_object('from', b.status));
  return 'ok';
end $$;
revoke all on function public.cancel_booking(uuid) from public, anon;
grant execute on function public.cancel_booking(uuid) to authenticated;

-- Provider status changes: start code checked against the hash, 5 wrong tries lock it for 1 hour, every try logged
create or replace function public.provider_set_status(p_booking uuid, p_status text, p_code text default null, p_note text default null)
returns text language plpgsql security definer set search_path = public, extensions as $$
declare b public.bookings; me text := public.my_provider_id(); s public.booking_secrets;
begin
  if me is null then return 'not_provider'; end if;
  select * into b from public.bookings where id = p_booking for update;
  if not found or b.provider_id is distinct from me then return 'not_found'; end if;
  if p_status = 'accepted' and b.status = 'confirmed' then
    update public.bookings set status = 'accepted', accepted_at = now(), updated_at = now(), provider_note = left(p_note, 300) where id = b.id;
  elsif p_status = 'declined' and b.status in ('confirmed', 'accepted') then
    update public.bookings set status = 'declined', updated_at = now(), provider_note = left(p_note, 300) where id = b.id;
    delete from public.booking_secrets where booking_id = b.id;
  elsif p_status = 'started' and b.status in ('confirmed', 'accepted') then
    select * into s from public.booking_secrets where booking_id = b.id for update;
    if not found then perform public.audit('provider', 'code.missing', 'bookings', b.id::text, null); return 'no_code'; end if;
    if s.locked_until is not null and s.locked_until > now() then
      perform public.audit('provider', 'code.locked', 'bookings', b.id::text, jsonb_build_object('attempts', s.attempts)); return 'locked';
    end if;
    if s.expires_at < now() then perform public.audit('provider', 'code.expired', 'bookings', b.id::text, null); return 'expired'; end if;
    if p_code is null or p_code !~ '^[0-9]{6}$' or extensions.crypt(p_code, s.code_hash) <> s.code_hash then
      update public.booking_secrets set attempts = attempts + 1,
        locked_until = case when attempts + 1 >= 5 then now() + interval '1 hour' else null end
        where booking_id = b.id;
      perform public.audit('provider', 'code.wrong', 'bookings', b.id::text, jsonb_build_object('attempts', s.attempts + 1));
      return case when s.attempts + 1 >= 5 then 'locked' else 'wrong_code' end;
    end if;
    update public.bookings set status = 'started', started_at = now(), updated_at = now() where id = b.id;
    delete from public.booking_secrets where booking_id = b.id;   -- single use
    perform public.audit('provider', 'code.ok', 'bookings', b.id::text, jsonb_build_object('attempts', s.attempts + 1));
    return 'ok';
  elsif p_status = 'completed' and b.status = 'started' then
    update public.bookings set status = 'completed', completed_at = now(), updated_at = now() where id = b.id;
  else
    return 'not_allowed';
  end if;
  perform public.audit('provider', 'booking.status', 'bookings', b.id::text, jsonb_build_object('from', b.status, 'to', p_status));
  return 'ok';
end $$;
revoke all on function public.provider_set_status(uuid, text, text, text) from public, anon;
grant execute on function public.provider_set_status(uuid, text, text, text) to authenticated;

-- Visitors no longer write booking rows directly (status could be set on insert, price was client-side)
drop policy if exists "own bookings insert" on public.bookings;
drop policy if exists "own bookings cancel" on public.bookings;
revoke insert, delete on public.bookings from authenticated;

-- ======================================================================
-- 6. Reviews: only the visitor of a completed booking, one per booking (C3)
-- ======================================================================
alter table public.reviews add column if not exists status text not null default 'published';
do $$ begin
  begin alter table public.reviews add constraint reviews_status check (status in ('published', 'hidden', 'pending')); exception when duplicate_object then null; end;
end $$;
-- reviews not tied to a booking cannot be verified: hidden (kept for the record, not counted)
update public.reviews set status = 'hidden' where booking_id is null and status = 'published';
create unique index if not exists reviews_one_per_booking on public.reviews (booking_id) where booking_id is not null;

drop policy if exists "own reviews" on public.reviews;
drop policy if exists "own reviews read" on public.reviews;
create policy "own reviews read" on public.reviews for select to authenticated using (user_id = auth.uid());
drop policy if exists "team updates reviews" on public.reviews;
create policy "team updates reviews" on public.reviews for update to authenticated using (public.is_admin()) with check (public.is_admin());
revoke insert, update, delete on public.reviews from authenticated;
grant select on public.reviews to authenticated;
grant update (status) on public.reviews to authenticated;   -- moderation only, and only admins pass the policy

create or replace function public.submit_review(p_booking uuid, p_stars int, p_comment text default null) returns text
language plpgsql security definer set search_path = public as $$
declare b public.bookings;
begin
  if p_stars is null or p_stars not between 1 and 5 then return 'bad_stars'; end if;
  select * into b from public.bookings where id = p_booking;
  if not found or b.user_id is distinct from auth.uid() then return 'not_found'; end if;
  if b.status <> 'completed' or b.provider_id is null then return 'not_eligible'; end if;
  if exists (select 1 from public.reviews where booking_id = b.id) then return 'already_reviewed'; end if;
  insert into public.reviews (user_id, provider_id, booking_id, stars, comment, status)
    values (b.user_id, b.provider_id, b.id, p_stars, left(p_comment, 1000), 'published');
  perform public.audit('visitor', 'review.create', 'reviews', b.id::text, jsonb_build_object('stars', p_stars));
  return 'ok';
exception when unique_violation then return 'already_reviewed';
end $$;
revoke all on function public.submit_review(uuid, int, text) from public, anon;
grant execute on function public.submit_review(uuid, int, text) to authenticated;

create or replace function public.refresh_provider_rating() returns trigger language plpgsql security definer set search_path = public as $$
declare pid text := coalesce(new.provider_id, old.provider_id);
begin
  update public.providers p set
    rating = coalesce((select round(avg(stars)::numeric, 1) from public.reviews r where r.provider_id = pid and r.status = 'published'), 0),
    reviews_count = (select count(*) from public.reviews r where r.provider_id = pid and r.status = 'published')
  where p.id = pid;
  return null;
end $$;
drop trigger if exists reviews_refresh_rating on public.reviews;
create trigger reviews_refresh_rating after insert or update or delete on public.reviews for each row execute function public.refresh_provider_rating();
-- recompute every provider from published reviews now
update public.providers p set
  rating = coalesce((select round(avg(stars)::numeric, 1) from public.reviews r where r.provider_id = p.id and r.status = 'published'), 0),
  reviews_count = (select count(*) from public.reviews r where r.provider_id = p.id and r.status = 'published');

-- ======================================================================
-- 7. SOS: the team acknowledges; the app only says "sent" once the server has it
-- ======================================================================
alter table public.sos_events add column if not exists acknowledged_at timestamptz;
alter table public.sos_events add column if not exists acknowledged_by uuid;
create or replace function public.ack_sos(p_id uuid) returns text language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  update public.sos_events set acknowledged_at = coalesce(acknowledged_at, now()), acknowledged_by = coalesce(acknowledged_by, auth.uid()),
    status = case when status = 'new' then 'contacted' else status end where id = p_id;
  if not found then return 'not_found'; end if;
  perform public.audit('team', 'sos.ack', 'sos_events', p_id::text, null);
  return 'ok';
end $$;
revoke all on function public.ack_sos(uuid) from public, anon;
grant execute on function public.ack_sos(uuid) to authenticated;

-- ======================================================================
-- 8. Team changes are recorded (status edits from the dashboard)
-- ======================================================================
create or replace function public.audit_team_update() returns trigger language plpgsql security definer set search_path = public as $$
begin
  if public.is_admin() then
    insert into public.audit_log (actor_kind, action, entity, entity_id, detail)
      values ('team', tg_table_name || '.update', tg_table_name, (to_jsonb(new) ->> 'id'),
        jsonb_build_object('old_status', to_jsonb(old) ->> 'status', 'new_status', to_jsonb(new) ->> 'status',
          'changed', (select jsonb_agg(k) from jsonb_object_keys(to_jsonb(new)) k where to_jsonb(new) -> k is distinct from to_jsonb(old) -> k)));
  end if;
  return new;
end $$;
do $$ declare t text; begin
  foreach t in array array['bookings','reports','sos_events','provider_applications','care_requests','providers','reviews'] loop
    execute format('drop trigger if exists audit_team_%1$s on public.%1$I', t);
    execute format('create trigger audit_team_%1$s after update on public.%1$I for each row execute function public.audit_team_update()', t);
  end loop;
end $$;

-- ======================================================================
-- 9. Anonymous (not signed in) API access: only the public provider list and error reports
-- ======================================================================
revoke all on public.profiles, public.bookings, public.reports, public.sos_events, public.reviews,
  public.provider_vetting, public.provider_applications, public.care_requests, public.admins, public.app_settings
  from anon;
revoke insert, update, delete on public.providers from anon;
grant select on public.providers to anon, authenticated;
revoke all on public.app_settings, public.admins, public.provider_vetting from authenticated;
