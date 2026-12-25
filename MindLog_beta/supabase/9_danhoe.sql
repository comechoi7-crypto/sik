-- MindLog 베타 · 단회: 준비 → 단회 자리 → 마친 뒤, 공동유무념, 회화 한 줄 (8_dan.sql 다음에 SQL Editor에 붙여 넣고 Run)
-- 단원이 고른 글만 사본으로 올라오고(계문은 고를 수 없음), 공동유무념은 단장에게 합계만 돌려준다. 여러 번 Run 해도 괜찮다.
create table if not exists public.dan_hoe (
  leader    uuid not null references auth.users(id) on delete cascade,
  ym        text not null check (ym ~ '^\d{4}-\d{2}$'),   -- 어느 달 단회인지
  day       date,                                          -- 단회 날
  theme     text not null default '',                      -- 이번 단회에서 지도할 것
  say       text not null default '',                      -- 단장의 지도 말씀
  talk      text not null default '',                      -- 나온 이야기 한 줄
  next_gong text not null default '',                      -- 다음 달 공동유무념
  line      text not null default '',                      -- 오늘 회화 한 줄
  ask       text not null default '',                      -- 교무님께 여쭐 것(단장 본인 매주 화면으로)
  sent_at   timestamptz,                                   -- 단원들에게 보낸 때
  primary key (leader, ym)
);
create table if not exists public.dan_share (
  id     bigserial primary key,
  leader uuid not null references auth.users(id) on delete cascade,
  member uuid not null references auth.users(id) on delete cascade,
  ym     text not null,
  src    text not null check (src in ('l', 'j')),           -- l 오늘 한 줄, j 정기일기
  day    date not null,
  body   text not null,
  title  text not null default '',
  note   text not null default '',                           -- 단원이 덧붙인 한마디
  pick   int  not null default 0 check (pick between 0 and 3), -- 0 정해 주세요 1 이번 단회 2 다음 단회 3 따로 지도
  why    text not null default '',                           -- 단장이 전한 말씀
  rec    boolean not null default false,                     -- 단장이 나누자고 권한 글
  ok     int  not null default 1 check (ok in (0, 1, 2)),    -- 권한 글에 대한 단원 답: 0 기다림 1 좋아요 2 나누지 않음
  at     timestamptz not null default now()
);
create index if not exists dan_share_leader on public.dan_share(leader, ym);
create index if not exists dan_share_member on public.dan_share(member);
create table if not exists public.dan_gong (
  member uuid not null references auth.users(id) on delete cascade,
  leader uuid not null references auth.users(id) on delete cascade,
  ym     text not null,                                      -- 그 공동유무념을 정한 단회의 달
  n      int  not null default 0 check (n >= 0),
  primary key (member, ym)
);
alter table public.dan_hoe enable row level security;
alter table public.dan_share enable row level security;
alter table public.dan_gong enable row level security;

-- 연결이 끊기면 그 단장에게 올린 글과 횟수도 지움
create or replace function public.dan_link_gone() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from dan_share where member = old.member and leader = old.leader;
  delete from dan_gong where member = old.member and leader = old.leader;
  return old;
end $$;
drop trigger if exists dan_link_gone on public.dan_link;
create trigger dan_link_gone after delete on public.dan_link for each row execute function public.dan_link_gone();

create or replace function public.dan_today() returns date
language sql stable as $$ select (now() at time zone 'Asia/Seoul')::date $$;
-- 글이 갈 단회의 달: 이달 단회를 이미 했거나(보냈거나 날이 지났으면) 다음 달
create or replace function public.dan_next_ym(p_leader uuid) returns text
language sql stable security definer set search_path = public as $$
  select case when exists (select 1 from dan_hoe where leader = p_leader and ym = to_char(dan_today(), 'YYYY-MM')
                           and (sent_at is not null or day < dan_today()))
         then to_char(dan_today() + interval '1 month', 'YYYY-MM') else to_char(dan_today(), 'YYYY-MM') end
$$;
create or replace function public.dan_my_leader() returns uuid
language sql stable security definer set search_path = public as $$ select leader from dan_link where member = auth.uid() $$;

-- 단원: 단장이 보낸 회화 한 줄·공동유무념, 단장이 정한 단회 날, 내가 올린 글과 권한 글
create or replace function public.dan_hoe_me() returns jsonb
language sql stable security definer set search_path = public as $$
  with l as (select dan_my_leader() v), c as (
    select h.* from dan_hoe h, l where h.leader = l.v and h.sent_at is not null order by h.ym desc limit 1)
  select case when (select v from l) is null then null else jsonb_build_object(
    'cur', (select jsonb_build_object('ym', c.ym, 'line', c.line, 'gong', c.next_gong, 'sent', (c.sent_at at time zone 'Asia/Seoul')::date,
            'next', (select h.day from dan_hoe h, l where h.leader = l.v and h.ym > c.ym and h.day is not null order by h.ym limit 1)) from c),
    'days', coalesce((select jsonb_object_agg(h.ym, h.day) from dan_hoe h, l where h.leader = l.v and h.day is not null and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '{}'::jsonb),
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'ym', s.ym, 'src', s.src, 'day', s.day, 'body', s.body, 'title', s.title,
            'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok) order by s.at desc)
            from dan_share s, l where s.member = auth.uid() and s.leader = l.v and s.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)) end
$$;
create or replace function public.dan_share_add(p_src text, p_day date, p_body text, p_note text) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid := dan_my_leader();
begin
  if v is null then raise exception 'not_linked'; end if;
  if btrim(p_body) = '' then return; end if;
  if exists (select 1 from dan_share where member = auth.uid() and leader = v and src = p_src and day = p_day and body = left(btrim(p_body), 4000)) then return; end if;
  insert into dan_share(leader, member, ym, src, day, body, note) values (v, auth.uid(), dan_next_ym(v), p_src, p_day, left(btrim(p_body), 4000), left(btrim(coalesce(p_note, '')), 300));
end $$;
-- 단원: 단장이 아직 정하지 않은 내 글 거두기
create or replace function public.dan_share_del(p_id bigint) returns void
language sql security definer set search_path = public as $$
  delete from dan_share where id = p_id and member = auth.uid() and pick = 0 and not rec
$$;
-- 단원: 단장이 권한 글에 답하기(1 나눠도 좋아요, 2 나누지 않을래요, 0 다시 고르기)
create or replace function public.dan_rec_ok(p_id bigint, p_ok int) returns void
language sql security definer set search_path = public as $$
  update dan_share set ok = p_ok, pick = case when p_ok = 2 then 0 else pick end where id = p_id and member = auth.uid() and rec and p_ok in (0, 1, 2)
$$;
create or replace function public.dan_gong_put(p_ym text, p_n int) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid := dan_my_leader();
begin
  if v is null or p_n < 0 then return; end if;
  insert into dan_gong(member, leader, ym, n) values (auth.uid(), v, p_ym, least(p_n, 100000))
  on conflict (member, ym) do update set n = excluded.n, leader = excluded.leader;
end $$;

-- 단장: 한 달의 단회(p_ym이 null이면 다음에 할 단회). 공동유무념은 합계만
create or replace function public.dan_hoe_lead(p_ym text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare y text := coalesce(p_ym, dan_next_ym(auth.uid())); r jsonb; p record;
begin
  if not is_leader() then return null; end if;
  select h.ym, h.next_gong into p from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ym < y order by h.ym desc limit 1;
  select jsonb_build_object(
    'ym', y,
    'hoe', (select to_jsonb(h) - 'leader' from dan_hoe h where h.leader = auth.uid() and h.ym = y),
    'prev', case when p.ym is null then null else jsonb_build_object('ym', p.ym, 'gong', p.next_gong,
            'n', (select coalesce(sum(g.n), 0) from dan_gong g join dan_link l on l.member = g.member and l.leader = g.leader where g.leader = auth.uid() and g.ym = p.ym)) end,
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'member', s.member, 'name', m.name, 'src', s.src, 'day', s.day, 'body', s.body,
            'title', s.title, 'note', s.note, 'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok) order by s.at)
            from dan_share s join dan_link l on l.member = s.member and l.leader = s.leader join members m on m.user_id = s.member
            where s.leader = auth.uid() and s.ym = y), '[]'::jsonb),
    'asks', coalesce((select jsonb_agg(jsonb_build_object('ym', h.ym, 'day', coalesce(h.day, (h.sent_at at time zone 'Asia/Seoul')::date), 'ask', h.ask) order by h.ym desc)
            from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ask <> '' and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)
  ) into r;
  return r;
end $$;
create or replace function public.dan_hoe_save(p_ym text, p jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_leader() or p_ym !~ '^\d{4}-\d{2}$' then raise exception 'not_leader'; end if;
  insert into dan_hoe(leader, ym) values (auth.uid(), p_ym) on conflict do nothing;
  update dan_hoe set
    day       = case when p ? 'day' then nullif(p->>'day', '')::date else day end,
    theme     = case when p ? 'theme' then left(btrim(p->>'theme'), 200) else theme end,
    say       = case when p ? 'say' then left(btrim(p->>'say'), 2000) else say end,
    talk      = case when p ? 'talk' then left(btrim(p->>'talk'), 1000) else talk end,
    next_gong = case when p ? 'next_gong' then left(btrim(p->>'next_gong'), 100) else next_gong end,
    line      = case when p ? 'line' then left(btrim(p->>'line'), 300) else line end,
    ask       = case when p ? 'ask' then left(btrim(p->>'ask'), 300) else ask end
  where leader = auth.uid() and ym = p_ym;
end $$;
create or replace function public.dan_hoe_send(p_ym text) returns void
language sql security definer set search_path = public as $$
  update dan_hoe set sent_at = now() where leader = auth.uid() and ym = p_ym and is_leader()
$$;
-- 단장: 단원 글을 어디서 다룰지 정하기(말씀은 다음 단회·따로 지도일 때), 제목 고치기
create or replace function public.dan_pick(p_id bigint, p_pick int, p_why text) returns void
language sql security definer set search_path = public as $$
  update dan_share set pick = p_pick, why = case when p_pick in (2, 3) then left(btrim(coalesce(p_why, '')), 500) else '' end
  where id = p_id and leader = auth.uid() and p_pick between 0 and 3 and ok = 1
$$;
create or replace function public.dan_title(p_id bigint, p_title text) returns void
language sql security definer set search_path = public as $$
  update dan_share set title = left(btrim(coalesce(p_title, '')), 100) where id = p_id and leader = auth.uid()
$$;
-- 단장: 단원 글을 단회에서 나누자고 권하기(단원이 '나눠도 좋아요'를 눌러야 목록에 올라옴)
create or replace function public.dan_rec(p_member uuid, p_src text, p_day date, p_body text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_leader() or not exists (select 1 from dan_link where member = p_member and leader = auth.uid()) then raise exception 'not_linked'; end if;
  if exists (select 1 from dan_share where member = p_member and leader = auth.uid() and src = p_src and day = p_day and body = left(btrim(p_body), 4000)) then return; end if;
  insert into dan_share(leader, member, ym, src, day, body, rec, ok) values (auth.uid(), p_member, dan_next_ym(auth.uid()), p_src, p_day, left(btrim(p_body), 4000), true, 0);
end $$;
create or replace function public.dan_unrec(p_id bigint) returns void
language sql security definer set search_path = public as $$
  delete from dan_share where id = p_id and leader = auth.uid() and rec and ok <> 1
$$;

do $$ declare f text; begin
  foreach f in array array['dan_today()','dan_next_ym(uuid)','dan_my_leader()','dan_hoe_me()','dan_share_add(text,date,text,text)','dan_share_del(bigint)',
    'dan_rec_ok(bigint,int)','dan_gong_put(text,int)','dan_hoe_lead(text)','dan_hoe_save(text,jsonb)','dan_hoe_send(text)','dan_pick(bigint,int,text)',
    'dan_title(bigint,text)','dan_rec(uuid,text,date,text)','dan_unrec(bigint)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  execute 'revoke all on function public.dan_link_gone() from public, anon, authenticated';
end $$;
