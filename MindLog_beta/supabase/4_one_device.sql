-- MindLog 베타 · 한 번에 한 기기만 (SQL Editor에 붙여 넣고 Run, 한 번만)
-- diaries에 '지금 쓰는 기기' 칸을 둔다. 로그인한 기기가 이 칸에 제 표시를 적고,
-- 앱은 이 칸이 제 표시와 같을 때만 저장하므로 먼저 쓰던 기기는 서버를 덮어쓸 수 없다.
alter table public.diaries add column if not exists device text;
