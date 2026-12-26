-- MindLog 베타 · 단장·매니저가 답한 날짜를 단원 일기에 보냄(감정 꽃을 답 받은 날에 피움)
-- 21번 다음에 SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다.
create or replace function public.dan_ask_me() returns jsonb
language sql stable security definer set search_path = public as $$
  select case when auth.uid() is null then null else coalesce(jsonb_agg(jsonb_build_object('id', a.id, 'src', a.src, 'day', a.day, 'body', a.body, 'reply', a.reply, 'kind', a.kind,
    'name', m.name, 'seen', a.seen, 'rat', a.rat, 'hoe', coalesce(s.ok <> 2, false)) order by a.at), '[]'::jsonb) end
  from dan_ask a join members m on m.user_id = a.leader left join dan_share s on s.id = a.share where a.member = auth.uid()
$$;
