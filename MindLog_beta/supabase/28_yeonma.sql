-- 회화 미리 연마: 단장이 회화 주제를 보내고, 단원이 마감까지 글을 적음. 27_hoesun.sql 다음에 실행. 여러 번 Run 해도 괜찮습니다.
-- 더하는 것: 단회에 보낸 주제·보낸 때·마감 칸, 단원이 적은 글 표(dan_talk). 글은 본인과 그 단장만 읽습니다(표를 직접 읽는 길은 막고 아래 함수로만).
-- 이미 있는 자료는 건드리지 않습니다. 이 파일 다음에 push-evening 함수를 7_push-evening.ts 새 내용으로 다시 Deploy합니다.
-- 주의: 9_danhoe.sql이나 25·26·27번을 다시 실행했다면 이 파일도 다시 실행하세요.
alter table public.dan_hoe add column if not exists top    jsonb;        -- 단원에게 보낸 주제 {kind, theme}
alter table public.dan_hoe add column if not exists top_at timestamptz;  -- 보낸 때
alter table public.dan_hoe add column if not exists due    date;         -- 마감(비우면 단회 날)
create table if not exists public.dan_talk (
  member uuid not null references auth.users(id) on delete cascade,
  leader uuid not null references auth.users(id) on delete cascade,
  ym     text not null,
  body   text not null default '',   -- 내 생각과 경험
  news   text not null default '',   -- 근황 한 줄
  at     timestamptz not null default now(),
  primary key (member, leader, ym)
);
create index if not exists dan_talk_leader on public.dan_talk(leader, ym);
alter table public.dan_talk enable row level security;
revoke all on public.dan_talk from anon, authenticated;
-- 단장: 적어 둔 주제를 단원들에게 보냄. 고쳐서 다시 보내도 단원이 적은 글은 남음
create or replace function public.dan_top_send(p_ym text) returns void
language plpgsql security definer set search_path = public as $$
declare h dan_hoe; d date; m uuid;
begin
  if not is_leader() then raise exception 'not_leader'; end if;
  select * into h from dan_hoe where leader = auth.uid() and ym = p_ym;
  if not found or h.theme = '' then raise exception 'no_theme'; end if;
  d := case when h.x->>'due' ~ '^\d{4}-\d{2}-\d{2}$' then (h.x->>'due')::date end;
  if coalesce(d, h.day) is null or coalesce(d, h.day) < dan_today() then raise exception 'bad_due'; end if;
  update dan_hoe set top = jsonb_build_object('kind', left(coalesce(h.x->>'kind', ''), 20), 'theme', h.theme), top_at = now(), due = d where leader = auth.uid() and ym = p_ym;
  for m in select member from dan_link where leader = auth.uid() and kind = 'dan' loop
    perform news_add(m, 'moon-dan', 'top-' || p_ym, right(p_ym, 2)::int || '월 단회 회화 주제가 왔어요', news_cut(h.theme), 'daily');
  end loop;
end $$;
-- 단원: 마감 날까지 적고 고침. 둘 다 비우면 거둠
create or replace function public.dan_talk_put(p_ym text, p_body text, p_news text) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid := dan_my_leader(); b text := left(btrim(coalesce(p_body, '')), 4000); n text := left(btrim(coalesce(p_news, '')), 300);
begin
  if v is null then raise exception 'not_linked'; end if;
  if not exists (select 1 from dan_hoe where leader = v and ym = p_ym and top is not null and coalesce(due, day) >= dan_today()) then raise exception 'top_closed'; end if;
  if b = '' and n = '' then delete from dan_talk where member = auth.uid() and leader = v and ym = p_ym; return; end if;
  insert into dan_talk(member, leader, ym, body, news) values (auth.uid(), v, p_ym, b, n)
    on conflict (member, leader, ym) do update set body = excluded.body, news = excluded.news, at = now();
end $$;
-- 저녁 알림(push-evening)만 부름: 내일이 마감인데 아직 적지 않은 단원
create or replace function public.dan_top_due() returns table(member uuid, theme text, dan boolean)
language sql stable security definer set search_path = public as $$
  select l.member, h.top->>'theme', coalesce(h.day = dan_today() + 1, false) from dan_hoe h join dan_link l on l.leader = h.leader and l.kind = 'dan'
  where h.top is not null and coalesce(h.due, h.day) = dan_today() + 1
    and not exists (select 1 from dan_talk t where t.member = l.member and t.leader = h.leader and t.ym = h.ym)
$$;
create or replace function public.dan_hoe_me() returns jsonb
language sql stable security definer set search_path = public as $$
  with l as (select dan_my_leader() v), c as (
    select h.* from dan_hoe h, l where h.leader = l.v and h.sent_at is not null order by h.ym desc limit 1)
  select case when (select v from l) is null then null else jsonb_build_object(
    'cur', (select jsonb_build_object('ym', c.ym, 'line', c.line, 'gong', c.next_gong, 'sent', (coalesce(c.first_at, c.sent_at) at time zone 'Asia/Seoul')::date,
            'next', (select h.day from dan_hoe h, l where h.leader = l.v and h.ym > c.ym and h.day is not null order by h.ym limit 1),
            -- 우리 단 나무: 단원 한 사람당 평균 유념 번수가 이른 단계의 시작 값만 줌(합계·평균은 주지 않음). 단계 값은 dan.js의 TR과 같아야 함
            'tree', (select max(t) from unnest(array[0, .01, 1, 3, 6, 10, 14, 18, 23, 28]) t where t <= (
              select coalesce(sum(g.n), 0)::numeric / greatest(coalesce(nullif(count(*) filter (where to_char(m.since, 'YYYY-MM') <= c.ym), 0), count(*)), 1)
              from dan_link m left join dan_gong g on g.member = m.member and g.leader = m.leader and g.ym = c.ym
              where m.leader = c.leader and m.kind = 'dan'))) from c),
    'top', (select jsonb_build_object('ym', h.ym, 'kind', h.top->>'kind', 'theme', h.top->>'theme', 'day', h.day, 'due', coalesce(h.due, h.day),
            'mine', (select jsonb_build_object('body', t.body, 'news', t.news) from dan_talk t where t.member = auth.uid() and t.leader = h.leader and t.ym = h.ym))
            from dan_hoe h, l where h.leader = l.v and h.top is not null and coalesce(h.due, h.day) >= dan_today() order by coalesce(h.due, h.day) limit 1),
    'days', coalesce((select jsonb_object_agg(h.ym, h.day) from dan_hoe h, l where h.leader = l.v and h.day is not null and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '{}'::jsonb),
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'ym', s.ym, 'src', s.src, 'day', s.day, 'body', s.body, 'title', s.title,
            'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok) order by s.at desc)
            from dan_share s, l where s.member = auth.uid() and s.leader = l.v and s.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)) end
$$;
create or replace function public.dan_hoe_lead(p_ym text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare y text := coalesce(p_ym, dan_next_ym(auth.uid())); r jsonb; p record;
begin
  if not is_leader() then return null; end if;
  select h.ym, h.next_gong into p from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ym < y order by h.ym desc limit 1;
  select jsonb_build_object(
    'v', 28,  -- 앱이 새 칸을 저장할 수 있는 서버인지 아는 표시
    'ym', y,
    'last', (select max(h.ym) from dan_hoe h where h.leader = auth.uid() and h.ym < y and h.day < dan_today() and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')),  -- 지난 단회 상황보고로 가는 길
    'hoe', (select to_jsonb(h) - 'leader' from dan_hoe h where h.leader = auth.uid() and h.ym = y),
    'prev', case when p.ym is null then null else jsonb_build_object('ym', p.ym, 'gong', p.next_gong,
            'n', (select coalesce(sum(g.n), 0) from dan_gong g join dan_link l on l.member = g.member and l.leader = g.leader where g.leader = auth.uid() and g.ym = p.ym)) end,
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'member', s.member, 'name', m.name, 'src', s.src, 'day', s.day, 'body', s.body,
            'title', s.title, 'note', s.note, 'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok, 'gam', s.gam, 'gam_at', s.gam_at) order by s.at)
            from dan_share s join dan_link l on l.member = s.member and l.leader = s.leader join members m on m.user_id = s.member
            where s.leader = auth.uid() and s.ym = y), '[]'::jsonb),
    'talks', coalesce((select jsonb_agg(jsonb_build_object('member', t.member, 'name', m.name, 'body', t.body, 'news', t.news, 'at', t.at) order by t.at)
            from dan_talk t join dan_link l on l.member = t.member and l.leader = t.leader join members m on m.user_id = t.member
            where t.leader = auth.uid() and t.ym = y), '[]'::jsonb),
    'asks', coalesce((select jsonb_agg(jsonb_build_object('ym', h.ym, 'day', coalesce(h.day, (h.sent_at at time zone 'Asia/Seoul')::date), 'ask', h.ask) order by h.ym desc)
            from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ask <> '' and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)
  ) into r;
  return r;
end $$;
revoke all on function public.dan_top_send(text), public.dan_talk_put(text, text, text), public.dan_top_due() from public, anon, authenticated;
grant execute on function public.dan_top_send(text), public.dan_talk_put(text, text, text) to authenticated;
grant execute on function public.dan_top_due() to service_role;
