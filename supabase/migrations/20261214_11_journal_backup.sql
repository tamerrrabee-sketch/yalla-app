-- Yalla Phase 6 step 2: travel journal cloud backup for signed-in visitors (own rows only, RLS). D-019.
-- The app keeps the journal on the phone (S.journal: one note per trip day, at most 2000 characters). This table lets a
-- visitor with a confirmed, non-guest account keep a copy in the cloud and restore it on another phone.
-- Privacy: journal text is personal. ONLY the owner can read, write or delete their rows. There is deliberately NO team
-- policy (the team dashboard cannot read journals) and the text is NOT copied into audit_log. Guest (anonymous) sessions
-- and unconfirmed accounts cannot use it: they would lose access to the copy anyway. Deleting the account deletes the rows.
-- Bounds: day 0..199 (one row per day per user, so at most 200 rows per user), text 1..2000 characters (an emptied day is
-- deleted, not stored). updated_at is always set by the server.
-- Apply AFTER 20261214_01..10. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_11_journal_backup.down.sql

create table if not exists public.journal_entries (
  user_id uuid not null default auth.uid() references auth.users (id) on delete cascade,
  day_index smallint not null check (day_index between 0 and 199),
  body text not null check (char_length(body) between 1 and 2000),
  updated_at timestamptz not null default now(),
  primary key (user_id, day_index)
);
alter table public.journal_entries enable row level security;
alter table public.journal_entries force row level security;

-- confirmed, non-guest account (read from auth.users, not from the client's token claims)
create or replace function public.is_full_account() returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from auth.users u
    where u.id = auth.uid() and u.email_confirmed_at is not null and coalesce(u.is_anonymous, false) = false) $$;
revoke all on function public.is_full_account() from public, anon;
grant execute on function public.is_full_account() to authenticated;

revoke all on public.journal_entries from anon, authenticated;
grant select, insert, update, delete on public.journal_entries to authenticated;   -- upsert from the app; RLS keeps the owner

drop policy if exists "own journal read" on public.journal_entries;
create policy "own journal read" on public.journal_entries for select to authenticated
  using (user_id = auth.uid() and public.is_full_account());
drop policy if exists "own journal add" on public.journal_entries;
create policy "own journal add" on public.journal_entries for insert to authenticated
  with check (user_id = auth.uid() and public.is_full_account());
drop policy if exists "own journal edit" on public.journal_entries;
create policy "own journal edit" on public.journal_entries for update to authenticated
  using (user_id = auth.uid() and public.is_full_account()) with check (user_id = auth.uid() and public.is_full_account());
drop policy if exists "own journal delete" on public.journal_entries;
create policy "own journal delete" on public.journal_entries for delete to authenticated
  using (user_id = auth.uid() and public.is_full_account());

-- server time only
create or replace function public.journal_touch() returns trigger language plpgsql set search_path = public as $$
begin new.updated_at := now(); return new; end $$;
revoke all on function public.journal_touch() from public, anon, authenticated;
drop trigger if exists journal_entries_touch on public.journal_entries;
create trigger journal_entries_touch before insert or update on public.journal_entries
  for each row execute function public.journal_touch();

insert into public.schema_migrations (version) values ('20261214_11_journal_backup') on conflict do nothing;
