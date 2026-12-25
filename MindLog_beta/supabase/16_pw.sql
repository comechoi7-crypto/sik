-- MindLog 베타 · 아이디로 가입 · 비밀번호 새로 정해 주기: 잊은 분이 관리자에게 요청 → 관리자가 임시 비밀번호를 만들어 직접 알려 줌 → 들어오면 새 비밀번호를 정함
-- 15_join.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다.
-- 아이디는 서버 안에서 '아이디@comechoi7-crypto.github.io'로 저장한다(실제 메일 주소가 아님). 예전에 이메일로 가입한 분은 그 이메일이 아이디.
create extension if not exists pgcrypto with schema extensions;
alter table public.members add column if not exists pw_ask timestamptz;                   -- 비밀번호를 새로 정해 달라고 한 때
alter table public.members add column if not exists pw_tmp boolean not null default false; -- 임시 비밀번호라 새로 정해야 함

create or replace function public.pw_on() returns boolean language sql stable set search_path = public as $$ select true $$;
-- 로그인 전: 요청. 아이디와 법명이 맞을 때만 남기되, 맞는지 틀린지는 알려 주지 않음
create or replace function public.pw_request(p_id text, p_name text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(btrim(coalesce(p_id, ''))); m members; a uuid;
begin
  if position('@' in e) = 0 then e := e || '@comechoi7-crypto.github.io'; end if;
  select * into m from members where lower(email) = e and btrim(name) = btrim(coalesce(p_name, '')) and btrim(name) <> '' and not barred and not is_admin limit 1;
  if m.user_id is null then return; end if;
  update members set pw_ask = now() where user_id = m.user_id;
  if m.pw_ask is null or m.pw_ask < now() - interval '10 minutes' then
    for a in select user_id from members where is_admin loop
      perform news_add(a, 'link', 'pw' || m.user_id, '비밀번호를 새로 정해 달라는 요청이 왔어요', news_name(m.user_id) || ' 님', 'members');
    end loop;
  end if;
end $$;
-- 로그인한 분: 임시 비밀번호로 들어왔는지, 새로 정함
create or replace function public.pw_me() returns boolean
language sql stable security definer set search_path = public as $$ select coalesce((select pw_tmp from members where user_id = auth.uid()), false) $$;
create or replace function public.pw_done() returns void
language sql security definer set search_path = public as $$ update members set pw_tmp = false, pw_ask = null where user_id = auth.uid() $$;

-- 관리자: 임시 비밀번호 만들기(영문 소문자·숫자 여덟 자리, 헷갈리는 글자 뺌). 돌려준 뒤 서버에는 암호로 바꾼 것만 남음. 관리자 계정에는 쓸 수 없음
create or replace function public.adm_pw(p_user uuid) returns text
language plpgsql security definer set search_path = public, extensions as $$
declare c text := 'abcdefghjkmnpqrstuvwxyz23456789'; b bytea := gen_random_bytes(8); p text := '';
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  if not exists (select 1 from members where user_id = p_user and not is_admin and not barred) then raise exception 'pw_no'; end if;
  for i in 0..7 loop p := p || substr(c, get_byte(b, i) % length(c) + 1, 1); end loop;
  update auth.users set encrypted_password = crypt(p, gen_salt('bf', 10)) where id = p_user;
  if not found then raise exception 'pw_no'; end if;
  update members set pw_tmp = true, pw_ask = null where user_id = p_user;
  return p;
end $$;
create or replace function public.adm_pw_clear(p_user uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update members set pw_ask = null where user_id = p_user;
end $$;
create or replace function public.adm_pw_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when is_admin() then coalesce(jsonb_object_agg(user_id, jsonb_build_object('pw', pw_ask is not null, 'pwtmp', pw_tmp)), '{}'::jsonb) end from members
$$;

do $$ declare f text; begin
  foreach f in array array['pw_me()','pw_done()','adm_pw(uuid)','adm_pw_clear(uuid)','adm_pw_list()'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  foreach f in array array['pw_on()','pw_request(text,text)'] loop
    execute 'revoke all on function public.' || f || ' from public';
    execute 'grant execute on function public.' || f || ' to anon, authenticated';
  end loop;
end $$;
