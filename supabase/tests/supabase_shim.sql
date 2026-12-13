-- Local stand-in for the parts of Supabase the Yalla SQL depends on.
-- Used ONLY by supabase/tests/run_local.sh against a throwaway local Postgres.
-- Never run this on a real Supabase project.
do $$ begin
  if not exists (select 1 from pg_roles where rolname = 'anon') then create role anon nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'authenticated') then create role authenticated nologin; end if;
  if not exists (select 1 from pg_roles where rolname = 'service_role') then create role service_role nologin bypassrls; end if;
end $$;
create schema if not exists auth;
create schema if not exists extensions;
create schema if not exists net;
create extension if not exists pgcrypto with schema extensions;
create extension if not exists pgcrypto;  -- Supabase also exposes gen_random_uuid() in public search path

create table if not exists auth.users (
  id uuid primary key,
  email text,
  email_confirmed_at timestamptz,
  is_anonymous boolean default false
);
-- auth.uid() / auth.jwt() read the claims that the test sets with set_config, as PostgREST does
create or replace function auth.jwt() returns jsonb language sql stable as $$
  select coalesce(nullif(current_setting('request.jwt.claims', true), ''), '{}')::jsonb $$;
create or replace function auth.uid() returns uuid language sql stable as $$
  select nullif(auth.jwt() ->> 'sub', '')::uuid $$;
create or replace function auth.role() returns text language sql stable as $$
  select coalesce(auth.jwt() ->> 'role', 'anon') $$;
grant usage on schema auth, extensions to anon, authenticated, service_role;
grant execute on all functions in schema auth to anon, authenticated;

-- pg_net stand-in: records calls instead of sending them
create table if not exists net.calls (id bigserial primary key, url text, body jsonb, at timestamptz default now());
create or replace function net.http_post(url text, body jsonb, headers jsonb default null) returns bigint language sql as $$
  insert into net.calls (url, body) values (url, body) returning id $$;
grant usage on schema net to anon, authenticated;
grant execute on function net.http_post(text, jsonb, jsonb) to anon, authenticated;
grant insert, select on net.calls to anon, authenticated;
grant usage, select on sequence net.calls_id_seq to anon, authenticated;

do $$ begin
  if not exists (select 1 from pg_publication where pubname = 'supabase_realtime') then create publication supabase_realtime; end if;
end $$;
