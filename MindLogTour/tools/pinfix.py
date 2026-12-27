# 번호 동그라미가 그림 속 글자·단추를 가리지 않게 자리를 잡는다.
# 가이드 페이지를 컴퓨터 폭(1100)으로 열어 그림마다 보이는 너비를 재고, 원래 그림 픽셀에서
# 동그라미가 덮을 자리에 글자나 선이 있는지 본다. 있으면 왼쪽·위아래로 조금씩 옮겨
# 빈 자리를 찾는다(그림 왼쪽 바깥으로 거의 다 나가는 데까지). 결과는 img/pinpos.json([left%, top%]); build.py가 meta.json 대신 쓴다.
# 고친 뒤: python3 build.py && python3 tools/pinfix.py && python3 build.py
import json, os, sys, warnings
warnings.filterwarnings('ignore')
from PIL import Image
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
META = json.load(open(f'{ROOT}/img/meta.json'))
FREE = {('d4_ymfab', 0)}
# 칸이 빽빽해 바깥에 빈 자리가 없을 때 손으로 정한 자리(그 칸 안의 빈 곳) [left%, top%]
FIXED = {('j5_gd', 0): [-5, 1.5], ('j5_gd', 1): [-4, 7.4], ('j5_gd', 2): [-4, 26.0], ('j5_gd', 3): [-5, 49.6], ('j5_gd', 4): [-5, 74.8], ('m1_top', 3): [38.5, 90.1], ('d1_today', 0): [9.0, 20.3], ('d1_today', 5): [27.2, 96.4], ('c1_cal', 1): [33.5, 17.3], ('c1_cal', 2): [74.3, 22.6], ('c1_cal', 3): [93.4, 22.6], ('c1_cal', 4): [23.0, 95.0], ('c2_date', 1): [16.5, 67.8], ('c2_date', 2): [61.8, 67.8], ('c2_date', 3): [41.0, 94.2], ('s_ky', 1): [78.5, 57.0], ('s_ky', 5): [84.0, 60.3], ('r10_bell', 7): [93.6, 7.8], ('r10_bell', 2): [33.6, 21.7]}  # 떠 있는 단추처럼 줄 맨 앞을 따지지 않을 번호
CHROME = os.environ.get('CHROME')  # 브라우저 위치(없으면 playwright 기본)

def widths():
    with sync_playwright() as p:
        kw = {'executable_path': CHROME, 'args': ['--no-sandbox', '--disable-gpu', '--single-process', '--no-zygote']} if CHROME else {}
        b = p.chromium.launch(**kw); pg = b.new_page(viewport={'width': 1100, 'height': 900})
        pg.goto('file://' + ROOT + '/index.html'); pg.wait_for_timeout(500)
        r = pg.evaluate("""[...document.querySelectorAll('figure img')].map(i=>{const p=i.closest('.ph');
          const s=p&&p.querySelector('.pin');return [i.getAttribute('src').slice(4,-5),i.getBoundingClientRect().width,s?s.getBoundingClientRect().width:26]})""")
        b.close()
    return {k: (w, d) for k, w, d in r}

def dirt(im, box):
    W, H = im.size; x0, y0, x1, y1 = [int(round(v)) for v in box]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 - x0 < 2 or y1 - y0 < 2: return 0.0
    px = list(im.crop((x0, y0, x1, y1)).getdata())
    q = {}
    for c in px: k = (c[0] // 24, c[1] // 24, c[2] // 24); q[k] = q.get(k, 0) + 1
    bg = max(q, key=q.get); bg = tuple(v * 24 + 12 for v in bg)
    bad = sum(1 for c in px if max(abs(c[i] - bg[i]) for i in range(3)) > 24)
    return bad / ((box[2] - box[0]) * (box[3] - box[1]))

def main():
    W = widths(); out = {}
    for key, pts in META.items():
        if key not in W or not os.path.exists(f'{ROOT}/img/{key}.webp'): continue
        im = Image.open(f'{ROOT}/img/{key}.webp').convert('RGB'); nw, nh = im.size
        dw, d = W[key]; s = nw / dw  # 그림 1px(보이는) = s px(원본)
        res = []
        for i, pt in enumerate(pts):
            if not pt: res.append(None); continue
            if (key, i) in FIXED: res.append(FIXED[(key, i)]); continue
            x, y = pt
            X, Y = x / 100 * dw, y / 100 * nh / s
            best = None
            for dy in (0, -5, 5, -10, 10, -15, 15, -20, 20, -25, 25):
                lo = -(d - 6)  # 그림 바깥으로 거의 다 나가는 데까지
                for k in range(0, 200):
                    l = max(lo, X - d - 3) - 3 * k
                    if l < lo: break
                    box = ((l - 1) * s, (Y + dy - d / 2 - 1) * s, (l + d + 1) * s, (Y + dy + d / 2 + 1) * s)
                    v = dirt(im, box)
                    # 낱말 사이 틈에 끼지 않게: 동그라미 왼쪽 20px도 비어 있어야(줄 맨 앞) 한다
                    if (key, i) not in FREE: v = max(v, dirt(im, ((l - 21) * s, (Y + dy - d * .3) * s, (l - 1) * s, (Y + dy + d * .3) * s)))
                    cost = k + 20 * abs(dy) + v * 2000
                    if best is None or cost < best[0]: best = (cost, l, Y + dy, v)
                    if v < .04: break
            _, l, yy, v = best
            res.append([round(l / dw * 100, 2), round(yy * s / nh * 100, 2)])
            if v >= .04: print('still covers', key, i, round(v, 2))
        out[key] = res
    json.dump(out, open(f'{ROOT}/img/pinpos.json', 'w'), ensure_ascii=False, indent=0)
    print('pins', sum(len(v) for v in out.values()))
main()
