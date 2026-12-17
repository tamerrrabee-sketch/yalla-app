drop function if exists public.place_rating_summary(text);
drop function if exists public.remove_my_rating(text);
drop function if exists public.rate_place(text, int);
drop table if exists public.rating_events;
drop table if exists public.place_ratings;
delete from public.schema_migrations where version = '20261217_02_place_ratings';
