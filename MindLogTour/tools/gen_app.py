# 가상 단원 한결의 3년치(원기111~113 = 2026~2028) 기록을 앱(MindLog_beta) 저장 형식에 맞는 값으로 만든다.
import random, datetime as dt, json

random.seed(113)
D0 = dt.date(2026, 1, 1); END = dt.date(2028, 12, 19)
SAMPLE = dt.date(2028, 11, 16)
KI = {'진심': 28, '악한 말': 5, '때 아닌 잠': 18, '꾸미는 말': 17, '나태': 23, '탐심': 27, '편심': 31, '아상': 32}
BUM_P = {'진심': [.16, .10, .045], '악한 말': [.03, .015, .005], '때 아닌 잠': [.08, .05, .03],
         '꾸미는 말': [.05, .03, .02], '나태': [.10, .06, .04], '탐심': [.04, .03, .02],
         '편심': [.05, .035, .02], '아상': [.06, .04, .025]}
WRITE_P = [.6, .8, .88]; YU_BASE = [.40, .51, .62]; JG_P = [.04, .08, .12]
CH = ['말하기 전에 한 번 멈추기', '아침 좌선']
SIM = ['남의 말 끊고 끼어들기']
PLAN = ['오전에 보고서 마무리', '오후 단원 전화 세 통', '저녁 경전 연습', '회의 자료 미리 읽기', '일찍 자고 아침 좌선']

L1 = ['오늘은 서두르지 않고 한 가지씩 했다.', '아침 좌선 30분, 마음이 금방 가라앉았다.', '전화 응대에서 목소리가 높아질 뻔했다.',
      '점심 뒤 졸음에 끌려 일을 미뤘다.', '회의에서 끝까지 듣고 말했다.', '바쁜 날일수록 심고를 챙기니 하루가 덜 흔들렸다.',
      '남의 말을 자르고 들어간 일이 두 번 있었다.', '일과표대로 거의 지켰다.', '감사할 일 세 가지를 적어 보았다.',
      '피곤해서 저녁 심고를 놓쳤다.', '작은 부탁을 기쁘게 들어 주었다.', '내 생각만 옳다고 여긴 순간이 있었다.',
      '경전 연습 20분, 한 구절을 오래 붙들었다.', '오늘은 별 경계 없이 담담했다.', '말을 꾸며서 넘어가려다 멈췄다.',
      '예회에서 들은 설교를 하루 종일 되새겼다.', '할 일을 미루고 싶은 마음을 알아차렸다.', '동료의 실수를 덮어 주었다.']
JG_C = [
    ('오후 회의에서 내가 낸 안이 받아들여지지 않자 얼굴이 굳고 말이 짧아졌다. 회의가 끝날 때까지 다른 사람 말이 잘 들리지 않았다.',
     '돌아보니 안이 옳고 그름보다 내 안이 꺾인 것이 서운했던 것이다. 이롭게 하려던 일이 나를 앞세우는 일로 바뀌어 있었다. 다음 회의에서는 다른 사람 안의 좋은 점부터 하나 찾아 말하기로 했다.'),
    ('퇴근길에 동생이 전화로 부탁을 했는데, 피곤해서 귀찮다는 말투가 먼저 나갔다. 동생이 서운했는지 곧 전화를 끊었다.',
     '부탁 자체보다 내 피곤함이 말투를 정했다. 거절할 일이었다면 분명히 말하고, 들어줄 일이었다면 기쁘게 들어주는 것이 옳았다. 다시 전화해 사과하고 주말에 돕기로 했다.'),
    ('후배가 보고서를 늦게 냈다. 한 번 더 늦으면 말하리라 마음먹고 있었는데, 막상 얼굴을 보니 사정부터 묻게 되었다.',
     '꾸짖고 싶은 마음과 감싸고 싶은 마음이 함께 있었다. 사정을 듣고 마감을 함께 다시 정하니 둘 다에게 이로웠다. 다음에도 판단은 듣고 나서 하기로 했다.'),
    ('단회에서 내 차례가 오기 전에 할 말을 머릿속으로 계속 고치느라 다른 단원의 발표를 제대로 듣지 못했다.',
     '잘 보이고 싶은 마음이 듣는 자리를 빼앗았다. 다음 단회에는 내 발표를 미리 적어 두고, 그 자리에서는 듣는 데만 마음을 두기로 했다.'),
]
JG_G = [
    ('길가 은행잎이 하룻밤 사이에 다 떨어졌다.',
     '붙들려 해도 때가 되면 놓이는 것을 보며, 내가 붙들고 있는 것들을 생각해 보았다. 놓아야 할 것을 놓을 때 마음이 가벼워진다.'),
    ('아침 좌선 때 바깥 공사 소리가 유난히 크게 들렸다.',
     '소리를 밀어내려 할수록 더 크게 들렸고, 그냥 듣고 있으니 어느새 작아졌다. 경계는 밀어낼 때보다 받아들일 때 힘을 잃는다는 것을 알았다.'),
    ('식당에서 옆자리 아이가 밥알 하나까지 다 먹는 것을 보았다.',
     '한 끼 밥에 들어 있는 많은 손길을 생각하니 고마움이 일었다. 작은 것을 귀하게 여기는 마음이 은혜를 아는 시작이다.'),
]

def days():
    out = []; d = D0
    while d <= END:
        y = d.year - 2026
        if d == SAMPLE or random.random() < WRITE_P[y]:
            n = random.randint(4, 9)
            r = min(.95, max(.1, random.gauss(YU_BASE[y] + MOFF[(y, d.month)], .12)))
            yu = round(n * r); mu = n - yu
            c1 = [int(random.random() < .5 + .1 * y), int(random.random() < .3 - .05 * y)]
            c2 = [int(random.random() < .45 + .15 * y), int(random.random() < .3 - .08 * y)]
            yu = max(yu, c1[0] + c2[0])
            bum = [KI[k] for k, p in BUM_P.items() if random.random() < p[y]]
            st = {'jw': random.choice([0, 20, 30, 30, 40]) if random.random() < .6 + .15 * y else 0,
                  'gj': random.choice([10, 20, 30]) if random.random() < .3 + .1 * y else 0,
                  'sgA': random.random() < .6 + .15 * y, 'sgP': random.random() < .5 + .15 * y}
            if random.random() < .25 + .1 * y: st['ui'] = random.choice([10, 15, 20])
            if d.weekday() == 6: st['ye'] = True
            if random.random() < .04: st['mdA'] = True
            if random.random() < .02: st['mdC'] = True
            st = {k: v for k, v in st.items() if v}
            x = {'i': (d - D0).days, 'yu': yu, 'mu': mu, 'bum': bum, 'cy': [c1[0], c2[0]], 'cm': [c1[1], c2[1]],
                 'sb': [0] if random.random() < .12 - .03 * y else [], 'st': st}
            if random.random() < .55: x['l1'] = random.choice(L1)
            if random.random() < .35 + .15 * y: x['pl'] = [{'t': random.choice(PLAN), 'ok': int(random.random() < .7)}]
            if d != SAMPLE and random.random() < JG_P[y]:
                if random.random() < .6:
                    g, s = random.choice(JG_C); x['jg'] = {'t': 'c', 'gyeong': g, 'sibi': s}
                else:
                    a, b = random.choice(JG_G); x['jg'] = {'t': 'g', 'al': a, 'daejo': b}
            out.append(x)
        d += dt.timedelta(1)
    s = next(x for x in out if x['i'] == (SAMPLE - D0).days)  # 가이드에 크게 보여 줄 하루
    s.update(yu=6, mu=2, bum=[KI['진심']], cy=[2, 1], cm=[1, 0], sb=[], st={'jw': 30, 'gj': 20, 'sgA': True, 'sgP': True},
             l1='회의에서 성을 냈지만, 돌아와 바로 그 마음을 들여다보았다.',
             jg={'t': 'c', 'gyeong': JG_C[0][0], 'sibi': JG_C[0][1]})
    # 표본 주(원기113년 11월 12~18일): 매주 화면에 보일 교당내왕 기록
    wk = {dt.date(2028, 11, 12): {'ye': True, 'sdT': '이번 주는 회의 때마다 남의 안부터 듣기로 했다.'},
          dt.date(2028, 11, 13): {'mdA': True, 'mdT': '성내는 마음을 바로 알아차리는 법을 여쭘 · 알아차리는 그 마음이 이미 공부라 하심'},
          dt.date(2028, 11, 15): {'mdB': True}}
    for x in out:
        d = D0 + dt.timedelta(x['i'])
        if d in wk: x['st'].update(wk[d])
    return out

MOFF = {(y, m): random.gauss(0, .05) for y in range(3) for m in range(1, 13)}
# 신분검사 당연등급 23갈래 본인 점수(0~10, 짝수): 해마다 조금씩 오름
SELFD = [[random.choice(v) for _ in range(23)] for v in ([4, 4, 6, 6], [4, 6, 6, 8], [6, 6, 8, 8])]
SUJI = [{'income': 2100, 'expense': 1850, 'hyesi': 110, 'hyesu': 70},
        {'income': 2200, 'expense': 1900, 'hyesi': 140, 'hyesu': 60},
        {'income': 2300, 'expense': 1950, 'hyesi': 170, 'hyesu': 60}]

if __name__ == '__main__':
    ds = days()
    json.dump({'days': ds, 'CH': CH, 'SIM': SIM, 'selfd': SELFD, 'suji': SUJI,
               'profile': {'hang': '예시', 'gak': '예시', 'name': '한결', 'birth': '1990', 'ip': '95', 'chul': '100'}},
              open('fill.json', 'w'), ensure_ascii=False)
    print(len(ds), sum('jg' in x for x in ds))
