# 활용 가이드용 장면을 웹 화면 폭(1280)으로 실제 앱에서 찍는다(서버 차단, 로그인된 상태처럼).
# 찍은 자리마다 글자 위치를 재어 img/meta.json에 남기고(번호 자리), png는 webp로 줄인다.
import datetime as dt, sys, os, json
from playwright.sync_api import sync_playwright
import cap

OUT = '/home/claude/sik/MindLogTour/img'; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 860
META = {}
HIDE = """()=>{for(const e of document.querySelectorAll('body *')){const p=getComputedStyle(e).position;if(p==='fixed'){e.dataset.hid=e.style.visibility;e.style.visibility='hidden'}}}"""
SHOW = """()=>{for(const e of document.querySelectorAll('[data-hid]')){e.style.visibility=e.dataset.hid;delete e.dataset.hid}}"""
# 글자 위치(그림 안의 % 자리): [가로%, 세로%]
FIND = """([texts,x0,y0,w,h,vp])=>texts.map(t=>{const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
 while(n=tw.nextNode()){const i=n.textContent.indexOf(t);if(i<0)continue;const p=n.parentElement;
  if(p.closest('[data-hid]')||getComputedStyle(p).visibility==='hidden'||(!p.offsetParent&&getComputedStyle(p).position!=='fixed'))continue;
  const r=document.createRange();r.setStart(n,i);r.setEnd(n,i+1);const b=r.getBoundingClientRect();if(!b.width)continue;
  const X=b.left-x0,Y=b.top+(vp?0:scrollY)-y0;if(X<0||X>w||Y<0||Y>h)continue;
  return [+(X/w*100).toFixed(1),+((Y+b.height/2)/h*100).toFixed(1)]}return null})"""

def box(pg):  # 본문 기둥(#view) 좌우
    r = pg.evaluate("(()=>{const r=document.getElementById('view').getBoundingClientRect();return [r.left,r.width]})()")
    return max(0, r[0] - 16), min(W, r[1] + 32)

def shot(pg, name, top, bottom=None, height=None, marks=()):
    pg.evaluate(HIDE)
    def y(sel):
        sel, edge = sel if isinstance(sel, tuple) else (sel, 'top')
        return pg.evaluate("([s,e])=>{const r=document.querySelector(s).getBoundingClientRect();return (e==='top'?r.top:r.bottom)+scrollY}", [sel, edge])
    x0, w = box(pg); y0 = y(top) - 10; y1 = y(bottom) + 10 if bottom else y0 + height
    pg.screenshot(path=f'{OUT}/{name}.png', full_page=True, clip={'x': x0, 'y': y0, 'width': w, 'height': y1 - y0})
    META[name] = pg.evaluate(FIND, [list(marks), x0, y0, w, y1 - y0, False])
    pg.evaluate(SHOW); print(name, round(w), round(y1 - y0), META[name])

def vp(pg, name, marks=()):
    pg.evaluate('scrollTo(0,0)'); pg.wait_for_timeout(250); pg.screenshot(path=f'{OUT}/{name}.png')
    META[name] = pg.evaluate(FIND, [list(marks), 0, 0, W, H, True]); print(name, 'vp', META[name])

def vpnow(pg, name, marks=()):  # 지금 스크롤 그대로
    pg.wait_for_timeout(250); pg.screenshot(path=f'{OUT}/{name}.png')
    META[name] = pg.evaluate(FIND, [list(marks), 0, 0, W, H, True]); print(name, 'vp', META[name])

def tag(pg, js, id_): pg.evaluate(f"(({js})||document.body).id='{id_}'")

def run(when, fn):
    with sync_playwright() as p:
        c, pg = cap.page(p, when); pg.set_viewport_size({'width': W, 'height': H})
        cap.open_(pg); pg.evaluate(cap.FILL, cap.F); cap.open_(pg)  # 다시 열어 저장값(내 급 등)을 읽힘
        fn(pg)
    f = f'{OUT}/meta.json'; m = json.load(open(f)) if os.path.exists(f) else {}
    m.update(META); json.dump(m, open(f, 'w'), ensure_ascii=False, indent=0); META.clear()
    from PIL import Image
    for n in os.listdir(OUT):
        if n.endswith('.png'): Image.open(f'{OUT}/{n}').convert('RGB').save(f'{OUT}/{n[:-4]}.webp', 'WEBP', quality=82, method=4); os.remove(f'{OUT}/{n}')

def go(pg, h): pg.evaluate(f"location.hash='{h}'"); pg.wait_for_timeout(450)

def day(pg):
    go(pg, 'daily'); vp(pg, 'd1_today', ['다른 날 고르기', '내 일기장 설정', '오늘 한 줄', '회고 거울', '이번 주', '매주'])
    shot(pg, 'd2_more', 'h3.dsec', height=330, marks=['상시일기', '정기일기', '지난 일기 보기', '이달의 일기 함께'])
    pg.get_by_role('button', name='⚙ 내 일기장 설정').first.click(); pg.wait_for_timeout(500)
    shot(pg, 'd3_cfg', '#cfg', ('#cfg', 'bottom'), marks=['한 번에 고르기', '아침·밤 교법', '1~6조', '급별 계문', '작업 시간 수'])
    pg.get_by_role('button', name='설정 닫기').first.click(); pg.wait_for_timeout(300)
    go(pg, 'sangsi'); pg.evaluate("document.querySelectorAll('details.sgd').forEach(d=>d.open=false)")
    for t in ['sg', 'au', 'ky']:
        pg.locator(f'[data-stab="{t}"]').first.click(); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelectorAll('details.sgd').forEach(d=>d.open=false)")
        if t == 'sg': shot(pg, 's_sg', '.stbar', ('#board', 'bottom'), marks=['심고·기도', '아침 교법 심고', '올림'])
        if t == 'au': shot(pg, 's_au', '.stbar', height=1180, marks=['응용하는 데 온전한', '말하기 전에', '응용하기 전에', '노는 시간이', '석반 후', '모든 일을 처리한'])
        if t == 'ky': shot(pg, 's_ky', '.stbar', ('.stw', 'bottom'), marks=['보이는 급', '진심', '심계(말자는', '남의 말 끊고', '매주 화면'])
    pg.get_by_role('button', name='✎ 이 탭 꾸미기').first.click(); pg.wait_for_timeout(600)
    shot(pg, 's_deco', '.bh2', ('#tray', 'bottom'), marks=['꾸미기 마치기', '손잡이를 끌어', '칸 서랍', '다 됐어요'])
    pg.get_by_role('button', name='다 됐어요').first.click(); pg.wait_for_timeout(400)
    go(pg, 'jeonggi')
    shot(pg, 'j0_mode', '#jg', height=330, marks=['심신작용 처리건', '길잡이 따라 적기', '자유롭게 적기', '적는 법 다섯', '감정 기준'])
    tag(pg, "[...document.querySelectorAll('section.blk')].find(e=>e.textContent.includes('오늘의 공부 기록'))", 'jgblk')
    shot(pg, 'j1_jg', '#jgblk', ('#jgblk', 'bottom'), marks=['경계와 처리한 실경', '시비이해를 밝혀 보기', '스스로 점검', '감정 받아 보기'])
    shot(pg, 'j2_share', 'details.shr', ('details.shr', 'bottom'), marks=['이달의 일기에 내기', '법명을 밝히고'])
    go(pg, 'jeonggi'); pg.locator('[data-jgm="f"]').click(); pg.wait_for_timeout(400)
    pg.locator('#jg-fr').fill('오후 회의에서 내 안이 받아들여지지 않자 얼굴이 굳고 말이 짧아졌다. 돌아보니 안이 옳고 그름보다 내 안이 꺾인 것이 서운했던 것이다. 다음 회의에서는 다른 사람 안의 좋은 점부터 하나 찾아 말하기로 했다.')
    pg.wait_for_timeout(300); shot(pg, 'j3_free', '#jg', height=560, marks=['자유롭게 적기', '적는 법 다섯 가지'])
    pg.locator('[data-jgm="g"]').click(); pg.wait_for_timeout(300)
    go(pg, 'cal'); vp(pg, 'c1_cal', ['씨앗 심은 날', '오늘 한 줄', '11월 16일'])

def week(pg):
    go(pg, 'weekly')
    tag(pg, "[...document.querySelectorAll('h3')].find(h=>h.textContent.includes('한 주 정리'))", 'wkh2')
    tag(pg, "[...document.querySelectorAll('h3')].find(h=>h.textContent.includes('주의사항'))", 'wkh1')
    shot(pg, 'w2_sum', 'h2', ('.wksw', 'bottom'), marks=['지난주', '일기 적은 날', '교당내왕:', '정기일기:', '정리 복사하기'])
    shot(pg, 'w1_week', '#wkh1', ('#board', 'bottom'), marks=['1조', '2조', '3조', '5조', '6조'])

def month(pg):
    go(pg, 'monthly')
    shot(pg, 'm1_top', 'h2', ('.months', 'bottom') if pg.locator('.months').count() else None, height=None if pg.locator('.months').count() else 760, marks=['매일 쓴 일기로 채우기', '이달 단회에서 나눌 것', '달마다 유념 비율'])
    tag(pg, "document.querySelector('section.kbm')", 'kbm'); shot(pg, 'm2_kye', '#kbm', height=520, marks=['이달 많이 적힌 계문', '범계의 원인 · 대치방법'])
    pg.evaluate("[...document.querySelectorAll('section.sheet fieldset')].forEach((f,k)=>f.id='fs'+k)")
    tag(pg, "document.querySelector('section.sheet')", 'sheet')
    shot(pg, 'm3_sheet', '#sheet', ('#fs3', 'bottom'), marks=['금색 테두리', '일기 값으로 채우기', '1조', '2. 교당내왕시', '3. 계문', '4. 유무념'])
    pg.get_by_role('button', name='단회 발표 예문').first.click(); pg.wait_for_timeout(600)
    tag(pg, "document.getElementById('b-pe').closest('.bar')", 'pebar'); shot(pg, 'm5_say', '#pebar', ('.pet', 'bottom'), marks=['단회 발표 예문', '괄호로 남은 칸', '복사'])
    pg.get_by_role('button', name='제출용 점검표 이미지').first.click(); pg.wait_for_timeout(900)
    pg.evaluate("[...document.querySelectorAll('summary')].find(s=>s.textContent.includes('점검표 미리보기'))?.scrollIntoView({block:'center'})"); vpnow(pg, 'm6_img', ['이미지 내려받기', '점검표 미리보기'])

def year(pg):
    go(pg, 'yearly')
    shot(pg, 'y1_top', 'h2', height=1060, marks=['원기 111년', '법위 말로 보면', '유념 비율', '당연등급', '원문 설명', '진리를 믿고'])
    for t, k, mk in [('부당등급', 'bu', ['일기로 미리 고른 값', '일기 기준']), ('수지대조', 'suji', ['전년도까지 계를', '혜시 전년도까지 계', '혜시 본년분']), ('자기평가', 'self', ['해 보면서', '내년에 날마다', '가장 키우고', '종합 평가'])]:
        go(pg, 'yearly'); pg.get_by_role('button', name=t).first.click(); pg.wait_for_timeout(500)
        pg.evaluate("t=>{[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t).id='ytab'}", t)
        shot(pg, 'y_' + k, '#ytab', height=900, marks=mk)
    tag(pg, "[...document.querySelectorAll('h3')].find(h=>h.textContent.includes('12개월 요약'))", 'y12')
    shot(pg, 'y5_12', '#y12', height=520, marks=['월 점검표 12개월', '상시응용 1조'])
    go(pg, 'yearly'); pg.locator('[data-hvgo="0"]').click(); pg.wait_for_timeout(500)
    pg.get_by_role('button', name='부당등급').first.click(); pg.wait_for_timeout(400)
    pg.locator('button', has_text='법마상전급').first.click(); pg.wait_for_timeout(400)
    pg.locator('[data-yb="28"][data-v="1"]').click(); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('[data-yb=\"28\"]').closest('div').parentElement.id='jin'")
    shot(pg, 'y_diff', '#jin', ('#jin', 'bottom'), marks=['일기 기준', '일기보다'])
    pg.locator('[data-yb="28"][data-v="3"]').click(); pg.wait_for_timeout(300); pg.locator('[data-hvgo="2"]').click(); pg.wait_for_timeout(300)
    hv_all(pg); pg.locator('[data-hvimg]').click(); pg.wait_for_timeout(1500)
    shot(pg, 'y6_hv', '#hvz', ('#hvz', 'bottom'), marks=['수확 증서', '확인 번호', '내년에 심을 씨앗', '증서 이미지 만들기', '거둠'])

def hv_all(pg):  # 세 해를 모두 거둠(확인 창은 승인)
    pg.on('dialog', lambda d: d.accept())
    for y in ['0', '1', '2']:
        go(pg, 'yearly'); pg.locator(f'[data-hvgo="{y}"]').click(); pg.wait_for_timeout(400)
        if pg.locator('#hvz > button[data-hv]').count(): pg.locator('#hvz > button[data-hv]').click(); pg.wait_for_timeout(400)

def three(pg):
    hv_all(pg)
    go(pg, 'three')
    shot(pg, 't1_top', 'h2', height=560, marks=['기초조사서 작성하러', '초록', '해마다 거둔'])
    tag(pg, "[...document.querySelectorAll('#view *')].find(e=>e.children.length===0&&e.textContent.trim()==='양식 1')", 'form1')
    shot(pg, 't1_form', '#form1', height=820, marks=['양식 1', '참고', '추천'])
    tag(pg, "[...document.querySelectorAll('td,th')].find(e=>e.textContent.trim().startsWith('1. 법마상전급'))", 'bm1')
    shot(pg, 't2_bm', '#bm1', height=820, marks=['천만 경계', '10×0.2+20×0.3+40×0.5'])
    shot(pg, 't3_flags', '#t-flags', height=640, marks=['문답할 거리', '일기 기재 일수', '당연등급이 기록과'])
    pg.get_by_role('button', name='기초조사서 이미지로 만들기').first.click(); pg.wait_for_timeout(1200)
    pg.evaluate("[...document.querySelectorAll('button')].find(b=>b.textContent.includes('이미지 내려받기'))?.scrollIntoView({block:'center'})"); vpnow(pg, 't4_img', ['이미지 내려받기'])

if __name__ == '__main__':
    a = sys.argv[1:]
    if 'day' in a: run(dt.datetime(2028, 11, 16, 21), day)
    if 'week' in a: run(dt.datetime(2028, 11, 18, 22), week)
    if 'month' in a: run(dt.datetime(2028, 11, 30, 21), month)
    if 'year' in a: run(dt.datetime(2028, 12, 31, 12), year)
    if 'three' in a: run(dt.datetime(2028, 12, 31, 12), three)
