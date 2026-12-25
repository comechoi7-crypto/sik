-- MindLog 베타 · 관리자: 단장 신청, 가입자에게 메시지, 연결 끊기(새 연결도 막음) / 다시 허용
-- 13_ask.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다.
alter table public.members add column if not exists lead_ask timestamptz;                 -- 단장 신청한 때
alter table public.members add column if not exists barred boolean not null default false; -- 다른 분과 연결할 수 없음(자기 일기는 그대로 씀)
create table if not exists public.adm_msg (
  id     bigserial primary key,
  member uuid not null references auth.users(id) on delete cascade,
  body   text not null,
  seen   boolean not null default false,
  at     timestamptz not null default now()
);
create index if not exists adm_msg_member on public.adm_msg(member);
alter table public.adm_msg enable row level security;          -- 정책 없음: 아래 함수로만

-- 가입자: 단장 신청하기·거두기, 받은 메시지 확인
create or replace function public.lead_ask_set(p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from members where user_id = auth.uid() and barred) then raise exception 'barred'; end if;
  update members set lead_ask = case when p_on then coalesce(lead_ask, now()) end where user_id = auth.uid() and not is_leader;
end $$;
create or replace function public.adm_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('lead_ask', m.lead_ask is not null, 'msgs', coalesce((select jsonb_agg(jsonb_build_object('id', a.id, 'body', a.body, 'at', a.at) order by a.at)
    from adm_msg a where a.member = m.user_id and not a.seen), '[]'::jsonb)) from members m where m.user_id = auth.uid()
$$;
create or replace function public.adm_msg_ok(p_id bigint) returns void
language sql security definer set search_path = public as $$ update adm_msg set seen = true where id = p_id and member = auth.uid() $$;

-- 관리자
create or replace function public.adm_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when is_admin() then coalesce(jsonb_object_agg(m.user_id, jsonb_build_object('ask', m.lead_ask, 'barred', m.barred, 'admin', m.is_admin, 'app', (select a.status from mgr_app a where a.member = m.user_id and a.status in ('wait', 'hold')),
    'want', exists (select 1 from mgr_want w where w.member = m.user_id), 'with', (select b.name || case l.kind when 'mgr' then ' 매니저' else ' 단장' end from dan_link l join members b on b.user_id = l.leader where l.member = m.user_id))), '{}'::jsonb) end
  from members m
$$;
create or replace function public.adm_send(p_user uuid, p_body text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  if btrim(p_body) = '' then return; end if;
  insert into adm_msg(member, body) values (p_user, left(btrim(p_body), 1000));
end $$;
create or replace function public.adm_sent(p_user uuid) returns jsonb
language sql stable security definer set search_path = public as $$
  select case when is_admin() then coalesce(jsonb_agg(jsonb_build_object('body', body, 'at', at, 'seen', seen) order by at desc), '[]'::jsonb) end from adm_msg where member = p_user
$$;
create or replace function public.adm_ask_clear(p_user uuid) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update members set lead_ask = null where user_id = p_user;
end $$;
create or replace function public.adm_bar(p_user uuid, p_on boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  if exists (select 1 from members where user_id = p_user and is_admin) then raise exception 'is_admin'; end if;
  if not p_on then update members set barred = false where user_id = p_user; return; end if;
  -- 맡던 분은 다시 매니저를 기다리는 줄로
  insert into mgr_want(member, scope) select member, scope from dan_link where leader = p_user and kind = 'mgr' on conflict do nothing;
  update members set is_leader = false, is_manager = false, lead_ask = null, barred = true where user_id = p_user;
  delete from dan_code where leader = p_user;
  delete from dan_link where leader = p_user or member = p_user;
  delete from mgr_want where member = p_user;
  delete from mgr_app where member = p_user;
end $$;

-- 막힌 분은 어떤 길로도 새로 연결되지 않음
create or replace function public.adm_guard() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if exists (select 1 from members where barred and (user_id = new.member or user_id = (to_jsonb(new)->>'leader')::uuid)) then raise exception 'barred'; end if;
  return new;
end $$;
create or replace function public.adm_guard_role() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.barred and (new.is_leader or new.is_manager) then raise exception 'barred'; end if;
  if new.is_leader then new.lead_ask := null; end if;   -- 지정되면 신청은 끝남
  return new;
end $$;
drop trigger if exists adm_guard on public.dan_link;
create trigger adm_guard before insert on public.dan_link for each row execute function public.adm_guard();
drop trigger if exists adm_guard on public.mgr_want;
create trigger adm_guard before insert or update on public.mgr_want for each row execute function public.adm_guard();
drop trigger if exists adm_guard on public.mgr_app;
create trigger adm_guard before insert on public.mgr_app for each row execute function public.adm_guard();
drop trigger if exists adm_guard_role on public.members;
create trigger adm_guard_role before update on public.members for each row execute function public.adm_guard_role();

-- 소식 알림: 단장 신청 → 관리자, 지정 → 신청한 분, 관리자 메시지 → 받는 분
create or replace function public.news_adm() returns trigger
language plpgsql security definer set search_path = public as $$
declare a uuid;
begin
  if tg_table_name = 'adm_msg' then
    perform news_add(new.member, 'ilwon', 'msg-' || new.id, '관리자가 메시지를 보냈어요', case when length(new.body) > 60 then left(new.body, 60) || '…' else new.body end, 'msg');
  elsif old.lead_ask is null and new.lead_ask is not null then
    for a in select user_id from members where is_admin loop perform news_add(a, 'link', 'lead' || new.user_id, '단장 신청이 들어왔어요', news_name(new.user_id) || ' 님', 'members'); end loop;
  elsif old.lead_ask is not null and new.is_leader and not old.is_leader then
    perform news_add(new.user_id, 'link', 'lead', '단장으로 지정됐어요', '“우리 단”에서 단원을 초대할 수 있어요', 'dan');
  end if;
  return new;
exception when others then return new;
end $$;
drop trigger if exists news_adm_msg on public.adm_msg;
create trigger news_adm_msg after insert on public.adm_msg for each row execute function public.news_adm();
drop trigger if exists news_adm_lead on public.members;
create trigger news_adm_lead after update of lead_ask, is_leader on public.members for each row execute function public.news_adm();

do $$ declare f text; begin
  foreach f in array array['lead_ask_set(boolean)','adm_me()','adm_msg_ok(bigint)','adm_list()','adm_send(uuid,text)','adm_sent(uuid)','adm_ask_clear(uuid)','adm_bar(uuid,boolean)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
  foreach f in array array['adm_guard()','adm_guard_role()','news_adm()'] loop
    execute 'revoke all on function public.' || f || ' from public, anon, authenticated';
  end loop;
end $$;
