-- Yalla Phase 11: team alerts for visitors (closures, road problems, weather warnings). D-037.
-- The Yalla team posts a short notice from the dashboard; the app shows active notices on Home and, when a place is
-- named, on that place's page, always with the time it was posted. Alerts expire on their own (1 hour to 30 days)
-- and can be withdrawn early. Nothing here is automatic or "live": every alert is written by a named team member.
-- Visitors read only through active_alerts(); the table itself is closed to the app. Team writes are audited.
-- Apply AFTER 20261217_03. Safe to run more than once. Rollback: supabase/rollbacks/20261217_04_team_alerts.down.sql

create table if not exists public.team_alerts (
  id bigint generated always as identity primary key,
  level text not null check (level in ('info', 'warning', 'closure')),
  title_en text not null check (char_length(title_en) between 3 and 90),
  title_ar text check (title_ar is null or char_length(title_ar) between 3 and 90),
  body_en text not null check (char_length(body_en) between 3 and 400),
  body_ar text check (body_ar is null or char_length(body_ar) between 3 and 400),
  place_key text check (place_key is null or place_key ~ '^[a-z0-9_-]{1,60}$'),
  city text check (city is null or city ~ '^[a-z0-9_-]{1,40}$'),
  starts_at timestamptz not null default now(),
  ends_at timestamptz not null,
  posted_by text,
  withdrawn_at timestamptz,
  created_at timestamptz not null default now(),
  check (ends_at > starts_at)
);
create index if not exists team_alerts_active on public.team_alerts (ends_at) where withdrawn_at is null;
alter table public.team_alerts enable row level security;
alter table public.team_alerts force row level security;
revoke all on public.team_alerts from anon, authenticated;

-- Everyone (guests too): the alerts that are in force right now. No team member names.
create or replace function public.active_alerts() returns table (id bigint, level text, title_en text, title_ar text,
  body_en text, body_ar text, place_key text, city text, posted_at timestamptz, ends_at timestamptz)
language sql stable security definer set search_path = public as $$
  select a.id, a.level, a.title_en, a.title_ar, a.body_en, a.body_ar, a.place_key, a.city, a.created_at, a.ends_at
  from public.team_alerts a
  where a.withdrawn_at is null and a.starts_at <= now() and a.ends_at > now()
  order by case a.level when 'closure' then 0 when 'warning' then 1 else 2 end, a.created_at desc
  limit 20;
$$;
revoke all on function public.active_alerts() from public;
grant execute on function public.active_alerts() to anon, authenticated;

create or replace function public.team_post_alert(p_level text, p_title_en text, p_body_en text, p_hours int,
  p_title_ar text default null, p_body_ar text default null, p_place text default null, p_city text default null) returns text
language plpgsql security definer set search_path = public, auth as $$
declare v_id bigint; te text := btrim(coalesce(p_title_en, '')); be text := btrim(coalesce(p_body_en, ''));
  ta text := nullif(btrim(coalesce(p_title_ar, '')), ''); ba text := nullif(btrim(coalesce(p_body_ar, '')), '');
  pl text := nullif(btrim(coalesce(p_place, '')), ''); ci text := nullif(btrim(coalesce(p_city, '')), '');
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  if coalesce(p_level, '') not in ('info', 'warning', 'closure') then return 'bad_level'; end if;
  if char_length(te) not between 3 and 90 or (ta is not null and char_length(ta) not between 3 and 90) then return 'bad_title'; end if;
  if char_length(be) not between 3 and 400 or (ba is not null and char_length(ba) not between 3 and 400) then return 'bad_body'; end if;
  if p_hours is null or p_hours < 1 or p_hours > 720 then return 'bad_hours'; end if;
  if pl is not null and pl !~ '^[a-z0-9_-]{1,60}$' then return 'bad_place'; end if;
  if ci is not null and ci !~ '^[a-z0-9_-]{1,40}$' then return 'bad_city'; end if;
  if (select count(*) from public.team_alerts where created_at > now() - interval '1 hour') >= 30 then return 'rate_limited'; end if;
  insert into public.team_alerts (level, title_en, title_ar, body_en, body_ar, place_key, city, ends_at, posted_by)
  values (p_level, te, ta, be, ba, pl, ci, now() + make_interval(hours => p_hours), (select email from auth.users where id = auth.uid()))
  returning id into v_id;
  perform public.audit('team', 'alert.post', 'team_alerts', v_id::text, jsonb_build_object('level', p_level, 'place', pl, 'city', ci, 'hours', p_hours));
  return 'ok:' || v_id;
end $$;
revoke all on function public.team_post_alert(text, text, text, int, text, text, text, text) from public, anon;
grant execute on function public.team_post_alert(text, text, text, int, text, text, text, text) to authenticated;

create or replace function public.team_withdraw_alert(p_id bigint) returns text
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  update public.team_alerts set withdrawn_at = now() where id = p_id and withdrawn_at is null;
  if not found then return 'not_found'; end if;
  perform public.audit('team', 'alert.withdraw', 'team_alerts', p_id::text, '{}'::jsonb);
  return 'ok';
end $$;
revoke all on function public.team_withdraw_alert(bigint) from public, anon;
grant execute on function public.team_withdraw_alert(bigint) to authenticated;

create or replace function public.team_alerts_list() returns table (id bigint, level text, title_en text, title_ar text, body_en text,
  body_ar text, place_key text, city text, created_at timestamptz, ends_at timestamptz, withdrawn_at timestamptz, posted_by text)
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then return; end if;
  return query select a.id, a.level, a.title_en, a.title_ar, a.body_en, a.body_ar, a.place_key, a.city, a.created_at, a.ends_at,
    a.withdrawn_at, a.posted_by from public.team_alerts a order by a.created_at desc limit 60;
end $$;
revoke all on function public.team_alerts_list() from public, anon;
grant execute on function public.team_alerts_list() to authenticated;

insert into public.schema_migrations (version) values ('20261217_04_team_alerts') on conflict do nothing;
