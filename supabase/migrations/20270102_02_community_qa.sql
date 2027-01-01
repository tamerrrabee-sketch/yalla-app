-- Jan 2027: Yalla community, step 2 — questions and answers on each place, checked before they appear, plus badges.
-- Badges: 'yalla_team' (the owner's team) and 'licensed_guide' (only after the guide checks in the team dashboard).
-- Only the team grants or removes badges. A post by a badged account is published at once; every other post starts
-- 'pending' and is shown only to its author and the team until the team approves it. Public lists never return user
-- ids or emails: a post shows its text, language, date and, for badged authors only, the badge label.
-- Same limits as community tips: 10..800 characters, no links, 5 new posts per 24 h, 10 pending at once.
-- Apply after 20270102_01. Safe to run more than once.
-- Rollback: supabase/rollbacks/20270102_02_community_qa.down.sql
begin;

create table if not exists public.user_badges (
  user_id uuid primary key references auth.users (id) on delete cascade,
  badge text not null check (badge in ('yalla_team', 'licensed_guide')),
  label text not null check (char_length(btrim(label)) between 2 and 60),
  granted_by text,
  granted_at timestamptz not null default now()
);
alter table public.user_badges enable row level security;
alter table public.user_badges force row level security;
revoke all on public.user_badges from public, anon, authenticated;

create table if not exists public.qa_posts (
  id bigint generated always as identity primary key,
  parent_id bigint references public.qa_posts (id) on delete cascade,
  user_id uuid not null references auth.users (id) on delete cascade,
  place_id text not null check (place_id ~ '^[a-z0-9_-]{1,60}$'),
  lang text not null check (lang in ('en', 'ar', 'fr', 'de', 'ru', 'zh')),
  body text not null check (char_length(body) between 10 and 800),
  status text not null default 'pending' check (status in ('pending', 'approved', 'rejected', 'hidden')),
  review_note text check (review_note is null or char_length(review_note) <= 300),
  reviewed_by text,
  reviewed_at timestamptz,
  created_at timestamptz not null default now(),
  check (status not in ('rejected', 'hidden') or char_length(coalesce(review_note, '')) >= 3)
);
create index if not exists qa_posts_public on public.qa_posts (place_id, status, created_at desc);
create index if not exists qa_posts_author on public.qa_posts (user_id, created_at desc);
alter table public.qa_posts enable row level security;
alter table public.qa_posts force row level security;
revoke all on public.qa_posts from public, anon, authenticated;

-- ---------- public: approved posts for one place, author shown only as a badge label ----------
create or replace function public.list_qa(p_place text)
returns table (id bigint, parent_id bigint, lang text, body text, created_at timestamptz, badge text, badge_label text)
language sql stable security definer set search_path = public as $$
  select q.id, q.parent_id, q.lang, q.body, q.created_at, b.badge, b.label
  from public.qa_posts q left join public.user_badges b on b.user_id = q.user_id
  where q.place_id = p_place and q.status = 'approved'
    and (q.parent_id is null or exists (select 1 from public.qa_posts p where p.id = q.parent_id and p.status = 'approved'))
  order by coalesce(q.parent_id, q.id) desc, q.parent_id nulls first, q.created_at
  limit 200 $$;
revoke all on function public.list_qa(text) from public;
grant execute on function public.list_qa(text) to anon, authenticated;

-- ---------- author: my posts (with status and the team's note) ----------
create or replace function public.my_qa(p_place text default null)
returns table (id bigint, parent_id bigint, place_id text, body text, status text, review_note text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select q.id, q.parent_id, q.place_id, q.body, q.status, q.review_note, q.created_at from public.qa_posts q
  where q.user_id = auth.uid() and (p_place is null or q.place_id = p_place) order by q.created_at desc limit 50 $$;
revoke all on function public.my_qa(text) from public, anon;
grant execute on function public.my_qa(text) to authenticated;

-- ---------- author: ask or answer ----------
create or replace function public.submit_qa(p_place text, p_body text, p_lang text, p_parent bigint default null) returns text
language plpgsql security definer set search_path = public as $$
declare v_body text := btrim(coalesce(p_body, '')); v_id bigint; v_badge text; v_status text := 'pending';
begin
  if auth.uid() is null or not public.is_full_account() then return 'sign_in_required'; end if;
  if coalesce(p_place, '') !~ '^[a-z0-9_-]{1,60}$' then return 'bad_place'; end if;
  if char_length(v_body) < 10 then return 'too_short'; end if;
  if char_length(v_body) > 800 then return 'too_long'; end if;
  if coalesce(p_lang, '') not in ('en', 'ar', 'fr', 'de', 'ru', 'zh') then return 'bad_lang'; end if;
  if v_body ~* '(https?://|www\.|[a-z0-9-]+\.(com|net|org|io|me|ly|eg)(/|\s|$))' then return 'no_links'; end if;
  if p_parent is not null and not exists (select 1 from public.qa_posts where id = p_parent and parent_id is null
      and status = 'approved' and place_id = p_place) then return 'bad_parent'; end if;
  perform pg_advisory_xact_lock(hashtext('qa:' || auth.uid()::text));
  if (select count(*) from public.qa_posts where user_id = auth.uid() and created_at > now() - interval '24 hours') >= 5
    then return 'rate_limited'; end if;
  if (select count(*) from public.qa_posts where user_id = auth.uid() and status = 'pending') >= 10
    then return 'too_many_pending'; end if;
  select badge into v_badge from public.user_badges where user_id = auth.uid();
  if v_badge is not null then v_status := 'approved'; end if;
  insert into public.qa_posts (parent_id, user_id, place_id, lang, body, status, reviewed_by, reviewed_at)
    values (p_parent, auth.uid(), p_place, p_lang, v_body, v_status,
            case when v_badge is not null then 'auto:' || v_badge end, case when v_badge is not null then now() end)
    returning id into v_id;
  perform public.audit('visitor', 'qa.submit', 'qa_posts', v_id::text,
    jsonb_build_object('place', p_place, 'answer', p_parent is not null, 'status', v_status));
  return case when v_status = 'approved' then 'published:' else 'ok:' end || v_id;
end $$;
revoke all on function public.submit_qa(text, text, text, bigint) from public, anon;
grant execute on function public.submit_qa(text, text, text, bigint) to authenticated;

create or replace function public.delete_my_qa(p_id bigint) returns text
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then return 'sign_in_required'; end if;
  delete from public.qa_posts where id = p_id and user_id = auth.uid();
  if not found then return 'not_found'; end if;
  perform public.audit('visitor', 'qa.delete', 'qa_posts', p_id::text, null);
  return 'ok';
end $$;
revoke all on function public.delete_my_qa(bigint) from public, anon;
grant execute on function public.delete_my_qa(bigint) to authenticated;

-- ---------- team: review queue and decisions ----------
create or replace function public.team_list_qa(p_status text default 'pending')
returns table (id bigint, parent_id bigint, place_id text, lang text, body text, status text, review_note text,
               created_at timestamptz, author_email text, parent_body text)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_admin() then return; end if;
  return query
    select q.id, q.parent_id, q.place_id, q.lang, q.body, q.status, q.review_note, q.created_at, u.email::text,
           (select p.body from public.qa_posts p where p.id = q.parent_id)
    from public.qa_posts q join auth.users u on u.id = q.user_id
    where q.status = coalesce(p_status, 'pending') order by q.created_at limit 200;
end $$;
revoke all on function public.team_list_qa(text) from public, anon;
grant execute on function public.team_list_qa(text) to authenticated;

create or replace function public.team_review_qa(p_id bigint, p_decision text, p_note text default null) returns text
language plpgsql security definer set search_path = public as $$
declare v_note text := nullif(btrim(coalesce(p_note, '')), ''); v_new text;
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  v_new := case p_decision when 'approve' then 'approved' when 'reject' then 'rejected' when 'hide' then 'hidden' end;
  if v_new is null then return 'bad_decision'; end if;
  if v_new in ('rejected', 'hidden') and char_length(coalesce(v_note, '')) < 3 then return 'note_required'; end if;
  update public.qa_posts set status = v_new, review_note = case when v_new = 'approved' then null else v_note end,
    reviewed_by = coalesce(auth.jwt() ->> 'email', 'team'), reviewed_at = now()
  where id = p_id and (status = 'pending' or (status = 'approved' and v_new = 'hidden'));
  if not found then return 'not_found'; end if;
  perform public.audit('team', 'qa.' || p_decision, 'qa_posts', p_id::text, null);
  return 'ok';
end $$;
revoke all on function public.team_review_qa(bigint, text, text) from public, anon;
grant execute on function public.team_review_qa(bigint, text, text) to authenticated;

-- ---------- team: badges ----------
create or replace function public.team_list_badges()
returns table (email text, badge text, label text, granted_by text, granted_at timestamptz)
language plpgsql stable security definer set search_path = public as $$
begin
  if not public.is_admin() then return; end if;
  return query select u.email::text, b.badge, b.label, b.granted_by, b.granted_at
    from public.user_badges b join auth.users u on u.id = b.user_id order by b.granted_at;
end $$;
revoke all on function public.team_list_badges() from public, anon;
grant execute on function public.team_list_badges() to authenticated;

create or replace function public.team_set_badge(p_email text, p_badge text, p_label text) returns text
language plpgsql security definer set search_path = public as $$
declare v_uid uuid; v_label text := btrim(coalesce(p_label, ''));
begin
  if not public.is_admin() then return 'not_allowed'; end if;
  select id into v_uid from auth.users where lower(email) = lower(btrim(coalesce(p_email, ''))) and email_confirmed_at is not null
    and coalesce(is_anonymous, false) = false;
  if v_uid is null then return 'no_account'; end if;
  if p_badge is null then
    delete from public.user_badges where user_id = v_uid;
    perform public.audit('team', 'badge.remove', 'user_badges', v_uid::text, null);
    return 'ok';
  end if;
  if p_badge not in ('yalla_team', 'licensed_guide') then return 'bad_badge'; end if;
  if char_length(v_label) not between 2 and 60 then return 'bad_label'; end if;
  insert into public.user_badges (user_id, badge, label, granted_by) values (v_uid, p_badge, v_label, coalesce(auth.jwt() ->> 'email', 'team'))
    on conflict (user_id) do update set badge = excluded.badge, label = excluded.label, granted_by = excluded.granted_by, granted_at = now();
  perform public.audit('team', 'badge.set', 'user_badges', v_uid::text, jsonb_build_object('badge', p_badge));
  return 'ok';
end $$;
revoke all on function public.team_set_badge(text, text, text) from public, anon;
grant execute on function public.team_set_badge(text, text, text) to authenticated;

insert into public.schema_migrations (version) values ('20270102_02_community_qa') on conflict do nothing;
commit;
notify pgrst, 'reload schema';
