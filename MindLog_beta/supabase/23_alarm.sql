-- MindLog 베타 · 알림 고르기: 저녁 알림 시각, 일정·작업 시간 수 알림, 소식 종류 고르기
-- 22_ask_rat.sql 다음에 SQL Editor에 붙여 넣고 Run. 그 뒤 push-evening 함수를 7_push-evening.ts 새 내용으로 다시 Deploy 한다(SQL을 먼저).
-- 여러 번 Run 해도 괜찮다. 6·11·17번을 다시 Run 했다면 이것도 다시 Run 한다.

-- ① 기기마다 고른 것. 이미 저녁 알림을 켠 기기는 밤 9시 그대로
alter table public.push_subs
  add column if not exists eve  int default 21 check (eve in (20, 21, 22)),       -- 저녁 알림 시각(비면 끔)
  add column if not exists ev   int check (ev in (0, 10, 30, 60)),                -- 분류 있는 일정: 몇 분 전(비면 끔)
  add column if not exists wk   int check (wk in (0, 10, 30, 60)),                -- 분류 없는 작업 시간: 몇 분 전(비면 끔)
  add column if not exists hide boolean not null default false,                   -- 제목 숨기기
  add column if not exists last_ev bigint;                                        -- 마지막으로 살핀 때(같은 때 두 번 보내지 않게)

-- ② 저녁 알림은 밤 8·9·10시에, 일정 알림은 10분·30분·1시간 전과 정각에 맞춰 부름(시각은 UTC로 적음)
select cron.unschedule(jobname) from cron.job where jobname in ('mindlog-evening', 'mindlog-alarm');
select cron.schedule('mindlog-evening', '0 11,12,13 * * *', $$
  select net.http_post(
    url     := 'https://ttaqyfhzghbyykbwpsvu.supabase.co/functions/v1/push-evening',
    headers := '{"Content-Type":"application/json"}'::jsonb,
    body    := '{}'::jsonb)
$$);
select cron.schedule('mindlog-alarm', '0,20,30,50 * * * *', $$
  select net.http_post(
    url     := 'https://ttaqyfhzghbyykbwpsvu.supabase.co/functions/v1/push-evening',
    headers := '{"Content-Type":"application/json"}'::jsonb,
    body    := '{"k":"ev"}'::jsonb)
$$);

-- ③ 소식 가운데 휴대폰으로 받지 않을 종류: say 한마디 · ans 답 · hoe 단회 · etc 연결·관리자 · mem 단원이 보낸 것
create table if not exists public.news_opt (
  user_id uuid primary key references auth.users(id) on delete cascade,
  off     text[] not null default '{}' check (off <@ array['say','ans','hoe','etc','mem'])
);
alter table public.news_opt enable row level security;
drop policy if exists p_own on public.news_opt;
create policy p_own on public.news_opt for all using (user_id = auth.uid()) with check (user_id = auth.uid());
grant select, insert, update on public.news_opt to authenticated;

-- 17_bell.sql의 news_add와 같고, 끈 종류는 종에만 남기고 휴대폰에는 보내지 않음
create or replace function public.news_add(p_user uuid, p_ico text, p_tag text, p_title text, p_body text, p_go text) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid; m jsonb := jsonb_build_object('ico', p_ico, 'tag', p_tag, 'title', p_title, 'body', p_body, 'go', p_go);
  k text := case when p_ico like 'say-%' then 'say' when p_ico in ('pen-dan', 'pen-mgr') then 'ans'
                 when p_ico in ('moon-dan', 'gong-dan') then 'hoe' when p_ico in ('pen-mem', 'moon-mem') then 'mem' else 'etc' end;
begin
  if p_user is null or p_user = auth.uid() then return; end if;
  begin
    delete from news_log where at < now() - interval '90 days';
    -- 같은 일(답 고침, 단회 뜻 바꿈 등)은 새것 하나만. 한마디·올라온 글·여쭌 글은 하나하나 남김
    if p_tag !~ '^(say-.*|share|ask|link|app|lead)$' then delete from news_log where user_id = p_user and tag = p_tag; end if;
    insert into news_log(user_id, by_id, tag, msg) values (p_user, auth.uid(), p_tag, m);
  exception when others then null;
  end;
  if exists (select 1 from news_opt where user_id = p_user and k = any(off)) then return; end if;
  if not exists (select 1 from news_subs where user_id = p_user) then return; end if;
  delete from news where at < now() - interval '1 day';
  insert into news(user_id, msg) values (p_user, m) returning id into v;
  perform net.http_post(
    url     := 'https://ttaqyfhzghbyykbwpsvu.supabase.co/functions/v1/push-news',
    headers := '{"Content-Type":"application/json"}'::jsonb,
    body    := jsonb_build_object('id', v));
exception when others then null;
end $$;
revoke all on function public.news_add(uuid,text,text,text,text,text) from public, anon, authenticated;
