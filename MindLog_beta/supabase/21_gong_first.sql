-- 같은 달에 고쳐 다시 보내도 공동유무념 번수는 처음 보낸 날부터 이어서 셉니다. 9_danhoe.sql 다음에 실행.
-- 주의: 9_danhoe.sql을 다시 실행하면 예전으로 돌아가니, 그때는 이 파일도 다시 실행하세요.
alter table public.dan_hoe add column if not exists first_at timestamptz; -- 처음 보낸 때
create or replace function public.dan_hoe_me() returns jsonb
language sql stable security definer set search_path = public as $$
  with l as (select dan_my_leader() v), c as (
    select h.* from dan_hoe h, l where h.leader = l.v and h.sent_at is not null order by h.ym desc limit 1)
  select case when (select v from l) is null then null else jsonb_build_object(
    'cur', (select jsonb_build_object('ym', c.ym, 'line', c.line, 'gong', c.next_gong, 'sent', (coalesce(c.first_at, c.sent_at) at time zone 'Asia/Seoul')::date,
            'next', (select h.day from dan_hoe h, l where h.leader = l.v and h.ym > c.ym and h.day is not null order by h.ym limit 1)) from c),
    'days', coalesce((select jsonb_object_agg(h.ym, h.day) from dan_hoe h, l where h.leader = l.v and h.day is not null and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '{}'::jsonb),
    'shares', coalesce((select jsonb_agg(jsonb_build_object('id', s.id, 'ym', s.ym, 'src', s.src, 'day', s.day, 'body', s.body, 'title', s.title,
            'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok) order by s.at desc)
            from dan_share s, l where s.member = auth.uid() and s.leader = l.v and s.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)) end
$$;
create or replace function public.dan_hoe_send(p_ym text) returns void
language sql security definer set search_path = public as $$
  update dan_hoe set first_at = coalesce(first_at, sent_at, now()), sent_at = now() where leader = auth.uid() and ym = p_ym and is_leader()
$$
