-- MindLog 베타 · 우리 단: 단장 지정 → 초대 → 수락 → 함께 보기 → 한마디 (SQL Editor에 붙여 넣고 Run)
-- 단장은 단원의 일기 원본(diaries)을 볼 수 없다. 단원의 앱이 '나누기로 한 것'만 골라 dan_link.data에 따로 올리고, 단장은 그것만 본다.
-- 표에는 정책이 없어 직접 읽고 쓸 수 없고, 아래 함수로만 다룬다. 여러 번 Run 해도 괜찮다.
alter table public.members add column if not exists is_leader boolean not null default false;

create table if not exists public.dan_code (
  leader uuid primary key references auth.users(id) on delete cascade,
  code   text not null unique
);
create table if not exists public.dan_link (
  member uuid primary key references auth.users(id) on delete cascade,   -- 한 사람은 한 단장과만 연결
  leader uuid not null references auth.users(id) on delete cascade,
  scope  int  not null check (scope in (1, 2)),                          -- 1 공부 나누기, 2 계문까지 나누기
  since  date not null default (now() at time zone 'Asia/Seoul')::date,  -- 연결한 날부터의 기록만 올림
  data   jsonb,
  at     timestamptz
);
create index if not exists dan_link_leader on public.dan_link(leader);
create table if not exists public.dan_note (
  id     bigserial primary key,
  leader uuid not null references auth.users(id) on delete cascade,
  member uuid not null references auth.users(id) on delete cascade,
  day    date not null,
  body   text not null,
  seen   boolean not null default false,
  at     timestamptz not null default now()
);
create index if not exists dan_note_member on public.dan_note(member, day);
alter table public.dan_code enable row level security;
alter table public.dan_link enable row level security;
alter table public.dan_note enable row level security;

create or replace function public.is_leader() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select is_leader from members where user_id = auth.uid()), false)
$$;

-- 내 쪽 화면에 필요한 것: 단장인지, 나를 봐 주는 단장, 받은 한마디
create or replace function public.dan_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'leader', is_leader(), 'admin', is_admin(),
    'link', (select jsonb_build_object('name', m.name, 'scope', l.scope, 'since', l.since)
             from dan_link l join members m on m.user_id = l.leader where l.member = auth.uid()),
    'notes', coalesce((select jsonb_agg(x order by x.at) from
             (select n.id, n.day, n.body, n.seen, n.at, m.name from dan_note n join members m on m.user_id = n.leader
              where n.member = auth.uid() order by n.at desc limit 100) x), '[]'::jsonb))
$$;

-- 단장: 초대 부호(p_new면 새로 만들어 예전 링크를 못 쓰게 함)
create or replace function public.dan_invite(p_new boolean) returns text
language plpgsql security definer set search_path = public as $$
declare c text;
begin
  if not is_leader() then raise exception 'not_leader'; end if;
  if p_new then delete from dan_code where leader = auth.uid(); end if;
  select code into c from dan_code where leader = auth.uid();
  if c is null then
    c := substr(replace(gen_random_uuid()::text, '-', ''), 1, 20);
    insert into dan_code(leader, code) values (auth.uid(), c);
  end if;
  return c;
end $$;

-- 초대받은 사람: 누구의 초대인지 보고(이름만), 범위를 골라 수락
create or replace function public.dan_peek(p_code text) returns text
language sql stable security definer set search_path = public as $$
  select m.name from dan_code c join members m on m.user_id = c.leader
  where auth.uid() is not null and c.code = p_code and m.is_leader
$$;
create or replace function public.dan_join(p_code text, p_scope int) returns void
language plpgsql security definer set search_path = public as $$
declare v uuid;
begin
  if auth.uid() is null then raise exception 'login'; end if;
  select c.leader into v from dan_code c join members m on m.user_id = c.leader where c.code = p_code and m.is_leader;
  if v is null then raise exception 'bad_code'; end if;
  if v = auth.uid() then raise exception 'self'; end if;
  if exists (select 1 from dan_link where member = auth.uid()) then raise exception 'already'; end if;
  insert into dan_link(member, leader, scope) values (auth.uid(), v, p_scope);
end $$;

-- 단원: 범위를 바꾸면 올려 둔 것을 먼저 비움(좁힐 때 계문이 남지 않게). 끊으면 올려 둔 것도 함께 지워짐
create or replace function public.dan_scope(p_scope int) returns void
language sql security definer set search_path = public as $$
  update dan_link set scope = p_scope, data = null, at = null where member = auth.uid()
$$;
create or replace function public.dan_leave() returns void
language sql security definer set search_path = public as $$
  delete from dan_link where member = auth.uid()
$$;
create or replace function public.dan_put(p_scope int, p_data jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  if octet_length(p_data::text) > 500000 then raise exception 'too_big'; end if;
  -- 범위가 그 사이 바뀌었으면 받지 않음
  update dan_link set data = p_data, at = now() where member = auth.uid() and scope = p_scope;
end $$;
create or replace function public.dan_seen(p_day date) returns void
language sql security definer set search_path = public as $$
  update dan_note set seen = true where member = auth.uid() and day = p_day and not seen
$$;

-- 단장: 우리 단, 한마디, 연결 끊기
create or replace function public.dan_mates() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', l.member, 'name', m.name, 'scope', l.scope, 'since', l.since, 'data', l.data, 'at', l.at,
    'notes', coalesce((select jsonb_agg(jsonb_build_object('id', n.id, 'day', n.day, 'body', n.body) order by n.at)
                       from dan_note n where n.member = l.member and n.leader = l.leader and n.day >= l.since), '[]'::jsonb)) order by m.name), '[]'::jsonb)
  from dan_link l join members m on m.user_id = l.member
  where l.leader = auth.uid() and is_leader()
$$;
create or replace function public.dan_say(p_member uuid, p_day date, p_body text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if btrim(p_body) = '' then return; end if;
  if not is_leader() or not exists (select 1 from dan_link where member = p_member and leader = auth.uid()) then raise exception 'not_linked'; end if;
  insert into dan_note(leader, member, day, body) values (auth.uid(), p_member, p_day, left(btrim(p_body), 1000));
end $$;
create or replace function public.dan_unsay(p_id bigint) returns void
language sql security definer set search_path = public as $$
  delete from dan_note where id = p_id and leader = auth.uid()
$$;
create or replace function public.dan_drop(p_member uuid) returns void
language sql security definer set search_path = public as $$
  delete from dan_link where member = p_member and leader = auth.uid()
$$;

-- 관리자: 가입자 목록과 단장 지정. 해제하면 초대 부호와 연결이 지워짐
create or replace function public.dan_members() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when is_admin() then coalesce(jsonb_agg(jsonb_build_object('id', m.user_id, 'name', m.name, 'email', m.email, 'leader', m.is_leader,
    'at', m.created_at, 'n', (select count(*) from dan_link l where l.leader = m.user_id)) order by m.created_at desc), '[]'::jsonb) else '[]'::jsonb end
  from members m
$$;
create or replace function public.dan_set_leader(p_user uuid, p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update members set is_leader = p_on where user_id = p_user;
  if not p_on then
    delete from dan_code where leader = p_user;
    delete from dan_link where leader = p_user;
  end if;
end $$;

do $$ declare f text; begin
  foreach f in array array['is_leader()','dan_me()','dan_invite(boolean)','dan_peek(text)','dan_join(text,int)','dan_scope(int)','dan_leave()','dan_put(int,jsonb)',
    'dan_seen(date)','dan_mates()','dan_say(uuid,date,text)','dan_unsay(bigint)','dan_drop(uuid)','dan_members()','dan_set_leader(uuid,boolean)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
end $$;
