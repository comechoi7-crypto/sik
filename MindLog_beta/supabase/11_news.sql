-- MindLog 베타 · 소식 알림: 한마디, 단회에서 나눌 글, 단회에서 정한 것, 매니저 연결·신청·지원 결과가 생기면 바로 휴대폰에 알림
-- 10_manager.sql 다음에, 먼저 push-news 함수(12_push-news.ts)를 올린 뒤 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다.
create extension if not exists pg_net;

-- 소식 알림을 켠 기기. 직접 읽고 쓸 수 없고 아래 함수로만 다룬다(저녁 알림의 push_subs와 따로)
create table if not exists public.news_subs (
  endpoint text primary key,
  user_id  uuid not null references auth.users(id) on delete cascade,
  sub      jsonb not null,
  at       timestamptz not null default now()
);
create index if not exists news_subs_user on public.news_subs(user_id);
-- 보낼 소식. push-news가 가져가면서 지운다(남는 것은 하루 뒤 지움)
create table if not exists public.news (
  id      uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users(id) on delete cascade,
  msg     jsonb not null,
  at      timestamptz not null default now()
);
alter table public.news_subs enable row level security;
alter table public.news enable row level security;

create or replace function public.news_on(p jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'login'; end if;
  -- 브라우저 회사의 알림 주소만 받음
  if coalesce(p->>'endpoint', '') !~ '^https://([a-z0-9-]+\.)*(googleapis\.com|push\.apple\.com|push\.services\.mozilla\.com|notify\.windows\.com)/' or octet_length(p::text) > 4000 then raise exception 'bad_sub'; end if;
  insert into news_subs(endpoint, user_id, sub) values (p->>'endpoint', auth.uid(), p)
  on conflict (endpoint) do update set user_id = excluded.user_id, sub = excluded.sub, at = now();
end $$;
create or replace function public.news_off(p_endpoint text) returns void
language sql security definer set search_path = public as $$ delete from news_subs where endpoint = p_endpoint and user_id = auth.uid() $$;
create or replace function public.news_mine(p_endpoint text) returns boolean
language sql stable security definer set search_path = public as $$ select exists (select 1 from news_subs where endpoint = p_endpoint and user_id = auth.uid()) $$;

-- 소식 하나를 넣고 push-news를 부름. 알림이 잘못돼도 한마디 남기기 같은 본래 일은 막지 않음
create or replace function public.news_add(p_user uuid, p_ico text, p_tag text, p_title text, p_body text, p_go text) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid;
begin
  if p_user is null or p_user = auth.uid() or not exists (select 1 from news_subs where user_id = p_user) then return; end if;
  delete from news where at < now() - interval '1 day';
  insert into news(user_id, msg) values (p_user, jsonb_build_object('ico', p_ico, 'tag', p_tag, 'title', p_title, 'body', p_body, 'go', p_go)) returning id into v;
  perform net.http_post(
    url     := 'https://ttaqyfhzghbyykbwpsvu.supabase.co/functions/v1/push-news',
    headers := '{"Content-Type":"application/json"}'::jsonb,
    body    := jsonb_build_object('id', v));
exception when others then null;
end $$;
create or replace function public.news_cut(p text) returns text
language sql immutable as $$ select '“' || case when length(t) > 60 then left(t, 60) || '…' else t end || '”' from (select btrim(regexp_replace(coalesce(p, ''), '\s+', ' ', 'g')) t) x $$;
create or replace function public.news_name(p uuid) returns text
language sql stable security definer set search_path = public as $$ select coalesce((select nullif(btrim(name), '') from members where user_id = p), '이름 없음') $$;

-- 한마디 → 쓴 분
create or replace function public.news_note() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  perform news_add(new.member, case new.kind when 'mgr' then 'say-mgr' else 'say-dan' end, 'say-' || new.leader,
    news_name(new.leader) || case new.kind when 'mgr' then ' 매니저님' else ' 단장님' end || '이 한마디를 남겼어요', news_cut(new.body), 'day:' || new.day);
  return new;
end $$;
-- 단회에 나눌 글: 단원이 올리면 단장에게, 단장이 권하거나 어디서 다룰지 정하면 단원에게
create or replace function public.news_share() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if tg_op = 'INSERT' then
    if new.rec then perform news_add(new.member, 'moon-dan', 'rec-' || new.id, '단회에서 나눠도 될까요?', news_cut(new.body), 'month');
    else perform news_add(new.leader, 'moon-mem', 'share', news_name(new.member) || ' 님이 단회에서 나눌 글을 올렸어요', news_cut(new.body), 'hoe'); end if;
  elsif new.pick is distinct from old.pick and new.pick in (1, 2, 3) then
    perform news_add(new.member, 'moon-dan', 'pick-' || new.id,
      case new.pick when 1 then '이번 단회에서 함께 나눠요' when 2 then '다음 단회에서 함께 나눠요' else '따로 이야기 나눠요' end,
      news_cut(coalesce(nullif(new.title, ''), new.body)), 'month');
  end if;
  return new;
end $$;
-- 단회에서 정한 것 → 단원 모두
create or replace function public.news_hoe() returns trigger
language plpgsql security definer set search_path = public as $$
declare m uuid; nx text;
begin
  if new.sent_at is null or new.sent_at is not distinct from old.sent_at then return new; end if;
  nx := extract(month from to_date(new.ym, 'YYYY-MM') + interval '1 month')::int || '월 공동유무념: ';
  for m in select member from dan_link where leader = new.leader and kind = 'dan' loop
    perform news_add(m, 'gong-dan', 'hoe-' || new.ym, right(new.ym, 2)::int || '월 단회에서 정한 것이에요',
      concat_ws(E'\n', nx || nullif(new.next_gong, ''), '“' || nullif(new.line, '') || '”'), 'daily');
  end loop;
  return new;
end $$;
-- 매니저 연결 → 두 분
create or replace function public.news_link() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.kind <> 'mgr' then return new; end if;
  perform news_add(new.member, 'link', 'link', news_name(new.leader) || ' 님과 연결됐어요', '이제 일기를 함께 봐 드려요', 'set');
  perform news_add(new.leader, 'link', 'link-' || new.member, news_name(new.member) || ' 님과 연결됐어요', '이제 일기를 함께 봐 주세요', 'dan');
  return new;
end $$;
-- 새 신청 → 관리자, 지원 결과 → 지원한 분
create or replace function public.news_ask() returns trigger
language plpgsql security definer set search_path = public as $$
declare a uuid;
begin
  if tg_op = 'INSERT' then
    for a in select user_id from members where is_admin loop
      perform news_add(a, 'link', tg_table_name || new.member, case tg_table_name when 'mgr_app' then '일기 매니저 지원서가 들어왔어요' else '일기 매니저 신청이 들어왔어요' end, news_name(new.member) || ' 님', 'board');
    end loop;
  elsif new.status is distinct from old.status and new.status in ('ok', 'no') then
    perform news_add(new.member, 'link', 'app', '일기 매니저 지원 결과가 나왔어요', case new.status when 'ok' then '이제 일기 매니저를 맡으실 수 있어요' else '앱에서 확인해 주세요' end, 'set');
  end if;
  return new;
end $$;

drop trigger if exists news_note on public.dan_note;
create trigger news_note after insert on public.dan_note for each row execute function public.news_note();
drop trigger if exists news_share on public.dan_share;
create trigger news_share after insert or update of pick on public.dan_share for each row execute function public.news_share();
drop trigger if exists news_hoe on public.dan_hoe;
create trigger news_hoe after update of sent_at on public.dan_hoe for each row execute function public.news_hoe();
drop trigger if exists news_link on public.dan_link;
create trigger news_link after insert on public.dan_link for each row execute function public.news_link();
drop trigger if exists news_want on public.mgr_want;
create trigger news_want after insert on public.mgr_want for each row execute function public.news_ask();
drop trigger if exists news_app on public.mgr_app;
create trigger news_app after insert or update of status on public.mgr_app for each row execute function public.news_ask();

do $$ declare f text; begin
  foreach f in array array['news_on(jsonb)','news_off(text)','news_mine(text)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  foreach f in array array['news_add(uuid,text,text,text,text,text)','news_cut(text)','news_name(uuid)','news_note()','news_share()','news_hoe()','news_link()','news_ask()'] loop
    execute 'revoke all on function public.' || f || ' from public, anon, authenticated';
  end loop;
end $$;
