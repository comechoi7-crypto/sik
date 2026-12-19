-- MindLog 베타 · 서버 보관본 (SQL Editor에 붙여 넣고 Run, 한 번만)
-- 서버 일기(diaries)는 한 벌을 계속 덮어쓴다. 덮어쓰기 직전 기록을 diary_history에 따로 남겨
-- 기기끼리 엇갈려 기록이 사라져도 서버에서 되살릴 수 있게 한다.
-- 남기는 때: 한 사람당 1시간에 한 벌. 다만 새 기록이 직전보다 10% 넘게 작아지면(덮어쓰기 의심) 바로 남김.
-- 남기는 양: 한 사람당 최근 48벌(한 벌 30KB 안팎).

create table if not exists public.diary_history (
  id         bigserial primary key,
  user_id    uuid not null references auth.users(id) on delete cascade,
  data       jsonb not null,
  saved_at   timestamptz,                         -- 그 기록이 서버에 올라갔던 시각
  kb         int not null default 0,
  created_at timestamptz not null default now()   -- 보관한 시각
);
create index if not exists diary_history_user on public.diary_history(user_id, created_at desc);

alter table public.diary_history enable row level security;
drop policy if exists h_read on public.diary_history;
create policy h_read on public.diary_history for select using (user_id = auth.uid() or public.is_admin());

create or replace function public.keep_history() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if old.data is distinct from new.data and old.data <> '{}'::jsonb and (
       octet_length(new.data::text) < octet_length(old.data::text) * 0.9
    or not exists (select 1 from diary_history where user_id = old.user_id and created_at > now() - interval '1 hour')
  ) then
    insert into diary_history(user_id, data, saved_at, kb)
    values (old.user_id, old.data, old.updated_at, ceil(octet_length(old.data::text) / 1024.0));
    delete from diary_history where user_id = old.user_id and id not in
      (select id from diary_history where user_id = old.user_id order by created_at desc limit 48);
  end if;
  return new;
end $$;

drop trigger if exists keep_history on public.diaries;
create trigger keep_history before update on public.diaries
  for each row execute function public.keep_history();
