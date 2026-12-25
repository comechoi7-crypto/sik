-- MindLog 베타 · 한마디를 어느 글에 했는지 함께 적음(오늘 한 줄의 그 줄, 그 계문). 계문에 한 말씀은 알림에 이름과 내용을 적지 않음
-- 17_bell.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다. 10·11·17번 SQL을 다시 Run 했다면 이것도 다시 Run 한다.
alter table public.dan_note add column if not exists src text not null default '';  -- '' 그날 전체(예전 것), l 오늘 한 줄, k 계문
alter table public.dan_note add column if not exists ref text not null default '';  -- l: 줄 표시(또는 't:'+글), k: 계문 이름

create or replace function public.dan_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select jsonb_build_object('ns', true,
    'leader', is_leader(), 'admin', is_admin(), 'manager', is_manager(),
    'want', (select scope from mgr_want where member = auth.uid()),
    'app', (select status from mgr_app where member = auth.uid()),
    'link', (select jsonb_build_object('name', m.name, 'scope', l.scope, 'since', l.since, 'kind', l.kind, 'intro', case when l.kind = 'mgr' then m.mgr_intro else '' end)
             from dan_link l join members m on m.user_id = l.leader where l.member = auth.uid()),
    'notes', coalesce((select jsonb_agg(x order by x.at) from
             (select n.id, n.day, n.body, n.seen, n.at, n.kind, n.src, n.ref, m.name from dan_note n join members m on m.user_id = n.leader
              where n.member = auth.uid() order by n.at desc limit 100) x), '[]'::jsonb))
$$;
-- 단원이 계문 나누기를 거두면 계문에 한 말씀도 단장·매니저 화면에서는 빠짐(단원에게는 남음)
create or replace function public.dan_mates() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('id', l.member, 'name', m.name, 'kind', l.kind, 'scope', l.scope, 'since', l.since, 'data', l.data, 'at', l.at,
    'notes', coalesce((select jsonb_agg(jsonb_build_object('id', n.id, 'day', n.day, 'body', n.body, 'src', n.src, 'ref', n.ref) order by n.at)
                       from dan_note n where n.member = l.member and n.leader = l.leader and n.day >= l.since and (n.src <> 'k' or l.scope = 2)), '[]'::jsonb)) order by m.name), '[]'::jsonb)
  from dan_link l join members m on m.user_id = l.member
  where l.leader = auth.uid() and case l.kind when 'dan' then is_leader() else is_manager() end
$$;
create or replace function public.dan_say(p_member uuid, p_day date, p_body text, p_src text, p_ref text) returns void
language plpgsql security definer set search_path = public as $$
declare l dan_link;
begin
  if btrim(p_body) = '' then return; end if;
  select * into l from dan_link where member = p_member and leader = auth.uid();
  if l.member is null or not (case l.kind when 'dan' then is_leader() else is_manager() end) then raise exception 'not_linked'; end if;
  if p_src not in ('', 'l', 'k') or (p_src = 'k' and l.scope <> 2) then raise exception 'no_scope'; end if;
  insert into dan_note(leader, member, day, body, kind, src, ref) values (auth.uid(), p_member, p_day, left(btrim(p_body), 1000), l.kind, p_src, left(coalesce(p_ref, ''), 220));
end $$;

-- 알림: 누르면 그 글 자리로(n:번호)
create or replace function public.news_note() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  perform news_add(new.member, case new.kind when 'mgr' then 'say-mgr' else 'say-dan' end, 'say-' || new.leader,
    news_name(new.leader) || case new.kind when 'mgr' then ' 매니저님' else ' 단장님' end || '이 한마디를 남겼어요',
    case new.src when 'k' then '계문 공부에 한마디를 남기셨어요' else news_cut(new.body) end, 'n:' || new.id);
  return new;
end $$;
create or replace function public.news_words() returns jsonb
language sql stable security definer set search_path = public as $$
  select coalesce(jsonb_agg(jsonb_build_object('t', x.t, 'id', x.id, 'src', x.src, 'ref', x.ref, 'kind', x.kind, 'name', news_name(x.leader), 'day', x.day, 'q', x.q, 'body', x.body, 'at', x.at) order by x.at desc), '[]'::jsonb)
  from (select * from (
          select 'say' t, id, src, ref, kind, leader, day, '' q, body, at from dan_note where member = auth.uid()
          union all
          select src, id, '', '', kind, leader, day, body, reply, coalesce(rat, at) from dan_ask where member = auth.uid() and reply <> '') u
        order by at desc limit 500) x
$$;
-- 한마디를 지우면 종에서도 사라짐(번호로 찾고, 예전 소식은 17번의 방식대로)
create or replace function public.news_note_gone() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  delete from news_log where user_id = old.member and tag = 'say-' || old.leader and msg->>'go' = 'n:' || old.id;
  return null;
exception when others then return null;
end $$;
drop trigger if exists news_note_gone on public.dan_note;
create trigger news_note_gone after delete on public.dan_note for each row execute function public.news_note_gone();

revoke all on function public.news_note() from public, anon, authenticated;
revoke all on function public.news_note_gone() from public, anon, authenticated;
do $$ declare f text; begin
  foreach f in array array['dan_me()','dan_mates()','dan_say(uuid,date,text,text,text)','news_words()'] loop
    execute 'revoke all on function public.' || f || ' from public, anon';
    execute 'grant execute on function public.' || f || ' to authenticated';
  end loop;
end $$;
