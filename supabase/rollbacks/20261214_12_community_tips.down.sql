-- Rollback for 20261214_12_community_tips.
-- WARNING: deletes every community tip (pending, approved, rejected, hidden). Take supabase/backups/snapshot.sql first
-- if they must be kept. audit_log rows (tip ids and statuses, never the text) are kept.
drop function if exists public.review_tip(bigint, text, text);
drop function if exists public.delete_my_tip(bigint);
drop function if exists public.submit_tip(text, text, text);
drop function if exists public.list_tips(text, text, int);
drop table if exists public.community_tips;
delete from public.schema_migrations where version = '20261214_12_community_tips';
