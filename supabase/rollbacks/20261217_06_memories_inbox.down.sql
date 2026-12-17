-- restore delete_my_data() from 20261217_03, then drop memories and the inbox count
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
  delete from public.place_ratings where user_id = me;      get diagnostics c = row_count; n := n || jsonb_build_object('ratings', c);
  delete from public.rating_events where user_id = me;
  delete from public.support_messages where thread_user = me; get diagnostics c = row_count; n := n || jsonb_build_object('team_messages', c);
  update public.bookings set visitor_name = null, meeting_point = null, local_id = null, client_ref = null
    where user_id = me;                                     get diagnostics c = row_count; n := n || jsonb_build_object('bookings_anonymised', c);
  update public.reports set details = null
    where user_id = me;                                     get diagnostics c = row_count; n := n || jsonb_build_object('reports_anonymised', c);

  perform public.audit('visitor', 'account.delete_data', 'auth.users', me::text, n);
  return jsonb_build_object('result', 'ok') || n;
end $$;
revoke all on function public.delete_my_data(text) from public, anon;
grant execute on function public.delete_my_data(text) to authenticated;

drop function if exists public.my_unread_team();
drop function if exists public.my_memories();
drop function if exists public.save_my_memories(text[], text[]);
drop table if exists public.user_memories;
delete from public.schema_migrations where version = '20261217_06_memories_inbox';
