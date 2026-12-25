-- MindLog 베타 · 종 모양(소식 모아 보기): 지나간 소식을 석 달 동안 남기고, 받은 한마디와 답을 한곳에서 봄
-- 16_pw.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다. 11_news.sql을 다시 Run 했다면 이것도 다시 Run 한다.
create table if not exists public.news_log (
  id      bigserial primary key,
  user_id uuid not null references auth.users(id) on delete cascade,   -- 받은 분
  by_id   uuid references auth.users(id) on delete cascade,            -- 소식을 만든 분(모르면 비움)
  tag     text not null default '',
  msg     jsonb not null,                                              -- 휴대폰 알림과 같은 제목·앞부분·갈 곳
  seen    boolean not null default false,
  at      timestamptz not null default now()
);
create index if not exists news_log_user on public.news_log(user_id, at desc);
alter table public.news_log enable row level security;                 -- 정책 없음: 아래 함수로만 다룬다

-- 소식이 생기면: 종에 남기고, 소식 알림을 켠 기기가 있으면 휴대폰에도 보냄
create or replace function public.news_add(p_user uuid, p_ico text, p_tag text, p_title text, p_body text, p_go text) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid; m jsonb := jsonb_build_object('ico', p_ico, 'tag', p_tag, 'title', p_title, 'body', p_body, 'go', p_go);
begin
  if p_user is null or p_user = auth.uid() then return; end if;
  begin
    delete from news_log where at < now() - interval '90 days';
    -- 같은 일(답 고침, 단회 뜻 바꿈 등)은 새것 하나만. 한마디·올라온 글·여쭌 글은 하나하나 남김
    if p_tag !~ '^(say-.*|share|ask|link|app|lead)$' then delete from news_log where user_id = p_user and tag = p_tag; end if;
    insert into news_log(user_id, by_id, tag, msg) values (p_user, auth.uid(), p_tag, m);
  exception when others then null;
  end;
  if not exists (select 1 from news_subs where user_id = p_user) then return; end if;
  delete from news where at < now() - interval '1 day';
  insert into news(user_id, msg) values (p_user, m) returning id into v;
  perform net.http_post(
    url     := 'https://ttaqyfhzghbyykbwpsvu.supabase.co/functions/v1/push-news',
    headers := '{"Content-Type":"application/json"}'::jsonb,
    body    := jsonb_build_object('id', v));
exception when others then null;
end $$;

-- 전체: 석 달 안의 소식 100개. 답은 답 글의 앞부분을 보여 줌(휴대폰 알림에는 안 나옴)
create or replace function public.news_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', x.id, 'ico', x.msg->>'ico', 'title', x.msg->>'title', 'body', coalesce(x.r, x.msg->>'body'), 'go', x.msg->>'go', 'seen', x.seen, 'at', x.at) order by x.at desc, x.id desc), '[]'::jsonb)
  from (select l.*, (select news_cut(a.reply) from dan_ask a where l.tag = 'ans-' || a.id and a.member = l.user_id and a.reply <> '') r
        from news_log l where l.user_id = auth.uid() and l.at > now() - interval '90 days' order by l.at desc, l.id desc limit 100) x
$$;
-- 읽음: 갈 곳을 주면 그것만, 안 주면 그 번호까지 모두
create or replace function public.news_seen(p_id bigint, p_go text default null) returns void
language sql security definer set search_path = public as $$
  update news_log set seen = true where user_id = auth.uid() and not seen and case when p_go is null then id <= p_id else msg->>'go' = p_go end
$$;
-- 받은 말씀: 나에게 남긴 한마디와 답 전부(지우지 않음)
create or replace function public.news_words() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('t', x.t, 'kind', x.kind, 'name', news_name(x.leader), 'day', x.day, 'q', x.q, 'body', x.body, 'at', x.at) order by x.at desc), '[]'::jsonb)
  from (select * from (
          select 'say' t, kind, leader, day, '' q, body, at from dan_note where member = auth.uid()
          union all
          select src, kind, leader, day, body, reply, coalesce(rat, at) from dan_ask where member = auth.uid() and reply <> '') u
        order by at desc limit 500) x
$$;

-- 지우거나 거둔 글은 종에서도 사라짐
create or replace function public.news_gone() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if tg_table_name = 'dan_note' then
    delete from news_log where id = (select id from news_log where user_id = old.member and tag = 'say-' || old.leader and msg->>'go' = 'day:' || old.day and msg->>'body' = news_cut(old.body) order by id desc limit 1);
  elsif tg_table_name = 'dan_share' then
    delete from news_log where (user_id = old.leader and by_id = old.member and tag = 'share' and msg->>'body' = news_cut(old.body)) or (user_id = old.member and tag in ('rec-' || old.id, 'pick-' || old.id));
  elsif tg_table_name = 'dan_ask' then
    if tg_op = 'DELETE' then delete from news_log where user_id = old.leader and by_id = old.member and tag = 'ask' and msg->>'body' = news_cut(old.body); end if;
    if tg_op = 'DELETE' or new.reply = '' then delete from news_log where user_id = old.member and tag = 'ans-' || old.id; end if;
  elsif tg_table_name = 'dan_link' then   -- 연결을 끊으면 단원이 보낸 글의 앞부분도 단장·매니저 종에서 지움
    delete from news_log where user_id = old.leader and by_id = old.member and tag in ('share', 'ask');
  elsif tg_table_name = 'adm_msg' then
    delete from news_log where user_id = old.member and tag = 'msg-' || old.id;
  elsif tg_table_name = 'members' then    -- 돌려보내거나 탈퇴한 분의 이름이 남지 않게
    delete from news_log where tag in ('join' || old.user_id, 'pw' || old.user_id, 'lead' || old.user_id, 'link-' || old.user_id, 'mgr_app' || old.user_id, 'mgr_want' || old.user_id);
  end if;
  return null;
exception when others then return null;
end $$;
do $$ declare t text; begin
  foreach t in array array['dan_note','dan_share','dan_ask','dan_link','adm_msg','members'] loop
    execute 'drop trigger if exists news_gone on public.' || t;
    execute 'create trigger news_gone after delete' || case t when 'dan_ask' then ' or update of reply' else '' end || ' on public.' || t || ' for each row execute function public.news_gone()';
  end loop;
end $$;

revoke all on function public.news_add(uuid,text,text,text,text,text) from public, anon, authenticated;
revoke all on function public.news_gone() from public, anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['news_list()','news_seen(bigint,text)','news_words()'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
end $$;
