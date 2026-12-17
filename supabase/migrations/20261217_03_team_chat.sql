-- Yalla Phase 10: chat with the Yalla team inside the app (instead of a WhatsApp Business line). D-036.
-- One thread per account (guests included, so a visitor can ask before signing up). Visitors write only through
-- send_team_message(); the team replies only through team_reply() (admins). Each new visitor message sends a short
-- ntfy alert to the team topic in app_settings WITHOUT the message text or any personal data.
-- No 24-hour promise: the app says the team answers when available and points to 122/123 for emergencies.
-- Limits: 1..1000 characters, 20 visitor messages per hour, no links from visitors (spam/phishing).
-- Every message and reply is written to audit_log (ids and topic only, never the text).
-- Also extends delete_my_data() (migration 14) to remove ratings (20261217_02) and team messages.
-- Apply AFTER 20261217_02. Safe to run more than once. Rollback: supabase/rollbacks/20261217_03_team_chat.down.sql

create table if not exists public.support_messages (
  id bigint generated always as identity primary key,
  thread_user uuid not null references auth.users (id) on delete cascade,
  sender text not null check (sender in ('visitor', 'team')),
  topic text not null default 'general' check (topic in ('general', 'trip', 'booking', 'medical', 'safety')),
  body text not null check (char_length(body) between 1 and 1000),
  team_member text,
  read_at timestamptz,
  created_at timestamptz not null default now()
);
create index if not exists support_messages_thread on public.support_messages (thread_user, created_at);
create index if not exists support_messages_unread on public.support_messages (sender, read_at) where read_at is null;
alter table public.support_messages enable row level security;
alter table public.support_messages force row level security;
revoke all on public.support_messages from anon, authenticated;
grant select on public.support_messages to authenticated;
drop policy if exists "own thread read" on public.support_messages;
create policy "own thread read" on public.support_messages for select to authenticated using (thread_user = auth.uid());
drop policy if exists "team reads threads" on public.support_messages;
create policy "team reads threads" on public.support_messages for select to authenticated using (public.is_admin());

create or replace function public.send_team_message(p_body text, p_topic text default 'general') returns text
language plpgsql security definer set search_path = public, extensions as $$
declare v text := btrim(coalesce(p_body, '')); v_id bigint; topic text;
begin
  if auth.uid() is null then return 'sign_in_required'; end if;
  if char_length(v) < 1 then return 'empty'; end if;
  if char_length(v) > 1000 then return 'too_long'; end if;
  if coalesce(p_topic, '') not in ('general', 'trip', 'booking', 'medical', 'safety') then return 'bad_topic'; end if;
  if v ~* '(https?://|www\.)' then return 'no_links'; end if;
  perform pg_advisory_xact_lock(hashtext('chat:' || auth.uid()::text));
  if (select count(*) from public.support_messages where thread_user = auth.uid() and sender = 'visitor'
      and created_at > now() - interval '1 hour') >= 20 then return 'rate_limited'; end if;
  insert into public.support_messages (thread_user, sender, topic, body) values (auth.uid(), 'visitor', p_topic, v) returning id into v_id;
  -- mark team replies as read by the visitor
  update public.support_messages set read_at = now() where thread_user = auth.uid() and sender = 'team' and read_at is null;
  perform public.audit('visitor', 'chat.send', 'support_messages', v_id::text, jsonb_build_object('topic', p_topic));
  select value into topic from public.app_settings where key = 'ntfy_topic';
  if topic is not null and topic <> '' then
    begin
      perform net.http_post(url := 'https://ntfy.sh', body := jsonb_build_object('topic', topic,
        'title', 'Yalla · New team chat message (' || p_topic || ')',
        'message', 'A visitor wrote in the Yalla team chat. Open the dashboard to reply.',
        'priority', case when p_topic in ('medical', 'safety') then 4 else 3 end,
        'click', 'https://tamerrrabee-sketch.github.io/yalla-app/admin.html'), headers := '{"Content-Type":"application/json"}'::jsonb);
    exception when others then null;
    end;
  end if;
  return 'ok:' || v_id;
end $$;
revoke all on function public.send_team_message(text, text) from public, anon;
grant execute on function public.send_team_message(text, text) to authenticated;

create or replace function public.my_team_messages() returns table (id bigint, sender text, topic text, body text, created_at timestamptz, read_at timestamptz)
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then return; end if;
  update public.support_messages m set read_at = now() where m.thread_user = auth.uid() and m.sender = 'team' and m.read_at is null;
  return query select m.id, m.sender, m.topic, m.body, m.created_at, m.read_at from public.support_messages m
    where m.thread_user = auth.uid() order by m.created_at, m.id limit 200;
end $$;
revoke all on function public.my_team_messages() from public, anon;
grant execute on function public.my_team_messages() to authenticated;

-- Team: list threads (no email; a short reference only) and reply.
create or replace function public.team_threads() returns table (thread_ref text, thread_user uuid, last_topic text, last_body text, last_at timestamptz, unread int, guest boolean)
language plpgsql security definer set search_path = public, auth as $$
begin
  if not public.is_admin() then return; end if;
  return query
  select left(m.thread_user::text, 8), m.thread_user,
         (array_agg(m.topic order by m.created_at desc))[1], (array_agg(m.body order by m.created_at desc))[1], max(m.created_at),
         count(*) filter (where m.sender = 'visitor' and m.read_at is null)::int,
         coalesce((select u.is_anonymous from auth.users u where u.id = m.thread_user), true)
  from public.support_messages m group by m.thread_user order by max(m.created_at) desc limit 200;
end $$;
revoke all on function public.team_threads() from public, anon;
grant execute on function public.team_threads() to authenticated;

create or replace function public.team_thread(p_user uuid) returns table (id bigint, sender text, topic text, body text, team_member text, created_at timestamptz)
language plpgsql security definer set search_path = public as $$
begin
  if not public.is_admin() then return; end if;
  update public.support_messages m set read_at = now() where m.thread_user = p_user and m.sender = 'visitor' and m.read_at is null;
  return query select m.id, m.sender, m.topic, m.body, m.team_member, m.created_at from public.support_messages m
    where m.thread_user = p_user order by m.created_at, m.id limit 500;
end $$;
revoke all on function public.team_thread(uuid) from public, anon;
grant execute on function public.team_thread(uuid) to authenticated;

create or replace function public.team_reply(p_user uuid, p_body text) returns text
language plpgsql security definer set search_path = public as $$
declare v text := btrim(coalesce(p_body, '')); v_id bigint; v_topic text; v_me text := lower(coalesce(auth.jwt() ->> 'email', ''));
begin
  if not public.is_admin() then return 'forbidden'; end if;
  if char_length(v) < 1 then return 'empty'; end if;
  if char_length(v) > 1000 then return 'too_long'; end if;
  select topic into v_topic from public.support_messages where thread_user = p_user order by created_at desc limit 1;
  if v_topic is null then return 'no_thread'; end if;
  insert into public.support_messages (thread_user, sender, topic, body, team_member) values (p_user, 'team', v_topic, v, split_part(v_me, '@', 1)) returning id into v_id;
  perform public.audit('team', 'chat.reply', 'support_messages', v_id::text, jsonb_build_object('topic', v_topic));
  return 'ok:' || v_id;
end $$;
revoke all on function public.team_reply(uuid, text) from public, anon;
grant execute on function public.team_reply(uuid, text) to authenticated;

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

insert into public.schema_migrations (version) values ('20261217_03_team_chat') on conflict do nothing;
