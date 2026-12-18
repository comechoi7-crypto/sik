# MindLog 활용 가이드(index.html)를 만든다. 그림은 tools/shots2.py가 실제 앱을 웹 화면 폭(1280)으로 찍은 것(img/),
# 번호 자리는 img/meta.json(찍을 때 글자 위치를 잰 값)을 쓴다. 고친 뒤: python3 build.py
import json
META = json.load(open('img/meta.json'))
N = '①②③④⑤⑥⑦⑧⑨'

def fig(img, items, title='', lead='', tip=''):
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
    return f'''<div class="fig">{h}{l}<figure><img src="img/{img}.webp" alt="{title or img} 화면" loading="lazy">{''.join(pts)}</figure>
<ol class="ex">{''.join(lis)}</ol>{t}</div>'''

sec = lambda id_, cls, kick, h2, lead, body: f'<section id="{id_}" class="sec {cls}"><p class="kick">{kick}</p><h2>{h2}</h2><p>{lead}</p>{body}</section>'

intro = sec('intro', '', '0 · 예시 단원 소개', '가상 단원 한결의 3년', '''이 안내의 화면은 모두 <b>실제 MindLog 앱</b>에서 찍은 것입니다. 앱에 <b>가상 단원 한결(가명)</b>의 3년치 기록을 넣고 컴퓨터 화면 그대로 찍었습니다. 앱의 3년 칸이 원기111~113년이어서 그 세 해를 채웠고, 한결은 법마상전급 단원으로 정했습니다.''', '''
<table class="tbl"><tr><th></th><th>원기111</th><th>원기112</th><th>원기113</th></tr>
<tr><td>일기 쓴 날</td><td>213일</td><td>297일</td><td>309일</td></tr>
<tr><td>정기일기</td><td>12편</td><td>34편</td><td>40편</td></tr>
<tr><td>유념 50% 넘긴 달</td><td>0달</td><td>6달</td><td>12달</td></tr>
<tr><td>'진심' 범과</td><td>32번</td><td>25번</td><td>13번</td></tr></table>
<p class="sub">첫해에는 쓰다 말다 했고, 둘째 해 중반부터 꾸준해졌으며, 셋째 해에는 정기일기가 늘었습니다. 이 흐름이 <b>매일 → 매주 → 매월 → 매년 → 3년</b> 화면으로 어떻게 이어지는지 차례로 봅니다. 다섯 단계는 <b>마음밭 농사의 한 해</b>로 그려 두었습니다. 매일 새싹을 매고, 매주 물을 대고, 매월 이웃과 논둑을 걷고, 매년 거두어 씨앗을 고르고, 3년 곳간을 엽니다(『대종경』 수행품 59·60, 심전 계발). 화면마다 제목 앞 작은 표시가 그 단계입니다. 화면 속 일기 글과 숫자는 모두 지어 넣은 것입니다.</p>''')

daily = sec('daily', 'c1', '1 · 매일 · 일기', '하루를 적습니다', '원기113년 11월 16일(목), 한결이 적은 하루입니다. 아래쪽의 <b>매일 · 매주 · 매월 · 매년 · 3년</b> 단추로 언제든 단계를 옮겨 다니고, 넓은 화면에서는 왼쪽 목록으로 매일 안의 화면을 오갑니다.', ''.join([
    fig('d1_today', [(0, '<b>다른 날 고르기</b>: 지난 날의 일기를 엽니다. 어제 일기까지는 고칠 수 있고, 그 전 날은 보기만 하며 빠뜨린 것은 "덧붙이기"로 남깁니다.'),
                     (1, '<b>내 일기장 설정</b>: 쓸 기능을 켜고 끕니다. 아래에서 따로 봅니다.'),
                     (2, '<b>오늘 한 줄</b>: 잠들기 전 하루를 한 줄로 적습니다. 한 줄만 적어도 일기를 쓴 날로 셉니다. "말로 적기"를 누르면 말한 것이 글로 들어갑니다.'),
                     (3, '<b>회고 거울 비추기</b>: 적은 한 줄을 돌아보게 하는 물음과 "소득 반조" 물음이 나옵니다.'),
                     (4, '<b>이번 주</b>: 점이 찍힌 날이 일기를 쓴 날입니다. 날짜를 누르면 그날 일기로 갑니다.'),
                     (5, '화면 아래 다섯 단추로 <b>매일 · 매주 · 매월 · 매년 · 3년</b>을 오갑니다.')],
        '오늘의 일기', '앱을 열면 처음 보이는 화면입니다. 제목 아래 두 줄은 그날 일기를 적었는지에 따라 바뀝니다.'),
    fig('d2_more', [(0, '<b>상시일기</b>: 날마다 적는 일기입니다. 카드 아래에 오늘 적은 유념·무념이 보입니다.'),
                    (1, '<b>정기일기</b>: 마음이 크게 흔들린 날 더 깊이 적습니다.'),
                    (2, '<b>지난 일기 보기</b>: 적어 온 일기를 목록으로 보고 "짜증", "감사" 같은 낱말로 찾습니다.'),
                    (3, '<b>이달의 일기 함께 읽기</b>: 단원들이 내놓은 정기일기를 함께 읽습니다.')],
        '오늘 더 적어 볼까요', '오늘의 일기 화면 아래쪽입니다.'),
    fig('d3_cfg', [(0, '<b>한 번에 고르기</b>: 간이일기 · 상시일기 · 정기일기까지 가운데 묶음을 고르면 그에 맞는 기능이 한꺼번에 켜집니다. 처음 쓰는 분은 간이일기로 가볍게 시작해도 됩니다.'),
                   (1, '<b>심고·기도</b>'), (2, '<b>상시응용 주의사항</b>: 1~6조가 들어 있어 늘 켜 둡니다.'),
                   (3, '<b>계문</b>: 급별 계문과 심계'),
                   (4, '<b>정기일기</b>: 작업 시간 수, 수입·지출, 처리건·감각감상'),
                   (None, '기능마다 무엇이 들어 있는지 한 줄 안내가 있고, 누르면 켜고 끕니다. 끈 기능은 상시일기·정기일기 화면에서 탭이 사라집니다. 끈 기능도 점검표와 신분검사에서는 따로 채울 수 있습니다.')],
        '내 일기장 설정 (1층)', '"⚙ 내 일기장 설정"을 누르면 오늘의 일기 위에 열립니다. 여기서는 <b>기능을 켜고 끄는 것</b>만 하고, 칸의 세부 조정은 각 탭에서 합니다.'),
    fig('s_sg', [(0, '상시일기는 세 갈래 탭(심고·기도 / 상시응용 주의사항 / 계문)으로 나뉩니다. 교당내왕시 주의사항은 매주 화면에서 챙깁니다. 탭 아래 작은 글씨로 오늘 적은 것이 요약됩니다.'),
                 (1, '<b>아침 · 밤 교법 심고</b>를 올렸는지 적습니다.'),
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
                 (1, '범과가 있는 계문에만 번수를 적습니다. 이날 한결은 회의에서 성을 낸 일로 <b>진심</b>에 1을 적었습니다. 조목 옆 ⓘ를 누르면 『계문 공부길』의 풀이가 펼쳐집니다.'),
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
    fig('c1_cal', [(0, '<b>일기 달력</b>: 한 달 동안 적은 날이 한눈에 보입니다.'),
                   (1, '날짜 아래 점의 색으로 그날 적은 것(오늘 한 줄 · 상시일기 · 정기일기)을 구분합니다.'),
                   (2, '날짜를 누르면 그날 적은 것이 펼쳐집니다.')],
        '지난 일기 · 달력'),
]))

week = sec('weekly', 'c5', '2 · 매주 · 법회', '한 주를 교당에 들고 갑니다', '원기113년 11월 12~18일, 한결의 <b>매주</b> 화면입니다. 교당내왕시 주의사항을 한 주 단위로 챙기고, 교당에서 문답·감정할 때 꺼내 볼 한 주 정리를 만듭니다.', ''.join([
    fig('w2_sum', [(0, '<b>지난주 · 다음 주</b>로 주를 옮겨 봅니다. 한 주 정리가 맨 위에 있습니다.'),
                   (1, '<b>일기 적은 날</b>, <b>유념 비율</b>(지난주와 견줌), 첨 조목을 챙긴 날수, <b>계문 범과</b>'),
                   (2, '<b>교당내왕</b>: 문답한 날, 감정·해오 받은 수, 예회 참석. 이어서 상시응용 실행 날수'),
                   (3, '<b>정기일기 · 의두 · 여쭌 것 · 오늘 한 줄</b>이 날짜별로 모입니다.'),
                   (4, '<b>정리 복사하기</b>: 정리 상자 오른쪽 위에 있습니다. 복사해서 지도인께 보내거나 교당에서 꺼내 봅니다.')],
        '교당 문답·감정용 한 주 정리', '이번 주 상시일기와 일기 기재 상황이 저절로 모입니다.'),
    fig('w1_week', [(0, '<b>1조 문답</b>: 교당에서든 전화로든 지낸 일을 문답한 날을 누릅니다. 조마다 『정전』 원문이 붙어 있고, 매일 화면에서 누른 것도 함께 보입니다. 법회 날에는 <b>법회</b> 딱지가 붙고, 예회에 참석하면 채워집니다.'),
                    (1, '<b>2조 감정</b>: 이번 주 정기일기가 감정 받을 거리로 모입니다. 받았으면 표시합니다.'),
                    (2, '<b>3조 해오</b>: 붙든 의두와 여쭐 것이 모입니다. 4조 입선은 선기에 입선한 날을 누릅니다.'),
                    (3, '<b>5조 예회</b>: 법회 날 하루만 챙깁니다. <b>모든 일을 미리 처결함</b>과 <b>예회 참석</b>을 표시하고, 법회 요일은 내 정보 설정에서 바꿉니다.'),
                    (4, '<b>6조 소득 반조</b>: 어떤 감각이 되었는지, 어떤 의심이 밝아졌는지, 생활에 어떻게 쓸지 늘 적을 수 있습니다. 법회 날 일기에 함께 저장됩니다.')],
        '교당내왕시 주의사항'),
]))

month = sec('monthly', 'c2', '3 · 매월 · 교화단', '한 달이 점검표가 됩니다', '원기113년 11월 말, 한결의 <b>매월</b> 화면입니다. 한 달 일기가 저절로 모여, 교화단회에서 이 누계를 함께 보며 점검합니다. 단회 준비로 따로 적을 것이 없습니다.', ''.join([
    fig('m1_top', [(0, '<b>매일 쓴 일기로 채우기</b>: 매일 일기를 쓰는 단원은 이쪽입니다. 일기를 쓰지 않았다면 "한 달을 돌아보며 직접 적기"를 고릅니다.'),
                   (1, '<b>이달 단회에서 나눌 것</b>: 유념 비율과 지난달 견주기, 가장 잦은 계문이 한 줄로 나옵니다. 단장은 이 한 줄을 문답감정의 실마리로 삼습니다.'),
                   (2, '<b>달마다 유념 비율</b>: 막대 하나가 한 달입니다. 막대를 누르면 그 달로 옮겨 갑니다.')],
        '단회 점검 한눈에'),
    fig('m2_kye', [(0, '<b>이달 많이 적힌 계문</b>: 본인만 보는 칸입니다. 이달 범과가 많았던 계문의 풀이가 나옵니다.'),
                   (1, '<b>범계의 원인 · 대치방법</b>을 열어 왜 범했는지, 어떻게 다스릴지 살펴봅니다.')],
        '이달 많이 적힌 계문'),
    fig('m3_sheet', [(0, '<b>금색 테두리 칸</b>은 이달 일기에서 센 값이 있는 칸입니다. 채운 뒤에도 고칠 수 있습니다.'),
                     (1, '<b>일기 값으로 채우기</b>: 누르면 1~6조와 심고·기도가 일기에서 센 날수로 채워집니다.'),
                     (2, '칸 아래 "일기 26일 → 甲"처럼 근거가 함께 보입니다. 아직 고르지 않은 칸은 차분한 색으로, 직접 고른 값이 일기 값과 다르면 빨간색으로 보입니다. 1조는 유념(온전한 생각으로 취사를 챙긴 순간)이 있는 날을 셉니다.'),
                     (3, '<b>교당내왕시주의사항</b>: 문답·감정·해오·법회·소득 날수(매주 화면과 이어짐)'),
                     (4, '<b>계문</b>: 급마다 범한 계문 수'),
                     (5, '<b>유무념(첨1·첨2)</b>: 나의 유무념 조목의 유념·무념 번수와 실행 정도')],
        '상시일기 점검표', '상시일기장의 월 점검표 양식 그대로입니다.'),
    fig('m5_say', [(0, '<b>단회 발표 예문</b>: 점검표 값으로 "저의 상시일기를 발표하겠습니다…"로 시작하는 발표 글을 스크롤 없이 한눈에 보여 줍니다.'),
                   (2, '괄호로 남은 칸은 상자 안에서 바로 채울 수 있고, <b>복사</b>해서 단회에서 읽습니다.')],
        '단회 발표 예문', '점검표 맨 아래 단추를 누르면 나옵니다.'),
    fig('m6_img', [(0, '<b>이미지 내려받기</b>: 제출용 점검표를 이미지로 내려받아 단회에 냅니다.'),
                   (1, '<b>점검표 미리보기</b>에서 낼 모양을 먼저 확인합니다.')],
        '제출용 점검표 이미지'),
]))

year = sec('yearly', 'c3', '4 · 매년 · 신분검사', '한 해가 신분검사로 모입니다', '원기113년 말, 한결의 <b>매년</b> 화면입니다. 수위단회사무처 신분검사 초안의 문항·척도를 그대로 쓰고, 한 해 일기와 12달 점검표가 근거로 곁에 놓입니다.', ''.join([
    fig('y1_top', [(0, '<b>신분검사할 해</b>: 연도 카드를 눌러 고릅니다. 한 해를 거두면 카드에 "거둠"과 확인 번호가 붙습니다.'),
                   (1, '<b>법위 말로 보면</b>: 급별 부당등급 점수와 "따로 뗄 것 없음" 계문 수가 요약됩니다.'),
                   (2, '<b>유념 비율</b>: 한 해 상시일기의 유념 비율'),
                   (3, '<b>당연등급 · 부당등급 · 수지대조 · 자기평가</b> 네 탭. 탭 아래 둥근 칩이 갈래(신심·서원·공심…)이고 옆 숫자가 점수입니다.'),
                   (4, '<b>원문 설명</b>: 신분검사 안내서의 설명이 그대로 나옵니다. 오른쪽 위 "설명 접기"로 접고 펼칩니다.'),
                   (5, '문항마다 0~5 가운데 하나를 누릅니다. 아래에 고른 단계의 뜻이 나옵니다.')],
        '당연등급'),
    fig('y_bu', [(0, '<b>일기로 미리 고른 값</b>: 한 해 일기에 적힌 범과 횟수로 단계를 미리 골라 둡니다. 실제와 다르면 눌러 고칩니다.'),
                 (1, '계문마다 <b>일기 기준</b>이 표시된 칸이 미리 골라진 값입니다.')],
        '부당등급', '부당등급은 기억이 아니라 한 해 일기의 범과 횟수를 보며 매깁니다.'),
    fig('y_diff', [(0, '원기111년, 한결의 일기에는 진심 범과가 32번 적혔습니다. 일기 기준은 "떼기도 했다"입니다.'),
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
    fig('y6_hv', [(0, '<b>올해 농사 거두기</b>: 신분검사를 다 매긴 뒤 누르면 거둔 날짜·시각과 <b>확인 번호</b>가 찍히고 수확 증서가 됩니다. 매년 화면 위 연도 카드와 3년 화면의 <b>곳간</b>에 해마다 쌓입니다.'),
                  (1, '<b>확인 번호</b>는 신분검사 값으로 만듭니다. 거둔 뒤 값을 고치면 번호가 바뀌고 "다시 거두기"가 나오며, 처음 거둔 날과 번호는 증서에 작게 남습니다.'),
                  (2, '<b>내년에 심을 씨앗</b>: 내년의 조목 둘과 고쳐 갈 계문 하나를 고릅니다. 새해 첫 달 오늘의 일기 맨 위에 "올해 심은 씨앗"으로 뜹니다.'),
                  (3, '<b>증서 이미지 만들기</b>: 증서를 이미지로 내려받아 단장께 보내 드립니다. 단장은 이미지의 번호가 단원 앱의 지금 번호와 같은지 견주어 확인합니다.')],
        '한 해를 거두기 · 수확 증서', '매년 화면 맨 아래입니다. 한 해 농사(일기 적은 날, 유념 비율 연초→연말, 많이 맨 잡초)와 신분검사 결과가 한 장에 담깁니다.'),
]))

three = sec('three', 'c4', '5 · 3년 · 법위사정', '3년이 기초조사서로 이어집니다', '세 번의 신분검사와 3년치 일기, 월 점검표가 <b>교도 법위 기초 조사서</b> 칸 순서로 모입니다.', ''.join([
    fig('t1_top', [(2, '<b>세 해의 곳간</b>: 해마다 거둔 수확 증서가 나란히 놓입니다. 누르면 그해 증서로 갑니다.'), (0, '<b>기초조사서 작성하러 가기</b>: 누르면 아래 양식으로 내려갑니다.'),
                   (1, '<b>초록</b>은 추천 등급, <b>진한 파랑</b>은 본인이 고른 등급, <b>빨간 동그라미</b>는 단장 판정입니다.')],
        '교도 법위 기초 조사서', '등급의 동그라미를 눌러 고릅니다. 추천과 다르게 고르면 문답·감정이 필요한 칸으로 표시됩니다.'),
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
    fig('t4_img', [(0, '<b>이미지 내려받기</b>: "기초조사서 이미지로 만들기"를 누르면 제출용 이미지가 만들어집니다. 매긴 등급(동그라미)과 머리 칸, 의견만 들어가고 참고·추천·계산식은 빠집니다.')],
        '제출용 기초조사서', '연동되지 않는 칸(판단할 수 없는 칸·개발 과제 칸)은 비워 두니, 내려받아 출력한 뒤 손으로 적습니다.'),
]))

rest = '''<section id="rest" class="sec"><p class="kick">더 있는 화면</p><h2>로그인해야 보이는 화면</h2>
<p>아래 화면은 서버에 연결되어야 움직여서 이 안내에는 아직 그림을 싣지 못했습니다.</p>
<ul class="dl"><li><b>AI 연습 감정 결과</b>: 정기일기에서 "AI 감정 받아 보기"를 누르면 공감 · 지금 모습 · 나아갈 방향 · 감정 순서로 연습 감정이 나옵니다.</li>
<li><b>이달의 일기 목록</b>: 단원들이 내놓은 정기일기를 함께 읽는 화면입니다.</li>
<li><b>단장 화면</b>: 단장이 단원의 점검표와 기초조사서를 보고 판정하는 화면입니다.</li></ul></section>'''

start = '''<section id="start" class="sec end"><h2>이제 내 일기로 시작해 봅니다</h2><p>한결의 3년도 하루 한 줄에서 시작했습니다.</p>
<a class="btn" href="https://comechoi7-crypto.github.io/sik/MindLog_beta/">가입하고 내 일기 적기 ›</a>
<a class="lnk" href="../MindLog/">처음 화면으로 ›</a>
<p class="note">화면은 MindLog 베타(원기111년 12월 19일 기준)를 컴퓨터 화면 폭으로 찍었습니다. 앱이 바뀌면 그림과 조금 다를 수 있습니다.<br>문의 : 수위단회사무처 출가교화단과 최광식</p></section>'''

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
 ('베타버전 · GitHub 자체 가입판', '원기111. 12. 17 ~', '가입해서 쓰고, 일기가 서버에 저장되는 판.', [
  '이메일 가입·서버 저장·AI 감정 중계, 비밀번호 재설정, 오류 문구 한국어화',
  '가상 기록을 지우고 오늘 날짜에서 시작(제로 베이스), 말로 적기(음성 인식)',
  '로그아웃 뒤 빈 기록이 서버를 덮어쓰던 문제 수정',
  '이달의 일기(가입자 함께 읽기·법명 공개 선택·거두기), 기초조사서 머리 칸을 원본 양식대로',
  '매월: 단회 발표 예문, 일기로 채우기/한 달 점검 자동 전환, 점검표 5단계 재구성',
  '12. 18 저녁: 매주(법회·교당내왕시 주의사항) 단계, 상시응용 1~6조 원문 제목, 꾸미기 두 층(내 일기장 설정/이 탭 꾸미기)과 빈 탭 안내, 내 급 기본값, 정기일기 길잡이 따라 적기/자유롭게 적기, 내 정보 설정을 모든 단원에게',
  '입구 페이지, 첫 방문 소개 창, 활용 가이드(가상 단원 3년치 실제 화면)',
  '12. 18 밤: 매주를 『정전』 교당내왕시 주의사항대로 개편 — 한 주 정리를 맨 위로, 1조 문답(교당·전화 모두), 2·3조 감정·해오 받을 것 목록, 5조 예회는 법회 날 하루(미리 처결함·참석), 6조 소득 반조 상시',
  '법회 딱지(달력·매주), 법회 날 오늘의 일기 인사, 내 정보 설정에 법회 요일',
  '상시일기에서 교당 내왕시 탭을 빼고 매주 화면으로(기록은 그대로), 매주 3조에 여쭐 것 적는 칸',
  '정기일기 머리 정리(무엇을 → 어떻게, 적는 법 접기), 단회 발표 예문을 스크롤 없이 한눈에',
  '로그인 때 기기 기록을 말없이 덮지 않게(어느 쪽을 쓸지 묻고 두 기록을 따로 보관), 화면 제목 위 여백',
  '소개 페이지에 매주 카드·매주 장, 시범판 → MindLog 이름 통일',
  '마음밭 농사 컨셉: 단계 상징(매일 새싹·매주 물방울·매월 달·매년 볏단·3년 곳간)을 아래 탭·화면 제목·입구·소개 카드에',
  '매년 수확 증서: 올해 농사 거두기(거둔 시각·확인 번호), 고치면 다시 거두기, 내년 씨앗 고르기와 새해 첫 달 표시, 곳간(매년·3년), 단장 확인용 증서 이미지',
  '화면(탭)이 바뀌면 맨 위부터, 소개 창에서 MindLog 열기 단추를 빼고 입구에서 고르게',
  '12. 19 새벽 · 화면 다듬기: 매주 한 주 정리 위 숫자 타일 3칸, 빈 달 막대그래프 안내, 3년 문답할 거리를 해마다 카드로, 저장 알림은 저장할 때만, 심고문 펼침 높이·카드 테두리·여백 정리, 마음밭 농사 문구',
  '12. 19 새벽 · 검토 반영(가독성): 다섯 단계 제목 글꼴·색 통일, 제목 아래 리드 문구를 두 줄(농사 한 줄 + 기능 한 줄)로 — 매일 씨앗·매주 물 주기·매월 김매기·매년 거두기·3년 곳간, 계문 풀이 카드 테두리 되살림',
  '12. 19 새벽 · 검토 반영(화면): 매주 정리 복사 단추를 정리 상자 안으로, 매월 이달 단회에서 나눌 것의 바뀌는 값만 강조, 매년 연도 상자 대신 연도 카드로 고르기, 법위 말로 보면 타일 정렬, 설명 접기 단추를 제목 줄에, 3년 기초조사서 안내 카드',
  '12. 19 새벽 · 고친 오류: 점검표에서 아직 고르지 않은 칸이 빨간색(일기와 다름)으로 뜨던 것, 3년 안내 카드 모양이 빠져 있던 것, 내 정보 설정을 열었다 닫으면 맨 위로 튀던 것, 매주 일기 적은 날이 늘 /7로 나오던 것',
  '12. 19 새벽 · 처음부터 접어 두기: 수지대조 작성 방법·전년도까지 계 어림, 부당등급 계문 해설, 심고문, 점검표 제출 방법 (한 번 펼치면 그대로 기억)',
  '12. 19 새벽 · 마음밭 농사 선화 워터마크: 매일 새싹·햇살, 매주 물뿌리개, 매월 달·밭고랑, 매년 벼 이삭, 3년 한옥 곳간, 월 점검표 12개월 요약에 볏단 (넓은 화면은 오른쪽 여백에, 인쇄에서는 빠짐)',
  '12. 19 새벽 · 수지대조에서 아직 적지 않은 칸이 빨간색으로 뜨던 것을 차분한 색으로, 코드 설명 주석 되살림, 이 활용 가이드의 그림과 설명을 새 화면으로'], []),
]
log = '<section id="log" class="sec log"><h2>개발 로그</h2><p class="small" style="margin:-6px 0 8px">줄마다 누르면 고친 내용과 그때 화면이 펼쳐집니다.</p>' + ''.join(
    f'<details><summary><b>{t}</b> <small>{d}</small><span>{s}</span></summary><ul>{"".join(f"<li>{x}</li>" for x in l)}</ul>'
    + (f'<div class="lgi">{"".join(f"<a href=img/{g}.webp target=_blank><img src=img/{g}.webp alt=\"{t} 화면\" loading=lazy></a>" for g in im)}</div>' if im else '') + '</details>' for t, d, s, l, im in LOG) + \
    '<p class="small">다음 작업: 로그인해야 보이는 화면(AI 감정·이달의 일기·단장 화면) 캡처<br>근거 자료: 『정전』 일기법·상시 훈련법, 『계문 공부길』, 감정기준 연구(원기103), 이용선(2015), 정금희·전영국(2014) 외</p></section>'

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
@media(max-width:760px){.ex{grid-template-columns:1fr}header h1{font-size:32px}h2{font-size:24px}nav a{font-size:14px}.pin{width:20px;height:20px;font-size:12px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
'''
JS = '''const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>a.classList.toggle('on',a.hash==='#'+e.target.id))}),{rootMargin:'-45% 0px -50% 0px'});
['daily','weekly','monthly','yearly','three'].forEach(id=>io.observe(document.getElementById(id)));'''

html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MindLog · 활용 가이드 (베타)</title>
<meta name="description" content="가상 단원의 3년치 기록을 넣은 실제 MindLog 화면으로 매일·매주·매월·매년·3년 화면을 따라가며 쓰는 법을 봅니다.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><p class="k">출가교화단 · 공부 일기</p><h1>MindLog <small>활용 가이드 (베타)</small></h1><p>가상 단원 한결의 3년을 실제 화면으로 따라가며<br>쓰는 법을 봅니다</p></header>
<nav aria-label="단계"><div><a href="#daily">매일</a><a href="#weekly">매주</a><a href="#monthly">매월</a><a href="#yearly">매년</a><a href="#three">3년</a></div></nav>
<main>{intro}{daily}{week}{month}{year}{three}{rest}{start}{log}</main>
<script>{JS}</script></body></html>'''
open('index.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
