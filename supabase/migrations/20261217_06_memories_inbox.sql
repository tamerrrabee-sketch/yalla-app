-- Yalla Phase 11: back up trip memories to the account, and an unread count for the in-app inbox. D-039.
-- 1. user_memories keeps a visitor's passport stamps (places visited) and saved places, so they survive a new phone.
--    Only confirmed (non-guest) accounts can save; each list holds at most 200 place keys. Read and written only through
--    my_memories() / save_my_memories(); the row belongs to its owner (RLS). The journal already has its own backup (D-019).
-- 2. my_unread_team() counts team replies the visitor has not opened yet, WITHOUT marking them read, so the app's inbox
--    and phone notification can say "the Yalla team replied". Opening the chat still marks them read (my_team_messages).
-- 3. delete_my_data() (last defined in 20261217_03) now also removes memories and the team's case owners for the
--    visitor's chat and care requests (20261217_05).
-- Apply AFTER 20261217_05. Safe to run more than once. Rollback: supabase/rollbacks/20261217_06_memories_inbox.down.sql

create table if not exists public.user_memories (
  user_id uuid primary key references auth.users (id) on delete cascade,
  visited text[] not null default '{}' check (cardinality(visited) <= 200),
  favs text[] not null default '{}' check (cardinality(favs) <= 200),
  updated_at timestamptz not null default now()
);
alter table public.user_memories enable row level security;
alter table public.user_memories force row level security;
revoke all on public.user_memories from anon, authenticated;
grant select on public.user_memories to authenticated;
drop policy if exists "own memories read" on public.user_memories;
create policy "own memories read" on public.user_memories for select to authenticated using (user_id = auth.uid());

create or replace function public.save_my_memories(p_visited text[], p_favs text[]) returns text
language plpgsql security definer set search_path = public as $$
declare v text[] := coalesce(p_visited, '{}'); f text[] := coalesce(p_favs, '{}');
begin
  if auth.uid() is null then return 'sign_in_required'; end if;
  if not public.is_full_account() then return 'full_account_required'; end if;
  if cardinality(v) > 200 or cardinality(f) > 200 then return 'too_many'; end if;
  if exists (select 1 from unnest(v || f) x where x is null or x !~ '^[a-z0-9_-]{1,60}$') then return 'bad_key'; end if;
  select coalesce(array_agg(distinct x order by x), '{}') into v from unnest(v) x;
  select coalesce(array_agg(distinct x order by x), '{}') into f from unnest(f) x;
  if exists (select 1 from public.user_memories where user_id = auth.uid() and updated_at > now() - interval '5 seconds') then
    return 'rate_limited'; end if;
  insert into public.user_memories (user_id, visited, favs) values (auth.uid(), v, f)
  on conflict (user_id) do update set visited = excluded.visited, favs = excluded.favs, updated_at = now();
  return 'ok';
end $$;
revoke all on function public.save_my_memories(text[], text[]) from public, anon;
grant execute on function public.save_my_memories(text[], text[]) to authenticated;

create or replace function public.my_memories() returns table (visited text[], favs text[], updated_at timestamptz)
language sql stable security definer set search_path = public as $$
  select m.visited, m.favs, m.updated_at from public.user_memories m where m.user_id = auth.uid();
$$;
revoke all on function public.my_memories() from public, anon;
grant execute on function public.my_memories() to authenticated;

create or replace function public.my_unread_team() returns table (unread int, last_at timestamptz)
language sql stable security definer set search_path = public as $$
  select count(*)::int, max(m.created_at) from public.support_messages m
  where m.thread_user = auth.uid() and m.sender = 'team' and m.read_at is null;
$$;
revoke all on function public.my_unread_team() from public, anon;
grant execute on function public.my_unread_team() to authenticated;

create or replace function public.delete_my_data(p_confirm text) returns jsonb
language plpgsql security definer set search_path = public as $$
declare me uuid := auth.uid(); v_block text[]; n jsonb := '{}'::jsonb; c int;
begin
  if me is null then return jsonb_build_object('result', 'not_signed_in'); end if;
  if p_confirm is distinct from 'DELETE' then return jsonb_build_object('result', 'confirm_required'); end if;
  -- one deletion at a time per account; a booking made at the same moment waits for this lock
  perform pg_advisory_xact_lock(hashtext('delete_my_data:' || me::text));
  perform 1 from public.bookings where user_id = me for update;
  v_block := public.my_data_blockers(me);
  if cardinality(v_block) > 0 then
    return jsonb_build_object('result', 'refused', 'blockers', to_jsonb(v_block));
  end if;

  delete from public.profiles where id = me;                get diagnostics c = row_count; n := n || jsonb_build_object('profile', c);
  delete from public.journal_entries where user_id = me;    get diagnostics c = row_count; n := n || jsonb_build_object('journal', c);
  delete from public.community_tips where user_id = me;     get diagnostics c = row_count; n := n || jsonb_build_object('tips', c);
  delete from public.reviews where user_id = me;            get diagnostics c = row_count; n := n || jsonb_build_object('reviews', c);
  delete from public.sos_events where user_id = me;         get diagnostics c = row_count; n := n || jsonb_build_object('sos', c);
  delete from public.loyalty_ledger where user_id = me;     get diagnostics c = row_count; n := n || jsonb_build_object('points_rows', c);
  delete from public.place_ratings where user_id = me;      get diagnostics c = row_count; n := n || jsonb_build_object('ratings', c);
  delete from public.rating_events where user_id = me;
  delete from public.case_owners where (kind = 'chat' and ref = me::text)
    or (kind = 'care' and ref in (select id::text from public.care_requests where user_id = me));
  delete from public.support_messages where thread_user = me; get diagnostics c = row_count; n := n || jsonb_build_object('team_messages', c);
  delete from public.user_memories where user_id = me;      get diagnostics c = row_count; n := n || jsonb_build_object('memories', c);
  delete from public.care_requests where user_id = me;      get diagnostics c = row_count; n := n || jsonb_build_object('care_requests', c);
  update public.bookings set visitor_name = null, meeting_point = null, local_id = null, client_ref = null
    where user_id = me;                                     get diagnostics c = row_count; n := n || jsonb_build_object('bookings_anonymised', c);
  update public.reports set details = null
    where user_id = me;                                     get diagnostics c = row_count; n := n || jsonb_build_object('reports_anonymised', c);

  perform public.audit('visitor', 'account.delete_data', 'auth.users', me::text, n);
  return jsonb_build_object('result', 'ok') || n;
end $$;
revoke all on function public.delete_my_data(text) from public, anon;
grant execute on function public.delete_my_data(text) to authenticated;

insert into public.schema_migrations (version) values ('20261217_06_memories_inbox') on conflict do nothing;
