# MindLog 베타 · 자체 가입판

Claude 베타판을 GitHub로 옮기고, 회원가입·서버 저장·AI 감정을 붙인 시험판입니다.

- 페이지: https://comechoi7-crypto.github.io/sik/MindLog_beta/ (Supabase 연결됨)
- 서버: Supabase 한 곳(가입·일기 저장·AI 중계)
- AI: 관리자 Claude API 계정(기본 모델 claude-haiku-5-5), 가입한 사람 누구나(원기 111년 12월 18일부터 승인 없이), 한 사람 하루 30번. 자동 충전을 꺼 두어 충전 잔액이 사용 상한

Supabase 설정 전에는 지금처럼 일기가 그 기기에만 저장됩니다.

## 설정 순서 (관리자가 한 번)

1. **Supabase 가입·프로젝트 만들기**: supabase.com → New project. 이름은 `MindLog`, 지역은 `Northeast Asia (Seoul)`. 데이터베이스 비밀번호는 따로 적어 둡니다.
2. **표 만들기**: 왼쪽 `SQL Editor` → `supabase/1_setup.sql` 내용을 통째로 붙여 넣고 `Run`.
3. **AI 열쇠 넣기**: Claude 콘솔(platform.claude.com)에서 새 열쇠 `MindLog 감정`을 만들어, 곧바로 Supabase `Edge Functions` → `Secrets`에 이름 `ANTHROPIC_API_KEY`로 붙여 넣고 저장. 쓰지 않는 예전 열쇠는 지웁니다.
4. **AI 중계 올리기**: `Edge Functions` → `Deploy a new function` → `Via Editor`. 이름은 `ai-gamjeong`, 내용은 `supabase/2_ai-gamjeong.ts`를 통째로 붙여 넣고 `Deploy function`.
5. **확인 메일 돌아올 주소**: `Authentication` → `URL Configuration` → Site URL에 `https://comechoi7-crypto.github.io/sik/MindLog_beta/`.
6. **페이지에 연결**: 프로젝트 설정의 API 화면에서 Project URL과 공개 키(publishable 또는 anon)를 확인해 Claude에게 알려 줍니다. 이 둘은 공개해도 되는 값입니다. `service_role`·`secret` 키는 절대 보내지 않습니다.
7. **관리자 지정**: 페이지에서 가입한 뒤, `Table Editor` → `members`에서 본인 줄의 `is_admin`을 체크합니다(관리자에게만 연구용 보기·단장 보기가 보임).
8. **이달의 일기**: `SQL Editor` → `supabase/3_shares.sql` 내용을 통째로 붙여 넣고 `Run`. 본인이 동의하고 낸 정기일기를 가입자 모두가 읽고, 본인은 거두고 관리자는 내릴 수 있습니다.
9. **서버 보관본**: `SQL Editor` → `supabase/5_history.sql` 내용을 통째로 붙여 넣고 `Run`. 서버 일기를 덮어쓰기 직전 기록을 1시간에 한 벌(기록이 갑자기 10% 넘게 줄면 바로) 남기고, 한 사람당 최근 48벌을 둡니다. 페이지의 `예비 사본` 창 위쪽 '서버 보관본'에서 되살립니다.
10. **저녁 알림 열쇠**: `https://comechoi7-crypto.github.io/sik/MindLog_beta/tools/vapid.html`을 열어 `열쇠 만들기`를 누르고, 나온 두 값을 Supabase `Edge Functions` → `Secrets`에 `VAPID_PUBLIC_KEY`, `VAPID_PRIVATE_KEY`라는 이름으로 넣습니다. 비공개 열쇠는 채팅으로 보내지 않습니다.
11. **저녁 알림 함수 올리기**: `Edge Functions` → `Deploy a new function` → `Via Editor`. 이름은 `push-evening`, 내용은 `supabase/7_push-evening.ts`를 통째로 붙여 넣고 `Deploy function`. 올린 뒤 함수 설정에서 `Verify JWT`(JWT 확인)를 끕니다.
12. **저녁 알림 예약**: `Database` → `Extensions`에서 `pg_cron`, `pg_net`을 켜고, `SQL Editor` → `supabase/6_push.sql`을 통째로 붙여 넣고 `Run`. 매일 밤 9시에 한 번, 아직 오늘 일기(한 줄·유무념·정기일기 등)를 적지 않았거나 다음 날이 법회·단회 날인 사람에게만 알림 한 건이 갑니다. 단원은 `내 정보 설정`의 `저녁 알림 → 알림 켜기`로 받습니다(아이폰은 홈 화면에 추가한 앱에서만).
13. **우리 단**: `SQL Editor` → `supabase/8_dan.sql`을 통째로 붙여 넣고 `Run`. 그 뒤 관리자로 로그인해 `설정 → 내 정보 설정 → 관리자 · 가입자와 단장 지정`에서 단장을 지정하면, 단장에게 `우리 단` 단추가 생기고 초대 링크를 보낼 수 있습니다. 실행 전에는 앱에 아무것도 보이지 않습니다. 단장은 일기 원본을 볼 수 없고, 단원 앱이 고른 범위만 따로 올린 사본(`dan_link.data`)을 봅니다.
14. **단회**: `SQL Editor` → `supabase/9_danhoe.sql`을 통째로 붙여 넣고 `Run`(13번 다음에). 단장의 `우리 단` 맨 위에 단회 카드(날짜·준비·단회 자리·마친 뒤)가 생기고, 단원 매일 화면에 `단회에 ›` 단추, 회화 한 줄, 공동유무념 +1이 생깁니다. 실행 전에는 앱에 아무것도 보이지 않습니다. 단원이 고른 글만 사본(`dan_share`)으로 올라가고, 공동유무념(`dan_gong`)은 단장에게 합계만 보입니다. 단원이 연결을 끊으면 함께 지워집니다.
15. **일기 매니저**: `SQL Editor` → `supabase/10_manager.sql`을 통째로 붙여 넣고 `Run`(14번 다음에). 설정에 `일기 매니저 받아 보기 · 해 보기`가, 관리자 칸에 `후보 · 매칭`이 생깁니다. 실행 전에는 앱에 아무것도 보이지 않습니다. 8번이나 9번 SQL을 다시 실행했다면 10번도 다시 실행해야 합니다.
16. **소식 알림 함수 올리기**: `Edge Functions` → `Deploy a new function` → `Via Editor`. 이름은 `push-news`, 내용은 `supabase/12_push-news.ts`를 통째로 붙여 넣고 `Deploy function`. 올린 뒤 함수 설정에서 `Verify JWT`를 끕니다. 열쇠(VAPID)는 10번에서 넣은 것을 그대로 씁니다.
17. **소식 알림 켜기**: `SQL Editor` → `supabase/11_news.sql`을 통째로 붙여 넣고 `Run`(15·16번 다음에). 설정에 `소식 알림` 스위치가 생기고, 켠 기기에 한마디·단회 소식·매니저 연결이 올 때마다 바로 알림이 갑니다. 실행 전에는 스위치가 보이지 않습니다.
18. **여쭙기와 답**: `SQL Editor` → `supabase/13_ask.sql`을 통째로 붙여 넣고 `Run`(17번 다음에). 단원의 매주 화면 `여쭐 것` 아래와 매일 화면 상시일기 카드에 `단장님께 여쭙기`가, 단장·매니저 화면 맨 위에 `답을 기다리는 글`과 답 쓰는 칸이 생깁니다. 실행 전에는 예전 모습 그대로입니다.
19. **관리자: 단장 신청 · 메시지 · 연결 끊기**: `SQL Editor` → `supabase/14_admin.sql`을 통째로 붙여 넣고 `Run`(18번 다음에). 설정에 `단장 신청`이, 가입자 화면에 `신청`만 보기 · `메시지` · `연결 끊기`가 생깁니다. 연결을 끊으면 단장·매니저 자격과 연결이 모두 끊기고 새로 맺을 수 없지만, 자기 일기는 계속 씁니다. 다른 이메일로 새로 가입하는 것은 막지 못합니다. 실행 전에는 예전 모습 그대로입니다.
20. **가입 승인 · 로그인 막기**: `SQL Editor` → `supabase/15_join.sql`을 통째로 붙여 넣고 `Run`(19번 다음에). 새로 가입한 분은 `설정 → 관리자 → 가입자`에서 승인해야 서버 저장·AI 감정·이달의 일기·연결을 쓰고, 그 전에는 로그인하지 않은 것과 같습니다. 단장 초대 링크로 온 분은 저절로 승인됩니다. 이미 가입한 분은 모두 승인된 것으로 둡니다. 가입자 화면의 `연결 끊기`는 `로그인 막기`로 바뀝니다. 막은 계정은 로그인할 수 없고 연결도 끊기며, 서버에 쓴 일기는 남습니다.
21. **확인 메일 끄기**: 20번을 마친 뒤 `Authentication` → `Sign In / Providers` → `Email` → `Confirm email`을 끄고 저장합니다. 끄기 전에는 확인 메일의 링크를 눌러야 신청됩니다.
22. **아이디 · 비밀번호**: `SQL Editor` → `supabase/16_pw.sql`을 통째로 붙여 넣고 `Run`(20·21번 다음에). 새로 가입하는 분은 이메일 대신 아이디(영문 소문자·숫자 4~20자)를 씁니다. 서버에는 `아이디@comechoi7-crypto.github.io`로 저장되며 실제 메일 주소가 아닙니다. 비밀번호를 잊은 분이 요청하면 `가입자`에서 임시 비밀번호를 만들어 직접 알려 줍니다. 관리자 계정은 이 방법을 쓸 수 없습니다.
23. **공동유무념 번수 이어 세기**: `SQL Editor` → `supabase/21_gong_first.sql`을 통째로 붙여 넣고 `Run`(14번 다음에). 같은 달 단회를 고쳐 다시 보내도 처음 보낸 날부터 셉니다. 9_danhoe.sql을 다시 실행했다면 이것도 다시 실행합니다.
23. **종 모양(소식 모아 보기)**: `SQL Editor` → `supabase/17_bell.sql`을 통째로 붙여 넣고 `Run`(22번 다음에). 맨 위 설정 옆에 종이 생기고, 지나간 소식(90일)과 받은 말씀(한마디·답 전부)을 모아 봅니다. 소식 알림을 켜지 않은 분에게도 쌓입니다. 실행 전에는 종이 보이지 않습니다. 11번 SQL을 다시 실행했다면 17번도 다시 실행합니다.
24. **한마디를 그 글 밑에**: `SQL Editor` → `supabase/18_note.sql`을 통째로 붙여 넣고 `Run`(23번 다음에). 단장·매니저 화면에서 글(오늘 한 줄의 한 줄, 계문)마다 `한마디` 단추가 생기고, 단원에게는 매일 맨 위에 한 번 떴다가 그 글 밑에 남습니다. 실행 전에는 예전처럼 그날 전체에 한 말씀으로 남습니다. 10·11·17번 SQL을 다시 실행했다면 18번도 다시 실행합니다.
25. **단장님께 보내기·아이디로 초대**: `SQL Editor` → `supabase/19_send.sql`을 통째로 붙여 넣고 `Run`(24번 다음에). 수확 증서 창과 기초조사서 창에 `단장님께 보내기`가 생기고, 단장은 `우리 단`의 그 단원 `받은 것`에서 분석·문답받을 거리를 보고 한마디를 남기거나 승인·의견을 보냅니다. 단장은 `아이디로 초대`를 할 수 있고, 받은 분은 매일 맨 위에서 확인합니다. 실행 전에는 아무것도 보이지 않습니다. 8·10번 SQL을 다시 실행했다면 19번도 다시 실행합니다.
26. **서버 점검 보완**: `SQL Editor` → `supabase/20_limits.sql`을 통째로 붙여 넣고 `Run`(25번 다음에). 그 뒤 `ai-gamjeong`과 `push-evening` 함수를 `2_ai-gamjeong.ts`·`7_push-evening.ts` 새 내용으로 다시 `Deploy`합니다(SQL을 먼저). 알림 기기는 승인된 분만 한 사람 5곳, AI 감정 하루 횟수는 한국 밤 12시에 새로 세고, 서버 보관본은 최근 48벌에 지난 30일의 하루 한 벌을 더 두며, 계문을 나누지 않으면 서버에서도 계문을 빼고, 이달의 일기는 한 달 5편까지입니다.

**옛 번호 SQL은 다시 실행하지 않습니다.** 뒤 번호에서 고친 것이 되돌아갑니다. 새 번호만 차례대로 한 번씩 실행합니다.

## 운영

- **AI 사용**: 승인된 가입자만 쓸 수 있습니다(`members.approved`, 20번 가입 승인과 같은 칸).
- **일기 열람**: `Table Editor` → `diaries` (관리자만 전체 열람).
- **사용 횟수**: `ai_usage`. 하루 한도와 모델은 `2_ai-gamjeong.ts` 맨 위 `DAILY`, `MODEL`에서 바꿉니다.
- **로그아웃**하면 그 기기의 일기는 지워지고 서버에만 남습니다(함께 쓰는 컴퓨터 대비).

## Claude 베타판과 다른 점

- AI 감정·소견은 Claude 로그인 대신 이 페이지 로그인으로 씁니다.
- 이달의 일기 함께 읽기, 말로 적기, 이미지 내려받기 단추는 Claude 전용이라 여기서는 꺼져 있습니다(이미지는 길게 눌러 저장).
