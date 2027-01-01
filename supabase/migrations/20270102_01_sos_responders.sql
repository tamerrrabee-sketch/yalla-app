-- Jan 2027: named SOS responders in 4-hour shifts (Riyadh time), chosen by the owner.
-- Numbers stay private: the table has no grants for visitors or anon; the team reads it through team_sos_responders().
-- A visitor sees only "Yalla team (<name>)" and gets a WhatsApp link to the responder on duty, and only from
-- sos_contact(), which answers only to a signed-in visitor who recorded an SOS event in the last 30 minutes.
-- The responder rows themselves are NOT in this file (no phone numbers in the repository); the owner's team adds them
-- in the SQL editor with team_set_sos_responder() or a direct insert as postgres.
-- Apply after 20270101_01_admin_mfa. Safe to run more than once.
-- Rollback: supabase/rollbacks/20270102_01_sos_responders.down.sql
begin;

create table if not exists public.sos_responders (
  id smallint generated always as identity primary key,
  display_name text not null unique check (char_length(btrim(display_name)) between 2 and 40),
  phone_e164 text not null check (phone_e164 ~ '^\+[1-9][0-9]{7,14}$'),
  shift_start smallint not null check (shift_start between 0 and 23),
  shift_end smallint not null check (shift_end between 1 and 24),
  active boolean not null default true,
  updated_at timestamptz not null default now(),
  check (shift_end > shift_start)
);
alter table public.sos_responders enable row level security;
alter table public.sos_responders force row level security;
revoke all on public.sos_responders from public, anon, authenticated;

-- responder on duty at a given time (Riyadh hours); falls back to the first active responder if no shift covers it
create or replace function public.sos_on_duty(p_at timestamptz default now())
returns table (display_name text, phone_e164 text, shift_start smallint, shift_end smallint)
language sql stable security definer set search_path = public as $$
  with h as (select extract(hour from (p_at at time zone 'Asia/Riyadh'))::int as hr)
  select r.display_name, r.phone_e164, r.shift_start, r.shift_end
  from public.sos_responders r, h
  where r.active
  order by (h.hr >= r.shift_start and h.hr < r.shift_end) desc, r.shift_start, r.id
  limit 1 $$;
revoke all on function public.sos_on_duty(timestamptz) from public, anon, authenticated;

-- visitor: who to message after recording an SOS event (name + number only for that visitor, only for 30 minutes)
create or replace function public.sos_contact() returns table (display_name text, whatsapp text)
language plpgsql security definer set search_path = public as $$
declare v record; ev uuid;
begin
  if auth.uid() is null then return; end if;
  select id into ev from public.sos_events where user_id = auth.uid() and created_at > now() - interval '30 minutes'
    order by created_at desc limit 1;
  if ev is null then return; end if;
  select * into v from public.sos_on_duty(now());
  if v.display_name is null then return; end if;
  perform public.audit('visitor', 'sos.contact_shown', 'sos_events', ev::text, jsonb_build_object('responder', v.display_name));
  display_name := v.display_name; whatsapp := regexp_replace(v.phone_e164, '[^0-9]', '', 'g');
  return next;
end $$;
revoke all on function public.sos_contact() from public, anon;
grant execute on function public.sos_contact() to authenticated;

-- team: list and set responders (two-factor team session only)
create or replace function public.team_sos_responders()
returns table (id smallint, display_name text, phone_e164 text, shift_start smallint, shift_end smallint, active boolean, on_duty boolean)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_admin() then return; end if;
  return query
    select r.id, r.display_name, r.phone_e164, r.shift_start, r.shift_end, r.active,
      (r.display_name = (select d.display_name from public.sos_on_duty(now()) d))
    from public.sos_responders r order by r.shift_start, r.id;
end $$;
revoke all on function public.team_sos_responders() from public, anon;
grant execute on function public.team_sos_responders() to authenticated;

create or replace function public.team_set_sos_responder(p_name text, p_phone text, p_start int, p_end int, p_active boolean default true)
returns text language plpgsql security definer set search_path = public as $$
declare v_name text := btrim(coalesce(p_name, '')); v_phone text := regexp_replace(coalesce(p_phone, ''), '[\s()-]', '', 'g');
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  if char_length(v_name) not between 2 and 40 then return 'bad_name'; end if;
  if v_phone !~ '^\+[1-9][0-9]{7,14}$' then return 'bad_phone'; end if;
  if p_start is null or p_end is null or p_start not between 0 and 23 or p_end not between 1 and 24 or p_end <= p_start then return 'bad_shift'; end if;
  insert into public.sos_responders (display_name, phone_e164, shift_start, shift_end, active)
    values (v_name, v_phone, p_start, p_end, coalesce(p_active, true))
    on conflict (display_name) do update set phone_e164 = excluded.phone_e164, shift_start = excluded.shift_start,
      shift_end = excluded.shift_end, active = excluded.active, updated_at = now();
  perform public.audit('team', 'sos.responder_set', 'sos_responders', v_name, jsonb_build_object('start', p_start, 'end', p_end, 'active', coalesce(p_active, true)));
  return 'ok';
end $$;
revoke all on function public.team_set_sos_responder(text, text, int, int, boolean) from public, anon;
grant execute on function public.team_set_sos_responder(text, text, int, int, boolean) to authenticated;

insert into public.schema_migrations (version) values ('20270102_01_sos_responders') on conflict do nothing;
commit;
notify pgrst, 'reload schema';
