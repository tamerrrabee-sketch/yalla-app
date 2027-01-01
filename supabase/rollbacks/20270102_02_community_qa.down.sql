-- Rollback of 20270102_02_community_qa.sql. Removes community questions/answers and badges (their rows too).
begin;
drop function if exists public.team_set_badge(text, text, text);
drop function if exists public.team_list_badges();
drop function if exists public.team_review_qa(bigint, text, text);
drop function if exists public.team_list_qa(text);
drop function if exists public.delete_my_qa(bigint);
drop function if exists public.submit_qa(text, text, text, bigint);
drop function if exists public.my_qa(text);
drop function if exists public.list_qa(text);
drop table if exists public.qa_posts;
drop table if exists public.user_badges;
delete from public.schema_migrations where version = '20270102_02_community_qa';
commit;
notify pgrst, 'reload schema';
