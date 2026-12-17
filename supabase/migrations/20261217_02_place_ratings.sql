-- Yalla Phase 10: Yalla's own place ratings (instead of Google stars). D-035.
-- One rating (1..5 stars) per confirmed, non-guest account per place; the author can change or remove it.
-- No direct API writes: rate_place / remove_my_rating only. Public summary shows a place only once 3+ people rated it
-- (one person cannot define a score, and a single rating would reveal how that person rated). No names are ever shown.
-- Nothing is seeded: places start with no ratings and the app says so. Rate limit: 30 changes per account per 24 h.
-- Apply AFTER 20261214_01..14 (needs audit(), is_full_account()). Safe to run more than once.
-- Rollback: supabase/rollbacks/20261217_02_place_ratings.down.sql

create table if not exists public.place_ratings (
  user_id uuid not null references auth.users (id) on delete cascade,
  place_id text not null check (place_id ~ '^[a-z0-9_-]{1,60}$'),
  stars smallint not null check (stars between 1 and 5),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  primary key (user_id, place_id)
);
create index if not exists place_ratings_place on public.place_ratings (place_id);
alter table public.place_ratings enable row level security;
alter table public.place_ratings force row level security;
revoke all on public.place_ratings from anon, authenticated;
grant select on public.place_ratings to authenticated;
drop policy if exists "own ratings read" on public.place_ratings;
create policy "own ratings read" on public.place_ratings for select to authenticated using (user_id = auth.uid());
drop policy if exists "team reads ratings" on public.place_ratings;
create policy "team reads ratings" on public.place_ratings for select to authenticated using (public.is_admin());

create table if not exists public.rating_events (user_id uuid not null, at timestamptz not null default now());
create index if not exists rating_events_user on public.rating_events (user_id, at desc);
alter table public.rating_events enable row level security;
alter table public.rating_events force row level security;
revoke all on public.rating_events from anon, authenticated;

create or replace function public.rate_place(p_place text, p_stars int) returns text
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null or not public.is_full_account() then return 'sign_in_required'; end if;
  if coalesce(p_place, '') !~ '^[a-z0-9_-]{1,60}$' then return 'bad_place'; end if;
  if p_stars is null or p_stars < 1 or p_stars > 5 then return 'bad_stars'; end if;
  perform pg_advisory_xact_lock(hashtext('rate:' || auth.uid()::text));
  if (select count(*) from public.rating_events where user_id = auth.uid() and at > now() - interval '24 hours') >= 30 then return 'rate_limited'; end if;
  insert into public.place_ratings (user_id, place_id, stars) values (auth.uid(), p_place, p_stars)
    on conflict (user_id, place_id) do update set stars = excluded.stars, updated_at = now();
  insert into public.rating_events (user_id) values (auth.uid());
  perform public.audit('visitor', 'rating.set', 'place_ratings', p_place, jsonb_build_object('stars', p_stars));
  return 'ok';
end $$;
revoke all on function public.rate_place(text, int) from public, anon;
grant execute on function public.rate_place(text, int) to authenticated;

create or replace function public.remove_my_rating(p_place text) returns text
language plpgsql security definer set search_path = public as $$
declare c int;
begin
  if auth.uid() is null then return 'sign_in_required'; end if;
  delete from public.place_ratings where user_id = auth.uid() and place_id = p_place;
  get diagnostics c = row_count;
  if c = 0 then return 'not_found'; end if;
  perform public.audit('visitor', 'rating.remove', 'place_ratings', p_place, '{}'::jsonb);
  return 'ok';
end $$;
revoke all on function public.remove_my_rating(text) from public, anon;
grant execute on function public.remove_my_rating(text) to authenticated;

-- Public summary: only places with at least 3 ratings; average rounded to 0.1. Never who rated.
create or replace function public.place_rating_summary(p_place text default null)
returns table (place_id text, n int, avg_stars numeric)
language sql stable security definer set search_path = public as $$
  select r.place_id, count(*)::int, round(avg(r.stars)::numeric, 1)
  from public.place_ratings r
  where p_place is null or r.place_id = p_place
  group by r.place_id having count(*) >= 3 $$;
revoke all on function public.place_rating_summary(text) from public;
grant execute on function public.place_rating_summary(text) to anon, authenticated;

-- delete_my_data() is extended in 20261217_03 to remove ratings and team messages too.

insert into public.schema_migrations (version) values ('20261217_02_place_ratings') on conflict do nothing;
