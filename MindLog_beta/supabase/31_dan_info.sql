-- 단의 이름·종류·중앙과 '이 단 마치기'. 30_salpim.sql 다음에 실행. 여러 번 Run 해도 괜찮습니다.
-- 더하는 것: 단 정보(dan_info, 단장 한 사람에 하나), 마친 단(dan_past, 그 단장만 읽음). 이미 있는 자료는 건드리지 않습니다.
-- 단장이 바뀌면 단원 구성도 모두 바뀌므로 넘겨주는 길은 없음: 마치고 새 단장이 새로 만듦.
-- 주의: 9_danhoe.sql을 다시 실행했다면 이 파일도 다시 실행하세요(dan_link_gone).
create table if not exists public.dan_info (
  leader uuid primary key references auth.users(id) on delete cascade,
  name   text not null default '',
  kind   text not null default '' check (kind in ('', '정단', '항단', '각단', '재가 단')),
  mid    uuid references auth.users(id) on delete set null,   -- 중앙
  since  date not null default (now() at time zone 'Asia/Seoul')::date
);
create table if not exists public.dan_past (
  id     bigserial primary key,
  leader uuid not null references auth.users(id) on delete cascade,
  name   text not null default '',
  kind   text not null default '',
  from_d date,
  to_d   date not null default (now() at time zone 'Asia/Seoul')::date,
  n      int not null default 0,        -- 단원 수(이름은 남기지 않음)
  hoes   jsonb not null default '[]'    -- 단회 날짜·장소·주제·상황보고·공동유무념·회화 한 줄
);
create index if not exists dan_past_leader on public.dan_past(leader);
alter table public.dan_info enable row level security;
alter table public.dan_past enable row level security;
revoke all on public.dan_info, public.dan_past from anon, authenticated;
-- 연결이 끊기면 그 단장에게 올린 글, 횟수, 단회에 가져온 글도 지움(가져온 글은 이제 함께 지움)
create or replace function public.dan_link_gone() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from dan_share where member = old.member and leader = old.leader;
  delete from dan_gong where member = old.member and leader = old.leader;
  delete from dan_talk where member = old.member and leader = old.leader;
  update dan_info set mid = null where leader = old.leader and mid = old.member;
  return old;
end $$;
-- 내가 이끄는 단(mine, 단장만)과 내가 단원으로 있는 단(up)
create or replace function public.dan_info_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'mine', case when is_leader() then coalesce((select jsonb_build_object('name', i.name, 'kind', i.kind, 'mid', i.mid) from dan_info i where i.leader = auth.uid()), '{"name":"","kind":"","mid":null}'::jsonb)
      || jsonb_build_object('past', coalesce((select jsonb_agg(jsonb_build_object('id', p.id, 'name', p.name, 'kind', p.kind, 'from', p.from_d, 'to', p.to_d, 'n', p.n) order by p.id desc) from dan_past p where p.leader = auth.uid()), '[]'::jsonb)) end,
    'up', (select jsonb_build_object('name', i.name, 'kind', i.kind) from dan_info i where i.leader = dan_my_leader()))
$$;
create or replace function public.dan_info_put(p jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_leader() then raise exception 'not_leader'; end if;
  insert into dan_info(leader) values (auth.uid()) on conflict do nothing;
  update dan_info set
    name = case when p ? 'name' then left(btrim(p->>'name'), 40) else name end,
    kind = case when p ? 'kind' then p->>'kind' else kind end,
    mid  = case when p ? 'mid' then (select l.member from dan_link l where l.leader = auth.uid() and l.kind = 'dan' and l.member::text = p->>'mid') else mid end
  where leader = auth.uid();
end $$;
create or replace function public.dan_past_get(p_id bigint) returns jsonb
language sql stable security definer set search_path = public as $$ select hoes from dan_past where id = p_id and leader = auth.uid() $$;
-- 이 단 마치기: 단회 기록만 dan_past에 남기고 단원과의 연결과 나눈 글을 지움. 한 번에 모두 되거나 모두 안 됨
create or replace function public.dan_end() returns void
language plpgsql security definer set search_path = public as $$
declare u uuid := auth.uid(); i dan_info; m uuid; c int; t text;
begin
  if not is_leader() then raise exception 'not_leader'; end if;
  select * into i from dan_info where leader = u;
  select count(*) into c from dan_link where leader = u and kind = 'dan';
  if c = 0 and not exists (select 1 from dan_hoe where leader = u) then raise exception 'empty_dan'; end if;
  insert into dan_past(leader, name, kind, from_d, n, hoes) values (u, coalesce(i.name, ''), coalesce(i.kind, ''),
    least(i.since, (select min(since) from dan_link where leader = u and kind = 'dan')), c,
    coalesce((select jsonb_agg(jsonb_build_object('ym', h.ym, 'day', h.day, 'place', h.place, 'theme', h.theme, 'rep', h.rep, 'gong', h.next_gong, 'line', h.line) order by h.ym desc) from dan_hoe h where h.leader = u), '[]'::jsonb));
  t := coalesce(nullif(i.name, ''), '우리 단');
  for m in select member from dan_link where leader = u and kind = 'dan' loop
    perform news_add(m, 'moon-dan', 'danend', '‘' || t || '’의 편성을 마쳤어요', '단장님과의 연결이 끝났습니다. 내 일기는 그대로 있습니다', 'daily');
  end loop;
  delete from dan_link where leader = u and kind = 'dan';
  delete from dan_talk where leader = u;
  delete from dan_share where leader = u;
  delete from dan_gong where leader = u;
  delete from dan_hoe where leader = u;
  delete from dan_code where leader = u;   -- 예전 초대 링크는 더 쓸 수 없음
  delete from dan_inv where leader = u;
  delete from dan_info where leader = u;
end $$;
revoke all on function public.dan_info_me(), public.dan_info_put(jsonb), public.dan_past_get(bigint), public.dan_end() from public, anon, authenticated;
grant execute on function public.dan_info_me(), public.dan_info_put(jsonb), public.dan_past_get(bigint), public.dan_end() to authenticated;
