-- Yalla Phase 6 step 1: loyalty points ledger (server-side, audit-logged). NO cash value, NO redemption yet.
-- Points are EARNED ONLY when a booking reaches 'completed' (the provider's start-code flow: confirmed/accepted →
-- started with the visitor's code → completed). Rule (D-018, owner may change it): 1 point per full EGP 10 of the
-- server price (bookings.total_egp, set by create_booking — never by the client). Sample (is_demo) providers earn
-- nothing. One earn row per booking (unique index), so a status flip-flop cannot earn twice.
-- Nobody writes the ledger through the API: visitors read their own rows, the team reads all and can only add
-- correction rows through admin_adjust_loyalty() (reason required, balance can never go below 0). Every earn and
-- every correction is written to audit_log. There is no paid membership and nothing is charged.
-- Apply AFTER 20261214_01..09. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_10_loyalty_ledger.down.sql

create table if not exists public.loyalty_ledger (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  booking_id uuid references public.bookings (id) on delete set null,
  points int not null check (points <> 0),
  reason text not null check (reason in ('booking_completed', 'team_adjust')),
  note text check (note is null or char_length(note) <= 300),
  created_by text,
  created_at timestamptz not null default now(),
  check (reason <> 'booking_completed' or points > 0),
  check (reason <> 'team_adjust' or char_length(coalesce(note, '')) >= 3)
);
create unique index if not exists loyalty_one_earn_per_booking on public.loyalty_ledger (booking_id) where reason = 'booking_completed';
create index if not exists loyalty_user on public.loyalty_ledger (user_id, created_at desc);
alter table public.loyalty_ledger enable row level security;
revoke all on public.loyalty_ledger from anon, authenticated;
grant select on public.loyalty_ledger to authenticated;
drop policy if exists "own points read" on public.loyalty_ledger;
create policy "own points read" on public.loyalty_ledger for select to authenticated using (user_id = auth.uid());
drop policy if exists "team reads points" on public.loyalty_ledger;
create policy "team reads points" on public.loyalty_ledger for select to authenticated using (public.is_admin());

-- ---------- the only earn rule ----------
create or replace function public.loyalty_points_for(p_total_egp int) returns int language sql immutable as $$
  select greatest(coalesce(p_total_egp, 0), 0) / 10 $$;

create or replace function public.loyalty_earn_on_complete() returns trigger language plpgsql security definer set search_path = public as $$
declare v_pts int; v_demo boolean; v_id bigint;
begin
  if new.status <> 'completed' or old.status = 'completed' or new.user_id is null or new.provider_id is null then return new; end if;
  select p.is_demo into v_demo from public.providers p where p.id = new.provider_id;
  if coalesce(v_demo, true) then return new; end if;
  v_pts := public.loyalty_points_for(new.total_egp);
  if v_pts <= 0 then return new; end if;
  insert into public.loyalty_ledger (user_id, booking_id, points, reason, created_by)
    values (new.user_id, new.id, v_pts, 'booking_completed', 'system')
    on conflict (booking_id) where reason = 'booking_completed' do nothing
    returning id into v_id;
  if v_id is not null then
    perform public.audit('system', 'loyalty.earn', 'bookings', new.id::text,
      jsonb_build_object('user_id', new.user_id, 'points', v_pts, 'total_egp', new.total_egp, 'ledger_id', v_id));
  end if;
  return new;
end $$;
revoke all on function public.loyalty_earn_on_complete() from public, anon, authenticated;
drop trigger if exists bookings_loyalty_earn on public.bookings;
create trigger bookings_loyalty_earn after update of status on public.bookings
  for each row execute function public.loyalty_earn_on_complete();

-- ---------- visitor: own balance ----------
create or replace function public.my_loyalty() returns table (balance int, earned int, rows_count int)
language sql stable security definer set search_path = public as $$
  select coalesce(sum(points), 0)::int, coalesce(sum(points) filter (where reason = 'booking_completed'), 0)::int, count(*)::int
  from public.loyalty_ledger where user_id = auth.uid() and auth.uid() is not null $$;
revoke all on function public.my_loyalty() from public, anon;
grant execute on function public.my_loyalty() to authenticated;

-- ---------- team: correction rows only ----------
-- Returns 'ok' or not_team | not_found | bad_points | note_required | below_zero
create or replace function public.admin_adjust_loyalty(p_user uuid, p_points int, p_note text) returns text
language plpgsql security definer set search_path = public as $$
declare v_bal int; v_id bigint;
begin
  if not public.is_admin() then return 'not_team'; end if;
  if not exists (select 1 from auth.users where id = p_user) then return 'not_found'; end if;
  if p_points is null or p_points = 0 or abs(p_points) > 100000 then return 'bad_points'; end if;
  if char_length(btrim(coalesce(p_note, ''))) < 3 then return 'note_required'; end if;
  perform pg_advisory_xact_lock(hashtext('loyalty:' || p_user::text));
  select coalesce(sum(points), 0) into v_bal from public.loyalty_ledger where user_id = p_user;
  if v_bal + p_points < 0 then return 'below_zero'; end if;
  insert into public.loyalty_ledger (user_id, points, reason, note, created_by)
    values (p_user, p_points, 'team_adjust', left(btrim(p_note), 300), coalesce(auth.jwt() ->> 'email', auth.uid()::text))
    returning id into v_id;
  perform public.audit('team', 'loyalty.adjust', 'loyalty_ledger', v_id::text,
    jsonb_build_object('user_id', p_user, 'points', p_points, 'note', left(btrim(p_note), 300), 'balance_before', v_bal));
  return 'ok';
end $$;
revoke all on function public.admin_adjust_loyalty(uuid, int, text) from public, anon;
grant execute on function public.admin_adjust_loyalty(uuid, int, text) to authenticated;

insert into public.schema_migrations (version) values ('20261214_10_loyalty_ledger') on conflict do nothing;
