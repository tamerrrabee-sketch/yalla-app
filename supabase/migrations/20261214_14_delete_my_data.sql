-- Yalla Phase 7 step 2a: "Delete my data in the database" for visitors (LEGAL_REVIEW L7, D-023).
-- my_data_summary(): what the signed-in caller has in the database (counts only) and what would stop deletion now.
-- delete_my_data('DELETE'): removes the caller's OWN rows and anonymises what other people still need:
--   deleted     : profile (trip preferences), journal backup, community tips (any state), reviews (provider rating is
--                 recomputed by the existing trigger), treatment requests (care_requests), SOS events, loyalty points
--   anonymised  : bookings — kept for the provider's and the team's records (service, time, price, status, commission),
--                 but visitor_name, meeting_point, local_id and client_ref are cleared;
--                 closed problem reports — case number, type and status kept for provider safety history, details cleared
--   refused     : not signed in; confirmation word missing; team account; provider account, provider application or
--                 provider documents (the team removes provider data — uploaded files live in Storage); a booking still
--                 confirmed/accepted/started (cancel or finish it first); an open problem report; an SOS from the last
--                 24 hours that the team has not closed
--   NOT touched : the sign-in account itself (auth.users, incl. the email of an email account) — deleting it would
--                 cascade-delete the provider's booking records; the team closes accounts on request (OWNER_TODO).
--                 audit_log keeps its security entries (they hold ids and counts, never the deleted text).
-- One audit_log row per deletion with the counts. Nothing can be undone: the rollback only removes the functions.
-- Apply AFTER 20261214_01..13. Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_14_delete_my_data.down.sql

create or replace function public.my_data_blockers(p_uid uuid) returns text[]
language sql stable security definer set search_path = public as $$
  select array_remove(array[
    case when public.is_admin() then 'team_account' end,
    case when public.my_provider_id() is not null
           or exists (select 1 from public.provider_applications a where a.user_id = p_uid)
           or exists (select 1 from public.provider_documents d where d.user_id = p_uid) then 'provider_data' end,
    case when exists (select 1 from public.bookings b where b.user_id = p_uid and b.status in ('confirmed', 'accepted', 'started'))
         then 'open_booking' end,
    case when exists (select 1 from public.reports r where r.user_id = p_uid and r.status in ('open', 'in_progress'))
         then 'open_report' end,
    case when exists (select 1 from public.sos_events s where s.user_id = p_uid and s.status <> 'closed'
                      and s.created_at > now() - interval '24 hours') then 'open_sos' end
  ], null) $$;
revoke all on function public.my_data_blockers(uuid) from public, anon, authenticated;

create or replace function public.my_data_summary() returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare me uuid := auth.uid();
begin
  if me is null then return jsonb_build_object('result', 'not_signed_in'); end if;
  return jsonb_build_object(
    'result', 'ok',
    'profile', (select count(*) from public.profiles where id = me),
    'journal', (select count(*) from public.journal_entries where user_id = me),
    'tips', (select count(*) from public.community_tips where user_id = me),
    'reviews', (select count(*) from public.reviews where user_id = me),
    'care_requests', (select count(*) from public.care_requests where user_id = me),
    'sos', (select count(*) from public.sos_events where user_id = me),
    'points_rows', (select count(*) from public.loyalty_ledger where user_id = me),
    'bookings', (select count(*) from public.bookings where user_id = me),
    'reports', (select count(*) from public.reports where user_id = me),
    'blockers', to_jsonb(public.my_data_blockers(me)));
end $$;
revoke all on function public.my_data_summary() from public, anon;
grant execute on function public.my_data_summary() to authenticated;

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
  delete from public.care_requests where user_id = me;      get diagnostics c = row_count; n := n || jsonb_build_object('care_requests', c);
  delete from public.sos_events where user_id = me;         get diagnostics c = row_count; n := n || jsonb_build_object('sos', c);
  delete from public.loyalty_ledger where user_id = me;     get diagnostics c = row_count; n := n || jsonb_build_object('points_rows', c);
  update public.bookings set visitor_name = null, meeting_point = null, local_id = null, client_ref = null
    where user_id = me;                                     get diagnostics c = row_count; n := n || jsonb_build_object('bookings_anonymised', c);
  update public.reports set details = null
    where user_id = me;                                     get diagnostics c = row_count; n := n || jsonb_build_object('reports_anonymised', c);

  perform public.audit('visitor', 'account.delete_data', 'auth.users', me::text, n);
  return jsonb_build_object('result', 'ok') || n;
end $$;
revoke all on function public.delete_my_data(text) from public, anon;
grant execute on function public.delete_my_data(text) to authenticated;

insert into public.schema_migrations (version) values ('20261214_14_delete_my_data') on conflict do nothing;
