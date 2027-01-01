-- Jan 2027: team access needs two-factor sign-in (Supabase MFA, authenticator-app codes).
-- is_admin(), which every team rule and team function uses, is now true only for a team account whose session has
-- passed the second factor (JWT claim aal = 'aal2'). is_admin_account() answers whether the signed-in account is on
-- the team list at all, whatever the sign-in level, so the dashboard knows to show the set-up or code screen.
-- Apply only after the dashboard with the two-factor screens is live (it falls back to is_admin before this runs).
-- Rollback: supabase/rollbacks/20270101_01_admin_mfa.down.sql (restores the previous is_admin, drops is_admin_account).
begin;
create or replace function public.is_admin_account() returns boolean language sql stable security definer set search_path = public as $$
  select exists (
    select 1 from public.admins a join auth.users u on lower(u.email) = lower(a.email)
    where u.id = auth.uid() and u.email_confirmed_at is not null and coalesce(u.is_anonymous, false) = false)
$$;
revoke all on function public.is_admin_account() from public, anon;
grant execute on function public.is_admin_account() to authenticated;

create or replace function public.is_admin() returns boolean language sql stable security definer set search_path = public as $$
  select coalesce(auth.jwt() ->> 'aal', 'aal1') = 'aal2' and public.is_admin_account()
$$;
grant execute on function public.is_admin() to authenticated;
insert into public.schema_migrations (version) values ('20270101_01_admin_mfa') on conflict do nothing;
commit;
notify pgrst, 'reload schema';
