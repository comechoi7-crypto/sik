-- MindLog 베타 · 여쭙기와 답: 단원이 문답 칸에서 고른 글을 단장·매니저에게 여쭙고, 답을 받음. 정기일기에도 답할 수 있음
-- 11_news.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다.
create table if not exists public.dan_ask (
  id     bigserial primary key,
  leader uuid not null references auth.users(id) on delete cascade,
  member uuid not null references auth.users(id) on delete cascade,
  kind   text not null default 'dan' check (kind in ('dan', 'mgr')),
  src    text not null check (src in ('q', 'j')),             -- q 여쭌 문답, j 정기일기에 한 답(여쭌 글 없음)
  day    date not null,
  body   text not null default '',
  reply  text not null default '',
  share  bigint references public.dan_share(id) on delete set null, -- 단회 때 나누자고 돌린 글
  seen   boolean not null default false,                      -- 단원이 답을 봄
  at     timestamptz not null default now(),
  rat    timestamptz
);
create index if not exists dan_ask_leader on public.dan_ask(leader, member);
create index if not exists dan_ask_member on public.dan_ask(member, day);
create unique index if not exists dan_ask_j on public.dan_ask(leader, member, day) where src = 'j';
alter table public.dan_ask enable row level security;          -- 정책 없음: 아래 함수로만
-- 단회에 나눌 글에 '문답'도 받음
alter table public.dan_share drop constraint if exists dan_share_src_check;
alter table public.dan_share add constraint dan_share_src_check check (src in ('l', 'j', 'q'));

-- 단원: 여쭙기, 거두기(답이 오기 전까지), 답 봄
create or replace function public.dan_ask_add(p_day date, p_body text) returns void
language plpgsql security definer set search_path = public as $$
declare l dan_link;
begin
  select * into l from dan_link where member = auth.uid();
  if l.member is null then raise exception 'not_linked'; end if;
  if btrim(p_body) = '' or exists (select 1 from dan_ask where member = auth.uid() and leader = l.leader and src = 'q' and day = p_day and body = left(btrim(p_body), 2000)) then return; end if;
  insert into dan_ask(leader, member, kind, src, day, body) values (l.leader, auth.uid(), l.kind, 'q', p_day, left(btrim(p_body), 2000));
end $$;
create or replace function public.dan_ask_del(p_id bigint) returns void
language sql security definer set search_path = public as $$ delete from dan_ask where id = p_id and member = auth.uid() and src = 'q' and reply = '' and share is null $$;
create or replace function public.dan_ask_seen(p_id bigint) returns void
language sql security definer set search_path = public as $$ update dan_ask set seen = true where id = p_id and member = auth.uid() and reply <> '' $$;
create or replace function public.dan_ask_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when auth.uid() is null then null else coalesce(jsonb_agg(jsonb_build_object('id', a.id, 'src', a.src, 'day', a.day, 'body', a.body, 'reply', a.reply, 'kind', a.kind,
    'name', m.name, 'seen', a.seen, 'rat', a.rat, 'hoe', coalesce(s.ok <> 2, false)) order by a.at), '[]'::jsonb) end
  from dan_ask a join members m on m.user_id = a.leader left join dan_share s on s.id = a.share where a.member = auth.uid()
$$;

-- 단장·매니저: 지금 연결된 분의 글만
create or replace function public.dan_ask_ok(p_member uuid) returns text
language sql stable security definer set search_path = public as $$
  select kind from dan_link where member = p_member and leader = auth.uid() and case kind when 'dan' then is_leader() else is_manager() end
$$;
create or replace function public.dan_ask_lead() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', a.id, 'member', a.member, 'src', a.src, 'day', a.day, 'body', a.body, 'reply', a.reply, 'hoe', coalesce(s.ok <> 2, false)) order by a.at), '[]'::jsonb)
  from dan_ask a join dan_link l on l.member = a.member and l.leader = a.leader left join dan_share s on s.id = a.share
  where a.leader = auth.uid() and dan_ask_ok(a.member) is not null and (a.reply = '' or a.day > dan_today() - 100)
$$;
create or replace function public.dan_ask_reply(p_id bigint, p_reply text) returns void
language sql security definer set search_path = public as $$
  update dan_ask set reply = left(btrim(p_reply), 2000), rat = now(), seen = false
  where id = p_id and leader = auth.uid() and src = 'q' and btrim(p_reply) <> '' and dan_ask_ok(member) is not null
$$;
create or replace function public.dan_ask_jreply(p_member uuid, p_day date, p_reply text) returns void
language plpgsql security definer set search_path = public as $$
declare k text := dan_ask_ok(p_member);
begin
  if k is null then raise exception 'not_linked'; end if;
  if btrim(p_reply) = '' then return; end if;
  insert into dan_ask(leader, member, kind, src, day, reply, rat) values (auth.uid(), p_member, k, 'j', p_day, left(btrim(p_reply), 2000), now())
  on conflict (leader, member, day) where src = 'j' do update set reply = excluded.reply, rat = now(), seen = false;
end $$;
-- 답 지우기: 여쭌 글은 다시 답을 기다리는 글로
create or replace function public.dan_ask_unreply(p_id bigint) returns void
language plpgsql security definer set search_path = public as $$
begin
  delete from dan_ask where id = p_id and leader = auth.uid() and src = 'j';
  update dan_ask set reply = '', rat = null, seen = false where id = p_id and leader = auth.uid() and src = 'q' and dan_ask_ok(member) is not null;
end $$;
-- 단회 때 나누기(단장만): 단원에게 나눠도 될지 먼저 물음. 나누지 않겠다고 하면 다시 답을 기다리는 글로
create or replace function public.dan_ask_hoe(p_id bigint) returns void
language plpgsql security definer set search_path = public as $$
declare a dan_ask; v bigint;
begin
  select * into a from dan_ask where id = p_id and leader = auth.uid() and src = 'q' and reply = '' for update;
  if a.id is null or dan_ask_ok(a.member) is distinct from 'dan' then raise exception 'not_linked'; end if;
  if exists (select 1 from dan_share where id = a.share and ok <> 2) then return; end if;
  insert into dan_share(leader, member, ym, src, day, body, rec, ok) values (a.leader, a.member, dan_next_ym(a.leader), 'q', a.day, a.body, true, 0) returning id into v;
  update dan_ask set share = v where id = p_id;
end $$;

-- 연결이 끊기면 답을 받지 못한 글은 지움(받은 답은 단원 일기에 남음)
create or replace function public.dan_ask_gone() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from dan_ask where member = old.member and leader = old.leader and reply = '';
  return old;
end $$;
drop trigger if exists dan_ask_gone on public.dan_link;
create trigger dan_ask_gone after delete on public.dan_link for each row execute function public.dan_ask_gone();

-- 소식 알림: 새로 여쭌 글 → 단장·매니저, 답 → 여쭌 분
create or replace function public.news_dan_ask() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.src = 'q' and tg_op = 'INSERT' then
    perform news_add(new.leader, 'pen-mem', 'ask', news_name(new.member) || ' 님이 여쭈었어요', news_cut(new.body), 'dan');
  elsif new.reply <> '' and (tg_op = 'INSERT' or new.reply is distinct from old.reply) then
    perform news_add(new.member, 'pen-' || new.kind, 'ans-' || new.id, news_name(new.leader) || case new.kind when 'mgr' then ' 매니저님' else ' 단장님' end
      || case new.src when 'q' then '이 문답에 답했어요' else '이 정기일기에 답했어요' end, '앱에서 답을 읽어 보세요', new.src || ':' || new.day);
  end if;
  return new;
exception when others then return new;
end $$;
drop trigger if exists news_dan_ask on public.dan_ask;
create trigger news_dan_ask after insert or update of reply on public.dan_ask for each row execute function public.news_dan_ask();

do $$ declare f text; begin
  foreach f in array array['dan_ask_add(date,text)','dan_ask_del(bigint)','dan_ask_seen(bigint)','dan_ask_me()','dan_ask_lead()','dan_ask_reply(bigint,text)',
    'dan_ask_jreply(uuid,date,text)','dan_ask_unreply(bigint)','dan_ask_hoe(bigint)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  foreach f in array array['dan_ask_ok(uuid)','dan_ask_gone()','news_dan_ask()'] loop
    execute 'revoke all on function public.' || f || ' from public, anon, authenticated';
  end loop;
end $$;
