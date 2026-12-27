-- 일정 알림용: 일기 전체 대신 해당 날짜의 일정·분류만 돌려줌 (push-evening 함수만 부름). 전송량 줄이기
create or replace function public.alarm_data(p_ids uuid[], p_idx int[], p_days text[]) returns table(user_id uuid, data jsonb)
language sql stable set search_path = public as $$
  select x.user_id, jsonb_build_object(
    'yeongye-diary', jsonb_build_object('o', jsonb_build_object('PL', coalesce((
      select jsonb_object_agg(i::text, case jsonb_typeof(x.d#>'{o,PL}') when 'array' then x.d#>'{o,PL}'->i else x.d#>'{o,PL}'->(i::text) end)
      from unnest(p_idx) i), '{}'::jsonb))),
    'yeongye-profile', jsonb_build_object(
      'cat', coalesce(x.p->'cat', '[]'::jsonb),
      'ev', coalesce((select jsonb_agg(e.v order by e.n)
        from jsonb_array_elements(case when jsonb_typeof(x.p->'ev') = 'array' then x.p->'ev' else '[]'::jsonb end) with ordinality e(v, n)
        where e.v->>'d1' = any(p_days)), '[]'::jsonb)))
  from (select d.user_id,
          coalesce(nullif(d.data->>'yeongye-diary', ''), '{}')::jsonb as d,
          coalesce(nullif(d.data->>'yeongye-profile', ''), '{}')::jsonb as p
        from diaries d where d.user_id = any(p_ids)) x
$$;
revoke all on function public.alarm_data(uuid[], int[], text[]) from public, anon, authenticated;
grant execute on function public.alarm_data(uuid[], int[], text[]) to service_role;
