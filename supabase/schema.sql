-- Yalla database (Supabase free tier)
-- Run once: Supabase dashboard → SQL Editor → New query → paste this file → Run.
-- Safe to run again: it only creates what is missing and refreshes the sample providers.

-- ========== tables ==========
create table if not exists public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  name text,
  nationality text,
  purpose text,
  travel_party text,
  budget text,
  step_free boolean default false,
  language text default 'en',
  updated_at timestamptz default now()
);

create table if not exists public.providers (
  id text primary key,
  name text not null,
  name_ar text,
  kind text not null default 'guide',          -- guide | driver | camel | felucca | ...
  female boolean default false,
  languages text[] default '{}',
  rating numeric(2,1) default 0,
  reviews_count int default 0,
  price_egp int not null,
  service_en text not null,
  service_ar text,
  bio_en text,
  bio_ar text,
  verified boolean default false,
  active boolean default true,
  created_at timestamptz default now()
);

create table if not exists public.bookings (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  local_id text,
  kind text not null,                           -- guide | ride
  provider_id text references public.providers (id),
  ride text,
  title text,
  subtitle text,
  total_egp int,
  start_code text,
  status text not null default 'confirmed',     -- confirmed | started | completed | reported | cancelled
  scheduled_for text,
  created_at timestamptz default now()
);

create table if not exists public.reports (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  case_no text unique,
  booking_id uuid references public.bookings (id) on delete set null,
  type text not null,                           -- r_over | r_noshow | r_unsafe | r_notdesc | r_other
  details text,
  status text not null default 'open',          -- open | in_progress | refunded | resolved
  created_at timestamptz default now(),
  resolved_at timestamptz
);

create table if not exists public.sos_events (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  lat double precision,
  lng double precision,
  accuracy_m int,
  booking_local_id text,
  language text,
  status text not null default 'new',           -- new | contacted | closed
  created_at timestamptz default now()
);

create table if not exists public.reviews (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  provider_id text not null references public.providers (id),
  booking_id uuid references public.bookings (id) on delete set null,
  stars int not null check (stars between 1 and 5),
  comment text,
  created_at timestamptz default now()
);

-- ========== security: each visitor sees only their own data ==========
alter table public.profiles   enable row level security;
alter table public.providers  enable row level security;
alter table public.bookings   enable row level security;
alter table public.reports    enable row level security;
alter table public.sos_events enable row level security;
alter table public.reviews    enable row level security;

drop policy if exists "providers are public" on public.providers;
create policy "providers are public" on public.providers for select to anon, authenticated using (active);

drop policy if exists "own profile" on public.profiles;
create policy "own profile" on public.profiles for all to authenticated using (id = auth.uid()) with check (id = auth.uid());

drop policy if exists "own bookings read" on public.bookings;
create policy "own bookings read" on public.bookings for select to authenticated using (user_id = auth.uid());
drop policy if exists "own bookings insert" on public.bookings;
create policy "own bookings insert" on public.bookings for insert to authenticated with check (user_id = auth.uid());

drop policy if exists "own reports read" on public.reports;
create policy "own reports read" on public.reports for select to authenticated using (user_id = auth.uid());
drop policy if exists "own reports insert" on public.reports;
create policy "own reports insert" on public.reports for insert to authenticated with check (user_id = auth.uid());

drop policy if exists "own sos insert" on public.sos_events;
create policy "own sos insert" on public.sos_events for insert to authenticated with check (user_id = auth.uid());
drop policy if exists "own sos read" on public.sos_events;
create policy "own sos read" on public.sos_events for select to authenticated using (user_id = auth.uid());

drop policy if exists "own reviews" on public.reviews;
create policy "own reviews" on public.reviews for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());

-- Private vetting records (licence, ID check, visit date). RLS is on with no policy,
-- so only you (in the Supabase dashboard) can read or edit them; the app never can.
create table if not exists public.provider_vetting (
  provider_id text primary key references public.providers (id) on delete cascade,
  licence_no text,
  id_checked boolean default false,
  training_done boolean default false,
  visit_date date,
  notes text
);
alter table public.provider_vetting enable row level security;

-- ========== sample providers (replace with your real, vetted providers) ==========
insert into public.providers (id, name, name_ar, kind, female, languages, rating, reviews_count, price_egp, service_en, service_ar, bio_en, bio_ar, verified) values
 ('mona',    'Mona',    'منى',  'guide',   true,  '{EN,DE}',    4.9, 212, 1400, 'Licensed Egyptologist · Pyramids & GEM', 'مرشدة مرخصة · الأهرامات والمتحف الكبير', 'Egyptologist with 9 years guiding. Calm pace, great with first-timers.', 'مرشدة سياحية بخبرة ٩ سنوات.', true),
 ('salma',   'Salma',   'سلمى', 'guide',   true,  '{EN,FR,AR}', 4.8, 156, 1300, 'Islamic Cairo & Khan El Khalili', 'القاهرة الإسلامية وخان الخليلي', 'Grew up near Al-Muizz Street. Food and bazaar evenings.', 'نشأت قرب شارع المعز.', true),
 ('ahmed',   'Ahmed',   'أحمد', 'guide',   false, '{EN,ES}',    4.9, 301, 1500, 'Full-day Giza & Saqqara', 'يوم كامل الجيزة وسقارة', 'Licensed guide, ex-archaeology student, loves Saqqara.', 'مرشد مرخص.', true),
 ('hassan',  'Hassan',  'حسن',  'camel',   false, '{EN,AR}',    4.7,  98,  600, 'Camel ride, 30 min · fixed route', 'ركوب جمل ٣٠ دقيقة · مسار ثابت', 'Family business at the Giza plateau. Photos included.', 'عمل عائلي في هضبة الجيزة.', true),
 ('youssef', 'Youssef', 'يوسف', 'felucca', false, '{EN,IT}',    4.8, 120,  800, 'Felucca captain · 1 hour', 'ريّس فلوكة · ساعة', 'Third-generation Nile sailor.', 'بحّار نيل من الجيل الثالث.', true)
on conflict (id) do update set
  name = excluded.name, name_ar = excluded.name_ar, kind = excluded.kind, female = excluded.female, languages = excluded.languages,
  rating = excluded.rating, reviews_count = excluded.reviews_count, price_egp = excluded.price_egp,
  service_en = excluded.service_en, service_ar = excluded.service_ar, bio_en = excluded.bio_en, bio_ar = excluded.bio_ar;

-- ========== API access (rows are still filtered by the security rules above) ==========
grant usage on schema public to anon, authenticated;
grant select on public.providers to anon, authenticated;
grant select, insert, update, delete on public.profiles, public.bookings, public.reports, public.sos_events, public.reviews to authenticated;
revoke all on public.provider_vetting from anon, authenticated;

-- ========== provider applications ("Join Yalla as a provider" form) ==========
-- Anyone using the app can send one; nobody can read them through the app. You see them in Table Editor.
create table if not exists public.provider_applications (
  id uuid primary key default gen_random_uuid(),
  user_id uuid default auth.uid() references auth.users (id) on delete set null,
  name text not null check (char_length(name) between 2 and 120),
  phone text not null check (char_length(phone) between 8 and 30),
  kind text,
  city text,
  languages text,
  licence_no text,
  language text,
  status text not null default 'new',            -- new | called | vetting | approved | rejected
  notes text,
  created_at timestamptz default now()
);
alter table public.provider_applications enable row level security;
drop policy if exists "anyone signed in can apply" on public.provider_applications;
create policy "anyone signed in can apply" on public.provider_applications for insert to authenticated with check (user_id = auth.uid());
grant insert on public.provider_applications to authenticated;
revoke select, update, delete on public.provider_applications from anon, authenticated;

-- ========== visitors can cancel their own bookings ==========
drop policy if exists "own bookings cancel" on public.bookings;
create policy "own bookings cancel" on public.bookings for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid() and status = 'cancelled');

-- ========== provider rating = average of real reviews ==========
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

-- ========== Yalla team dashboard (admin.html) ==========
-- Only emails in this table can use the dashboard. Add yours with:
--   insert into public.admins (email) values ('you@example.com');
create table if not exists public.admins (email text primary key, added_at timestamptz default now());
alter table public.admins enable row level security;  -- no policies: invisible to the app

create or replace function public.is_admin() returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.admins a where lower(a.email) = lower(coalesce(auth.jwt() ->> 'email', '')))
$$;
grant execute on function public.is_admin() to authenticated;

do $$ declare t text; begin
  foreach t in array array['bookings','reports','sos_events','provider_applications','reviews','profiles'] loop
    execute format('drop policy if exists "team reads %1$s" on public.%1$I', t);
    execute format('create policy "team reads %1$s" on public.%1$I for select to authenticated using (public.is_admin())', t);
  end loop;
  foreach t in array array['bookings','reports','sos_events','provider_applications'] loop
    execute format('drop policy if exists "team updates %1$s" on public.%1$I', t);
    execute format('create policy "team updates %1$s" on public.%1$I for update to authenticated using (public.is_admin()) with check (public.is_admin())', t);
  end loop;
end $$;
drop policy if exists "team manages providers" on public.providers;
create policy "team manages providers" on public.providers for all to authenticated using (public.is_admin()) with check (public.is_admin());
grant select, update on public.provider_applications to authenticated;
grant update on public.reports, public.sos_events to authenticated;
grant insert, update on public.providers to authenticated;
-- new SOS alerts appear instantly on the team dashboard
do $$ begin alter publication supabase_realtime add table public.sos_events; exception when others then null; end $$;

-- ========== medical-care quote requests (Care → Request quote) ==========
create table if not exists public.care_requests (
  id uuid primary key default gen_random_uuid(),
  user_id uuid default auth.uid() references auth.users (id) on delete set null,
  hospital text,
  treatment text not null check (char_length(treatment) between 2 and 500),
  preferred_when text,
  contact text not null check (char_length(contact) between 5 and 120),
  language text,
  status text not null default 'new',   -- new | contacted | quoted | booked | closed
  created_at timestamptz default now()
);
alter table public.care_requests enable row level security;
drop policy if exists "visitors send care requests" on public.care_requests;
create policy "visitors send care requests" on public.care_requests for insert to authenticated with check (user_id = auth.uid());
drop policy if exists "team reads care_requests" on public.care_requests;
create policy "team reads care_requests" on public.care_requests for select to authenticated using (public.is_admin());
drop policy if exists "team updates care_requests" on public.care_requests;
create policy "team updates care_requests" on public.care_requests for update to authenticated using (public.is_admin()) with check (public.is_admin());
grant insert, select, update on public.care_requests to authenticated;

-- ========== phone alerts for the team (free ntfy app: subscribe to the topic below) ==========
create extension if not exists pg_net with schema extensions;
create table if not exists public.app_settings (key text primary key, value text);
alter table public.app_settings enable row level security;   -- private
-- Set your own secret topic name (keep it private, anyone who knows it can read the alerts):
--   insert into public.app_settings (key, value) values ('ntfy_topic', 'yalla-team-<random>') on conflict (key) do update set value = excluded.value;

create or replace function public.notify_team() returns trigger language plpgsql security definer set search_path = public, extensions as $$
declare topic text; ttl text; msg text; prio int := 3; tag text;
begin
  select value into topic from public.app_settings where key = 'ntfy_topic';
  if topic is null or topic = '' then return new; end if;
  if tg_table_name = 'sos_events' then ttl := 'SOS alert'; msg := 'A visitor pressed SOS. Open the dashboard now.'; prio := 5; tag := 'rotating_light';
  elsif tg_table_name = 'reports' then ttl := 'New complaint ' || coalesce(new.case_no, ''); msg := 'Type: ' || coalesce(new.type, ''); prio := 4; tag := 'warning';
  elsif tg_table_name = 'care_requests' then ttl := 'New care request'; msg := coalesce(new.hospital, '') || ' · ' || left(coalesce(new.treatment, ''), 80); tag := 'hospital';
  elsif tg_table_name = 'provider_applications' then ttl := 'New provider application'; msg := coalesce(new.kind, '') || ' · ' || coalesce(new.city, ''); tag := 'handshake';
  else return new; end if;
  perform net.http_post(url := 'https://ntfy.sh', body := jsonb_build_object('topic', topic, 'title', 'Yalla · ' || ttl, 'message', msg, 'priority', prio, 'tags', jsonb_build_array(tag), 'click', 'https://tamerrrabee-sketch.github.io/yalla-app/admin.html'), headers := '{"Content-Type":"application/json"}'::jsonb);
  return new;
exception when others then return new;  -- an alert problem must never block the visitor
end $$;
do $$ declare t text; begin
  foreach t in array array['sos_events','reports','care_requests','provider_applications'] loop
    execute format('drop trigger if exists notify_team_%1$s on public.%1$I', t);
    execute format('create trigger notify_team_%1$s after insert on public.%1$I for each row execute function public.notify_team()', t);
  end loop;
end $$;
