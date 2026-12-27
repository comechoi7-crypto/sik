-- 일기와 서버 보관본은 본인만 읽음 (관리자 계정도 앱·API로는 남의 일기를 못 읽음)
-- SQL Editor에 붙여 넣고 Run. 여러 번 Run 해도 괜찮다. 아래 결과의 두 줄에 is_admin 이 없으면 된 것.
drop policy if exists d_read on public.diaries;
create policy d_read on public.diaries for select using (user_id = auth.uid());
drop policy if exists h_read on public.diary_history;
create policy h_read on public.diary_history for select using (user_id = auth.uid());
select tablename, policyname, cmd, qual from pg_policies where schemaname = 'public' and tablename in ('diaries', 'diary_history') order by 1, 2;
