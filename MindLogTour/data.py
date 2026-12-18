# 활용 가이드용 가상 단원 3년치 기록을 만들고, 앱(MindLog_beta)과 같은 식으로 수치를 계산한다.
# 다시 만들 때: python3 data.py (build.py가 불러 씀)
import random, datetime as dt
from collections import Counter

random.seed(111)
YEARS = [(109, 2024), (110, 2025), (111, 2026)]
END = dt.date(2026, 12, 17)
SAMPLE = dt.date(2026, 11, 12)
# 앱 K 목록에서 고른 계문 [이름, 급(0 보통·1 특신·2 법마상전·3 신분검사 추가)]
KYE = {'진심': 2, '악한 말': 0, '때 아닌 잠': 1, '꾸미는 말': 1, '나태': 2, '탐심': 2, '편심': 3, '아상': 3}
# 연차별 하루 범과 확률 (줄어드는 흐름)
BUM_P = {'진심': [.16, .10, .045], '악한 말': [.03, .015, .005], '때 아닌 잠': [.08, .05, .03],
         '꾸미는 말': [.05, .03, .02], '나태': [.10, .06, .04], '탐심': [.04, .03, .02],
         '편심': [.05, .035, .02], '아상': [.06, .04, .025]}
WRITE_P = [.6, .8, .88]       # 일기 쓴 날 비율
YU_BASE = [.40, .51, .62]     # 유념 비율 바탕
JEONGGI_P = [.04, .08, .12]   # 정기일기 쓴 날 비율
# 신분검사 당연등급 본인 점수(신심·서원·공심) — 앱 척도 10·8·6·4·2·0
SELF = [{'신심': 6, '서원': 6, '공심': 4}, {'신심': 8, '서원': 6, '공심': 6}, {'신심': 8, '서원': 8, '공심': 6}]

def gen():
    days = []
    for yi, (wg, y) in enumerate(YEARS):
        moff = {m: random.gauss(0, .05) for m in range(1, 13)}  # 달마다 기복
        d = dt.date(y, 1, 1)
        while d.year == y and d <= END:
            if random.random() < WRITE_P[yi]:
                n = random.randint(4, 9)
                r = min(.95, max(.1, random.gauss(YU_BASE[yi] + moff[d.month], .12)))
                yu = round(n * r); mu = n - yu
                bum = [k for k, p in BUM_P.items() if random.random() < p[yi]]
                days.append({'d': d, 'yi': yi, 'yu': yu, 'mu': mu, 'bum': bum,
                             'jg': random.random() < JEONGGI_P[yi]})
            d += dt.timedelta(1)
    if not any(x['d'] == SAMPLE for x in days):
        days.append({'d': SAMPLE, 'yi': 2}); days.sort(key=lambda x: x['d'])
    for x in days:  # 가이드에 크게 보여 줄 하루(원기111년 11월 12일)는 고정
        if x['d'] == SAMPLE:
            x.update(yu=6, mu=2, bum=['진심'], jg=True)
    return days

def stats(days):
    S = {'years': []}
    for yi, (wg, y) in enumerate(YEARS):
        yd = [x for x in days if x['yi'] == yi]
        months = []
        for m in range(1, 13):
            md = [x for x in yd if x['d'].month == m]
            yu = sum(x['yu'] for x in md); mu = sum(x['mu'] for x in md)
            c = Counter(k for x in md for k in x['bum'])
            months.append({'m': m, 'n': len(md), 'yu': yu, 'mu': mu,
                           'rate': yu / (yu + mu) if yu + mu else None,
                           'top': c.most_common(1)[0] if c else None, 'bum': dict(c),
                           'jg': sum(x['jg'] for x in md)})
        rates = [x['rate'] for x in months if x['rate'] is not None]
        won = sum(r >= .5 for r in rates)            # 앱 won(): 유념 50% 이상인 달
        bum = Counter(k for x in yd for k in x['bum'])
        S['years'].append({'wg': wg, 'y': y, 'days': len(yd), 'months': months, 'won': won,
                           'mcount': len(rates), 'bum': dict(bum), 'self': SELF[yi],
                           'jg': sum(x['jg'] for x in yd)})
    return S

# 앱과 같은 등급 함수
gR = lambda x: '특' if x >= .9 else '갑' if x >= .7 else '을' if x >= .5 else '병'
gP = lambda a: '특' if a >= 8 else '갑' if a >= 6 else '을' if a >= 4 else '병'
PTS = {'특': 40, '갑': 30, '을': 20, '병': 10}; RW = [.2, .3, .5]

def rec(grades):
    """앱 recG: 3년 가중평균(.2·.3·.5)에 가장 가까운 등급, 한가운데면 낮은 쪽"""
    a = sum(PTS[g] * w for g, w in zip(grades, RW))
    best = min(PTS, key=lambda g: (abs(PTS[g] - a), PTS[g]))
    return a, best

if __name__ == '__main__':
    S = stats(gen())
    for Y in S['years']:
        print(Y['wg'], Y['days'], '일', '정기', Y['jg'], 'won', Y['won'], '/', Y['mcount'],
              [f"{m['rate']:.0%}" if m['rate'] is not None else '-' for m in Y['months']], Y['bum'])
    g3 = [gR(Y['won'] / 12) for Y in S['years']]
    gS = [gP(sum(Y['self'].values()) / 3) for Y in S['years']]
    print('법마3', g3, rec(g3), '특신3', gS, rec(gS))
    assert rec(['병', '을', '갑'])[1] == '을'  # 10*.2+20*.3+30*.5=23 → 을
