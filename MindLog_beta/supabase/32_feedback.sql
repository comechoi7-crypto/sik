-- MindLog 베타 · 의견 보내기(가입자 → 관리자)와 연구 과제 메모 서버 저장. 여러 번 Run 해도 괜찮다.
create table if not exists public.feedback (
  id     bigserial primary key,
  member uuid not null references auth.users(id) on delete cascade,
  kind   text not null,
  body   text not null default '',
  screen text not null default '',
  device text not null default '',
  errs   text not null default '',
  imgs   jsonb not null default '[]',   -- shortcut: 줄인 JPEG을 DB에 그대로 둠, 많아지면 Storage로
  status text not null default '접수',
  task   boolean not null default false,
  at     timestamptz not null default now()
);
create index if not exists feedback_member on public.feedback(member);
alter table public.feedback enable row level security;   -- 정책 없음: 아래 함수로만
create table if not exists public.rq_memo (
  member uuid primary key references auth.users(id) on delete cascade,
  data   jsonb not null default '{}'
);
alter table public.rq_memo enable row level security;

create or replace function public.fb_add(p_kind text, p_body text, p_screen text, p_device text, p_errs text, p_imgs jsonb) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from members where user_id = auth.uid() and approved) then raise exception 'not_granted'; end if;
  if (select count(*) from feedback where member = auth.uid() and at > now() - interval '1 day') >= 20 then raise exception 'too_many'; end if;
  if jsonb_typeof(p_imgs) is distinct from 'array' or jsonb_array_length(p_imgs) > 3
     or exists (select 1 from jsonb_array_elements(p_imgs) e where jsonb_typeof(e) <> 'string' or length(e #>> '{}') > 600000 or (e #>> '{}') !~ '^data:image/jpeg;base64,[A-Za-z0-9+/=]+$')
  then raise exception 'bad_image'; end if;
  if btrim(coalesce(p_body,'')) = '' and jsonb_array_length(p_imgs) = 0 and coalesce(p_errs,'') = '' then raise exception 'empty'; end if;
  insert into feedback(member, kind, body, screen, device, errs, imgs)
  values (auth.uid(), left(coalesce(p_kind,''),10), left(btrim(coalesce(p_body,'')),2000), left(coalesce(p_screen,''),100), left(coalesce(p_device,''),300), left(coalesce(p_errs,''),3000), p_imgs);
end $$;
create or replace function public.fb_list() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when is_admin() then coalesce((select jsonb_agg(x order by x.at desc) from (
    select f.id, f.member, coalesce(m.name,'') as name, f.kind, f.body, f.screen, f.device, f.errs, jsonb_array_length(f.imgs) as n, f.status, f.task, f.at
    from feedback f left join members m on m.user_id = f.member order by f.at desc limit 200) x), '[]'::jsonb) end
$$;
create or replace function public.fb_imgs(p_id bigint) returns jsonb
language sql stable security definer set search_path = public as $$ select imgs from feedback where id = p_id and is_admin() $$;
create or replace function public.fb_set(p_id bigint, p_status text, p_task boolean) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  update feedback set status = case when p_status in ('접수','검토','반영','보류') then p_status else status end, task = coalesce(p_task, task) where id = p_id;
end $$;
create or replace function public.fb_del(p_id bigint) returns void
language plpgsql security definer set search_path = public as $$
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  delete from feedback where id = p_id;
end $$;
-- 과제마다 더 나중에 적은 메모를 남기고, 합친 결과를 돌려줌
create or replace function public.rq_memo_sync(p_data jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare d jsonb;
begin
  if not is_admin() then raise exception 'not_admin'; end if;
  insert into rq_memo(member) values (auth.uid()) on conflict do nothing;
  select data into d from rq_memo where member = auth.uid() for update;
  select d || coalesce(jsonb_object_agg(k, v), '{}') into d from jsonb_each(coalesce(p_data,'{}')) as n(k, v)
    where coalesce((v->>'at')::numeric, 0) > coalesce((d->k->>'at')::numeric, -1);
  update rq_memo set data = d where member = auth.uid();
  return d;
end $$;
revoke execute on function public.fb_add(text,text,text,text,text,jsonb), public.fb_list(), public.fb_imgs(bigint), public.fb_set(bigint,text,boolean), public.fb_del(bigint), public.rq_memo_sync(jsonb) from public, anon;
grant execute on function public.fb_add(text,text,text,text,text,jsonb), public.fb_list(), public.fb_imgs(bigint), public.fb_set(bigint,text,boolean), public.fb_del(bigint), public.rq_memo_sync(jsonb) to authenticated;
