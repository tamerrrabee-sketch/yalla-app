-- Yalla Phase 6 step 4: community tips with moderation (pending -> team approves). D-020.
-- Visitors with a confirmed, non-guest account write short practical tips (optionally about one place). A new tip is
-- always 'pending' and visible only to its author and the team. Only the team can approve it; only approved tips are
-- shown to everyone, through list_tips(), which never returns who wrote it (no user id, no email). A rejection needs a
-- reason the author can read. The team can later hide an approved tip (reason required). Authors can delete their own
-- tips at any time. No direct writes through the API: everything goes through the functions below.
-- Limits: text 10..500 characters, no links (spam), at most 5 new tips per author per 24 h and 10 pending at once.
-- Every submit / approve / reject / hide / delete is written to audit_log (tip id and status only, never the text).
-- No ratings, no likes, no counts are invented: a tip is shown with its text, place, language and date only.
-- Apply AFTER 20261214_01..11 (uses is_full_account() from 11). Safe to run more than once.
-- Rollback: supabase/rollbacks/20261214_12_community_tips.down.sql

create table if not exists public.community_tips (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade,
  place_id text check (place_id is null or place_id ~ '^[a-z0-9_-]{1,60}$'),
  lang text not null check (lang in ('en', 'ar', 'fr', 'de', 'ru', 'zh')),
  body text not null check (char_length(body) between 10 and 500),
  status text not null default 'pending' check (status in ('pending', 'approved', 'rejected', 'hidden')),
  review_note text check (review_note is null or char_length(review_note) <= 300),
  reviewed_by text,
  reviewed_at timestamptz,
  created_at timestamptz not null default now(),
  check (status not in ('rejected', 'hidden') or char_length(coalesce(review_note, '')) >= 3)
);
create index if not exists community_tips_public on public.community_tips (status, place_id, created_at desc);
create index if not exists community_tips_author on public.community_tips (user_id, created_at desc);
alter table public.community_tips enable row level security;
alter table public.community_tips force row level security;

revoke all on public.community_tips from anon, authenticated;
grant select on public.community_tips to authenticated;          -- own rows + team, through the policies below
drop policy if exists "own tips read" on public.community_tips;
create policy "own tips read" on public.community_tips for select to authenticated using (user_id = auth.uid());
drop policy if exists "team reads tips" on public.community_tips;
create policy "team reads tips" on public.community_tips for select to authenticated using (public.is_admin());

-- ---------- public list: approved only, no author ----------
create or replace function public.list_tips(p_place text default null, p_lang text default null, p_limit int default 30)
returns table (id bigint, place_id text, lang text, body text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select t.id, t.place_id, t.lang, t.body, t.created_at
  from public.community_tips t
  where t.status = 'approved'
    and (p_place is null or t.place_id = p_place)
    and (p_lang is null or t.lang = p_lang)
  order by t.created_at desc
  limit least(greatest(coalesce(p_limit, 30), 1), 100) $$;
revoke all on function public.list_tips(text, text, int) from public;
grant execute on function public.list_tips(text, text, int) to anon, authenticated;

-- ---------- author: submit ----------
create or replace function public.submit_tip(p_body text, p_lang text, p_place text default null) returns text
language plpgsql security definer set search_path = public as $$
declare v_body text := btrim(coalesce(p_body, '')); v_place text := nullif(btrim(coalesce(p_place, '')), ''); v_id bigint;
begin
  if auth.uid() is null or not public.is_full_account() then return 'sign_in_required'; end if;
  if char_length(v_body) < 10 then return 'too_short'; end if;
  if char_length(v_body) > 500 then return 'too_long'; end if;
  if coalesce(p_lang, '') not in ('en', 'ar', 'fr', 'de', 'ru', 'zh') then return 'bad_lang'; end if;
  if v_place is not null and v_place !~ '^[a-z0-9_-]{1,60}$' then return 'bad_place'; end if;
  if v_body ~* '(https?://|www\.|[a-z0-9-]+\.(com|net|org|io|me|ly|eg)(/|\s|$))' then return 'no_links'; end if;
  perform pg_advisory_xact_lock(hashtext('tips:' || auth.uid()::text));
  if (select count(*) from public.community_tips where user_id = auth.uid() and created_at > now() - interval '24 hours') >= 5
    then return 'rate_limited'; end if;
  if (select count(*) from public.community_tips where user_id = auth.uid() and status = 'pending') >= 10
    then return 'too_many_pending'; end if;
  insert into public.community_tips (user_id, place_id, lang, body) values (auth.uid(), v_place, p_lang, v_body)
    returning id into v_id;
  perform public.audit('visitor', 'tip.submit', 'community_tips', v_id::text, jsonb_build_object('place', v_place, 'lang', p_lang));
  return 'ok:' || v_id;
end $$;
revoke all on function public.submit_tip(text, text, text) from public, anon;
grant execute on function public.submit_tip(text, text, text) to authenticated;

-- ---------- author: delete own ----------
create or replace function public.delete_my_tip(p_id bigint) returns text
language plpgsql security definer set search_path = public as $$
declare v_status text;
begin
  if auth.uid() is null then return 'sign_in_required'; end if;
  delete from public.community_tips where id = p_id and user_id = auth.uid() returning status into v_status;
  if v_status is null then return 'not_found'; end if;
  perform public.audit('visitor', 'tip.delete', 'community_tips', p_id::text, jsonb_build_object('status', v_status));
  return 'ok';
end $$;
revoke all on function public.delete_my_tip(bigint) from public, anon;
grant execute on function public.delete_my_tip(bigint) to authenticated;

-- ---------- team: approve / reject (pending only) / hide (approved only) ----------
create or replace function public.review_tip(p_id bigint, p_decision text, p_note text default null) returns text
language plpgsql security definer set search_path = public as $$
declare v_status text; v_note text := nullif(left(btrim(coalesce(p_note, '')), 300), '');
begin
  if not public.is_admin() then return 'not_team'; end if;
  if p_decision not in ('approve', 'reject', 'hide') then return 'bad_decision'; end if;
  select status into v_status from public.community_tips where id = p_id for update;
  if v_status is null then return 'not_found'; end if;
  if p_decision in ('approve', 'reject') and v_status <> 'pending' then return 'not_pending'; end if;
  if p_decision = 'hide' and v_status <> 'approved' then return 'not_approved'; end if;
  if p_decision in ('reject', 'hide') and char_length(coalesce(v_note, '')) < 3 then return 'note_required'; end if;
  update public.community_tips set
    status = case p_decision when 'approve' then 'approved' when 'reject' then 'rejected' else 'hidden' end,
    review_note = v_note, reviewed_by = coalesce(auth.jwt() ->> 'email', auth.uid()::text), reviewed_at = now()
  where id = p_id;
  perform public.audit('team', 'tip.' || p_decision, 'community_tips', p_id::text,
    jsonb_build_object('from', v_status, 'note', v_note));
  return 'ok';
end $$;
revoke all on function public.review_tip(bigint, text, text) from public, anon;
grant execute on function public.review_tip(bigint, text, text) to authenticated;

insert into public.schema_migrations (version) values ('20261214_12_community_tips') on conflict do nothing;
