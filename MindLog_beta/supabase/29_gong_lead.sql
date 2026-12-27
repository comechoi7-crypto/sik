-- 단장도 공동유무념을 함께 챙김: 단장의 '오늘의 유무념'에도 뜨고, 단장이 챙긴 번수도 우리 단 합계와 나무에 들어감. 28_yeonma.sql 다음에 실행. 여러 번 Run 해도 괜찮습니다.
-- 또 단회 날을 정하지 않고 보낸 단회도 지난 단회로 다시 열어 고칠 수 있게 함('last').
-- 다른 단장의 단원이기도 한 단장은 그 단의 공동유무념만 챙김(한 사람이 한 달에 한 가지, dan_gong의 기본 열쇠가 member·ym).
-- 단장에게도 합계만 보이는 것은 그대로입니다. 이미 있는 자료는 건드리지 않습니다.
-- 주의: 9_danhoe.sql이나 21·25·26·27·28번을 다시 실행했다면 이 파일도 다시 실행하세요.
-- 그 단장이 마지막으로 보낸 단회(공동유무념·회화 한 줄·나무 단계). 아래 함수들만 부름
create or replace function public.dan_cur(p_leader uuid) returns jsonb
language sql stable security definer set search_path = public as $$
  with c as (select * from dan_hoe where leader = p_leader and sent_at is not null order by ym desc limit 1),
  m as (select member, since from dan_link where leader = p_leader and kind = 'dan'),
  me as (select p_leader member where not exists (select 1 from dan_link where member = p_leader and kind = 'dan'))  -- 단장 한 사람
  select jsonb_build_object('ym', c.ym, 'line', c.line, 'gong', c.next_gong, 'sent', (coalesce(c.first_at, c.sent_at) at time zone 'Asia/Seoul')::date,
    'next', (select h.day from dan_hoe h where h.leader = p_leader and h.ym > c.ym and h.day is not null order by h.ym limit 1),
    -- 우리 단 나무: 한 사람당 평균 유념 번수가 이른 단계의 시작 값만 줌(합계·평균은 주지 않음). 단계 값은 dan.js의 TR, 사람 수는 tAvg와 같아야 함
    'tree', (select max(t) from unnest(array[0, .01, 1, 3, 6, 10, 14, 18, 23, 28]) t where t <= (
      select coalesce(sum(g.n), 0) from dan_gong g where g.leader = p_leader and g.ym = c.ym and g.member in (select member from m union all select member from me))::numeric
      / greatest((select coalesce(nullif(count(*) filter (where to_char(since, 'YYYY-MM') <= c.ym), 0), count(*)) from m) + (select count(*) from me), 1)))
  from c
$$;
create or replace function public.dan_hoe_me() returns jsonb
language sql stable security definer set search_path = public as $$
  with l as (select dan_my_leader() v)
  select case when (select v from l) is null then null else jsonb_build_object(
    'cur', (select dan_cur(v) from l),
    'top', (select jsonb_build_object('ym', h.ym, 'kind', h.top->>'kind', 'theme', h.top->>'theme', 'day', h.day, 'due', coalesce(h.due, h.day),
            'mine', (select jsonb_build_object('body', t.body, 'news', t.news) from dan_talk t where t.member = auth.uid() and t.leader = h.leader and t.ym = h.ym))
            from dan_hoe h, l where h.leader = l.v and h.top is not null and coalesce(h.due, h.day) >= dan_today() order by coalesce(h.due, h.day) limit 1),
    'days', coalesce((select jsonb_object_agg(h.ym, h.day) from dan_hoe h, l where h.leader = l.v and h.day is not null and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '{}'::jsonb),
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'ym', s.ym, 'src', s.src, 'day', s.day, 'body', s.body, 'title', s.title,
            'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok) order by s.at desc)
            from dan_share s, l where s.member = auth.uid() and s.leader = l.v and s.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)) end
$$;
-- 단장: 내가 보낸 공동유무념(다른 단장의 단원이면 없음)
create or replace function public.dan_gong_lead() returns jsonb
language sql stable security definer set search_path = public as $$ select case when is_leader() and dan_my_leader() is null then dan_cur(auth.uid()) end $$;
create or replace function public.dan_gong_put(p_ym text, p_n int) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid := coalesce(dan_my_leader(), case when is_leader() then auth.uid() end);
begin
  if v is null or p_n < 0 then return; end if;
  insert into dan_gong(member, leader, ym, n) values (auth.uid(), v, p_ym, least(p_n, 100000))
  on conflict (member, ym) do update set n = excluded.n, leader = excluded.leader;
end $$;
create or replace function public.dan_hoe_lead(p_ym text) returns jsonb
language plpgsql stable security definer set search_path = public as $$
declare y text := coalesce(p_ym, dan_next_ym(auth.uid())); r jsonb; p record;
begin
  if not is_leader() then return null; end if;
  select h.ym, h.next_gong into p from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ym < y order by h.ym desc limit 1;
  select jsonb_build_object(
    'v', 28,  -- 앱이 새 칸을 저장할 수 있는 서버인지 아는 표시
    'ym', y,
    'last', (select max(h.ym) from dan_hoe h where h.leader = auth.uid() and h.ym < y and (h.sent_at is not null or h.day < dan_today()) and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')),  -- 지난 단회 상황보고로 가는 길
    'hoe', (select to_jsonb(h) - 'leader' from dan_hoe h where h.leader = auth.uid() and h.ym = y),
    'prev', case when p.ym is null then null else jsonb_build_object('ym', p.ym, 'gong', p.next_gong,
            'n', (select coalesce(sum(g.n), 0) from dan_gong g where g.leader = auth.uid() and g.ym = p.ym
              and (g.member = auth.uid() or exists (select 1 from dan_link l where l.member = g.member and l.leader = g.leader)))) end,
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
revoke all on function public.dan_cur(uuid), public.dan_gong_lead() from public, anon, authenticated;
grant execute on function public.dan_gong_lead() to authenticated;
