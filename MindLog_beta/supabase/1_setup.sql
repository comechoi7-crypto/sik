-- MindLog 베타 · Supabase 준비 (SQL Editor에 통째로 붙여 넣고 Run)
-- 단원(members), 일기(diaries), AI 사용 횟수(ai_usage) 세 표를 만든다.

create table if not exists public.members (
  user_id   uuid primary key references auth.users(id) on delete cascade,
  email     text,
  name      text,
  approved  boolean not null default false,  -- 관리자가 체크해야 AI 감정을 쓸 수 있음
  is_admin  boolean not null default false,  -- 관리자: 모든 일기 열람
  created_at timestamptz not null default now()
);

create table if not exists public.diaries (
  user_id    uuid primary key references auth.users(id) on delete cascade,
  data       jsonb not null default '{}'::jsonb,  -- 시범판의 저장 내용(일기·프로필)을 그대로 담음
  updated_at timestamptz not null default now()
);

create table if not exists public.ai_usage (
  user_id uuid references auth.users(id) on delete cascade,
  day     date not null default current_date,
  n       int  not null default 0,
  primary key (user_id, day)
);

-- 가입하면 members에 한 줄이 저절로 생김(법명은 가입할 때 적은 값)
create or replace function public.on_signup() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into public.members(user_id, email, name)
  values (new.id, new.email, coalesce(new.raw_user_meta_data->>'name', ''))
  on conflict do nothing;
  return new;
end $$;
drop trigger if exists on_signup on auth.users;
create trigger on_signup after insert on auth.users
  for each row execute function public.on_signup();

create or replace function public.is_admin() returns boolean
language sql stable security definer set search_path = public as $$
  select coalesce((select is_admin from public.members where user_id = auth.uid()), false)
$$;

alter table public.members  enable row level security;
alter table public.diaries  enable row level security;
alter table public.ai_usage enable row level security;

-- 본인 것은 본인이, 관리자는 전부 볼 수 있음
drop policy if exists m_read on public.members;
create policy m_read on public.members for select using (user_id = auth.uid() or public.is_admin());

drop policy if exists d_read on public.diaries;
create policy d_read on public.diaries for select using (user_id = auth.uid() or public.is_admin());
drop policy if exists d_ins on public.diaries;
create policy d_ins on public.diaries for insert with check (user_id = auth.uid());
drop policy if exists d_upd on public.diaries;
create policy d_upd on public.diaries for update using (user_id = auth.uid()) with check (user_id = auth.uid());

drop policy if exists u_read on public.ai_usage;
create policy u_read on public.ai_usage for select using (user_id = auth.uid() or public.is_admin());
-- ai_usage 쓰기와 members 승인 변경은 AI 함수(서비스 키)와 대시보드에서만 함
