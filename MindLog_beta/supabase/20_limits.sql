-- MindLog 베타 · 서버 점검 보완: 알림 기기 5곳 · AI 횟수 · 서버 보관본 · 나누는 범위 · 비밀번호 요청 알림 · 이달의 일기 월 5편
-- 19_send.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다. 3·5·6·8·11·16번을 다시 Run 했다면 이것도 다시 Run 한다.

-- ① 알림 기기: 승인된 분만, 한 사람 5곳(넘으면 가장 오래된 곳이 빠짐)
create or replace function public.subs_limit() returns trigger
language plpgsql security definer set search_path = public as $$
declare t text := case tg_table_name when 'push_subs' then 'created_at' else 'at' end;
begin
  if exists (select 1 from members where user_id = new.user_id and (not approved or barred)) then raise exception 'wait'; end if;
  perform pg_advisory_xact_lock(hashtext(tg_table_name || new.user_id));
  execute format('delete from %1$I where user_id = $1 and endpoint <> $2 and endpoint not in
    (select endpoint from %1$I where user_id = $1 and endpoint <> $2 order by %2$I desc limit 4)', tg_table_name, t)
  using new.user_id, new.endpoint;
  return new;
end $$;
revoke all on function public.subs_limit() from public, anon, authenticated;
drop trigger if exists subs_limit on public.push_subs;
create trigger subs_limit before insert on public.push_subs for each row execute function public.subs_limit();
drop trigger if exists subs_limit on public.news_subs;
create trigger subs_limit before insert on public.news_subs for each row execute function public.subs_limit();
-- 이미 쌓인 것 정리
delete from public.push_subs s using public.members m where m.user_id = s.user_id and (not m.approved or m.barred);
delete from public.news_subs s using public.members m where m.user_id = s.user_id and (not m.approved or m.barred);
delete from public.push_subs where endpoint in (select endpoint from (select endpoint, row_number() over (partition by user_id order by created_at desc) r from public.push_subs) x where r > 5);
delete from public.news_subs where endpoint in (select endpoint from (select endpoint, row_number() over (partition by user_id order by at desc) r from public.news_subs) x where r > 5);

-- ② AI 감정 횟수: 한 번에 세고, 한도면 false (ai-gamjeong 함수만 부름)
create or replace function public.ai_take(p_user uuid, p_day date, p_max int) returns boolean
language sql security definer set search_path = public as $$
  with x as (
    insert into ai_usage as a (user_id, day, n) values (p_user, p_day, 1)
    on conflict (user_id, day) do update set n = a.n + 1 where a.n < p_max
    returning 1)
  select exists (select 1 from x)
$$;
revoke all on function public.ai_take(uuid, date, int) from public, anon, authenticated;
grant execute on function public.ai_take(uuid, date, int) to service_role;

-- ③ 서버 보관본: 1시간에 한 벌 + 그날 첫 한 벌, 10% 넘게 줄면 10분에 한 벌(줄기 직전 것이 남음).
--    최근 48벌과, 지난 30일의 하루 첫 한 벌을 둠
alter table public.diary_history add column if not exists shrink boolean not null default false;
create or replace function public.keep_history() returns trigger
language plpgsql security definer set search_path = public as $$
declare s boolean;
begin
  if old.data is distinct from new.data and old.data <> '{}'::jsonb then
    s := octet_length(new.data::text) < octet_length(old.data::text) * 0.9;
    if not exists (select 1 from diary_history where user_id = old.user_id and created_at > now() - interval '1 hour')
       or not exists (select 1 from diary_history where user_id = old.user_id
                      and (created_at at time zone 'Asia/Seoul')::date = (now() at time zone 'Asia/Seoul')::date)
       or (s and not exists (select 1 from diary_history where user_id = old.user_id and shrink and created_at > now() - interval '10 minutes'))
    then
      insert into diary_history(user_id, data, saved_at, kb, shrink)
      values (old.user_id, old.data, old.updated_at, ceil(octet_length(old.data::text) / 1024.0), s);
      delete from diary_history where user_id = old.user_id
        and id not in (select id from diary_history where user_id = old.user_id order by created_at desc, id desc limit 48)
        and id not in (select distinct on ((created_at at time zone 'Asia/Seoul')::date) id from diary_history
                       where user_id = old.user_id and created_at > now() - interval '30 days'
                       order by (created_at at time zone 'Asia/Seoul')::date, created_at, id);
    end if;
  end if;
  return new;
end $$;

-- ④ 계문을 나누지 않으면(범위 1) 서버에서도 계문 항목(days·months의 k)을 뺌
create or replace function public.no_gye(p jsonb) returns jsonb
language sql immutable as $$
  select case when jsonb_typeof(p) = 'object'
    then coalesce((select jsonb_object_agg(key, case when jsonb_typeof(value) = 'object' then value - 'k' else value end) from jsonb_each(p)), '{}'::jsonb)
    else p end
$$;
create or replace function public.dan_put(p_scope int, p_data jsonb) returns void
language plpgsql security definer set search_path = public as $$
declare d jsonb := p_data;
begin
  if octet_length(p_data::text) > 500000 then raise exception 'too_big'; end if;
  if p_scope is distinct from 2 then
    if d ? 'days' then d := jsonb_set(d, '{days}', no_gye(d->'days')); end if;
    if d ? 'months' then d := jsonb_set(d, '{months}', no_gye(d->'months')); end if;
  end if;
  -- 범위가 그 사이 바뀌었으면 받지 않음
  update dan_link set data = d, at = now() where member = auth.uid() and scope = p_scope;
end $$;

-- ⑤ 비밀번호 요청: 처리 전에는 관리자 알림이 한 번만
create or replace function public.pw_request(p_id text, p_name text) returns void
language plpgsql security definer set search_path = public as $$
declare e text := lower(btrim(coalesce(p_id, ''))); m members; a uuid;
begin
  if position('@' in e) = 0 then e := e || '@comechoi7-crypto.github.io'; end if;
  select * into m from members where lower(email) = e and btrim(name) = btrim(coalesce(p_name, '')) and btrim(name) <> '' and not barred and not is_admin limit 1 for update;
  if m.user_id is null or m.pw_ask is not null then return; end if;
  update members set pw_ask = now() where user_id = m.user_id;
  for a in select user_id from members where is_admin loop
    perform news_add(a, 'link', 'pw' || m.user_id, '비밀번호를 새로 정해 달라는 요청이 왔어요', news_name(m.user_id) || ' 님', 'members');
  end loop;
end $$;

-- ⑥ 이달의 일기: 한 사람 한 달(한국 시각) 5편
create or replace function public.add_share(p_id text, p_t text, p_text text, p_m text, p_named boolean)
returns void
language plpgsql security definer set search_path = public as $$
begin
  if auth.uid() is null then raise exception 'login'; end if;
  perform pg_advisory_xact_lock(hashtext('share' || auth.uid()));
  if (select count(*) from shares where user_id = auth.uid()
      and at >= date_trunc('month', now() at time zone 'Asia/Seoul') at time zone 'Asia/Seoul') >= 5 then raise exception 'share_max'; end if;
  insert into public.shares(id, user_id, t, body, m, nm)
  values (p_id, auth.uid(), p_t, left(p_text, 3000), p_m,
          case when p_named then coalesce((select name from public.members where user_id = auth.uid()), '') else '' end);
end $$;
