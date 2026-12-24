# MindLog 활용 가이드(index.html)를 만든다. 그림은 tools/shots2.py가 실제 앱을 웹 화면 폭(1280)으로 찍은 것(img/),
# 번호 자리는 img/meta.json(찍을 때 글자 위치를 잰 값)을 쓴다. 고친 뒤: python3 build.py
import json
META = json.load(open('img/meta.json'))
N = '①②③④⑤⑥⑦⑧⑨'

def fig(img, items, title='', lead='', tip='', cls=''):
    """items: [(meta 번호 또는 None, 설명)] — 번호가 잡힌 것만 그림 위에 동그라미를 찍는다"""
    pts, lis, k = [], [], 0
    for mi, text in items:
        m = META.get(img, [])
        p = m[mi] if mi is not None and mi < len(m) else None
        if p:
            pts.append(f'<span class="pin" style="left:{max(.3, p[0] - 2.6)}%;top:{p[1]}%">{N[k]}</span>')
            lis.append(f'<li><span class="mk">{N[k]}</span>{text}</li>'); k += 1
        else:
            lis.append(f'<li class="plain">{text}</li>')
    h = f'<h3>{title}</h3>' if title else ''
    l = f'<p>{lead}</p>' if lead else ''
    t = f'<p class="tip">{tip}</p>' if tip else ''
    return f'''<div class="fig{cls}">{h}{l}<figure><img src="img/{img}.webp" alt="{title or img} 화면" loading="lazy">{''.join(pts)}</figure>
<ol class="ex">{''.join(lis)}</ol>{t}</div>'''

sec = lambda id_, cls, kick, h2, lead, body: f'<section id="{id_}" class="sec {cls}"><p class="kick">{kick}</p><h2>{h2}</h2><p>{lead}</p>{body}</section>'

intro = sec('intro', '', '0 · 예시 단원 소개', '가상 단원 한결의 3년', '''이 안내의 화면은 모두 <b>실제 MindLog 앱</b>에서 찍은 것입니다. 앱에 <b>가상 단원 한결(가명)</b>의 3년치 기록을 넣고 컴퓨터 화면 그대로 찍었습니다. 원기111~113년 세 해를 채웠고(3년 화면의 사정 주기도 이 세 해에 맞춰 두었습니다), 한결은 법마상전급 단원으로 정했습니다.''', '''
<table class="tbl"><tr><th></th><th>원기111</th><th>원기112</th><th>원기113</th></tr>
<tr><td>일기 쓴 날</td><td>213일</td><td>297일</td><td>309일</td></tr>
<tr><td>정기일기</td><td>12편</td><td>34편</td><td>40편</td></tr>
<tr><td>유념 50% 넘긴 달</td><td>0달</td><td>6달</td><td>12달</td></tr>
<tr><td>'진심' 범과</td><td>32번</td><td>25번</td><td>13번</td></tr></table>
<p class="sub">첫해에는 쓰다 말다 했고, 둘째 해 중반부터 꾸준해졌으며, 셋째 해에는 정기일기가 늘었습니다. 이 흐름이 <b>매일 → 매주 → 매월 → 매년 → 3년</b> 화면으로 어떻게 이어지는지 차례로 봅니다. 다섯 단계는 <b>마음밭 농사의 한 해</b>로 그려 두었습니다. 매일 새싹을 매고, 매주 물을 대고, 매월 이웃과 논둑을 걷고, 매년 거두어 씨앗을 고르고, 3년 곳간을 엽니다(『대종경』 수행품 59·60, 심전 계발). 화면마다 제목 앞 작은 표시가 그 단계입니다. 화면 속 일기 글과 숫자는 모두 지어 넣은 것입니다.</p>''')

daily = sec('daily', 'c1', '1 · 매일 · 일기', '하루를 적습니다', '원기113년 11월 16일(목), 한결이 적은 하루입니다. 아래쪽의 <b>매일 · 매주 · 매월 · 매년 · 3년</b> 단추로 언제든 단계를 옮겨 다니고, 넓은 화면에서는 왼쪽 목록으로 매일 안의 화면을 오갑니다.', ''.join([
    fig('d1_today', [(0, '<b>날짜 ▾</b>: 눌러서 지난 날의 일기를 엽니다. 어제 일기까지는 고칠 수 있고, 그 전 날은 보기만 하며 빠뜨린 것은 "덧붙이기"로 남깁니다.'),
                     (1, '<b>⚙ 설정</b>: <b>내 정보 설정</b>과 <b>내 일기장 설정</b>(쓸 기능 켜고 끄기)이 들어 있습니다. 일기장 설정은 아래에서 따로 봅니다.'),
                     (2, '<b>오늘 한 줄</b>: 잠들기 전 하루를 한 줄로 적습니다. 한 줄만 적어도 일기를 쓴 날로 셉니다. "말로 적기"를 누르면 말한 것이 글로 들어갑니다.'),
                     (3, '<b>말로 적기 · 씨앗 심기</b>: "씨앗 심기"를 누를 때마다 한 줄씩 쌓입니다. 그 아래 <b>이번 주</b>에는 날마다 한 일이 많을수록 자라는 작물이 보이고, 교당내왕을 챙긴 날은 물을 주어 꽃이 핍니다.'),
                     (None, '넓은 화면에서는 오른쪽에 <b>오늘의 유무념</b> 상자가 떠 있어 바로 셀 수 있습니다. 달력은 <b>이번 주</b>의 "이달 달력"으로, 지난 일기는 화면 아래쪽의 "지난 일기 보기"로 갑니다.'),
                     (5, '화면 아래 다섯 단추로 <b>매일 · 매주 · 매월 · 매년 · 3년</b>을 오갑니다.')],
        '오늘의 일기', '앱을 열면 처음 보이는 화면입니다. 제목 아래 두 줄은 그날 일기를 적었는지에 따라 바뀝니다.'),
    fig('d2_more', [(0, '<b>상시일기</b>: 날마다 적는 일기입니다. 카드 아래에 오늘 적은 유념·무념이 보입니다.'),
                    (1, '<b>정기일기</b>: 마음이 크게 흔들린 날 더 깊이 적습니다.'),
                    (None, '<b>지난 일기 보기</b>: 적어 온 일기를 목록으로 보고 "짜증", "감사" 같은 낱말로 찾습니다.'),
                    (None, '<b>이달의 일기 함께 읽기</b>: 단원들이 내놓은 정기일기를 함께 읽습니다.')],
        '오늘 더 적어 볼까요', '오늘의 일기 화면 아래쪽입니다.'),
    fig('d3_cfg', [(0, '<b>한 번에 고르기</b>: 간이일기 · 상시일기 · 정기일기까지 가운데 묶음을 고르면 그에 맞는 기능이 한꺼번에 켜집니다. 처음 쓰는 분은 간이일기로 가볍게 시작해도 됩니다.'),
                   (1, '<b>심고·기도</b>'), (2, '<b>상시응용 주의사항</b>: 1~6조가 들어 있어 늘 켜 둡니다.'),
                   (3, '<b>계문</b>: 급별 계문과 심계'),
                   (4, '<b>정기일기</b>: 작업 시간 수, 수입·지출, 처리건·감각감상'),
                   (None, '기능마다 무엇이 들어 있는지 한 줄 안내가 있고, 누르면 켜고 끕니다. 끈 기능은 상시일기·정기일기 화면에서 탭이 사라집니다. 끈 기능도 점검표와 신분검사에서는 따로 채울 수 있습니다.')],
        '내 일기장 설정 (1층)', '오른쪽 위 "⚙ 설정"에서 "내 일기장 설정"을 누르면 오늘의 일기 위에 열립니다. 여기서는 <b>기능을 켜고 끄는 것</b>만 하고, 칸의 세부 조정은 각 탭에서 합니다.'),
    fig('s_sg', [(0, '상시일기는 세 갈래 탭(심고·기도 / 상시응용 주의사항 / 계문)으로 나뉩니다. 교당내왕시 주의사항은 매주 화면에서 챙깁니다. 탭 아래 작은 글씨로 오늘 적은 것이 요약됩니다.'),
                 (1, '<b>아침 · 밤 교법 심고</b>를 올렸는지 적습니다. 같은 탭에 <b>기도</b> 칸도 있습니다.'),
                 (2, '<b>올림</b>을 누르면 표시됩니다. "심고문 보기"를 열면 심고문 전문이 나옵니다.')],
        '상시일기 ① 심고·기도'),
    fig('s_au', [(0, '<b>1조</b> 응용하는 데 온전한 생각으로 취사하기를 주의할 것이요 — 그 아래에 <b>유념·무념</b>을 적습니다. 조목(나의 유무념)별 번수가 모여 위 합계가 저절로 셈해집니다. 한결은 "말하기 전에 한 번 멈추기"와 "아침 좌선"을 조목으로 정했습니다.'),
                 (2, '<b>2조</b> 미리 연마: 내일 할 일을 시간표에 미리 그려 둡니다.'),
                 (3, '<b>3조</b> 경전 연습 · <b>4조</b> 의두 연마: 연습·연마한 시간(분)과 붙든 의두 한 줄'),
                 (4, '<b>5조</b> 염불·좌선한 시간(분)'),
                 (5, '<b>6조</b> 오늘 돌아보기: 위에 적은 것이 저절로 모여 유념 비율, 조목 챙김, 계문 범과가 한눈에 보입니다.')],
        '상시일기 ② 상시응용 주의사항', '조마다 제목은 『정전』 수행편 상시 훈련법의 원문 그대로이고, 그 아래 작은 글씨가 적는 칸의 이름입니다. 탭 위의 "○/6조"는 오늘 챙긴 조의 수입니다.',
        '6조 아래에는 오늘 범과를 적은 계문의 풀이와 대치방법이 바로 펼쳐집니다(『계문 공부길』 문구).'),
    fig('s_ky', [(0, '<b>보이는 급</b>: 내 정보 설정에 적은 내 급으로 시작합니다. 여기서 바꿔 보면 그 자리에서만 바뀌고, "내 정보의 급으로 되돌리기" 단추가 나옵니다.'),
                 (1, '범과가 있는 계문에만 번수를 적습니다. 범과가 없는 날은 <b>오늘 범과 없음</b>을 눌러 두면 그날 계문을 돌아본 것으로 셉니다. 이날 한결은 회의에서 성을 낸 일로 <b>진심</b>에 1을 적었습니다. 조목 옆 ⓘ를 누르면 『계문 공부길』의 풀이가 펼쳐집니다.'),
                 (2, '<b>심계(말자는 조목)</b>: 30계문을 넘어 스스로 세운 계입니다. 허위·편심·아상은 신분검사 부당등급과 이어지는 기본 조목입니다.'),
                 (3, '한결이 스스로 세운 조목 "남의 말 끊고 끼어들기"입니다. 맨 아래 칸에 적고 "더하기"를 누르면 생깁니다.'),
                 (4, '탭 아래 안내: <b>교당내왕시 주의사항</b>(문답·감정·해오·입선·예회·소득 반조)은 매주 화면에서 챙깁니다.')],
        '상시일기 ③ 계문'),
    fig('s_deco', [(0, '<b>이 탭 꾸미기</b>를 누르면 지금 보고 있는 탭의 칸만 꾸미기 모양으로 바뀝니다. 다 하면 "꾸미기 마치기"를 누릅니다.'),
                   (2, '<b>칸 서랍</b>: 그 탭에 붙일 수 있는 칸만 나옵니다. 눌러서 붙이거나 끌어서 원하는 자리에 놓습니다.'),
                   (3, '<b>다 됐어요</b>로 마칩니다.'),
                   (None, '칸 머리의 손잡이(⠿)를 끌거나 ↑↓로 자리를 바꾸고, ×로 뗍니다. 한 탭의 칸을 모두 떼면 그 탭에는 "이 탭에 붙인 칸이 없습니다"와 "이 탭 꾸미기" 단추가 나옵니다.')],
        '이 탭 꾸미기 (2층)', '계문 탭에서 "이 탭 꾸미기"를 누른 모습입니다. 정기일기 화면에는 같은 자리에 "정기일기 꾸미기"가 있습니다.'),
    fig('j0_mode', [(0, '<b>무엇을 적을까요</b>: 심신작용 처리건과 감각감상 가운데 오늘 쓸 것을 먼저 고릅니다.'),
                    (1, '<b>어떻게 적을까요 · 길잡이 따라 적기</b>: 단계와 칸 안내를 따라 나눠 적습니다.'),
                    (2, '<b>자유롭게 적기</b>: 정해진 칸 없이 한 번에 적습니다.'),
                    (3, '<b>적는 법 다섯 가지</b>: 접혀 있고, 누르면 펼쳐집니다.'),
                    (4, '<b>감정 기준 · 본보기 보기</b>: 넓은 화면에서는 오른쪽에 열려 일기와 나란히 대조합니다.')],
        '정기일기 · 두 갈래', '정기일기 화면 위쪽에는 <b>작업 시간 수</b>와 <b>수입·지출·혜시·혜수</b> 칸이 있고, 그 아래가 오늘의 공부 기록입니다.'),
    fig('j1_jg', [(0, '<b>경계와 처리한 실경</b>: 있었던 일을 사진 찍듯, 제3자의 눈으로 적습니다.'),
                  (1, '<b>시비이해를 밝혀 보기</b>: 온전하게 시비이해를 밝혀 어떻게 취사했는지 적습니다.'),
                  (2, '<b>스스로 점검</b>: 다섯 가지 틀을 지켰는지 스스로 체크합니다. 감정은 지도인(단장)이 합니다.'),
                  (3, '<b>AI 감정 받아 보기</b>: 로그인한 단원은 AI에게 연습 감정을 받아 볼 수 있습니다. 연습용이라 법위사정 자료에 들어가지 않습니다.')],
        '길잡이 따라 적기', '상시일기의 "진심 1번"과 같은 일을 정기일기에 깊이 적었습니다.', '화면 속 정기일기 글은 이 안내를 위해 지어 쓴 예문입니다.'),
    fig('j3_free', [(0, '<b>자유롭게 적기</b>를 고른 모습입니다.'),
                    (1, '칸이 하나뿐입니다. <b>적는 법 다섯 가지</b>를 펼쳐 마음에 두고 한 번에 적습니다. 스스로 점검과 AI 감정은 그대로 쓸 수 있습니다.')],
        '자유롭게 적기'),
    fig('j2_share', [(0, '<b>이달의 일기에 내기</b>: 실려도 좋다고 표시한 뒤 내면, 가입한 단원들이 바로 읽을 수 있습니다.'),
                     (1, '<b>법명을 밝히고 싣기</b>에 표시하지 않으면 이름 없이 실립니다. 낸 일기는 언제든 거둘 수 있습니다.')],
        '이달의 일기에 내기', '정기일기 맨 아래입니다.'),
    fig('c1_cal', [(0, '<b>일기 달력</b>: 한 달 동안 <b>씨앗 심은 날</b>과 정기일기 편수가 보입니다.'),
                   (1, '날짜 아래 작물은 그날 한 일이 많을수록 자라고, 교당내왕을 한 주에는 꽃이 핍니다.'),
                   (2, '날짜를 누르면 그날 적은 것이 펼쳐지고, <b>이날을 단회 날로 정하기</b>를 할 수 있습니다.')],
        '지난 일기 · 달력'),
    fig('d4_ymfab', [(0, '<b>오늘의 유무념</b> 단추: 휴대폰의 매일 화면에서 오른쪽 아래에 작게 떠 있습니다. 어느 칸을 보고 있어도 따라옵니다.'),
                     (1, '<b>유념 · 무념</b>: 오늘 챙긴 순간(유념)과 놓친 순간(무념)을 센 숫자입니다. 둘은 같은 비중이라 색과 굵기를 같게 했습니다.'),
                     (None, '아직 센 것이 없으면 "눌러서 유무념 체크"라고 보입니다. 왼쪽 작물 그림은 오늘 적은 만큼 자랍니다. 글을 적으려고 칸을 누르면 단추가 잠시 사라집니다. 씨앗 심기 같은 저장 단추를 가릴 때도 잠시 비켜 줍니다.')],
        '오늘의 유무념 단추 (휴대폰)', '휴대폰 화면에서만 보입니다. 상시일기 칸까지 가지 않고도 하루 중에 바로 셀 수 있습니다.', cls=' ph'),
    fig('d5_ymopen', [(0, '단추를 누르면 아래에서 <b>오늘의 유무념</b> 창이 올라옵니다.'),
                      (1, '오늘 센 <b>총 유념 · 무념</b>입니다.'),
                      (3, '조목마다 <b>유념 · 무념 단추</b>를 한 번 누를 때마다 하나씩 늘고, 옆의 <b>−</b>를 누르면 하나 줄어듭니다.'),
                      (4, '<b>닫기</b>를 누르면 원래 화면으로 돌아갑니다.'),
                      (5, '<b>상시일기에서 관리</b>: 조목 이름을 고치거나 더 자세히 적으려면 상시일기 칸으로 갑니다.')],
        '유무념 창에서 바로 세기', '', cls=' ph'),
]))

week = sec('weekly', 'c5', '2 · 매주 · 법회', '한 주를 교당에 들고 갑니다', '원기113년 11월 13~19일, 한결의 <b>매주</b> 화면입니다. 교당내왕시 주의사항을 <b>오기 전 → 교당에서 → 돌아와서</b> 흐름으로 챙깁니다. 위의 작은 주 밭(작물 7칸 · 물방울 6개)이 따라오며 이번 주에 챙긴 것을 보여 줍니다.', ''.join([
    fig('w1_week', [(0, '<b>1조 문답</b>: 교당에서든 전화로든 지낸 일을 문답한 날을 누릅니다. 조마다 『정전』 원문이 붙어 있고, 법회 날에는 <b>법회</b> 딱지가 붙습니다.'),
                    (1, '<b>오기 전 · 2조 감정</b>: 이번 주 정기일기가 감정 받을 거리로 모입니다. 받았으면 표시합니다.'),
                    (2, '<b>3조 해오</b>: 붙든 의두와 여쭐 것이 한 줄씩 모입니다. 여기서 바로 적고, 여쭐 것은 ×로 지웁니다.'),
                    (3, '<b>교당에서 · 5조 예회</b>: <b>모든 일을 미리 처결함</b>과 <b>예회 참석</b>은 법회 날이 되면 누를 수 있습니다. 법회 요일은 내 정보 설정에서 바꿉니다.'),
                    (4, '<b>돌아와서 · 6조 소득 반조</b>: 감각된 것, 밝아진 의심, 생활에 쓸 것을 적습니다. 예회일 일기에 함께 저장됩니다.'),
                    (None, '4조 입선은 맨 아래에 접혀 있고, 선기 때 펼쳐서 누릅니다.')],
        '교당내왕시 주의사항'),
    fig('w2_sum', [(0, '아래 <b>이번 주 법회 준비</b> 띠를 누르면 <b>이번 주 법회에서 나눌 것</b> 창이 열립니다.'),
                   (1, '일기 적은 날, <b>유념 비율</b>(지난주와 견줌), 범과, 가장 잦은 계문이 한 줄로 나오고, 그 아래 <b>문답·감정 받을 거리</b>와 <b>의두·여쭌 것</b>이 모입니다.'),
                   (2, '<b>한 주 자세히</b>: 잘 챙긴 것, 살필 점, 교당내왕, 오늘 한 줄을 펼쳐 봅니다.'),
                   (4, '<b>정리 복사하기</b>: 복사해서 지도인께 보내거나 교당에서 꺼내 봅니다. 왼쪽을 펼치면 복사될 글을 미리 봅니다.')],
        '교당 문답·감정용 한 주 정리'),
]))

month = sec('monthly', 'c2', '3 · 매월 · 교화단', '한 달이 점검표가 됩니다', '원기113년 11월 말, 한결의 <b>매월</b> 화면입니다. 한 달 일기가 저절로 모여 점검표가 됩니다. 점검표의 빈 칸은 <b>잡초</b>여서 채울 때마다 한 포기씩 뽑히고, 다 채운 뒤 <b>이달 점검 저장</b>을 누르면 꽃이 열매로 바뀝니다.', ''.join([
    fig('m1_top', [(0, '<b>일기로 채움 / 직접 적기</b>: 매일 일기를 쓰는 단원은 일기로 채우고, 쓰지 않았다면 직접 적습니다.'),
                   (1, '<b>이달 단회 날</b>: "달력에서 정하기"로 날을 정해 둡니다.'),
                   (2, '<b>상시일기 점검 · 제출과 발표</b>: 여기서 채운 값이 제출용 이미지와 발표 예문에 그대로 들어갑니다. 달마다 유념 비율 그래프는 매년 화면에 있습니다.'),
                   (None, '매주 · 매월 · 매년 · 3년의 제목 아래 설명은 처음에만 펼쳐 보이고, 다음부터는 접혀 있어 <b>설명 보기</b>를 누르면 열립니다.')],
        '이달 점검 시작'),
    fig('m2_kye', [(0, '<b>내 계문 보기</b>를 펼치면 이달 많이 적힌 계문의 풀이가 나옵니다. 본인만 보는 칸입니다.'),
                   (1, '<b>범계의 원인 · 대치방법</b>을 열어 왜 범했는지, 어떻게 다스릴지 살펴봅니다.')],
        '이달 많이 적힌 계문'),
    fig('m3_sheet', [(0, '<b>금색 테두리 칸</b>은 이달 일기에서 센 값이 있는 칸입니다. 채운 뒤에도 고칠 수 있습니다.'),
                     (1, '<b>일기 값으로 채우기</b>: 누르면 1~6조와 심고·기도가 일기에서 센 날수로 채워집니다.'),
                     (2, '칸 아래 "일기 26일 → 甲"처럼 근거가 함께 보입니다. 아직 고르지 않은 칸은 차분한 색으로, 직접 고른 값이 일기 값과 다르면 빨간색으로 보입니다. 1조는 유념(온전한 생각으로 취사를 챙긴 순간)이 있는 날을 셉니다.'),
                     (3, '<b>교당내왕시주의사항</b>: 문답·감정·해오·법회·소득 날수(매주 화면과 이어짐)'),
                     (4, '<b>계문</b>: 급마다 범한 계문 수'),
                     (5, '<b>유무념(첨1·첨2)</b>: 나의 유무념 조목의 유념·무념 번수와 실행 정도')],
        '상시일기 점검표', '상시일기장의 월 점검표 양식 그대로입니다.'),
    fig('m5_say', [(0, '아래 띠의 <b>이달 점검 저장</b>을 누른 뒤 <b>단회 제출·발표 준비</b>를 누르면 <b>이달 단회에서 나눌 것</b> 창이 열립니다.'),
                   (1, '<b>이미지 내려받기</b>: 제출용 점검표를 이미지로 내려받아 단회에 냅니다. 바로 아래 <b>점검표 미리보기</b>로 낼 모양을 확인합니다.'),
                   (2, '<b>단회 발표 예문</b>: 점검표 값으로 "저의 상시일기를 발표하겠습니다…"로 시작하는 발표 글이 나옵니다.'),
                   (3, '괄호로 남은 칸은 상자 안에서 바로 채울 수 있습니다.'),
                   (4, '<b>복사</b>해서 단회에서 읽습니다.')],
        '단회 제출·발표 준비', cls=' ph'),
]))

year = sec('yearly', 'c3', '4 · 매년 · 신분검사', '한 해가 신분검사로 모입니다', '원기113년 말, 한결의 <b>매년</b> 화면입니다. 수위단회사무처 신분검사 초안의 문항·척도를 그대로 쓰고, 한 해 일기와 12달 점검표가 근거로 곁에 놓입니다. 매긴 뒤에는 아래 띠로 <b>신분검사 저장 → 수확 증서 만들기</b>를 합니다.', ''.join([
    fig('y1_top', [(0, '<b>신분검사할 해</b>: 연도 카드를 눌러 고르고, 좌우 화살표로 넘깁니다. 그 아래 열두 칸은 월 점검표를 다 채운 달마다 열매 한 알이 맺힙니다.'),
                   (1, '<b>법위 말로 보면</b>: 급별 부당등급 점수와 "따로 뗄 것 없음" 계문 수가 요약됩니다.'),
                   (2, '<b>유념 비율</b>: 한 해 상시일기의 유념 비율. 아래 <b>달마다 유념 비율</b> 막대를 누르면 그 달 점검으로 갑니다.'),
                   (3, '<b>당연등급 · 부당등급 · 수지대조 · 자기평가</b> 네 탭. 탭 아래 둥근 칩이 갈래(신심·서원·공심…)이고 옆 숫자가 점수입니다.'),
                   (4, '<b>원문 설명</b>: 신분검사 안내서의 설명이 그대로 나옵니다. 오른쪽 위 "설명 접기"로 접고 펼칩니다.'),
                   (5, '문항마다 0~5 가운데 하나를 누릅니다. 아래에 고른 단계의 뜻이 나옵니다.')],
        '당연등급'),
    fig('y_bu', [(0, '<b>일기로 미리 고른 값</b>: 한 해 일기에 적힌 범과 횟수로 단계를 미리 골라 둡니다. 실제와 다르면 눌러 고칩니다.'),
                 (1, '계문마다 <b>일기 기준</b>이 표시된 칸이 미리 골라진 값입니다.')],
        '부당등급', '부당등급은 기억이 아니라 한 해 일기의 범과 횟수를 보며 매깁니다.'),
    fig('y_diff', [(0, '원기113년, 한결의 일기에는 진심 범과가 13번 적혔습니다. 일기 기준은 6점 "반 정도 떼었다"입니다.'),
                   (1, '이보다 범과가 드문 쪽("거의 떼어 버렸다")을 고르면 <b>"일기보다 적게 매김"</b>이 붙습니다. 틀렸다는 뜻이 아니라 단장과 문답할 거리라는 표시입니다.')],
        '일기 기준과 어긋날 때'),
    fig('y_suji', [(0, '<b>전년도까지 계를 처음 적는다면</b>: 접혀 있는 이 칸을 펼쳐 문답에 답하면 전년도까지의 계를 어림해 넣어 줍니다. 이듬해부터는 지난해 기록에서 이어집니다.'),
                   (1, '<b>혜시 전년도까지 계</b>와'), (2, '<b>혜시 본년분</b>처럼 수지대조 칸을 차례로 적습니다. 정기일기에 적은 혜시·혜수도 여기로 모입니다. 칸마다 접혀 있는 "작성 방법"을 펼치면 안내서의 설명이 나옵니다.')],
        '수지대조', '화면의 금액은 지어 넣은 값입니다.'),
    fig('y_self', [(0, '<b>해 보면서 새로 발견한 나</b>'), (1, '<b>내년에 날마다 상시일기로 점검할 계문</b>: 올해 가장 자주 적힌 계문이 함께 보입니다.'),
                   (2, '<b>가장 키우고 싶은 당연등급</b>'), (3, '<b>종합 평가</b>')],
        '자기평가', '여기서 고른 계문과 실천은 내년 상시일기의 첨(유무념)과 심계로 이어 적습니다.'),
    fig('y5_12', [(0, '<b>월 점검표 12개월 요약</b>: 단회에 매달 낸 점검표가 모입니다.'),
                  (1, '조목마다 달별 등급과 날수가 한 표에 보이고, 당연등급과 법위사정의 근거가 됩니다.')],
        '월 점검표 12개월 요약', '매년 화면 맨 아래입니다.'),
    fig('y6_hv', [(0, '<b>수확 증서</b>: 아래 띠에서 <b>신분검사 저장</b>을 누르면 띠가 <b>수확 증서 만들기</b>로 바뀌고, 누르면 증서 창이 열립니다.'),
                  (None, '증서에는 일기 적은 날, 유념 비율, 정기일기 편수, 신분검사 결과, 혜시·혜수 계와 부빈 결과, <b>내년에 심을 씨앗</b>이 담깁니다. 씨앗은 직접 고치기 전까지 지금 값을 따라갑니다.'),
                  (None, '<b>확인 번호</b>는 신분검사 값으로 만듭니다. 값을 고친 뒤 띠를 다시 누르면 증서를 새로 그리고, 바뀐 때에만 번호와 시각이 달라집니다.'),
                  (1, '내려받은 증서 이미지를 단장께 보내면, 단장은 확인 번호를 단원 앱의 지금 번호와 견주어 확인합니다.')],
        '한 해를 거두기 · 수확 증서', cls=' ph'),
]))

three = sec('three', 'c4', '5 · 3년 · 법위사정', '3년이 기초조사서로 이어집니다', '세 번의 신분검사와 3년치 일기, 월 점검표가 <b>교도 법위 기초 조사서</b> 칸 순서로 모입니다.', ''.join([
    fig('t1_top', [(0, '<b>사정 주기</b>: 앱의 기본값은 <b>원기115년 법위사정</b>(원기112년 4월 ~ 114년 7월)입니다. 이 화면은 한결의 기록에 맞춰 111~113년으로 바꾼 모습입니다.'),
                   (1, '<b>사정 설정</b>: 사정 연도와 행정 기간(시작·마감 연월)을 바꾸거나 다음 주기를 더합니다.'),
                   (None, '그 아래 <b>세 해의 곳간</b>에는 해마다 거둔 수확 증서가 나란히 놓입니다. <b>초록</b>은 추천 등급, <b>진한 파랑</b>은 본인이 고른 등급, <b>빨간 동그라미</b>는 단장 판정입니다. 본인이 고른 등급은 저장됩니다.')],
        '교도 법위 기초 조사서'),
    fig('t1_form', [(0, '양식의 머리 칸(법명·연령·입교·출가 등)은 "내 정보 설정"에 적은 값이 들어갑니다.'),
                    (1, '<b>참고</b>: 세 해(111·112·113)의 값이 나란히 보입니다.'),
                    (2, '<b>추천</b>: 세 해를 2 : 3 : 5로 평균(특40·갑30·을20·병10)해 가장 가까운 등급입니다. 아래에 계산식이 함께 나옵니다.')],
        '', '양식은 실제 기초조사서 칸 순서 그대로입니다.'),
    fig('t2_bm', [(0, '<b>법마상전급 3</b>("반수 이상 법의 승")은 유념이 반수를 넘은 달의 비율로 봅니다.'),
                  (1, '한결은 원기111년 병, 112년 을, 113년 특이었습니다. 최근 해에 무게를 두어 평균하면 <b>갑</b>이 추천됩니다. 첫해가 낮아도 꾸준히 올라온 흐름이 반영됩니다.')],
        '법마상전급 칸'),
    fig('t3_flags', [(0, '<b>문답할 거리</b>: 사정 전에 단장과 나눌 이야기가 저절로 모입니다. 점수가 아니라 근거를 함께 보는 자리입니다.'),
                     (1, '<b>일기 기재 일수</b>: 일기를 적은 날이 적으면, 범과가 적은 것이 실제인지 확인하자는 물음이 붙습니다.'),
                     (2, '<b>당연등급이 기록과 어긋남</b>: 본인 점수와 일기 기록이 맞지 않는 칸을 짚어 줍니다.')],
        '문답할 거리'),
    fig('t4_img', [(None, '아래 띠의 <b>기초조사서 저장</b>을 누르면 곳간이 금빛으로 바뀌고 제출용 창이 열립니다.'),
                   (0, '<b>이미지 내려받기</b>'),
                   (1, '<b>PDF로 저장 / 인쇄</b>: 매긴 등급(동그라미)과 머리 칸, 의견만 들어가고 참고·추천·계산식은 빠집니다.')],
        '제출용 기초조사서', '연동되지 않는 칸은 비워 두니, 출력한 뒤 손으로 적습니다.', cls=' ph'),
]))

rest = '<section id="rest" class="sec"><p class="kick">로그인하면</p><h2>서버에 연결되어야 보이는 화면</h2><p>가입해 로그인한 단원에게만 움직이는 화면입니다. 시험 계정(한결)으로 로그인해 원기111년 12월 19일에 찍었습니다.</p>' + ''.join([
    fig('r1_ai', [(0, '<b>AI 감정 받아 보기</b>: 정기일기를 적은 뒤 누르면 연습 감정이 나옵니다. 한 사람이 하루에 쓸 수 있는 횟수가 정해져 있습니다.'),
                  (1, '<b>공감</b>: 쓴 사람의 마음과 상황을 먼저 알아줍니다.'),
                  (2, '<b>지금 모습</b>: 적는 법의 틀(주제·당일 기재·객관성·주제 유지·취사)로 비추어 잘된 것부터 말합니다.'),
                  (3, '<b>나아갈 방향</b>: 다음 일기에서 해 볼 한 가지'),
                  (4, '<b>감정</b>: 감정 기준에 견준 등급과 까닭. 연습용이라 법위사정 자료에 들어가지 않고, 문답·감정은 단장과 합니다.')],
        'AI 연습 감정', '정기일기 화면에서 "AI 감정 받아 보기"를 누른 모습입니다.', '화면 속 일기와 감정은 이 안내를 위해 적어 본 것입니다.'),
    fig('r2_share', [(0, '<b>이달의 일기</b>: 지난 일기 화면의 두 번째 탭입니다.'),
                     (1, '단원이 "이달의 일기에 내기"로 낸 정기일기가 실립니다. 법명을 밝히지 않으면 이름 없이 날짜와 갈래만 보입니다.'),
                     (2, '<b>거두기</b>: 내가 낸 일기는 언제든 거둘 수 있습니다.')],
        '이달의 일기 함께 읽기', '가입한 단원 모두가 함께 읽는 화면입니다.', '이 안내를 찍은 뒤 일기는 바로 거두었습니다.'),
    fig('r3_sj', [(0, '<b>이달의 선진님 일기</b>: <b>청타원 박길선 선진님</b>의 일기(기사년, 수위단회사무처 엮음)를 원문 그대로 실었습니다. 원기112년 1월부터 달마다 한 편씩 바뀝니다. 지금은 6편이 차례로 돌아가며, 지난 글도 다시 볼 수 있습니다.')],
        '이달의 선진님 일기', '「이달의 일기」에서 단원들이 낸 일기와 따로 보입니다.'),
]) + '</section>'

use = '''<section id="use" class="sec"><p class="kick">휴대폰에서</p><h2>앱으로 설치하고, 여러 기기에서 이어 쓰기</h2>
<p>MindLog는 휴대폰 홈 화면에 앱처럼 두고 쓸 수 있습니다. <a href="../MindLog/">처음 화면</a> 아래쪽 <b>앱 설치</b> 칸에서 시작합니다.</p>
<ul class="dl"><li><b>안드로이드</b>: <b>앱 설치</b>를 누르면 설치 창이 뜹니다. [설치]를 누르면 홈 화면에 MindLog 아이콘이 생깁니다.</li>
<li><b>아이폰</b>: Safari에서 <b>앱 설치</b>를 누르면 순서가 나옵니다. 아래쪽 <b>공유</b> 버튼 → <b>홈 화면에 추가</b> → <b>추가</b>.</li>
<li><b>카카오톡으로 받은 링크</b>: 카톡 안의 브라우저에서는 설치할 수 없어, 휴대폰 브라우저(크롬·Safari)로 넘어가 열립니다. 넘어가지 않으면 오른쪽 아래 ⋯에서 <b>다른 브라우저로 열기</b>를 고르세요.</li></ul>
<p><b>여러 기기에서 쓸 때</b></p>
<ul class="dl"><li>한 계정으로 휴대폰과 컴퓨터에서 함께 쓸 수 있습니다. 다른 기기를 열면 서버의 새 기록을 불러옵니다.</li>
<li>두 기기에서 <b>같은 때에</b> 적으면 어느 쪽 기록을 남길지 묻습니다. 어느 쪽을 골라도 두 기록은 그 기기에 따로 보관해 둡니다.</li>
<li>되도록 한쪽에서 다 적은 뒤 다른 기기를 여세요.</li></ul>
<p><b>저녁 알림</b></p>
<ul class="dl"><li><b>내 정보 설정</b>에서 저녁 알림을 켜면, 그날 아무것도 적지 않은 날 밤 9시에 한 번 알려 드립니다.</li>
<li>달력에서 <b>단회 날</b>을 정해 두면 법회·단회 전날 저녁에도 알려 드립니다.</li></ul>
<p class="sub"><a href="../MindLog_beta/privacy.html">개인정보처리방침</a> · <a href="../MindLog_beta/delete.html">계정 삭제 안내</a></p></section>'''

start = '''<section id="start" class="sec end"><h2>이제 내 일기로 시작해 봅니다</h2><p>한결의 3년도 하루 한 줄에서 시작했습니다.</p>
<a class="btn" href="https://comechoi7-crypto.github.io/sik/MindLog_beta/">가입하고 내 일기 적기 ›</a>
<a class="lnk" href="../MindLog/">처음 화면으로 ›</a>
<p class="note">화면은 MindLog 베타(원기111년 12월 22일 앱 기준, 로그인 화면 두 장은 12월 19일)를 컴퓨터 화면 폭으로 찍었습니다. 앱이 바뀌면 그림과 조금 다를 수 있습니다.<br>문의 : 수위단회사무처 출가교화단과 최광식</p></section>'''

LOG = [
 ('알파버전 · 1차 시범판', '원기111. 12. 16 ~ 17 새벽 · 66판', '매일·매월·매년·3년을 한 점검 흐름으로 잇는 첫 판. 가상 단원 기록으로 동작하는 견본.', [
  '네 화면 틀: 상시일기 번수·첨·심계 / 월 점검표와 이미지 / 신분검사 4쪽(당연·부당·수지대조·자기평가) / 3년 기초조사서',
  '일기 범과 번수로 부당등급 미리 고르기, 3년 참고값·추천 등급(111:112:113 = 20:30:50 가중 평균)',
  '본인 선택이 추천과 다르면 "문답·감정 필요", 문답할 거리 자동 기재, 기초조사서를 출가용 양식1 배치로, 제출용 이미지',
  '연구용 도구: 반영 근거, 조항별 대조표, 연구 과제 점검 창(27개)',
  '바로잡은 오류: "한 입 두말" 계산 누락, 융화 점수 환산, 4조 "의두 연마"·5조 문구를 정전 원문대로, 연원지도 풀이, 근거 없는 유지비 설명·칸 삭제, 휴대폰 탭 잘림',
  '남은 한계: 정보 과다, 입력 저장 안 됨, 한 사람·한 브라우저 범위'], ['log_alpha']),
 ('베타버전 · 2차 시범판', '원기111. 12. 17', '알파판을 복사해 "매일 중심"으로 다시 짠 판.', [
  '화면 아래 매일·매월·매년·3년 단추 고정, 갈래별 파스텔 상징색',
  '오늘의 일기: 오늘 한 줄, 회고 거울, 이번 주 달력, 일기법 안내 카드 창',
  '상시일기를 탭으로(심고·기도 / 상시응용 / 교당 내왕시 / 계문), 교법 심고문, 『계문 공부길』 풀이 연결',
  '내 일기장 꾸미기(통치조단 규약의 간이일기 착안)',
  '정기일기: 작업 시간 수, 수입·지출·혜시·혜수, 처리건·감각감상 적는 법 5단계와 감정 기준·본보기 서랍',
  'AI 연습 감정·소견(법위사정 자료에 넣지 않음)'], ['log_beta']),
 ('디자인 시안 · 일기장 개편', '원기111. 12. 17 · 반영됨', '오늘의 일기·상시일기·정기일기 화면을 다시 그린 시안. 2차 시범판과 자체 가입판의 화면이 이 시안을 바탕으로 만들어졌고, 지금 앱은 여기서 더 발전했습니다.', [
  '색은 세 가지만: 상시 초록(날마다 자라는 공부), 정기 남색(한 걸음 더 깊이), 오늘 한 줄 꿀색(잠들기 전 등불) — 나머지는 먹색과 한지색',
  '칠하는 규칙: 꽉 찬 색은 한 화면에 주요 단추 하나, 고른 것은 연한 바탕과 ✓, 다른 일기로 가는 단추는 가는 쪽의 색',
  '오늘의 일기: 원불교 일기법 안내 한 줄, 잠들기 전 1분 "오늘 한 줄", 상시·정기일기 카드에 이어 쓰기 상태',
  '상시일기: 상시응용 1~6조를 한 화면에, 탭마다 적은 정도(○/6조) 표시, 내 급이 하나일 때 계문 두 줄 배치',
  '일기장 안내·꾸미기: 칸마다 이어지는 곳(↪ 정기일기, ↗ 점검표) 표시'], ['log_design01', 'log_design02', 'log_design05', 'log_design10']),
 ('베타버전 · 자체 가입판 ①', '원기111. 12. 17', '가입해서 쓰고, 일기가 서버에 저장되는 판의 시작.', [
  '이메일 가입·서버 저장·AI 감정 중계, 비밀번호 재설정, 오류 문구 한국어화',
  '가상 기록을 지우고 오늘 날짜에서 시작(제로 베이스), 말로 적기(음성 인식)',
  '로그아웃 뒤 빈 기록이 서버를 덮어쓰던 문제 수정',
  '이달의 일기(가입자 함께 읽기·법명 공개 선택·거두기), 기초조사서 머리 칸을 원본 양식대로',
  '매월: 단회 발표 예문, 일기로 채우기/한 달 점검 자동 전환, 점검표 5단계 재구성'], []),
 ('베타버전 · 자체 가입판 ②', '원기111. 12. 18', '매주 단계를 『정전』 교당내왕시 주의사항대로 세우고, 마음밭 농사 컨셉과 입구·소개를 갖춘 날.', [
  '매주(법회·교당내왕시 주의사항) 단계: 한 주 정리를 맨 위로, 1조 문답(교당·전화 모두), 2·3조 감정·해오 받을 것 목록과 여쭐 것 적는 칸, 5조 예회는 법회 날 하루(미리 처결함·참석), 6조 소득 반조',
  '상시일기에서 교당 내왕시 탭을 빼고 매주 화면으로(기록은 그대로), 법회 딱지(달력·매주), 법회 날 오늘의 일기 인사, 내 정보 설정에 법회 요일',
  '상시응용 1~6조 원문 제목, 꾸미기 두 층(내 일기장 설정/이 탭 꾸미기)과 빈 탭 안내, 내 급 기본값, 내 정보 설정을 모든 단원에게',
  '정기일기: 길잡이 따라 적기/자유롭게 적기, 머리 정리(무엇을 → 어떻게, 적는 법 접기), 단회 발표 예문을 스크롤 없이 한눈에',
  '로그인 때 기기 기록을 말없이 덮지 않게(어느 쪽을 쓸지 묻고 두 기록을 따로 보관), 화면(탭)이 바뀌면 맨 위부터, 화면 제목 위 여백',
  '입구 페이지, 첫 방문 소개 창(MindLog 열기 단추는 입구에서 고르게), 활용 가이드(가상 단원 3년치 실제 화면), 소개 페이지에 매주 카드·매주 장, 시범판 → MindLog 이름 통일',
  '마음밭 농사 컨셉: 단계 상징(매일 새싹·매주 물방울·매월 달·매년 볏단·3년 곳간)을 아래 탭·화면 제목·입구·소개 카드에',
  '매년 수확 증서: 올해 농사 거두기(거둔 시각·확인 번호), 고치면 다시 거두기, 내년 씨앗 고르기와 새해 첫 달 표시, 곳간(매년·3년), 단장 확인용 증서 이미지'], []),
 ('베타버전 · 자체 가입판 ③', '원기111. 12. 19', '화면을 다듬고 오류를 바로잡고, 앱으로 설치해 여러 기기에서 쓰게 한 날.', [
  '화면 다듬기·검토 반영: 매주 한 주 정리 위 숫자 타일 3칸·복사 단추를 정리 상자 안으로, 매월 이달 단회에서 나눌 것의 바뀌는 값만 강조, 매년 연도 카드로 고르기, 법위 말로 보면 타일 정렬, 3년 문답할 거리를 해마다 카드로·기초조사서 안내 카드, 저장 알림은 저장할 때만',
  '가독성: 다섯 단계 제목 글꼴·색 통일, 제목 아래 리드 문구를 두 줄(농사 한 줄 + 기능 한 줄)로 — 매일 씨앗·매주 물 주기·매월 김매기·매년 거두기·3년 곳간, 설명 접기 단추를 제목 줄에, 심고문 펼침 높이·카드 테두리·여백 정리',
  '처음부터 접어 두기: 수지대조 작성 방법·전년도까지 계 어림, 부당등급 계문 해설, 심고문, 점검표 제출 방법 (한 번 펼치면 그대로 기억)',
  '마음밭 농사 선화 워터마크: 매일 새싹·햇살, 매주 물뿌리개, 매월 달·밭고랑, 매년 벼 이삭, 3년 한옥 곳간, 월 점검표 12개월 요약에 볏단 (넓은 화면은 오른쪽 여백에, 인쇄에서는 빠짐)',
  '고친 오류: 점검표·수지대조에서 아직 고르지 않은 칸이 빨간색으로 뜨던 것(차분한 색으로), 3년 안내 카드 모양, 내 정보 설정을 열었다 닫으면 맨 위로 튀던 것, 매주 일기 적은 날이 늘 /7로 나오던 것',
  '여러 기기에서 쓸 때 기록이 꼬이던 것: 화면으로 돌아올 때마다 서버를 다시 확인해 새 기록을 불러오고, 그사이 다른 기기가 고쳤으면 덮어쓰지 않고 물음(두 기록은 기기에 따로 보관), 새것·옛것을 기기 시계 대신 서버 저장 표시로 판단. 여러 기기 안내를 로그인 창과 이 가이드에',
  '앱으로 설치(홈 화면 추가): 아이콘(초록 바탕 금빛 원 안의 밭고랑과 새싹), 앱 정보 파일, 인터넷이 끊겨도 마지막 화면이 열리게. 처음 화면 아래 앱 설치 칸(안드로이드는 버튼 한 번에 설치 창, 아이폰은 공유 → 홈 화면에 추가 그림 안내), 앱 화면에도 휴대폰 브라우저에서만 보이는 설치 안내(× 닫으면 30일), 카카오톡 안에서 열리면 휴대폰 브라우저로 넘기기',
  '활용 가이드: 그림과 설명을 새 화면으로, 로그인 화면(AI 연습 감정·이달의 일기)을 시험 계정으로 찍어 넣음(단장 화면은 구상 전이라 빼고 다음 과제로), 링크 미리보기 그림을 다섯 단계와 새 아이콘으로, 코드 설명 주석 되살림'], []),
 ('베타버전 · 자체 가입판 ④', '원기111. 12. 20', '휴대폰에서 일기를 이어 쓰게 돕는 단추와 알림, 설정 화면 정리, 추천 연구.', [
  '오늘의 유무념 단추(휴대폰): 그날 유념·무념 총계를 같은 색·같은 굵기로 표시(유념과 무념 모두 챙긴 마음이라 위아래를 두지 않음), 체크 전에는 "눌러서 유무념 체크"',
  '저녁 알림(웹 푸시): 밤 9시, 그날 일기를 적지 않았으면 한 줄 알림, 내일이 법회·단회 날이면 전날 저녁 알림(둘이 겹치면 한 번에). 한 줄·유무념·정기일기 무엇이든 적었으면 적은 것으로 봄. 내 정보 설정에서 밀어서 켜고 끔',
  '내 정보 설정 정리: 나·기초 조사서 칸·일기장·공개와 화면 네 묶음으로, 짧은 칸은 나란히, 열려 있는 동안 유무념 단추 숨김',
  '3년 화면의 조석심고·염불·좌선·기도·상시응용 평균: 월 점검표에 고르지 않은 달은 그달 일기에서 센 값으로 대신 계산(직접 고른 값이 먼저, 일기가 없는 달은 계산에서 뺌)',
  '개발 로그 정리: 자체 가입판을 날짜별로 나누고 같은 기능의 줄을 묶음',
  '활용 가이드: 맨 위에 찾기 칸과 #태그 단추 추가(말을 넣으면 그 화면으로 이동), 매일 단계 끝에 오늘의 유무념 단추 설명 추가'], []),
 ('베타버전 · 자체 가입판 ⑤', '원기111. 12. 21', '탭마다 주력 화면을 앞세우고, 마음밭 농사의 성취 그림을 넣은 날.', [
  '매월: 상시일기 점검·제출과 발표 카드를 가운데 두고 나머지는 접기, 단회 제출·발표 준비 창(점검표 미리보기·발표 예문), 상시 심고·기도 탭에 기도 칸',
  '3년: 사정 연도와 행정 기간을 설정값으로(기본 115년 사정), 연도를 원기111~125년으로 확장',
  '마음밭 성취 그림: 날마다 자라는 작물, 교당내왕 꽃, 오늘 범과 없음, 매월 잡초와 열매, 매년 열매 열두 칸, 3년 곳간',
  '아래 띠에서 저장 → 창: 이달 점검 저장, 신분검사 저장·수확 증서(혜시·혜수와 부빈 결과 추가), 기초조사서 저장(이미지·PDF), 본인이 고른 등급 저장'], []),
 ('베타버전 · 자체 가입판 ⑥', '원기111. 12. 22', '플레이스토어 등록 준비와 작은 손질.', [
  '개인정보처리방침 보완, 계정 삭제 안내 페이지',
  '매주 해오칸: 여쭐 것을 한 줄씩 보이고 × 삭제',
  '상시일기 수입·지출·혜시·혜수의 −/+ 를 1,000원 단위로'], []),
 ('베타버전 · 자체 가입판 ⑦', '원기111. 12. 24', '첫 화면에서 할 일이 바로 보이게 다듬은 날.', [
  '휴대폰의 오늘의 유무념 띠를 오른쪽 아래 작은 단추로, 저장 알림은 화면 위에 잠깐',
  '매주·매월·매년·3년 제목 아래 설명은 처음에만 펼치고 다음부터 "설명 보기"로',
  '위쪽을 한 줄로, 내 정보 설정·내 일기장 설정은 "⚙ 설정" 하나에',
  '매일 화면의 작은 바로가기 단추(상시일기·정기일기·달력·지난 일기) 정리'], []),
]
log = '<section id="log" class="sec log"><h2>개발 로그</h2><p class="small" style="margin:-6px 0 8px">줄마다 누르면 고친 내용과 그때 화면이 펼쳐집니다.</p><p class="small" style="margin:0 0 10px"><a href="../MindLogGrowth/"><b>마음밭 성장 요소 구상 보기 ›</b></a> 매일·매주·매월·매년·3년을 마음밭 농사로 그린 방법과 성장 규칙</p>' + ''.join(
    f'<details><summary><b>{t}</b> <small>{d}</small><span>{s}</span></summary><ul>{"".join(f"<li>{x}</li>" for x in l)}</ul>'
    + (f'<div class="lgi">{"".join(f"<a href=img/{g}.webp target=_blank><img src=img/{g}.webp alt=\"{t} 화면\" loading=lazy></a>" for g in im)}</div>' if im else '') + '</details>' for t, d, s, l, im in LOG) + \
    '<p class="small">다음 작업: 3년 법위사정 추천 개선(일기를 적은 날이 없는 해는 계산에서 빼고, 기재 일수가 적은 해는 추천 보류) · 단장 화면 구상 — 우리 단 단원 목록, 제출한 점검표·신분검사 받아 보기, 판정 저장과 돌려주기, 누가 어디까지 볼지(열람 범위·공개 동의)<br>숙제: 홈 화면 위젯 — 정식 앱(APK·플레이스토어)으로 감싸 안드로이드부터, 처음엔 보기만 하는 위젯<br>근거 자료: 『정전』 일기법·상시 훈련법, 『계문 공부길』, 감정기준 연구(원기103), 이용선(2015), 정금희·전영국(2014) 외</p><h2 style="margin-top:22px">연구 기록</h2><ul class="small"><li><a href="../MindLogBeobwi/">3년 법위사정 추천 연구 정리</a> · 원기111. 12. 20 · 데이터가 쌓이는 길, 추천 계산, 추천하지 못하는 칸과 교서 근거</li></ul></section>'

CSS = '''
:root{--paper:#F6F3EC;--ink:#1E2421;--sub:#5E625D;--line:#E4DFD3;--sun:#2E6B57}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.75 'Noto Sans KR',sans-serif;word-break:keep-all}
header{max-width:1100px;margin:0 auto;padding:40px 22px 8px}header .k{color:var(--sun);font-weight:800;letter-spacing:.2em;font-size:14px;margin:0}
header h1{font-size:40px;line-height:1.15;margin:.2em 0 .1em;font-weight:800}header h1 small{font-size:18px;color:var(--sub);font-weight:500}
header p{font-family:'Gowun Batang',serif;font-size:20px;margin:.4em 0 0}
nav{position:sticky;top:0;z-index:5;background:var(--paper);border-bottom:1px solid var(--line)}
nav div{max-width:1100px;margin:0 auto;padding:10px 16px;display:grid;grid-template-columns:repeat(5,1fr);gap:8px}
nav a{text-align:center;padding:8px 0;border-radius:12px;font-weight:700;text-decoration:none;background:var(--b);color:var(--c);opacity:.55}
nav a.on,nav a:hover,nav a:focus-visible{opacity:1;outline:2px solid var(--c);outline-offset:-2px}
.c1,nav a[href="#daily"]{--b:#CFE3D8;--c:#1F4E3F}.c5,nav a[href="#weekly"]{--b:#CCE3E8;--c:#1D4B57}.c2,nav a[href="#monthly"]{--b:#D3DCEE;--c:#2B3F6B}
.c3,nav a[href="#yearly"]{--b:#EEDFC4;--c:#5E4220}.c4,nav a[href="#three"]{--b:#E1D6E6;--c:#432F4E}
main{max-width:1100px;margin:0 auto;padding:0 22px 40px}
.sec{padding:36px 0 16px;scroll-margin-top:64px;border-bottom:1px solid var(--line)}
.kick{display:inline-block;margin:0;padding:2px 12px;border-radius:99px;background:var(--b,#e6e1d5);color:var(--c,var(--ink));font-weight:700;font-size:14px}
h2{font-size:28px;margin:.4em 0 .4em}h3{font-size:21px;margin:0 0 .3em;color:var(--c,var(--ink))}.sub{color:var(--sub)}
.fig{margin:40px 0 10px}.fig>p{margin:0 0 12px;max-width:52em}
figure{position:relative;margin:0 0 16px;border-radius:14px;overflow:hidden;border:1px solid var(--line);box-shadow:0 4px 18px #00000014;background:#fff}
figure img{display:block;width:100%;height:auto}
.pin{position:absolute;transform:translateY(-50%);width:26px;height:26px;border-radius:50%;background:#C0392B;color:#fff;display:grid;place-items:center;font-size:15px;font-weight:700;box-shadow:0 0 0 2px #fff,0 2px 6px #0005}
.ex{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:4px 32px}.ex li{position:relative;padding-left:34px;margin:0 0 10px}
.ex li .mk{position:absolute;left:0;top:2px;width:24px;height:24px;border-radius:50%;background:#C0392B;color:#fff;display:grid;place-items:center;font-size:14px}
.ex li.plain{grid-column:1/-1}.ex li.plain::before{content:'·';position:absolute;left:9px;font-weight:800}
.tip{background:#ffffffa0;border-left:4px solid var(--c,var(--sun));padding:10px 14px;border-radius:0 10px 10px 0;font-size:15px;color:var(--sub);margin-top:14px}
.tbl{width:100%;max-width:560px;border-collapse:collapse;margin:16px 0;background:#fff;font-size:15px}
.tbl th,.tbl td{border:1px solid var(--line);padding:8px 6px;text-align:center}.tbl td:first-child{text-align:left}
.dl li{margin:0 0 8px}.end{text-align:center}
.btn{display:block;margin:20px auto 10px;max-width:420px;padding:18px;border-radius:18px;background:#2E6B57;color:#fff;font-weight:800;font-size:18px;text-decoration:none;border:2px solid #C9A548}
.lnk{display:inline-block;margin:6px 10px;color:var(--sun)}.note{color:var(--sub);font-size:14px;margin-top:24px}
.log{border:0;font-size:14px;color:var(--sub)}.log h2{font-size:18px;color:var(--ink)}.small{font-size:13px}
.log details{border-top:1px solid var(--line);padding:8px 0}.log summary{cursor:pointer;display:flex;flex-wrap:wrap;gap:2px 10px;align-items:baseline;list-style:none;position:relative;padding-right:5.5em}.log summary::-webkit-details-marker{display:none}
.log summary::before{content:'›';display:inline-block;width:1em;color:var(--sun);font-weight:800;transition:transform .15s}.log details[open]>summary::before{transform:rotate(90deg)}
.log summary::after{content:'펼쳐 보기';position:absolute;right:0;top:2px;font-size:12px;color:var(--sun);border:1px solid var(--line);border-radius:999px;padding:0 9px;background:#fff}.log details[open]>summary::after{content:'접기'}.log summary:hover b{text-decoration:underline}
.log summary b{color:var(--ink)}.log summary span{flex-basis:100%;padding-left:1.1em}.log ul{margin:6px 0 4px;padding-left:2.2em}.lgi{display:flex;gap:10px;flex-wrap:wrap;margin:8px 0 6px 1.1em;align-items:flex-start}.lgi a{display:block;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:#fff}.lgi img{display:block;width:220px;height:auto;max-height:300px;object-fit:cover;object-position:top}.log li{margin:2px 0}
.ph{max-width:760px;display:grid;grid-template-columns:minmax(0,340px) 1fr;gap:0 28px;align-items:start}.ph>h3,.ph>p{grid-column:1/-1}.ph figure{grid-row:3}.ph .ex{grid-template-columns:1fr;grid-row:3;padding-top:8px}
.srch{max-width:1100px;margin:0 auto;padding:10px 22px 0}.srch input{width:100%;font:inherit;font-size:16px;padding:11px 16px;border:1.5px solid var(--line);border-radius:999px;background:#fff;color:var(--ink)}.srch input:focus{outline:2px solid var(--sun);outline-offset:1px}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 0}.chips button,.rs button{font:inherit;font-size:14px;border:1px solid var(--line);background:#fff;color:var(--sun);border-radius:999px;padding:2px 12px;cursor:pointer}
.rs{margin:8px 0 0;font-size:15px}.rs p{margin:4px 0;color:var(--sub)}.rs button{display:block;width:100%;text-align:left;border-radius:12px;margin:4px 0;padding:8px 14px;color:var(--ink)}.rs button small{color:var(--sub)}
.hit{animation:hit 2.4s ease-out}@keyframes hit{0%,60%{background:#FFE9A8;box-shadow:0 0 0 8px #FFE9A8}100%{background:transparent;box-shadow:0 0 0 8px transparent}}
@media(max-width:760px){.ph{display:block;max-width:360px}.ph .ex{padding-top:0}.srch{padding:8px 16px 0}}
@media(max-width:760px){.ex{grid-template-columns:1fr}header h1{font-size:32px}h2{font-size:24px}nav a{font-size:14px}.pin{width:20px;height:20px;font-size:12px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
'''
TAGS = {
 '오늘의 일기': '오늘한줄 일기쓰기 첫화면 잠들기전 씨앗심기 말로적기 음성',
 '오늘 더 적어 볼까요': '더적기 이어쓰기 상시일기 정기일기',
 '내 일기장 설정 (1층)': '설정 일기장설정 조목 이름바꾸기 1층 내정보',
 '상시일기 ① 심고·기도': '심고 기도 조석심고 염불 좌선 상시일기 체크',
 '상시일기 ② 상시응용 주의사항': '유념 무념 상시응용 1조 6조 번수 체크 취사',
 '상시일기 ③ 계문': '계문 범과 심계 30계문 십계문 진심',
 '이 탭 꾸미기 (2층)': '꾸미기 2층 탭 색 배치',
 '정기일기 · 두 갈래': '정기일기 두갈래 길잡이 자유 선택',
 '길잡이 따라 적기': '정기일기 길잡이 처리건 감각감상 수입지출 작업시간 감정기준',
 '자유롭게 적기': '정기일기 자유 적는법 스스로점검',
 '이달의 일기에 내기': '이달의일기 내기 법명 거두기 공유',
 '지난 일기 · 달력': '달력 지난일기 날짜 점 이달달력',
 '교당 문답·감정용 한 주 정리': '주간 한주 문답 감정 교당 정리',
 '교당내왕시 주의사항': '교당내왕 주의사항 법회 한주',
 '이달 점검 시작': '단회 점검 한눈에 한달점검 교화단회',
 '이달 많이 적힌 계문': '계문 범과 이달 많이 단회',
 '상시일기 점검표': '점검표 월점검표 甲乙丙 일기로채우기 심고 기도',
 '단회 제출·발표 준비': '점검표 이미지 제출 내려받기 저장 단회발표 발표 예문 말로적기 한달점검 음성',
 '당연등급': '신분검사 당연등급 법위 비율',
 '부당등급': '신분검사 부당등급 법마상전급 일기로미리고른값',
 '일기 기준과 어긋날 때': '신분검사 어긋날때 일기기준 부당등급',
 '수지대조': '수지대조 신분검사 전년도 계',
 '자기평가': '자기평가 신분검사 문항',
 '월 점검표 12개월 요약': '12개월 요약 점검표 신분검사',
 '한 해를 거두기 · 수확 증서': '수확 증서 거두기 한해 확인번호 씨앗',
 '교도 법위 기초 조사서': '3년 법위사정 기초조사서 특갑을병 추천등급 기초조사',
 '법마상전급 칸': '법마상전급 3년 추천등급 가중치 법위사정',
 '문답할 거리': '문답 3년 기초조사서 기재일수 법위사정',
 '제출용 기초조사서': '기초조사서 제출 이미지 내려받기 3년',
 'AI 연습 감정': 'AI 감정 연습 로그인 정기일기 공감',
 '이달의 선진님 일기': '선진님 청타원 박길선 일기 이달의일기 원문 감정',
 '이달의 일기 함께 읽기': '이달의일기 함께읽기 거두기 법명 로그인',
 '오늘의 유무념 단추 (휴대폰)': '유무념 단추 휴대폰 오른쪽아래 유념 무념 체크 떠있는',
 '유무념 창에서 바로 세기': '유무념 창 세기 올라옵니다 마이너스 닫기 조목',
 '앱으로 설치하고, 여러 기기에서 이어 쓰기': '알림 저녁알림 푸시 단회날 계정삭제 설치 앱 홈화면 아이폰 안드로이드 카카오톡 여러기기 이어쓰기 동기화',
 '개발 로그': '업데이트 개발로그 바뀐점 새기능 알림 저녁알림 푸시',
}
JS = '''const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>a.classList.toggle('on',a.hash==='#'+e.target.id))}),{rootMargin:'-45% 0px -50% 0px'});
['daily','weekly','monthly','yearly','three'].forEach(id=>io.observe(document.getElementById(id)));'''

import json as _j
JS = 'const TAGS='+_j.dumps(TAGS,ensure_ascii=False)+';\n'+JS+'''
const ID=[...document.querySelectorAll('main h3,#use h2,#log h2')].map(h=>({h,t:h.textContent.trim(),k:(TAGS[h.textContent.trim()]||'').split(' ').map(x=>x.toLowerCase()),b:(h.closest('.fig,section')||h).textContent.replace(/\\s+/g,'').toLowerCase()}));
const q=document.getElementById('q'),rs=document.getElementById('rs'),nz=v=>v.replace(/^#+/,'').replace(/\\s+/g,'').toLowerCase();
function go(h){rs.innerHTML='';const d=h.closest('details');if(d)d.open=true;h.scrollIntoView({behavior:'smooth',block:'start'});document.querySelectorAll('.hit').forEach(x=>x.classList.remove('hit'));void h.offsetWidth;h.classList.add('hit')}
function find(v,jump){const w=nz(v);if(!w){rs.innerHTML='';return}
 let r=ID.filter(o=>o.k.some(x=>x===w)); if(!r.length)r=ID.filter(o=>o.k.some(x=>x.includes(w)||w.includes(x)&&x.length>1)||nz(o.t).includes(w));
 let how='이 말이 붙은 화면';if(!r.length){r=ID.filter(o=>o.b.includes(w));how='본문에서 찾은 화면'}
 if(!r.length){rs.innerHTML='<p>찾지 못했습니다. 다른 말로 찾아 보세요. (예: 유념, 점검표, 설치)</p>';return}
 if(r.length===1&&jump){go(r[0].h);return}
 rs.innerHTML='<p>'+how+' '+r.length+'곳</p>';r.slice(0,12).forEach(o=>{const b=document.createElement('button');b.innerHTML=o.t+' <small>'+(o.h.closest('section')?.querySelector('.kick')?.textContent||(o.h.closest('section')?.id==='log'?'개발 로그':''))+'</small>';b.onclick=()=>go(o.h);rs.appendChild(b)})}
q.addEventListener('input',()=>find(q.value));q.addEventListener('keydown',e=>{if(e.key==='Enter')find(q.value,1)});
document.querySelectorAll('.chips button').forEach(b=>b.onclick=()=>{q.value=b.textContent;find(b.textContent,1)});'''

CHIPS=''.join(f'<button type="button">#{c}</button>' for c in ['일기쓰기','유념','계문','정기일기','점검표','신분검사','3년','설치','여러기기','말로적기','업데이트'])
html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MindLog · 활용 가이드 (베타)</title>
<meta name="description" content="가상 단원의 3년치 기록을 넣은 실제 MindLog 화면으로 매일·매주·매월·매년·3년 화면을 따라가며 쓰는 법을 봅니다.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><p class="k">출가교화단 · 공부 일기</p><h1>MindLog <small>활용 가이드 (베타)</small></h1><p>가상 단원 한결의 3년을 실제 화면으로 따라가며<br>쓰는 법을 봅니다</p></header>
<div class="srch"><input id="q" type="search" placeholder="궁금한 말로 찾기 (예: 유념, 점검표, 설치)" aria-label="가이드 안에서 찾기" autocomplete="off"><div class="chips">{CHIPS}</div><div id="rs" class="rs" aria-live="polite"></div></div>
<nav aria-label="단계"><div><a href="#daily">매일</a><a href="#weekly">매주</a><a href="#monthly">매월</a><a href="#yearly">매년</a><a href="#three">3년</a></div></nav>
<main>{intro}{daily}{week}{month}{year}{three}{rest}{use}{start}{log}</main>
<script>{JS}</script></body></html>'''
open('index.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
