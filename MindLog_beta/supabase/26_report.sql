-- 단회 상황보고와 준비한 감정. 25_tree.sql 다음에 실행. 여러 번 Run 해도 괜찮습니다.
-- 더하는 것: 단회에 장소·불참·상황보고 칸, 단회에 올라온 글에 단장이 준비한 감정 칸. 모두 그 단장만 읽고 씁니다(단원에게 가는 dan_hoe_me에는 넣지 않음).
-- '나온 이야기'는 말로 길게 적을 수 있게 6만 자까지 받습니다. 이미 있는 자료는 건드리지 않습니다.
-- 주의: 9_danhoe.sql을 다시 실행했다면 21·25번과 이 파일도 다시 실행하세요.
alter table public.dan_hoe add column if not exists place text not null default '';  -- 장소
alter table public.dan_hoe add column if not exists away  text not null default '';  -- 불참한 단원 id(쉼표로 이음)
alter table public.dan_hoe add column if not exists rep   text not null default '';  -- 상황보고
alter table public.dan_share add column if not exists gam    text not null default '';  -- 단장이 준비한 감정
alter table public.dan_share add column if not exists gam_at timestamptz;               -- 단원에게 보낸 때
create or replace function public.dan_hoe_save(p_ym text, p jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_leader() or p_ym !~ '^\d{4}-\d{2}$' then raise exception 'not_leader'; end if;
  insert into dan_hoe(leader, ym) values (auth.uid(), p_ym) on conflict do nothing;
  update dan_hoe set
    day       = case when p ? 'day' then nullif(p->>'day', '')::date else day end,
    theme     = case when p ? 'theme' then left(btrim(p->>'theme'), 200) else theme end,
    say       = case when p ? 'say' then left(btrim(p->>'say'), 2000) else say end,
    talk      = case when p ? 'talk' then left(btrim(p->>'talk'), 60000) else talk end,
    next_gong = case when p ? 'next_gong' then left(btrim(p->>'next_gong'), 100) else next_gong end,
    line      = case when p ? 'line' then left(btrim(p->>'line'), 300) else line end,
    place     = case when p ? 'place' then left(btrim(p->>'place'), 100) else place end,
    away      = case when p ? 'away' then left(p->>'away', 2000) else away end,
    rep       = case when p ? 'rep' then left(btrim(p->>'rep'), 6000) else rep end,
    ask       = case when p ? 'ask' then left(btrim(p->>'ask'), 300) else ask end
  where leader = auth.uid() and ym = p_ym;
end $$;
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
            'title', s.title, 'note', s.note, 'pick', s.pick, 'why', s.why, 'rec', s.rec, 'ok', s.ok, 'gam', s.gam, 'gam_at', s.gam_at) order by s.at)
            from dan_share s join dan_link l on l.member = s.member and l.leader = s.leader join members m on m.user_id = s.member
            where s.leader = auth.uid() and s.ym = y), '[]'::jsonb),
    'asks', coalesce((select jsonb_agg(jsonb_build_object('ym', h.ym, 'day', coalesce(h.day, (h.sent_at at time zone 'Asia/Seoul')::date), 'ask', h.ask) order by h.ym desc)
            from dan_hoe h where h.leader = auth.uid() and h.sent_at is not null and h.ask <> '' and h.ym >= to_char(dan_today() - interval '2 month', 'YYYY-MM')), '[]'::jsonb)
  ) into r;
  return r;
end $$;
create or replace function public.dan_gam(p_id bigint, p_text text, p_sent boolean) returns void
language sql security definer set search_path = public as $$
  update dan_share set gam = left(btrim(p_text), 1000), gam_at = case when p_sent then now() else gam_at end
  where id = p_id and leader = auth.uid() and is_leader()
$$;
revoke all on function public.dan_gam(bigint, text, boolean) from public, anon;
grant execute on function public.dan_gam(bigint, text, boolean) to authenticated;
