-- 단원 매일 화면에도 우리 단 공동유무념 나무가 보이게 합니다. 24_hist.sql 다음에 실행.
-- 단원에게는 나무의 단계만 가고, 우리 단 합계와 누가 몇 번 챙겼는지는 가지 않습니다. 일기는 건드리지 않습니다. 여러 번 Run 해도 괜찮습니다.
-- 주의: 9_danhoe.sql이나 21_gong_first.sql을 다시 실행했다면 이 파일도 다시 실행하세요.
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
    'days', coalesce((select jsonb_object_agg(h.ym, h.day) from dan_hoe h, l where h.leader = l.v and h.day is not null and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '{}'::jsonb),
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'ym', s.ym, 'src', s.src, 'day', s.day, 'body', s.body, 'title', s.title,
            'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok) order by s.at desc)
            from dan_share s, l where s.member = auth.uid() and s.leader = l.v and s.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)) end
$$;
