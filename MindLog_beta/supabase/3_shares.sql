-- MindLog 베타 · 이달의 일기 (SQL Editor에 통째로 붙여 넣고 Run)
-- 본인이 동의하고 낸 정기일기를 가입자 모두가 함께 읽는다.
-- 표는 아래 세 함수로만 읽고 쓴다(다른 사람에게 누가 냈는지 user_id가 보이지 않게).

create table if not exists public.shares (
  id      text primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  t       text,                         -- c: 있었던 일과 내 대처, g: 알아진 것
  body    text not null,
  m       text,                         -- 예: 원기 111년 12월
  nm      text not null default '',     -- 법명을 밝히고 냈을 때만(가입 때 적은 법명)
  at      timestamptz not null default now()
);
alter table public.shares enable row level security;  -- 정책 없음: 직접 읽고 쓰기는 막고 함수로만

-- 읽기: 로그인한 사람 모두. 내 글인지(mine)만 알려 주고 user_id는 내보내지 않음
create or replace function public.list_shares()
returns table(id text, t text, body text, m text, nm text, at double precision, mine boolean)
language sql stable security definer set search_path = public as $$
  select s.id, s.t, s.body, s.m, s.nm, extract(epoch from s.at) * 1000, s.user_id = auth.uid()
  from public.shares s
  where auth.uid() is not null
  order by s.at desc
  limit 300
$$;

-- 내기: 법명을 밝히면 members의 법명을 넣음(화면에서 다른 이름을 넣을 수 없게)
create or replace function public.add_share(p_id text, p_t text, p_text text, p_m text, p_named boolean)
returns void
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'login'; end if;
  insert into public.shares(id, user_id, t, body, m, nm)
  values (p_id, auth.uid(), p_t, left(p_text, 3000), p_m,
          case when p_named then coalesce((select name from public.members where user_id = auth.uid()), '') else '' end);
end $$;

-- 거두기·내리기: 본인 글은 본인이, 관리자는 모든 글을
create or replace function public.del_share(p_id text)
returns void
language plpgsql security definer set search_path = public as $$
begin
  delete from public.shares where id = p_id and (user_id = auth.uid() or public.is_admin());
end $$;

revoke all on function public.list_shares() from public, anon;
revoke all on function public.add_share(text, text, text, text, boolean) from public, anon;
revoke all on function public.del_share(text) from public, anon;
grant execute on function public.list_shares() to authenticated;
grant execute on function public.add_share(text, text, text, text, boolean) to authenticated;
grant execute on function public.del_share(text) to authenticated;
