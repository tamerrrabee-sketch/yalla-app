-- In-database snapshot of every public table before a migration (free plan has no automatic backups).
-- Creates schema backup_20261214 with a copy of each table. The schema is not exposed by the API.
-- Restore one table: truncate public.X; insert into public.X select * from backup_20261214.X;  (columns must match)
-- Remove when no longer needed: drop schema backup_20261214 cascade;
create schema if not exists backup_20261214;
revoke all on schema backup_20261214 from public, anon, authenticated;
do $$ declare t text; begin
  for t in select tablename from pg_tables where schemaname = 'public' loop
    execute format('drop table if exists backup_20261214.%I', t);
    execute format('create table backup_20261214.%I as table public.%I', t, t);
  end loop;
end $$;
select table_name, (xpath('/row/c/text()', query_to_xml(format('select count(*) as c from backup_20261214.%I', table_name), false, true, '')))[1]::text::int as rows
from information_schema.tables where table_schema = 'backup_20261214' order by 1;
