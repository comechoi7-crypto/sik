-- 단회를 '단회 마치기'를 누를 때까지 열어 두고, 공부·교화 살핌을 더함. 29_gong_lead.sql 다음에 실행. 여러 번 Run 해도 괜찮습니다.
-- 더하는 것: 단원이 적는 살핌 두 칸(dan_talk.care·stuck), 맡은 자리 한 줄(dan_link.place). 살핌은 본인과 그 단장만 읽습니다. 마친 표시는 dan_hoe.x의 done(날짜).
-- 이미 있는 자료는 건드리지 않습니다.
-- 주의: 9_danhoe.sql이나 21·25~29번을 다시 실행했다면 이 파일도 다시 실행하세요.
alter table public.dan_talk add column if not exists care  text not null default '';  -- 마음 쓰이는 것
alter table public.dan_talk add column if not exists stuck text not null default '';  -- 공부하는 것, 막히는 곳
alter table public.dan_link add column if not exists place text not null default '';  -- 맡은 자리(교당, 기관 상담 등)
-- 단원의 글이 갈 단회의 달: 이달 단회를 마쳤거나 단회 날이 지났으면 다음 달. 공동유무념을 보낸 것만으로는 넘어가지 않음
create or replace function public.dan_next_ym(p_leader uuid) returns text
language sql stable security definer set search_path = public as $$
  select case when exists (select 1 from dan_hoe where leader = p_leader and ym = to_char(dan_today(), 'YYYY-MM')
                           and (coalesce(x->>'done', '') <> '' or day < dan_today()))
         then to_char(dan_today() + interval '1 month', 'YYYY-MM') else to_char(dan_today(), 'YYYY-MM') end
$$;
-- 단장이 처음 볼 달: 지난달 단회를 적다가 마치지 않았으면 그것, 이달을 마쳤으면 다음 달, 아니면 이달
create or replace function public.dan_open_ym(p_leader uuid) returns text
language sql stable security definer set search_path = public as $$
  select coalesce(
    (select ym from dan_hoe where leader = p_leader and ym = to_char(dan_today() - interval '1 month', 'YYYY-MM') and coalesce(x->>'done', '') = ''
       and (day is not null or sent_at is not null or rep <> '')),
    (select to_char(dan_today() + interval '1 month', 'YYYY-MM') from dan_hoe where leader = p_leader and ym = to_char(dan_today(), 'YYYY-MM') and coalesce(x->>'done', '') <> ''),
    to_char(dan_today(), 'YYYY-MM'))
$$;
-- 단원: 마감 날까지 적고 고침. 모두 비우면 거둠. 맡은 자리는 다음 단회에도 남음
create or replace function public.dan_talk_put2(p_ym text, p jsonb) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid := dan_my_leader(); b text := left(btrim(coalesce(p->>'body', '')), 4000); n text := left(btrim(coalesce(p->>'news', '')), 300);
  c text := left(btrim(coalesce(p->>'care', '')), 500); s text := left(btrim(coalesce(p->>'stuck', '')), 500);
begin
  if v is null then raise exception 'not_linked'; end if;
  if not exists (select 1 from dan_hoe where leader = v and ym = p_ym and top is not null and coalesce(due, day) >= dan_today()) then raise exception 'top_closed'; end if;
  if p ? 'place' then update dan_link set place = left(btrim(p->>'place'), 30) where member = auth.uid() and leader = v; end if;
  if b = '' and n = '' and c = '' and s = '' then delete from dan_talk where member = auth.uid() and leader = v and ym = p_ym; return; end if;
  insert into dan_talk(member, leader, ym, body, news, care, stuck) values (auth.uid(), v, p_ym, b, n, c, s)
    on conflict (member, leader, ym) do update set body = excluded.body, news = excluded.news, care = excluded.care, stuck = excluded.stuck, at = now();
end $$;
create or replace function public.dan_hoe_me() returns jsonb
language sql stable security definer set search_path = public as $$
  with l as (select dan_my_leader() v)
  select case when (select v from l) is null then null else jsonb_build_object(
    'cur', (select dan_cur(v) from l),
    'top', (select jsonb_build_object('ym', h.ym, 'kind', h.top->>'kind', 'theme', h.top->>'theme', 'day', h.day, 'due', coalesce(h.due, h.day),
            'care', coalesce(h.x->>'care', '') <> '0', 'place', (select k.place from dan_link k where k.member = auth.uid()),
            'mine', (select jsonb_build_object('body', t.body, 'news', t.news, 'care', t.care, 'stuck', t.stuck) from dan_talk t where t.member = auth.uid() and t.leader = h.leader and t.ym = h.ym))
            from dan_hoe h, l where h.leader = l.v and h.top is not null and coalesce(h.due, h.day) >= dan_today() order by coalesce(h.due, h.day) limit 1),
    'days', coalesce((select jsonb_object_agg(h.ym, h.day) from dan_hoe h, l where h.leader = l.v and h.day is not null and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '{}'::jsonb),
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'ym', s.ym, 'src', s.src, 'day', s.day, 'body', s.body, 'title', s.title,
            'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok) order by s.at desc)
            from dan_share s, l where s.member = auth.uid() and s.leader = l.v and s.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)) end
$$;
create or replace function public.dan_hoe_lead(p_ym text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare y text := coalesce(p_ym, dan_open_ym(auth.uid())); r jsonb; p record;
begin
  if not is_leader() then return null; end if;
  select h.ym, h.next_gong into p from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ym < y order by h.ym desc limit 1;
  select jsonb_build_object(
    'v', 30,  -- 앱이 새 칸을 저장할 수 있는 서버인지 아는 표시
    'ym', y,
    'last', (select max(h.ym) from dan_hoe h where h.leader = auth.uid() and h.ym < y and (h.sent_at is not null or h.day < dan_today()) and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')),  -- 지난 단회 상황보고로 가는 길
    'list', coalesce((select jsonb_agg(jsonb_build_object('ym', h.ym, 'day', h.day, 'theme', h.theme, 'done', coalesce(h.x->>'done', '') <> '') order by h.ym desc)
            from dan_hoe h where h.leader = auth.uid() and h.ym >= to_char(dan_today() - interval '24 month', 'YYYY-MM')), '[]'::jsonb),
    'now', (select jsonb_build_object('ym', c.ym, 'gong', c.next_gong, 'n', (select coalesce(sum(g.n), 0) from dan_gong g where g.leader = auth.uid() and g.ym = c.ym
              and (g.member = auth.uid() or exists (select 1 from dan_link l where l.member = g.member and l.leader = g.leader))))
            from dan_hoe c where c.leader = auth.uid() and c.sent_at is not null order by c.ym desc limit 1),  -- 지금 함께 챙기는 공동유무념
    'places', coalesce((select jsonb_object_agg(l.member, l.place) from dan_link l where l.leader = auth.uid() and l.kind = 'dan' and l.place <> ''), '{}'::jsonb),
    'hoe', (select to_jsonb(h) - 'leader' from dan_hoe h where h.leader = auth.uid() and h.ym = y),
    'prev', case when p.ym is null then null else jsonb_build_object('ym', p.ym, 'gong', p.next_gong,
            'n', (select coalesce(sum(g.n), 0) from dan_gong g where g.leader = auth.uid() and g.ym = p.ym
              and (g.member = auth.uid() or exists (select 1 from dan_link l where l.member = g.member and l.leader = g.leader)))) end,
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'member', s.member, 'name', m.name, 'src', s.src, 'day', s.day, 'body', s.body,
            'title', s.title, 'note', s.note, 'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok, 'gam', s.gam, 'gam_at', s.gam_at) order by s.at)
            from dan_share s join dan_link l on l.member = s.member and l.leader = s.leader join members m on m.user_id = s.member
            where s.leader = auth.uid() and s.ym = y), '[]'::jsonb),
    'talks', coalesce((select jsonb_agg(jsonb_build_object('member', t.member, 'name', m.name, 'body', t.body, 'news', t.news, 'care', t.care, 'stuck', t.stuck, 'at', t.at) order by t.at)
            from dan_talk t join dan_link l on l.member = t.member and l.leader = t.leader join members m on m.user_id = t.member
            where t.leader = auth.uid() and t.ym = y), '[]'::jsonb),
    'asks', coalesce((select jsonb_agg(jsonb_build_object('ym', h.ym, 'day', coalesce(h.day, (h.sent_at at time zone 'Asia/Seoul')::date), 'ask', h.ask) order by h.ym desc)
            from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ask <> '' and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)
  ) into r;
  return r;
end $$;
revoke all on function public.dan_open_ym(uuid), public.dan_talk_put2(text, jsonb) from public, anon, authenticated;
grant execute on function public.dan_talk_put2(text, jsonb) to authenticated;
