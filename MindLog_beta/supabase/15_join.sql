-- MindLog 베타 · 가입 승인과 로그인 막기: 새로 가입한 분은 관리자가 승인해야 서버 저장·AI 감정·이달의 일기·연결을 씀. 그 전에는 로그인하지 않은 것과 같음
-- 14_admin.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다. -- 로그인 막기(members.barred): 관리자가 막은 계정은 로그인할 수 없고 맺은 연결도 끊김. 서버에 쓴 일기는 지우지 않음
-- (1_setup·3_shares·14_admin을 다시 Run 했으면 이 파일도 다시 Run)
-- 지금까지 가입한 분은 처음 Run 할 때 모두 승인된 것으로 둔다(church 칸이 아직 없을 때 한 번만).
do $$ begin
  if not exists (select 1 from information_schema.columns where table_schema = 'public' and table_name = 'members' and column_name = 'church') then
    alter table public.members add column church text not null default '';
    update public.members set approved = true;
  end if;
end $$;
alter table public.members alter column approved set default false;
update public.members set approved = false where barred;   -- 막은 분은 승인도 거둔 것으로(AI 감정도 막힘)

create or replace function public.is_ok() returns boolean
language sql stable security definer set search_path = public as $$ select coalesce((select approved and not barred from members where user_id = auth.uid()), auth.uid() is not null) $$;

-- 가입하면 members에 한 줄. 단장 초대 링크로 온 분은 바로 승인, 나머지는 관리자에게 알림
create or replace function public.on_signup() returns trigger
language plpgsql security definer set search_path = public as $$
declare v boolean := false; a uuid;
begin
  begin v := exists (select 1 from dan_code where code = new.raw_user_meta_data->>'dan'); exception when others then v := false; end;
  insert into public.members(user_id, email, name, church, approved)
  values (new.id, new.email, coalesce(new.raw_user_meta_data->>'name', ''), left(coalesce(new.raw_user_meta_data->>'church', ''), 60), coalesce(v, false))
  on conflict do nothing;
  if not coalesce(v, false) then
    begin
      for a in select user_id from members where is_admin loop
        perform news_add(a, 'link', 'join' || new.id, '새 가입 신청이 들어왔어요', concat_ws(' · ', news_name(new.id) || ' 님', nullif(btrim(new.raw_user_meta_data->>'church'), '')), 'members');
      end loop;
    exception when others then null; end;
  end if;
  return new;
end $$;

-- 가입 창: 승인제가 켜져 있는지(로그인 전에 물어봄)
create or replace function public.join_on() returns boolean language sql stable set search_path = public as $$ select true $$;
-- 신청한 분: 내 상태(gone: 신청이 닫혀 계정이 없음), 초대 링크로 승인, 신청 취소
create or replace function public.join_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when not exists (select 1 from auth.users where id = auth.uid()) then '{"ok":false,"gone":true}'::jsonb
    else coalesce((select jsonb_build_object('ok', approved and not barred, 'blocked', barred, 'name', name, 'church', church, 'email', email) from members where user_id = auth.uid()), '{"ok":true}'::jsonb) end
$$;
create or replace function public.join_code(p_code text) returns boolean
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from dan_code where code = p_code) then return false; end if;
  update members set approved = true where user_id = auth.uid() and not barred;
  return found;
end $$;
create or replace function public.join_cancel() returns void
language sql security definer set search_path = public as $$
  delete from auth.users u where u.id = auth.uid() and exists (select 1 from members where user_id = u.id and not approved and not barred and not is_admin)
$$;

-- 관리자
create or replace function public.adm_join() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when is_admin() then coalesce(jsonb_object_agg(user_id, jsonb_build_object('wait', not approved and not barred, 'church', church, 'lb', true)), '{}'::jsonb) end from members
$$;
create or replace function public.adm_approve(p_user uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update members set approved = true where user_id = p_user and not barred;
end $$;
-- 돌려보내기: 아직 승인하지 않은 분만. 계정을 지움(서버에 일기가 없음)
create or replace function public.adm_reject(p_user uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  delete from auth.users u where u.id = p_user and exists (select 1 from members where user_id = u.id and not approved and not barred and not is_admin);
end $$;

-- 로그인 막기 / 막기 풀기(14_admin.sql의 연결 끊기를 대신함)
create or replace function public.adm_bar(p_user uuid, p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  if exists (select 1 from members where user_id = p_user and is_admin) then raise exception 'is_admin'; end if;
  if not p_on then update members set barred = false, approved = true where user_id = p_user and barred; return; end if;
  -- 맡던 분은 다시 매니저를 기다리는 줄로
  insert into mgr_want(member, scope) select member, scope from dan_link where leader = p_user and kind = 'mgr' on conflict do nothing;
  update members set is_leader = false, is_manager = false, lead_ask = null, barred = true, approved = false where user_id = p_user;
  delete from dan_code where leader = p_user;
  delete from dan_link where leader = p_user or member = p_user;
  delete from mgr_want where member = p_user;
  delete from mgr_app where member = p_user;
  delete from news_subs where user_id = p_user;
  begin delete from push_subs where user_id = p_user; exception when undefined_table then null; end;
end $$;

-- 승인 전이거나 로그인이 막힌 분은 서버에 일기를 올리거나 이달의 일기를 읽고 내거나 연결할 수 없음
drop policy if exists d_ins on public.diaries;
create policy d_ins on public.diaries for insert with check (user_id = auth.uid() and public.is_ok());
drop policy if exists d_upd on public.diaries;
create policy d_upd on public.diaries for update using (user_id = auth.uid() and public.is_ok()) with check (user_id = auth.uid());
create or replace function public.list_shares()
returns table(id text, t text, body text, m text, nm text, at double precision, mine boolean)
language sql stable security definer set search_path = public as $$
  select s.id, s.t, s.body, s.m, s.nm, extract(epoch from s.at) * 1000, s.user_id = auth.uid()
  from public.shares s where auth.uid() is not null and is_ok() order by s.at desc limit 300
$$;
create or replace function public.join_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from members where not approved and user_id = coalesce((to_jsonb(new)->>'member')::uuid, (to_jsonb(new)->>'user_id')::uuid)) then raise exception 'wait'; end if;
  return new;
end $$;
drop trigger if exists join_guard on public.dan_link;
create trigger join_guard before insert on public.dan_link for each row execute function public.join_guard();
drop trigger if exists join_guard on public.mgr_want;
create trigger join_guard before insert on public.mgr_want for each row execute function public.join_guard();
drop trigger if exists join_guard on public.mgr_app;
create trigger join_guard before insert on public.mgr_app for each row execute function public.join_guard();
drop trigger if exists join_guard on public.shares;
create trigger join_guard before insert on public.shares for each row execute function public.join_guard();

do $$ declare f text; begin
  foreach f in array array['join_me()','join_code(text)','join_cancel()','adm_join()','adm_approve(uuid)','adm_reject(uuid)','is_ok()','list_shares()','adm_bar(uuid,boolean)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  execute 'revoke all on function public.join_guard() from public, anon, authenticated';
  execute 'grant execute on function public.join_on() to anon, authenticated';
end $$;
