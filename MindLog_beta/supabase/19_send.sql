-- MindLog 베타 · 단장님께 보내기(수확 증서·기초조사서)와 아이디로 초대
-- 18_note.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다.
-- 보낸 것은 dan_link.data(저장 때마다 갈아 끼움)와 따로 두고, 연결이 끊기면 함께 지워진다.
create table if not exists public.dan_sent (
  member  uuid not null references public.dan_link(member) on delete cascade,
  leader  uuid not null references auth.users(id) on delete cascade,
  kind    text not null check (kind in ('hv', 'gc')),
  year    int  not null,
  data    jsonb not null,
  prev    jsonb,                                  -- 다시 보낸 것이면 앞의 것(바뀐 칸 표시)
  at      timestamptz not null default now(),
  status  text not null default 'sent',           -- sent 받음 · back 의견 · ok 승인(증서는 답)
  opinion text not null default '',
  judge   jsonb not null default '{}',            -- 단장 의견 칸(빨간 동그라미)
  rat     timestamptz,
  primary key (member, kind, year)
);
create table if not exists public.dan_inv (
  leader uuid not null references auth.users(id) on delete cascade,
  idk    text not null,                           -- 단장이 적은 아이디(가입 여부와 상관없이 그대로)
  st     text not null default '',                -- '' 기다림 · no 사양 · ok 수락
  at     timestamptz not null default now(),
  primary key (leader, idk)
);
alter table public.dan_sent enable row level security;   -- 정책 없음: 아래 함수로만 다룬다
alter table public.dan_inv enable row level security;

-- 단원: 보내기 / 다시 보내기
create or replace function public.sent_put(p_kind text, p_year int, p_data jsonb) returns void
language plpgsql security definer set search_path = public as $$
declare l dan_link; d jsonb := p_data; what text;
begin
  select * into l from dan_link where member = auth.uid() and kind = 'dan';
  if l.member is null then raise exception 'not_linked'; end if;
  if p_kind not in ('hv', 'gc') or octet_length(d::text) > 100000 then raise exception 'too_big'; end if;
  if l.scope <> 2 then d := d - 'gye'; end if;    -- 계문을 나누지 않으면 계문 항목은 받지 않음
  insert into dan_sent(member, leader, kind, year, data) values (l.member, l.leader, p_kind, p_year, d)
  on conflict (member, kind, year) do update
    set prev = dan_sent.data, data = excluded.data, leader = excluded.leader, at = now(), status = 'sent', rat = null;
  what := case p_kind when 'hv' then '수확 증서' else '기초조사서' end;
  perform news_add(l.leader, 'pen-mem', 'got-' || p_kind || '-' || l.member, news_name(l.member) || '의 ' || what || '가 왔어요',
    '우리 단에서 확인해 주세요', 'got:' || p_kind || ':' || l.member);
end $$;

-- 단장: 받은 것 모두 / 한마디·의견·승인
create or replace function public.sent_lead() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('member', s.member, 'kind', s.kind, 'year', s.year, 'data', s.data, 'prev', s.prev,
    'at', s.at, 'status', s.status, 'opinion', s.opinion, 'judge', s.judge) order by s.year desc), '[]'::jsonb)
  from dan_sent s join dan_link l on l.member = s.member and l.leader = s.leader and l.kind = 'dan'
  where s.leader = auth.uid() and is_leader()
$$;
-- p_at: 내가 보고 있는 것이 그 사이 바뀌었으면 받지 않음
create or replace function public.sent_reply(p_member uuid, p_kind text, p_year int, p_at timestamptz, p_ok boolean, p_opinion text, p_judge jsonb) returns void
language plpgsql security definer set search_path = public as $$
declare what text;
begin
  if not is_leader() or not exists (select 1 from dan_link where member = p_member and leader = auth.uid() and kind = 'dan') then raise exception 'not_linked'; end if;
  if octet_length(coalesce(p_judge, '{}')::text) > 2000 then raise exception 'too_big'; end if;
  update dan_sent set status = case when p_ok then 'ok' else 'back' end, opinion = left(btrim(coalesce(p_opinion, '')), 1000),
    judge = coalesce(p_judge, '{}'), rat = now()
  where member = p_member and leader = auth.uid() and kind = p_kind and year = p_year and at = p_at;
  if not found then raise exception 'changed'; end if;
  what := case p_kind when 'hv' then '수확 증서를 살펴보셨어요' when 'gc' then case when p_ok then '기초조사서 승인' else '기초조사서에 의견' end end;
  perform news_add(p_member, 'say-dan', 'back-' || p_kind, '단장님 답이 왔어요', what, 'back:' || p_kind || ':' || p_year);
end $$;

-- 내 쪽: 내가 보낸 것과 답, 나에게 온 초대
create or replace function public.my_login() returns text
language sql stable security definer set search_path = public as $$ select lower(email) from members where user_id = auth.uid() and approved and not barred $$;
create or replace function public.sent_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object(
    'mine', coalesce((select jsonb_agg(jsonb_build_object('kind', kind, 'year', year, 'code', data->>'code', 'at', at, 'status', status, 'opinion', opinion, 'judge', judge, 'rat', rat))
                      from dan_sent where member = auth.uid()), '[]'::jsonb),
    'inv', coalesce((select jsonb_agg(jsonb_build_object('leader', i.leader, 'name', news_name(i.leader)) order by i.at desc)
                     from dan_inv i join members m on m.user_id = i.leader and m.is_leader and not m.barred
                     where i.idk = my_login() and i.st = '' and i.leader <> auth.uid() and i.at > now() - interval '90 days'
                       and not exists (select 1 from dan_link where member = auth.uid() and kind = 'dan')), '[]'::jsonb))
$$;

-- 단장: 아이디로 초대. 그 아이디가 있는지는 알려 주지 않음(목록에는 적은 그대로)
create or replace function public.inv_key(p text) returns text
language sql immutable as $$ select case when position('@' in t) = 0 then t || '@comechoi7-crypto.github.io' else t end from (select lower(btrim(coalesce(p, ''))) t) x $$;
create or replace function public.inv_send(p_id text) returns void
language plpgsql security definer set search_path = public as $$
declare k text; u uuid;
begin
  if not is_leader() then raise exception 'not_leader'; end if;
  if btrim(coalesce(p_id, '')) = '' or length(p_id) > 80 then return; end if;
  k := inv_key(p_id);
  delete from dan_inv where leader = auth.uid() and at < now() - interval '90 days';
  if (select count(*) from dan_inv where leader = auth.uid() and idk <> k) >= 50 then raise exception 'inv_full'; end if;
  insert into dan_inv(leader, idk) values (auth.uid(), k)
  on conflict (leader, idk) do update set st = '', at = now() where dan_inv.st <> '' or dan_inv.at < now() - interval '10 minutes';
  if not found then return; end if;
  select user_id into u from members where lower(email) = k and approved and not barred limit 1;
  if u is not null and not exists (select 1 from dan_link where member = u and kind = 'dan') then
    perform news_add(u, 'link', 'inv-' || auth.uid(), news_name(auth.uid()) || ' 단장님이 초대했습니다', '열어서 확인해 주세요', 'inv');
  end if;
end $$;
create or replace function public.inv_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', replace(idk, '@comechoi7-crypto.github.io', ''), 'st', st, 'at', at) order by at desc), '[]'::jsonb)
  from dan_inv where leader = auth.uid() and is_leader() and at > now() - interval '90 days'
$$;
create or replace function public.inv_del(p_id text) returns void
language plpgsql security definer set search_path = public as $$
declare k text := inv_key(p_id);
begin
  delete from dan_inv where leader = auth.uid() and idk = k;
  delete from news_log where tag = 'inv-' || auth.uid() and user_id = (select user_id from members where lower(email) = k limit 1);
end $$;
-- 초대받은 분: 수락(범위 고름) / 사양
create or replace function public.inv_join(p_leader uuid, p_scope int) returns void
language plpgsql security definer set search_path = public as $$
declare k text := my_login();
begin
  if not exists (select 1 from dan_inv i join members m on m.user_id = i.leader and m.is_leader where i.leader = p_leader and i.idk = k and i.st = '' and i.at > now() - interval '90 days') then raise exception 'bad_code'; end if;
  if p_leader = auth.uid() then raise exception 'self'; end if;
  if exists (select 1 from dan_link where member = auth.uid() and kind = 'dan') then raise exception 'already'; end if;
  delete from dan_link where member = auth.uid() and kind = 'mgr';
  delete from mgr_want where member = auth.uid();
  insert into dan_link(member, leader, scope) values (auth.uid(), p_leader, p_scope);
  update dan_inv set st = 'ok' where leader = p_leader and idk = k;
end $$;
create or replace function public.inv_no(p_leader uuid) returns void
language sql security definer set search_path = public as $$ update dan_inv set st = 'no' where leader = p_leader and idk = my_login() and st = '' $$;

-- 범위를 좁히면 보낸 것도 지움(계문이 남지 않게). 지워지면 단장 종에서도 사라짐
create or replace function public.sent_narrow() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  if new.scope < old.scope then delete from dan_sent where member = new.member; end if;
  return null;
end $$;
drop trigger if exists sent_narrow on public.dan_link;
create trigger sent_narrow after update of scope on public.dan_link for each row execute function public.sent_narrow();
create or replace function public.sent_gone() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from news_log where user_id = old.leader and tag = 'got-' || old.kind || '-' || old.member;
  delete from news_log where user_id = old.member and tag = 'back-' || old.kind;
  return null;
exception when others then return null;
end $$;
drop trigger if exists sent_gone on public.dan_sent;
create trigger sent_gone after delete on public.dan_sent for each row execute function public.sent_gone();

revoke all on function public.sent_narrow() from public, anon, authenticated;
revoke all on function public.sent_gone() from public, anon, authenticated;
revoke all on function public.my_login() from public, anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['sent_put(text,int,jsonb)','sent_lead()','sent_reply(uuid,text,int,timestamptz,boolean,text,jsonb)','sent_me()',
    'inv_send(text)','inv_list()','inv_del(text)','inv_join(uuid,int)','inv_no(uuid)'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
end $$;
