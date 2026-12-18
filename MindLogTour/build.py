# MindLog 활용 가이드(index.html)를 만든다. 그림은 tools/shots.py가 실제 앱 화면에서 찍은 것(img/),
# 번호 자리는 img/meta.json(찍을 때 글자 위치를 잰 값)을 쓴다. 고친 뒤: python3 build.py
import json
META = json.load(open('img/meta.json'))
N = '①②③④⑤⑥⑦⑧⑨'

def fig(img, items, title='', lead='', tip=''):
    """items: [(meta 번호 또는 None, 설명)] — 번호가 잡힌 것만 그림 위에 동그라미를 찍는다"""
    pts, lis, k = [], [], 0
    for mi, text in items:
        p = META.get(img, [])[mi] if mi is not None and mi < len(META.get(img, [])) else None
        if p:
            x, y = max(.5, p[0] - 7.5), p[1]
            pts.append(f'<span class="pin" style="left:{x}%;top:{y}%">{N[k]}</span>')
            lis.append(f'<li><span class="mk">{N[k]}</span>{text}</li>'); k += 1
        else:
            lis.append(f'<li class="plain">{text}</li>')
    h = f'<h3>{title}</h3>' if title else ''
    l = f'<p>{lead}</p>' if lead else ''
    t = f'<p class="tip">{tip}</p>' if tip else ''
    return f'''<div class="fig">{h}{l}<div class="pair"><figure><img src="img/{img}.webp" alt="{title or img} 화면" loading="lazy">{''.join(pts)}</figure>
<ol class="ex">{''.join(lis)}</ol></div>{t}</div>'''

sec = lambda id_, cls, kick, h2, lead, body: f'<section id="{id_}" class="sec {cls}"><p class="kick">{kick}</p><h2>{h2}</h2><p>{lead}</p>{body}</section>'

# 소개 표: 일기 쓴 날은 앱 '문답할 거리'의 일기 기재 일수, 나머지는 tools/fill.json에서 셈
intro = sec('intro', '', '0 · 예시 단원 소개', '가상 단원 한결의 3년', '''이 안내의 화면은 모두 <b>실제 MindLog 앱</b>에서 찍은 것입니다. 앱에 <b>가상 단원 한결(가명)</b>의 3년치 기록을 넣고 화면을 그대로 찍었습니다. 앱의 3년 칸이 원기111~113년이어서 그 세 해를 채웠습니다. 한결은 법마상전급 단원으로 정했습니다.''', '''
<table class="tbl"><tr><th></th><th>원기111</th><th>원기112</th><th>원기113</th></tr>
<tr><td>일기 쓴 날</td><td>213일</td><td>297일</td><td>309일</td></tr>
<tr><td>정기일기</td><td>12편</td><td>34편</td><td>40편</td></tr>
<tr><td>유념 50% 넘긴 달</td><td>0달</td><td>6달</td><td>12달</td></tr>
<tr><td>'진심' 범과</td><td>32번</td><td>25번</td><td>13번</td></tr></table>
<p class="sub">첫해에는 쓰다 말다 했고, 둘째 해 중반부터 꾸준해졌으며, 셋째 해에는 정기일기가 늘었습니다. 이 흐름이 매일 → 매월 → 매년 → 3년 화면으로 어떻게 이어지는지 차례로 봅니다. 화면 속 일기 글과 숫자는 모두 지어 넣은 것입니다.</p>''')

daily = sec('daily', 'c1', '1 · 매일', '하루를 적습니다', '원기113년 11월 16일(목), 한결이 적은 하루입니다. 아래쪽의 <b>매일 · 매월 · 매년 · 3년</b> 단추로 언제든 단계를 옮겨 다닙니다.', ''.join([
    fig('d1_today', [(0, '<b>다른 날 고르기</b>: 지난 날의 일기를 엽니다. 어제 일기까지는 고칠 수 있고, 그 전 날은 보기만 하며 빠뜨린 것은 "덧붙이기"로 남깁니다.'),
                     (1, '<b>내 일기장 꾸미기</b>: 내 일기장에 어떤 칸을 둘지 고릅니다. 아래에서 따로 봅니다.'),
                     (2, '<b>오늘 한 줄</b>: 잠들기 전 하루를 한 줄로 적습니다. 한 줄만 적어도 일기를 쓴 날로 셉니다. "말로 적기"를 누르면 말한 것이 글로 들어갑니다.'),
                     (3, '<b>회고 거울 비추기</b>: 적은 한 줄을 돌아보게 하는 물음과 "소득 반조" 물음이 나옵니다.'),
                     (4, '<b>이번 주</b>: 점이 찍힌 날이 일기를 쓴 날입니다. 날짜를 누르면 그날 일기로 갑니다.')],
        '오늘의 일기', '앱을 열면 처음 보이는 화면입니다.'),
    fig('d2_more', [(0, '<b>상시일기</b>: 날마다 적는 일기입니다. 카드 아래에 오늘 적은 유념·무념이 보입니다.'),
                    (1, '<b>정기일기</b>: 마음이 크게 흔들린 날 더 깊이 적습니다. 적은 날은 "오늘 적음"으로 표시됩니다.'),
                    (2, '<b>지난 일기 보기</b>: 적어 온 일기를 달력이나 목록으로 찾아봅니다.'),
                    (3, '<b>이달의 일기 함께 읽기</b>: 단원들이 내놓은 정기일기를 함께 읽습니다.')],
        '오늘 더 적어 볼까요', '오늘의 일기 화면 아래쪽입니다.'),
    fig('d3_deco', [(0, '다 고른 뒤 <b>꾸미기 마치기</b>를 누릅니다.'),
                    (1, '<b>한 번에 고르기</b>: 간이일기 · 상시일기 · 정기일기까지 가운데 묶음을 고르면 그에 맞는 칸이 한꺼번에 붙습니다. 칸은 손잡이를 끌어 자리를 바꾸고, 서랍으로 끌어내리면 뗍니다.'),
                    (None, '같은 화면에서 <b>내 급</b>(보통급·특신급·법마상전급)을 고르면 계문 칸에 그 급의 계문이 나옵니다.')],
        '내 일기장 꾸미기', '내 공부에 맞는 칸만 붙여 씁니다. 처음 쓰는 분은 간이일기 묶음으로 가볍게 시작해도 됩니다.',
        '뗀 칸도 달마다 내는 점검표와 신분검사에서 따로 채울 수 있습니다.'),
    fig('s_sg', [(0, '상시일기는 네 갈래 탭으로 나뉩니다. 탭 아래 작은 글씨로 오늘 적은 것이 요약됩니다.'),
                 (1, '<b>심고·기도</b>: 아침과 밤 교법 심고를 올렸는지 적습니다.'),
                 (2, '<b>올림</b>을 누르면 표시됩니다. "심고문 보기"를 열면 심고문 전문이 나옵니다.')],
        '상시일기 ① 심고·기도'),
    fig('s_au', [(0, '<b>1조 유념·무념</b>: 챙긴 순간과 놓친 순간의 번수입니다. 아래 조목(나의 유무념)별 번수가 모여 위의 합계가 저절로 셈해집니다. 한결은 "말하기 전에 한 번 멈추기"와 "아침 좌선"을 조목으로 정했습니다.'),
                 (2, '<b>2조 미리 연마</b>: 내일 할 일을 시간표에 미리 그려 둡니다.'),
                 (3, '<b>3조 경전 연습</b>: 경전을 읽고 연습한 시간(분)입니다.'),
                 (4, '<b>5조 염불·좌선</b>: 염불·좌선한 시간(분)입니다. 그 위의 4조는 의두·성리 연마입니다.'),
                 (5, '<b>6조 오늘 돌아보기</b>: 위에 적은 것이 저절로 모여 오늘의 유념 비율, 조목 챙김, 계문 범과가 한눈에 보입니다.')],
        '상시일기 ② 상시응용 주의사항', '상시응용 주의사항 1~6조 차례로 적습니다.',
        '6조 아래에는 오늘 범과를 적은 계문의 풀이와 대치방법이 바로 펼쳐집니다(『계문 공부길』 문구).'),
    fig('s_gd', [(0, '<b>문답 · 감정 · 해오</b>: 지도인과 문답했거나 감정·해오를 얻은 날 단추를 누릅니다.'),
                 (1, '<b>입선 · 예회</b>: 참석한 날 누릅니다.'),
                 (2, '<b>소득 반조</b>: 교당에서 얻은 것을 생활에 어떻게 썼는지 돌아봅니다.')],
        '상시일기 ③ 교당 내왕시 주의사항', '행한 날만 표시하면 월 점검표의 교당내왕시 칸 날수로 이어집니다.'),
    fig('s_ky', [(0, '<b>계문</b> 탭입니다.'), (1, '범과가 있는 계문에만 범한 번수를 적습니다. 빈 칸은 범과 없음입니다. 조목 옆 ⓘ를 누르면 『계문 공부길』의 풀이와 대치방법이 펼쳐집니다.')],
        '상시일기 ④ 계문'),
    fig('s_ky2', [(0, '이날 한결은 회의에서 성을 낸 일로 <b>진심</b>에 1을 적었습니다.'),
                  (1, '<b>심계(말자는 조목)</b>: 30계문을 넘어 스스로 세운 계입니다. 허위·편심·아상은 신분검사 부당등급과 이어지는 기본 조목입니다.'),
                  (2, '한결이 스스로 세운 조목 "남의 말 끊고 끼어들기"입니다.'),
                  (None, '맨 아래 칸에 나에게 필요한 조목을 적고 "더하기"를 누르면 새 심계가 생깁니다.')],
        '', '내 급을 법마상전급으로 두면 보통급부터 법마상전급까지의 계문이 나옵니다. 아래는 법마상전급과 심계 부분입니다.'),
    fig('j1_jg', [(0, '<b>심신작용 처리건</b>과 <b>감각감상</b> 가운데 오늘 쓸 것을 먼저 고릅니다.'),
                  (1, '<b>감정 기준 · 본보기 보기</b>: 무엇을 어떻게 적으면 좋은지 기준과 본보기를 봅니다.'),
                  (2, '<b>경계와 처리한 실경</b>: 있었던 일을 사진 찍듯, 제3자의 눈으로 적습니다.'),
                  (3, '<b>시비이해를 밝혀 보기</b>: 온전하게 시비이해를 밝혀 어떻게 취사했는지 적습니다.'),
                  (4, '<b>스스로 점검</b>: 다섯 가지 틀을 지켰는지 스스로 체크합니다. 감정은 지도인(단장)이 합니다.'),
                  (5, '<b>AI 감정 받아 보기</b>: 로그인한 단원은 AI에게 연습 감정을 받아 볼 수 있습니다. 연습용이라 법위사정 자료에 들어가지 않습니다.')],
        '정기일기', '상시일기의 "진심 1번"과 같은 일을 정기일기에 깊이 적었습니다. 정기일기 화면에는 이 칸 위에 <b>작업 시간 수</b>와 <b>수입·지출·혜시·혜수</b> 칸도 있습니다.',
        '화면 속 처리건 글은 이 안내를 위해 지어 쓴 예문입니다.'),
    fig('j2_share', [(0, '<b>이달의 일기에 내기</b>: 실려도 좋다고 표시한 뒤 내면, 가입한 단원들이 바로 읽을 수 있습니다.'),
                     (1, '<b>법명을 밝히고 싣기</b>에 표시하지 않으면 이름 없이 실립니다. 낸 일기는 언제든 거둘 수 있습니다.')],
        '이달의 일기에 내기', '정기일기 맨 아래입니다.'),
    fig('c1_cal', [(1, '<b>일기 달력</b>: 날짜 아래 점의 색으로 그날 적은 것(오늘 한 줄 · 상시일기 · 정기일기)을 구분합니다.'),
                   (2, '날짜를 누르면 아래에 그날 적은 것이 펼쳐집니다.')],
        '지난 일기 · 달력', '"달력"에서는 한 달 동안 무엇을 적었는지 한눈에 봅니다. "지난 일기"에서는 목록으로 보고 "짜증", "감사" 같은 낱말로 찾을 수 있습니다.'),
]))

month = sec('monthly', 'c2', '2 · 매월', '한 달이 점검표가 됩니다', '원기113년 11월 말, 한결의 <b>매월</b> 화면입니다. 한 달 일기가 저절로 모여, 교화단회에서 이 누계를 함께 보며 점검합니다. 단회 준비로 따로 적을 것이 없습니다.', ''.join([
    fig('m1_top', [(0, '<b>매일 쓴 일기로 채우기</b>: 매일 일기를 쓰는 단원은 이쪽을 고릅니다. 일기를 쓰지 않았다면 "한 달을 돌아보며 직접 적기"를 골라 점검표를 직접 채웁니다.'),
                   (1, '<b>이달 단회에서 나눌 것</b>: 유념 비율과 지난달 견주기, 가장 잦은 계문이 한 줄로 나옵니다. 단장은 이 한 줄을 문답감정의 실마리로 삼습니다.'),
                   (2, '<b>달마다 유념 비율</b>: 막대 하나가 한 달입니다. 막대를 누르면 그 달로 옮겨 갑니다.'),
                   (3, '이달 유념·무념 합계와 비율, 범과 횟수입니다.')],
        '단회 점검 한눈에'),
    fig('m2_kye', [(0, '<b>이달 많이 적힌 계문</b>: 본인만 보는 칸입니다. 이달 범과가 많았던 계문의 풀이가 나옵니다.'),
                   (1, '<b>범계의 원인 · 대치방법</b>을 열어 왜 범했는지, 어떻게 다스릴지 살펴봅니다.')],
        '이달 많이 적힌 계문'),
    fig('m3_sheet', [(0, '<b>금색 테두리 칸</b>은 이달 일기에서 센 값이 있는 칸입니다. 채운 뒤에도 고칠 수 있습니다.'),
                     (1, '<b>일기 값으로 채우기</b>: 누르면 2~6조와 심고·기도가 일기에서 센 날수로 채워집니다. 칸 아래 "일기 15일 → 丙"처럼 근거가 함께 보입니다.'),
                     (2, '<b>교당내왕시주의사항</b>: 문답·감정·해오·법회·소득 날수입니다.'),
                     (3, '<b>계문</b>: 급마다 범한 계문 수입니다.'),
                     (4, '<b>유무념(첨1·첨2)</b>: 나의 유무념 조목의 유념·무념 번수와 실행 정도입니다.')],
        '상시일기 점검표', '상시일기장의 월 점검표 양식 그대로입니다.'),
    fig('m5_say_vp', [(1, '<b>단회 발표 예문</b>: 점검표 값으로 "저의 상시일기를 발표하겠습니다…"로 시작하는 발표 글을 만들어 줍니다. 그대로 읽어도 되고 고쳐 써도 됩니다.')],
        '단회 발표 예문', '점검표 맨 아래 단추를 누르면 나옵니다.'),
    fig('m6_img_vp', [(0, '<b>이미지 내려받기</b>: 제출용 점검표를 이미지로 내려받습니다.'),
                      (1, '<b>점검표 미리보기</b>에서 낼 모양을 먼저 확인합니다.')],
        '제출용 점검표 이미지', '"제출용 점검표 이미지"를 누르면 상시일기장 점검표 모양으로 만들어집니다. 단회에 이 이미지를 내면 됩니다.'),
]))

year = sec('yearly', 'c3', '3 · 매년', '한 해가 신분검사로 모입니다', '원기113년 말, 한결의 <b>매년</b> 화면입니다. 수위단회사무처 신분검사 초안의 문항·척도를 그대로 쓰고, 한 해 일기와 12달 점검표가 근거로 곁에 놓입니다.', ''.join([
    fig('y1_top', [(1, '<b>법위 말로 보면</b>: 급별 부당등급 점수와 "따로 뗄 것 없음" 계문 수가 요약됩니다. 맨 위 상자에서 다른 해를 고를 수 있습니다.'),
                   (2, '<b>유념 비율</b>: 한 해 상시일기의 유념 비율입니다.'),
                   (3, '<b>당연등급 · 부당등급 · 수지대조 · 자기평가</b> 네 탭으로 나뉩니다. 탭 아래 둥근 칩이 갈래(신심·서원·공심…)이고 옆 숫자가 점수입니다.'),
                   (4, '<b>원문 설명</b>: 신분검사 안내서의 설명이 그대로 나옵니다.'),
                   (5, '문항마다 0~5 가운데 하나를 누릅니다. 아래에 고른 단계의 뜻이 나옵니다.')],
        '당연등급'),
    fig('y_bu', [(0, '<b>부당등급</b>은 급별 칩(보통급·특신급·법마상전급)으로 나뉩니다.'),
                 (1, '<b>일기로 미리 고른 값</b>: 한 해 일기에 적힌 범과 횟수로 단계를 미리 골라 둡니다. 실제와 다르면 눌러 고칩니다.'),
                 (2, '계문마다 <b>일기 기준</b>이 표시된 칸이 미리 골라진 값입니다.')],
        '부당등급', '부당등급은 기억이 아니라 한 해 일기의 범과 횟수를 보며 매깁니다.'),
    fig('y_diff', [(0, '원기111년, 한결의 일기에는 진심 범과가 32번 적혔습니다. 일기 기준은 "떼기도 했다"입니다.'),
                   (1, '그런데 이보다 범과가 드문 쪽("거의 떼어 버렸다")을 고르면 <b>"일기보다 적게 매김"</b>이 붙습니다. 틀렸다는 뜻이 아니라 단장과 문답할 거리라는 표시입니다.')],
        '일기 기준과 어긋날 때'),
    fig('y_suji', [(0, '<b>전년도까지 계를 처음 적는다면</b>: 문답에 답하면 전년도까지의 계를 어림해 넣어 줍니다. 이듬해부터는 지난해 기록에서 이어집니다.'),
                   (1, '<b>혜시 전년도까지 계</b>와'), (2, '<b>혜시 본년분</b>처럼 신분검사 수지대조 칸을 차례로 적습니다. 정기일기에 적은 혜시·혜수도 여기로 모입니다.')],
        '수지대조', '화면의 금액은 지어 넣은 값입니다.'),
    fig('y_self', [(0, '<b>해 보면서 새로 발견한 나</b>를 적습니다.'),
                   (1, '<b>내년에 날마다 상시일기로 점검할 계문</b>을 고릅니다. 올해 가장 자주 적힌 계문이 함께 보입니다.'),
                   (2, '<b>가장 키우고 싶은 당연등급</b>을 고릅니다.'), (3, '<b>종합 평가</b>를 적습니다.')],
        '자기평가', '여기서 고른 계문과 실천은 내년 상시일기의 첨(유무념)과 심계로 이어 적습니다.'),
    fig('y5_12', [(0, '<b>월 점검표 12개월 요약</b>: 단회에 매달 낸 점검표가 모입니다.'),
                  (1, '조목마다 달별 등급과 날수가 한 표에 보이고, 당연등급과 법위사정의 근거가 됩니다.')],
        '월 점검표 12개월 요약', '매년 화면 맨 아래입니다.'),
]))

three = sec('three', 'c4', '4 · 3년', '3년이 기초조사서로 이어집니다', '세 번의 신분검사와 3년치 일기, 월 점검표가 <b>교도 법위 기초 조사서</b> 칸 순서로 모입니다.', ''.join([
    fig('t1_top', [(0, '<b>기초조사서 작성하러 가기</b>: 누르면 아래 양식으로 내려갑니다.'),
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
                     (1, '<b>일기 기재 일수</b>: 일기를 적은 날이 적으면, 범과가 적은 것이 실제인지 적지 않아서인지 확인하자는 물음이 붙습니다.'),
                     (2, '<b>당연등급이 기록과 어긋남</b>: 본인이 매긴 점수와 일기 기록이 맞지 않는 칸을 짚어 줍니다.')],
        '문답할 거리'),
    fig('t4_img_vp', [(0, '<b>기초조사서 이미지로 만들기</b>를 누르면 제출용 이미지가 만들어지고 <b>이미지 내려받기</b>로 받습니다. 이미지에는 매긴 등급(동그라미)과 머리 칸, 의견만 들어가고 참고·추천·계산식은 빠집니다.')],
        '제출용 기초조사서', '연동되지 않는 칸(판단할 수 없는 칸·개발 과제 칸)은 비워 두니, 내려받아 출력한 뒤 손으로 적습니다.'),
]))

rest = '''<section id="rest" class="sec"><p class="kick">더 있는 화면</p><h2>로그인해야 보이는 화면</h2>
<p>아래 화면은 서버에 연결되어야 움직여서 이 안내에는 아직 그림을 싣지 못했습니다.</p>
<ul class="dl"><li><b>AI 연습 감정 결과</b>: 정기일기에서 "AI 감정 받아 보기"를 누르면 공감 · 지금 모습 · 나아갈 방향 · 감정 순서로 연습 감정이 나옵니다.</li>
<li><b>이달의 일기 목록</b>: 단원들이 내놓은 정기일기를 함께 읽는 화면입니다.</li>
<li><b>단장 화면</b>: 단장이 단원의 점검표와 기초조사서를 보고 판정하는 화면입니다.</li></ul></section>'''

start = '''<section id="start" class="sec end"><h2>이제 내 일기로 시작해 봅니다</h2><p>한결의 3년도 하루 한 줄에서 시작했습니다.</p>
<a class="btn" href="https://comechoi7-crypto.github.io/sik/MindLog_beta/">가입하고 내 일기 적기 ›</a>
<a class="lnk" href="https://comechoi7-crypto.github.io/sik/MindLogGuide/">사용 안내서 ›</a><a class="lnk" href="../MindLog/">처음 화면으로 ›</a>
<p class="note">화면은 MindLog 베타(원기111년 12월 18일 기준)에서 찍었습니다. 앱이 바뀌면 그림과 조금 다를 수 있습니다.<br>문의 : 수위단회사무처 출가교화단과 최광식</p></section>'''

CSS = '''
:root{--paper:#F6F3EC;--ink:#1E2421;--sub:#5E625D;--line:#E4DFD3;--sun:#2E6B57}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.75 'Noto Sans KR',sans-serif;word-break:keep-all}
header{max-width:1000px;margin:0 auto;padding:40px 22px 8px}header .k{color:var(--sun);font-weight:800;letter-spacing:.2em;font-size:14px;margin:0}
header h1{font-size:40px;line-height:1.15;margin:.2em 0 .1em;font-weight:800}header h1 small{font-size:18px;color:var(--sub);font-weight:500}
header p{font-family:'Gowun Batang',serif;font-size:20px;margin:.4em 0 0}
nav{position:sticky;top:0;z-index:5;background:var(--paper);border-bottom:1px solid var(--line)}
nav div{max-width:1000px;margin:0 auto;padding:10px 16px;display:grid;grid-template-columns:repeat(4,1fr);gap:8px}
nav a{text-align:center;padding:8px 0;border-radius:12px;font-weight:700;text-decoration:none;background:var(--b);color:var(--c);opacity:.55}
nav a.on,nav a:hover,nav a:focus-visible{opacity:1;outline:2px solid var(--c);outline-offset:-2px}
.c1,nav a[href="#daily"]{--b:#CFE3D8;--c:#1F4E3F}.c2,nav a[href="#monthly"]{--b:#D3DCEE;--c:#2B3F6B}
.c3,nav a[href="#yearly"]{--b:#EEDFC4;--c:#5E4220}.c4,nav a[href="#three"]{--b:#E1D6E6;--c:#432F4E}
main{max-width:1000px;margin:0 auto;padding:0 22px 60px}
.sec{padding:36px 0 16px;scroll-margin-top:64px;border-bottom:1px solid var(--line)}
.kick{display:inline-block;margin:0;padding:2px 12px;border-radius:99px;background:var(--b,#e6e1d5);color:var(--c,var(--ink));font-weight:700;font-size:14px}
h2{font-size:28px;margin:.4em 0 .4em}h3{font-size:21px;margin:0 0 .3em;color:var(--c,var(--ink))}.sub{color:var(--sub)}
.fig{margin:34px 0 10px}.fig>p{margin:0 0 12px}
.pair{display:grid;grid-template-columns:minmax(0,400px) 1fr;gap:28px;align-items:start}
figure{position:relative;margin:0;border-radius:18px;overflow:hidden;border:1px solid var(--line);box-shadow:0 4px 18px #00000014;background:#fff}
figure img{display:block;width:100%;height:auto}
.pin{position:absolute;transform:translateY(-50%);width:26px;height:26px;border-radius:50%;background:#C0392B;color:#fff;display:grid;place-items:center;font-size:15px;font-weight:700;box-shadow:0 0 0 2px #fff,0 2px 6px #0005}
.ex{list-style:none;padding:0;margin:0;position:sticky;top:76px}.ex li{position:relative;padding-left:34px;margin:0 0 14px}
.ex li .mk{position:absolute;left:0;top:2px;width:24px;height:24px;border-radius:50%;background:#C0392B;color:#fff;display:grid;place-items:center;font-size:14px}
.ex li.plain::before{content:'·';position:absolute;left:9px;font-weight:800}
.tip{background:#ffffffa0;border-left:4px solid var(--c,var(--sun));padding:10px 14px;border-radius:0 10px 10px 0;font-size:15px;color:var(--sub);margin-top:14px}
.tbl{width:100%;max-width:560px;border-collapse:collapse;margin:16px 0;background:#fff;font-size:15px}
.tbl th,.tbl td{border:1px solid var(--line);padding:8px 6px;text-align:center}.tbl td:first-child{text-align:left}
.dl li{margin:0 0 8px}.end{text-align:center;border:0}
.btn{display:block;margin:20px auto 10px;max-width:420px;padding:18px;border-radius:18px;background:#2E6B57;color:#fff;font-weight:800;font-size:18px;text-decoration:none;border:2px solid #C9A548}
.lnk{display:inline-block;margin:6px 10px;color:var(--sun)}.note{color:var(--sub);font-size:14px;margin-top:24px}
@media(max-width:760px){.pair{grid-template-columns:1fr;gap:16px}.ex{position:static}figure{max-width:400px;margin:0 auto}header h1{font-size:32px}h2{font-size:24px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
'''
JS = '''const links=[...document.querySelectorAll('nav a')];
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>a.classList.toggle('on',a.hash==='#'+e.target.id))}),{rootMargin:'-45% 0px -50% 0px'});
['daily','monthly','yearly','three'].forEach(id=>io.observe(document.getElementById(id)));'''

html = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MindLog · 활용 가이드 (베타)</title>
<meta name="description" content="가상 단원의 3년치 기록을 넣은 실제 MindLog 화면으로 매일·매월·매년·3년 화면을 따라가며 쓰는 법을 봅니다.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang:wght@400;700&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><p class="k">출가교화단 · 공부 일기</p><h1>MindLog <small>활용 가이드 (베타)</small></h1><p>가상 단원 한결의 3년을 실제 화면으로 따라가며<br>쓰는 법을 봅니다</p></header>
<nav aria-label="단계"><div><a href="#daily">매일</a><a href="#monthly">매월</a><a href="#yearly">매년</a><a href="#three">3년</a></div></nav>
<main>{intro}{daily}{month}{year}{three}{rest}{start}</main>
<script>{JS}</script></body></html>'''
open('index.html', 'w', encoding='utf-8').write(html)
print('ok', len(html))
