-- Yalla Phase 11: an owner for each support case, so nothing waits without someone responsible. D-038.
-- Cases are complaints (reports), care requests and team-chat threads. The dashboard shows who owns each one and a
-- "reply by" time (worked out in the dashboard from when the case arrived; targets in docs/DECISIONS.md D-038).
-- The owner is a short team name (e.g. "Mona"), never shown to visitors. Only admins read or set owners, through
-- team_assign_case(); every change is audited. Existing tables are not altered.
-- Apply AFTER 20261217_04. Safe to run more than once. Rollback: supabase/rollbacks/20261217_05_case_owners.down.sql

create table if not exists public.case_owners (
  kind text not null check (kind in ('report', 'care', 'chat')),
  ref text not null check (char_length(ref) between 1 and 64),
  owner text not null check (char_length(owner) between 1 and 40),
  set_at timestamptz not null default now(),
  set_by uuid references auth.users (id) on delete set null,
  primary key (kind, ref)
);
alter table public.case_owners enable row level security;
alter table public.case_owners force row level security;
revoke all on public.case_owners from anon, authenticated;
grant select on public.case_owners to authenticated;
drop policy if exists "team reads case owners" on public.case_owners;
create policy "team reads case owners" on public.case_owners for select to authenticated using (public.is_admin());

-- Set or clear (empty owner) the owner of a case. The case must exist.
create or replace function public.team_assign_case(p_kind text, p_ref text, p_owner text) returns text
language plpgsql security definer set search_path = public as $$
declare o text := btrim(coalesce(p_owner, '')); ok boolean;
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  if coalesce(p_kind, '') not in ('report', 'care', 'chat') then return 'bad_kind'; end if;
  if p_ref is null or p_ref !~ '^[0-9a-fA-F-]{1,64}$' then return 'bad_ref'; end if;
  if char_length(o) > 40 then return 'bad_owner'; end if;
  ok := case p_kind
    when 'report' then exists (select 1 from public.reports where id::text = p_ref)
    when 'care' then exists (select 1 from public.care_requests where id::text = p_ref)
    else exists (select 1 from public.support_messages where thread_user::text = p_ref) end;
  if not ok then return 'not_found'; end if;
  if o = '' then
    delete from public.case_owners where kind = p_kind and ref = p_ref;
  else
    insert into public.case_owners (kind, ref, owner, set_by) values (p_kind, p_ref, o, auth.uid())
    on conflict (kind, ref) do update set owner = excluded.owner, set_at = now(), set_by = excluded.set_by;
  end if;
  perform public.audit('team', 'case.assign', 'case_owners', p_kind || ':' || p_ref, jsonb_build_object('owner', nullif(o, '')));
  return 'ok';
end $$;
revoke all on function public.team_assign_case(text, text, text) from public, anon;
grant execute on function public.team_assign_case(text, text, text) to authenticated;

insert into public.schema_migrations (version) values ('20261217_05_case_owners') on conflict do nothing;
