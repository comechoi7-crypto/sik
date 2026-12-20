-- MindLog 베타 · 저녁 알림 (SQL Editor에 붙여 넣고 Run, 한 번만)
-- 먼저 push-evening 함수를 올리고(README 10번), Database → Extensions에서 pg_cron, pg_net을 켭니다.

-- ① 알림을 켠 기기 목록. 본인 기기만 넣고 뺄 수 있음. last_day: 그 기기에 마지막으로 알림을 처리한 날(하루 한 번만 보내려고)
create table if not exists public.push_subs (
  endpoint   text primary key,
  user_id    uuid not null references auth.users(id) on delete cascade,
  sub        jsonb not null,
  last_day   date,
  created_at timestamptz not null default now()
);
alter table public.push_subs enable row level security;
drop policy if exists p_own on public.push_subs;
create policy p_own on public.push_subs for all using (user_id = auth.uid()) with check (user_id = auth.uid());

-- ② 매일 밤 9시(한국 시각 = UTC 12시)에 push-evening 함수를 부름
create extension if not exists pg_cron;
create extension if not exists pg_net;
select cron.unschedule('mindlog-evening') where exists (select 1 from cron.job where jobname = 'mindlog-evening');
select cron.schedule('mindlog-evening', '0 12 * * *', $$
  select net.http_post(
    url     := 'https://ttaqyfhzghbyykbwpsvu.supabase.co/functions/v1/push-evening',
    headers := '{"Content-Type":"application/json"}'::jsonb,
    body    := '{}'::jsonb)
$$);
