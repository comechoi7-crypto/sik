# 가이드에 쓸 장면을 실제 앱 화면에서 골라 찍는다(서버 차단, 로그인된 상태처럼).
import datetime as dt, sys, os
from playwright.sync_api import sync_playwright
import cap, json
META = {}
FIND = """([texts,y0,h])=>texts.map(t=>{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
 while(n=w.nextNode()){const i=n.textContent.indexOf(t);if(i<0)continue;const p=n.parentElement;if(!p.offsetParent&&getComputedStyle(p).position!=='fixed')continue;
  if(p.closest('[data-hid]')||getComputedStyle(p).visibility==='hidden')continue;
  const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();if(!b.width)continue;
  const Y=b.top+(y0<0?0:scrollY);const top=y0<0?0:y0;if(Y<top||Y>top+h)continue;
  return [+(b.left/400*100).toFixed(1),+((Y+b.height/2-top)/h*100).toFixed(1)]}return null})"""

OUT = '/home/claude/sik/MindLogTour/img'; os.makedirs(OUT, exist_ok=True)
HIDE_FIXED = """()=>{for(const e of document.querySelectorAll('body *')){const p=getComputedStyle(e).position;if(p==='fixed'||p==='sticky'){e.dataset.hid=e.style.visibility;e.style.visibility='hidden'}}}"""
SHOW_FIXED = """()=>{for(const e of document.querySelectorAll('[data-hid]')){e.style.visibility=e.dataset.hid;delete e.dataset.hid}}"""

def shot(pg, name, top, bottom=None, height=None, marks=()):
    """top·bottom: CSS 선택자 또는 (선택자, 'bottom') — 두 요소 사이를 잘라 찍음"""
    pg.evaluate(HIDE_FIXED)
    def y(sel, edge='top'):
        if isinstance(sel, tuple): sel, edge = sel
        return pg.evaluate("([s,e])=>{const r=document.querySelector(s).getBoundingClientRect();return (e==='top'?r.top:r.bottom)+scrollY}", [sel, edge])
    y0 = y(top) - 8
    y1 = y(bottom) + 8 if bottom else y0 + height
    pg.screenshot(path=f'{OUT}/{name}.png', full_page=True, clip={'x': 0, 'y': y0, 'width': 400, 'height': y1 - y0})
    META[name] = pg.evaluate(FIND, [list(marks), y0, y1 - y0])
    pg.evaluate(SHOW_FIXED); print(name, round(y1 - y0), META[name])

def vp(pg, name, marks=()):
    pg.wait_for_timeout(200); pg.screenshot(path=f'{OUT}/{name}.png')
    META[name] = pg.evaluate(FIND, [list(marks), -1, 860]); print(name, 'vp', META[name])

def click(pg, sel):
    pg.locator(sel).first.click(); pg.wait_for_timeout(400)

def run(when, fn):
    with sync_playwright() as p:
        c, pg = cap.page(p, when); cap.open_(pg); pg.evaluate(cap.FILL, cap.F); cap.open_(pg)  # 다시 열어 저장값(내 급 등)을 읽힘
        fn(pg)
    f = f'{OUT}/meta.json'; m = json.load(open(f)) if os.path.exists(f) else {}
    m.update(META); json.dump(m, open(f, 'w'), ensure_ascii=False, indent=0); META.clear()
    from PIL import Image
    for n in os.listdir(OUT):  # png → webp(용량 줄이기)
        if n.endswith('.png'): Image.open(f'{OUT}/{n}').convert('RGB').save(f'{OUT}/{n[:-4]}.webp', 'WEBP', quality=80, method=4); os.remove(f'{OUT}/{n}')

def day(pg):
    cap.open_(pg, '#daily'); vp(pg, 'd1_today', ['다른 날 고르기', '내 일기장 꾸미기', '오늘 한 줄', '회고 거울', '이번 주'])
    shot(pg, 'd2_more', 'h3.dsec', height=560, marks=['상시일기', '정기일기', '지난 일기 보기', '이달의 일기 함께'])
    pg.get_by_role('button', name='내 일기장 꾸미기').first.click(); pg.wait_for_timeout(400); pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(300); vp(pg, 'd3_deco', ['꾸미기 마치기', '한 번에 고르기', '간이일기란']); pg.get_by_role('button', name='꾸미기 마치기').first.click(); pg.wait_for_timeout(300)
    cap.open_(pg, '#sangsi')
    pg.evaluate("document.querySelectorAll('details.sgd').forEach(d=>d.open=false)")  # 긴 심고문은 접어 둠
    pg.wait_for_timeout(300)
    for t in ['sg', 'au', 'gd', 'ky']:
        click(pg, f'[data-stab="{t}"]')
        if t == 'au': shot(pg, 's_au', '[data-stab="sg"]', height=1330, marks=['유념·무념', '말하기 전에', '미리 연마', '경전 연습', '염불·좌선', '오늘 돌아보기'])
        elif t == 'ky':
            pg.evaluate("[...document.querySelectorAll('.grp')].find(e=>e.textContent.startsWith('법마상전급')).id='g2'")
            shot(pg, 's_ky', '[data-stab="sg"]', height=330, marks=['계문', '계문 범과'])
            shot(pg, 's_ky2', '#g2', ('#b-sim-add', 'bottom'), marks=['진심', '심계(말자는', '남의 말 끊고', '나에게 필요한'])
        elif t == 'sg': shot(pg, 's_sg', '[data-stab="sg"]', ('details.tpane[open]', 'bottom'), marks=['심고·기도', '아침 교법 심고', '올림'])
        else: shot(pg, 's_gd', '[data-stab="sg"]', ('details.tpane[open]', 'bottom'), marks=['문답', '입선', '소득 반조', '오늘 얻은'])
    cap.open_(pg, '#jeonggi')
    pg.evaluate("[...document.querySelectorAll('section.blk')].find(e=>e.textContent.includes('오늘의 공부 기록')).id='jgblk'")
    shot(pg, 'j1_jg', '#jgblk', ('#jgblk', 'bottom'), marks=['심신작용 처리건', '감정 기준', '경계와 처리한 실경', '시비이해를 밝혀 보기', '스스로 점검', '감정 받아 보기'])
    shot(pg, 'j2_share', 'details.shr', height=420, marks=['이달의 일기에 내기', '법명을 밝히고'])
    cap.open_(pg, '#cal'); vp(pg, 'c1_cal', ['원기 113년 11월', '오늘 한 줄', '11월 16일'])
    cap.open_(pg, '#hist'); vp(pg, 'h1_hist', ['내 지난 일기', '이달의 일기', '낱말로 찾기', '전체'])

def month(pg):
    cap.open_(pg, '#monthly')
    shot(pg, 'm1_top', 'h2', height=760, marks=['매일 쓴 일기로 채우기', '이달 단회에서 나눌 것', '달마다 유념 비율', '범과'])
    pg.evaluate("document.querySelector('section.kbm').id='kbm'")
    shot(pg, 'm2_kye', '#kbm', height=560, marks=['이달 많이 적힌 계문', '범계의 원인 · 대치방법'])
    pg.evaluate("document.querySelector('section.sheet').id='sheet'")
    shot(pg, 'm3_sheet', '#sheet', height=1250, marks=['금색 테두리', '일기 값으로 채우기', '2. 교당내왕시', '3. 계문', '4. 유무념'])
    pg.evaluate("[...document.querySelectorAll('#sheet fieldset')].forEach((f,k)=>f.id='fs'+k)")
    shot(pg, 'm4_kye', '#fs2', ('#fs3', 'bottom'), marks=['보통급', '심계', '첨1 유무념 조목', '실행 정도'])
    pg.get_by_role('button', name='단회 발표 예문').first.click(); pg.wait_for_timeout(600)
    vp(pg, 'm5_say_vp', ['저의 상시일기를', '단회 발표 예문'])
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    pg.get_by_role('button', name='제출용 점검표 이미지').first.click(); pg.wait_for_timeout(900)
    vp(pg, 'm6_img_vp', ['이미지 내려받기', '점검표 미리보기'])

def year(pg):
    cap.open_(pg, '#yearly')
    shot(pg, 'y1_top', 'h2', height=1400, marks=['원기 113년 신분검사', '법위 말로 보면', '유념 비율', '당연등급', '원문 설명', '진리를 믿고'])
    for t in ['부당등급', '수지대조', '자기평가']:
        cap.open_(pg, '#yearly'); pg.get_by_role('button', name=t).first.click(); pg.wait_for_timeout(500)
        pg.evaluate("""t=>{const b=[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t);b.id='ytab'}""", t)
        k = {'부당등급': 'bu', '수지대조': 'suji', '자기평가': 'self'}[t]
        shot(pg, 'y_' + k, '#ytab', height=1300, marks={'bu': ['보통급 2', '일기로 미리 고른 값', '일기 기준'], 'suji': ['전년도까지 계를', '혜시 전년도까지 계', '혜시 본년분'], 'self': ['해 보면서', '내년에 날마다', '가장 키우고', '종합 평가']}[k])
    cap.open_(pg, '#yearly')
    pg.locator('#yy').select_option('0'); pg.wait_for_timeout(500)
    pg.get_by_role('button', name='부당등급').first.click(); pg.wait_for_timeout(400)
    pg.locator('button', has_text='법마상전급').first.click(); pg.wait_for_timeout(400)
    pg.locator('[data-yb="28"][data-v="1"]').click(); pg.wait_for_timeout(500)  # 진심: 일기 기준보다 범과가 드문 쪽을 고름
    pg.evaluate("document.querySelector('[data-yb=\"28\"]').closest('div').parentElement.id='jin'")
    shot(pg, 'y_diff', '#jin', ('#jin', 'bottom'), marks=['일기 기준', '일기보다'])
    pg.locator('[data-yb="28"][data-v="3"]').click(); pg.wait_for_timeout(300)  # 되돌림
    cap.open_(pg, '#yearly'); pg.locator('#yy').select_option('2'); pg.wait_for_timeout(500)  # 원기113년으로 되돌림
    pg.evaluate("[...document.querySelectorAll('h3')].find(h=>h.textContent.includes('12개월 요약')).id='y12'")
    shot(pg, 'y5_12', '#y12', height=560, marks=['월 점검표 12개월', '상시응용 1조'])

def three(pg):
    cap.open_(pg, '#three')
    shot(pg, 't1_top', 'h2', height=520, marks=['기초조사서 작성하러', '초록'])
    pg.evaluate("[...document.querySelectorAll('#view *')].find(e=>e.children.length===0&&e.textContent.trim()==='양식 1').id='form1'")
    shot(pg, 't1_form', '#form1', height=900, marks=['양식 1', '참고', '추천'])
    pg.evaluate("[...document.querySelectorAll('td,th')].find(e=>e.textContent.trim().startsWith('1. 법마상전급')).id='bm1'")
    shot(pg, 't2_bm', '#bm1', height=900, marks=['3. 천만 경계', '10×0.2+20×0.3+40×0.5'])
    shot(pg, 't3_flags', '#t-flags', height=700, marks=['문답할 거리', '일기 기재 일수', '당연등급이 기록과'])
    pg.get_by_role('button', name='기초조사서 이미지로 만들기').first.click(); pg.wait_for_timeout(1200)
    vp(pg, 't4_img_vp', ['이미지 내려받기', '교 도 법 위'])

if __name__ == '__main__':
    if 'month' in sys.argv: run(dt.datetime(2028, 11, 30, 21), month)
    if 'year' in sys.argv: run(dt.datetime(2028, 12, 31, 12), year)
    if 'three' in sys.argv: run(dt.datetime(2028, 12, 31, 12), three)
    if 'day' in sys.argv: run(dt.datetime(2028, 11, 16, 21), day)
