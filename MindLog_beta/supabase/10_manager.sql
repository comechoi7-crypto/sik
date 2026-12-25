-- MindLog 베타 · 일기 매니저: 받아 보기 신청 → 관리자가 짝지음 → 함께 보기·한마디, 매니저 해 보기 지원 → 관리자 검토
-- 8_dan.sql, 9_danhoe.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다. (8·9를 다시 Run 했으면 이 파일도 다시 Run)
-- 매니저 연결은 dan_link에 kind='mgr'로 함께 둔다. 한 사람은 단장이든 매니저든 한 분과만 연결되고, 단장 초대를 수락하면 매니저 연결은 끝난다.
alter table public.members add column if not exists is_manager boolean not null default false;
alter table public.members add column if not exists mgr_max int not null default 3;
alter table public.members add column if not exists mgr_intro text not null default '';
alter table public.dan_link add column if not exists kind text not null default 'dan' check (kind in ('dan', 'mgr'));
alter table public.dan_note add column if not exists kind text not null default 'dan';

create table if not exists public.mgr_want (            -- 매니저를 기다리는 분
  member uuid primary key references auth.users(id) on delete cascade,
  scope  int not null check (scope in (1, 2)),
  at     timestamptz not null default now()
);
create table if not exists public.mgr_app (             -- 매니저 해 보기 지원서
  member uuid primary key references auth.users(id) on delete cascade,
  church text not null default '', rec text not null default '', recword text not null default '',
  max    int  not null default 2 check (max between 1 and 3),
  why    text not null default '', intro text not null default '', a1 text not null default '', a2 text not null default '',
  data   jsonb,                                         -- 검토용 최근 30일 일기 사본(계문 없음). 승인하거나 돌려보내면 지움
  status text not null default 'wait' check (status in ('wait', 'hold', 'no', 'ok')),
  memo   text not null default '',                      -- 관리자만 봄
  at     timestamptz not null default now()
);
alter table public.mgr_want enable row level security;
alter table public.mgr_app enable row level security;

create or replace function public.is_manager() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select is_manager from members where user_id = auth.uid()), false)
$$;

create or replace function public.dan_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'leader', is_leader(), 'admin', is_admin(), 'manager', is_manager(),
    'want', (select scope from mgr_want where member = auth.uid()),
    'app', (select status from mgr_app where member = auth.uid()),
    'link', (select jsonb_build_object('name', m.name, 'scope', l.scope, 'since', l.since, 'kind', l.kind, 'intro', case when l.kind = 'mgr' then m.mgr_intro else '' end)
             from dan_link l join members m on m.user_id = l.leader where l.member = auth.uid()),
    'notes', coalesce((select jsonb_agg(x order by x.at) from
             (select n.id, n.day, n.body, n.seen, n.at, n.kind, m.name from dan_note n join members m on m.user_id = n.leader
              where n.member = auth.uid() order by n.at desc limit 100) x), '[]'::jsonb))
$$;
create or replace function public.dan_join(p_code text, p_scope int) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  select c.leader into v from dan_code c join members m on m.user_id = c.leader where c.code = p_code and m.is_leader;
  if v is null then raise exception 'bad_code'; end if;
  if v = auth.uid() then raise exception 'self'; end if;
  if exists (select 1 from dan_link where member = auth.uid() and kind = 'dan') then raise exception 'already'; end if;
  delete from dan_link where member = auth.uid() and kind = 'mgr';
  delete from mgr_want where member = auth.uid();
  insert into dan_link(member, leader, scope) values (auth.uid(), v, p_scope);
end $$;
create or replace function public.dan_mates() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', l.member, 'name', m.name, 'kind', l.kind, 'scope', l.scope, 'since', l.since, 'data', l.data, 'at', l.at,
    'notes', coalesce((select jsonb_agg(jsonb_build_object('id', n.id, 'day', n.day, 'body', n.body) order by n.at)
                       from dan_note n where n.member = l.member and n.leader = l.leader and n.day >= l.since), '[]'::jsonb)) order by m.name), '[]'::jsonb)
  from dan_link l join members m on m.user_id = l.member
  where l.leader = auth.uid() and case l.kind when 'dan' then is_leader() else is_manager() end
$$;
create or replace function public.dan_say(p_member uuid, p_day date, p_body text) returns void
language plpgsql security definer set search_path = public as $$
declare k text;
begin
  if btrim(p_body) = '' then return; end if;
  select kind into k from dan_link where member = p_member and leader = auth.uid();
  if k is null or not (case k when 'dan' then is_leader() else is_manager() end) then raise exception 'not_linked'; end if;
  insert into dan_note(leader, member, day, body, kind) values (auth.uid(), p_member, p_day, left(btrim(p_body), 1000), k);
end $$;
-- 단회는 단장과 연결된 분만
create or replace function public.dan_my_leader() returns uuid
language sql stable security definer set search_path = public as $$ select leader from dan_link where member = auth.uid() and kind = 'dan' $$;
create or replace function public.dan_rec(p_member uuid, p_src text, p_day date, p_body text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_leader() or not exists (select 1 from dan_link where member = p_member and leader = auth.uid() and kind = 'dan') then raise exception 'not_linked'; end if;
  if exists (select 1 from dan_share where member = p_member and leader = auth.uid() and src = p_src and day = p_day and body = left(btrim(p_body), 4000)) then return; end if;
  insert into dan_share(leader, member, ym, src, day, body, rec, ok) values (auth.uid(), p_member, dan_next_ym(auth.uid()), p_src, p_day, left(btrim(p_body), 4000), true, 0);
end $$;
create or replace function public.dan_members() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when is_admin() then coalesce(jsonb_agg(jsonb_build_object('id', m.user_id, 'name', m.name, 'email', m.email, 'leader', m.is_leader, 'manager', m.is_manager,
    'at', m.created_at, 'n', (select count(*) from dan_link l where l.leader = m.user_id and l.kind = 'dan'),
    'mn', (select count(*) from dan_link l where l.leader = m.user_id and l.kind = 'mgr')) order by m.created_at desc), '[]'::jsonb) else '[]'::jsonb end
  from members m
$$;
create or replace function public.dan_set_leader(p_user uuid, p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update members set is_leader = p_on where user_id = p_user;
  if not p_on then
    delete from dan_code where leader = p_user;
    delete from dan_link where leader = p_user and kind = 'dan';
  end if;
end $$;

-- 받아 보기: 한 번만 신청하면 짝이 지어진 뒤 저절로 함께 보임
create or replace function public.mgr_want_set(p_scope int) returns void
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if exists (select 1 from dan_link where member = auth.uid()) then raise exception 'linked'; end if;
  insert into mgr_want(member, scope) values (auth.uid(), p_scope) on conflict (member) do update set scope = excluded.scope;
end $$;
create or replace function public.mgr_want_del() returns void
language sql security definer set search_path = public as $$ delete from mgr_want where member = auth.uid() $$;

-- 해 보기: 지원서와 검토용 일기 사본
create or replace function public.mgr_apply(p jsonb, p_data jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'login'; end if;
  if is_manager() then return; end if;
  if octet_length(p_data::text) > 500000 then raise exception 'too_big'; end if;
  delete from mgr_app where member = auth.uid();
  insert into mgr_app(member, church, rec, recword, max, why, intro, a1, a2, data) values (auth.uid(),
    left(btrim(coalesce(p->>'church', '')), 60), left(btrim(coalesce(p->>'rec', '')), 60), left(btrim(coalesce(p->>'recword', '')), 300),
    greatest(1, least(3, coalesce((p->>'max')::int, 2))), left(btrim(coalesce(p->>'why', '')), 1000), left(btrim(coalesce(p->>'intro', '')), 100),
    left(btrim(coalesce(p->>'a1', '')), 1000), left(btrim(coalesce(p->>'a2', '')), 1000), p_data);
end $$;
create or replace function public.mgr_apply_del() returns void
language sql security definer set search_path = public as $$ delete from mgr_app where member = auth.uid() and status <> 'ok' $$;

-- 관리자: 기다리는 분, 후보, 매니저, 연결된 분
create or replace function public.mgr_board() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when not is_admin() then null else jsonb_build_object(
    'wait', coalesce((select jsonb_agg(jsonb_build_object('id', w.member, 'name', m.name, 'scope', w.scope, 'at', w.at) order by w.at) from mgr_want w join members m on m.user_id = w.member), '[]'::jsonb),
    'apps', coalesce((select jsonb_agg(to_jsonb(a) || jsonb_build_object('name', m.name) order by a.at) from mgr_app a join members m on m.user_id = a.member where a.status in ('wait', 'hold')), '[]'::jsonb),
    'mgrs', coalesce((select jsonb_agg(jsonb_build_object('id', m.user_id, 'name', m.name, 'max', m.mgr_max, 'n', (select count(*) from dan_link l where l.leader = m.user_id and l.kind = 'mgr')) order by m.name) from members m where m.is_manager), '[]'::jsonb),
    'links', coalesce((select jsonb_agg(jsonb_build_object('id', l.member, 'name', a.name, 'mgr', b.name, 'since', l.since) order by l.since desc) from dan_link l join members a on a.user_id = l.member join members b on b.user_id = l.leader where l.kind = 'mgr'), '[]'::jsonb)) end
$$;
create or replace function public.mgr_decide(p_user uuid, p_status text, p_memo text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update mgr_app set status = p_status, memo = left(coalesce(p_memo, ''), 1000), data = case when p_status = 'hold' then data end where member = p_user and p_status in ('hold', 'no', 'ok');
  if p_status = 'ok' then
    update members m set is_manager = true, mgr_max = a.max, mgr_intro = a.intro from mgr_app a where a.member = p_user and m.user_id = p_user;
  end if;
end $$;
create or replace function public.mgr_match(p_member uuid, p_mgr uuid) returns void
language plpgsql security definer set search_path = public as $$
declare s int; x int;
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  if p_member = p_mgr then raise exception 'same'; end if;
  select scope into s from mgr_want where member = p_member;
  if s is null then raise exception 'no_want'; end if;
  select mgr_max into x from members where user_id = p_mgr and is_manager for update;
  if x is null or (select count(*) from dan_link where leader = p_mgr and kind = 'mgr') >= x then raise exception 'full'; end if;
  insert into dan_link(member, leader, scope, kind) values (p_member, p_mgr, s, 'mgr');
  delete from mgr_want where member = p_member;
end $$;
create or replace function public.mgr_unmatch(p_member uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  delete from dan_link where member = p_member and kind = 'mgr';
end $$;
-- 관리자가 바로 지정하거나 해제. 해제하면 맡던 분은 다시 기다리는 줄로
create or replace function public.mgr_set(p_user uuid, p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update members set is_manager = p_on where user_id = p_user;
  if not p_on then
    insert into mgr_want(member, scope) select member, scope from dan_link where leader = p_user and kind = 'mgr' on conflict do nothing;
    delete from dan_link where leader = p_user and kind = 'mgr';
    delete from mgr_app where member = p_user;
  end if;
end $$;

do $$ declare f text; begin
  foreach f in array array['is_manager()','dan_me()','dan_join(text,int)','dan_mates()','dan_say(uuid,date,text)','dan_my_leader()','dan_rec(uuid,text,date,text)','dan_members()',
    'dan_set_leader(uuid,boolean)','mgr_want_set(int)','mgr_want_del()','mgr_apply(jsonb,jsonb)','mgr_apply_del()','mgr_board()','mgr_decide(uuid,text,text)',
    'mgr_match(uuid,uuid)','mgr_unmatch(uuid)','mgr_set(uuid,boolean)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
end $$;
