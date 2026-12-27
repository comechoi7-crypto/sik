-- MindLog 베타 · 의견이 들어오면 관리자에게 알림(종 + 휴대폰). 32_feedback.sql, 23_alarm.sql 다음. 여러 번 Run 해도 괜찮다.
create or replace function public.fb_news() returns trigger
language plpgsql security definer set search_path = public as $$
declare a uuid;
begin
  if tg_op = 'DELETE' then delete from news_log where tag = 'fb' || old.id; return null; end if;
  for a in select user_id from members where is_admin loop
    perform news_add(a, 'link', 'fb' || new.id, news_name(new.member) || '님 의견 · ' || new.kind,
      case when new.body <> '' then news_cut(new.body) when new.errs <> '' then '글 없이 오류 기록을 보냈어요' else '글 없이 캡처를 보냈어요' end, 'feedback');
  end loop;
  return null;
exception when others then return null;   -- 알림이 안 되어도 의견은 저장
end $$;
drop trigger if exists fb_news on public.feedback;
create trigger fb_news after insert or delete on public.feedback for each row execute function public.fb_news();
revoke all on function public.fb_news() from public, anon, authenticated;
