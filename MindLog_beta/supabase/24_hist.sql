-- MindLog 베타 · 예비 사본 창: 서버 보관본마다 무엇이 몇 개 들었는지 세어 줌(내용은 보내지 않음, 본인 것만)
-- 23_alarm.sql 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다. 보관하는 수는 바꾸지 않는다.
create or replace function public.hist_list() returns jsonb
language sql stable security invoker set search_path = public as $$
  with d as (
    select id, saved_at, created_at, nullif(data->>'yeongye-diary', '')::jsonb j, nullif(data->>'yeongye-profile', '')::jsonb p
    from diary_history where user_id = auth.uid() order by created_at desc, id desc limit 80
  ), o as (
    select id, saved_at, created_at,
      case when jsonb_typeof(j->'o'->'L1') = 'object' then j->'o'->'L1' else '{}' end l1,
      case when jsonb_typeof(j->'o'->'JG') = 'object' then j->'o'->'JG' else '{}' end jg,
      case when jsonb_typeof(j->'o'->'PL') = 'object' then j->'o'->'PL' else '{}' end pl,
      case when jsonb_typeof(j->'a'->'yu') = 'array' then j->'a'->'yu' else '[]' end yu,
      case when jsonb_typeof(j->'a'->'mu') = 'array' then j->'a'->'mu' else '[]' end mu,
      case when jsonb_typeof(p->'ev') = 'array' then p->'ev' else '[]' end ev
    from d
  )
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'saved_at', saved_at, 'created_at', created_at, 'n', jsonb_build_array(
    (select count(*) from jsonb_each_text(l1) where btrim(value) <> ''),
    (select count(*) from jsonb_each(jg) where coalesce(value->>'t', '') <> ''),
    (select coalesce(sum(v::numeric), 0) from (select jsonb_array_elements_text(yu) v union all select jsonb_array_elements_text(mu)) t where v ~ '^[0-9]+$'),
    (select coalesce(sum(jsonb_array_length(value)), 0) from jsonb_each(pl) where jsonb_typeof(value) = 'array') + jsonb_array_length(ev)
  )) order by created_at desc, id desc), '[]'::jsonb) from o
$$;
revoke all on function public.hist_list() from public, anon;
grant execute on function public.hist_list() to authenticated;
