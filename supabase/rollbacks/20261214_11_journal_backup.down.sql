-- Rollback for 20261214_11_journal_backup.
-- WARNING: deletes every cloud copy of visitors' journals. The notes stay on each visitor's phone (the app's own copy is
-- the main one); take supabase/backups/snapshot.sql first if the cloud copies must be kept.
drop trigger if exists journal_entries_touch on public.journal_entries;
drop function if exists public.journal_touch();
drop table if exists public.journal_entries;
drop function if exists public.is_full_account();
delete from public.schema_migrations where version = '20261214_11_journal_backup';
