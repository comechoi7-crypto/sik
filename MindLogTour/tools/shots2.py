# 활용 가이드용 장면을 웹 화면 폭(1280)으로 실제 앱에서 찍는다(서버 차단, 로그인된 상태처럼).
# 찍은 자리마다 글자 위치를 재어 img/meta.json에 남기고(번호 자리), png는 webp로 줄인다.
import datetime as dt, sys, os, json
from playwright.sync_api import sync_playwright
import cap

OUT = '/home/claude/sik/MindLogTour/img'; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 860
META = {}
HIDE = """()=>{for(const e of document.querySelectorAll('body *')){const p=getComputedStyle(e).position;if(p==='sticky'&&!e.classList.contains('wkbtn')&&!e.closest('#tray')){e.dataset.stk=1;e.style.setProperty('position','relative','important');e.style.setProperty('inset','auto','important')}else if(p==='fixed'||e.classList.contains('wkbtn')){e.dataset.hid=e.style.visibility;e.style.visibility='hidden'}}}"""
SHOW = """()=>{for(const e of document.querySelectorAll('[data-hid]')){e.style.visibility=e.dataset.hid;delete e.dataset.hid}for(const e of document.querySelectorAll('[data-stk]')){e.style.removeProperty('position');e.style.removeProperty('inset');delete e.dataset.stk}}"""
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

EV = """()=>{const P=window.__ML.PROFILE;P.cat=[{id:'a',n:'교화단',c:'#2563B0'},{id:'b',n:'교당',c:'#1F7A5A'},{id:'c',n:'개인',c:'#D9731A'}];
 const e=(id,t,d,a,b,c,m)=>({id,t,d1:'2028-11-'+d,d2:'2028-11-'+d,a,b,c,m:m||''});
 P.ev=[e('1','단회 자료 읽기','16',0,0,'a','나눌 것 한 가지 적어 두기'),e('2','교당 청소','16',28,30,'b'),e('3','부모님께 전화','16',40,41,'c'),e('4','단회','23',38,42,'a'),e('5','법회 준비 모임','11',20,22,'b'),e('6','건강 검진','28',18,20,'c')];
 P.sun=[['2028-11-06','2028-11-10']];const M=window.__ML;P.ev=P.ev.filter(x=>{if(!(x.b>x.a))return true;const i=M.idx[x.d1],l=M.PL[i]=(M.PL[i]||[]).filter(y=>Math.min(y.b,x.b)<=Math.max(y.a,x.a));l.push({a:x.a,b:x.b,p:x.t,c:x.c,m:x.m,s:x.d1==='2028-11-16'?1:0,ok:x.d1==='2028-11-16'?1:0});l.sort((p,q)=>p.a-q.a)}); // 시간 있는 하루 일정은 앱처럼 일과표에
 P.ev.push(e('7','입선 준비물 챙기기','17',0,0,'b'));M.PL[M.idx['2028-11-16']].push({a:32,b:34,t:'이웃 단원과 차담',x:true,c:'c',m:'',s:1});M.saveP();M.saveD()}"""

def day(pg):
    pg.evaluate(EV)
    go(pg, 'daily'); vp(pg, 'd1_today', ['11월 16일', '설정', '오늘 한 줄', '씨앗 심기', '이번 주', '매주', '일기법 안내'])
    shot(pg, 'd7_ev', '.tdev', ('.tdev', 'bottom'), marks=['작업 시간 수', '단회 자료', '14:00', '+ 일정 넣기'])
    shot(pg, 'd2_more', 'h3.dsec', height=170, marks=['상시일기', '정기일기'])
    pg.locator('#setm summary').click(); pg.locator('#setm [data-cfg]').click(); pg.wait_for_timeout(500)
    shot(pg, 'd3_cfg', '#cfg', ('#cfg', 'bottom'), marks=['한 번에 고르기', '아침·밤 교법', '1~6조', '급별 계문', '작업 시간 수'])
    pg.get_by_role('button', name='설정 닫기').first.click(); pg.wait_for_timeout(300)
    go(pg, 'sangsi'); pg.evaluate("document.querySelectorAll('details.sgd').forEach(d=>d.open=false)")
    for t in ['sg', 'au', 'ky']:
        pg.locator(f'[data-stab="{t}"]').first.click(); pg.wait_for_timeout(400)
        pg.evaluate("document.querySelectorAll('details.sgd').forEach(d=>d.open=false)")
        if t == 'sg': shot(pg, 's_sg', '.stbar', ('#board', 'bottom'), marks=['심고·기도', '아침 교법 심고', '올림'])
        if t == 'au': shot(pg, 's_au', '.stbar', height=1240, marks=['응용하는 데 온전한', '말하기 전에', '응용하기 전에', '노는 시간이', '석반 후', '모든 일을 처리한'])
        if t == 'au':  # 저녁 질문이 보이게 빈 조목을 하나 잠시 더함
            pg.evaluate("()=>{const M=window.__ML;M.CH.push('남의 말 끝까지 듣기');render()}"); pg.wait_for_timeout(300)
            tag(pg, "document.querySelector('#rv6').closest('.blk')", 'jo6')
            shot(pg, 's_jo6', '#jo6', ('#jo6', 'bottom'), marks=['유무념 조목', '적지 않은 조목', '남의 말 끝까지', '계문 · 심계'])
            pg.evaluate("()=>{window.__ML.CH.pop();render()}"); pg.wait_for_timeout(300)
        if t == 'ky': shot(pg, 's_ky', '.stbar', ('.stw', 'bottom'), marks=['보이는 급', '진심', '심계(말자는', '남의 말 끊고', '매주 화면'])
    pg.get_by_role('button', name='✎ 이 탭 꾸미기').first.click(); pg.wait_for_timeout(600)
    shot(pg, 's_deco', '.bh2', ('#tray', 'bottom'), marks=['꾸미기 마치기', '손잡이를 끌어', '칸 서랍', '다 됐어요'])
    pg.get_by_role('button', name='다 됐어요').first.click(); pg.wait_for_timeout(400)
    go(pg, 'jeonggi')
    tag(pg, "document.querySelector('[data-tadd]').closest('.blk')", 'wtblk')
    shot(pg, 'j4_wt', '#wtblk', ('#wtblk', 'bottom'), marks=['가치 ', '이날 일정', '14:00', '계획에 없던 일', '+ 계획에 없던'])
    shot(pg, 'j0_mode', '#jg', height=330, marks=['심신작용 처리건', '길잡이 따라 적기', '자유롭게 적기', '적는 법 다섯', '감정 기준'])
    tag(pg, "[...document.querySelectorAll('section.blk')].find(e=>e.textContent.includes('오늘의 공부 기록'))", 'jgblk')
    shot(pg, 'j1_jg', '#jgblk', ('#jgblk', 'bottom'), marks=['경계와 처리한 실경', '시비이해를 밝혀 보기', '스스로 점검', '감정 받아 보기'])
    shot(pg, 'j2_share', 'details.shr', ('details.shr', 'bottom'), marks=['이달의 일기에 내기', '법명을 밝히고'])
    go(pg, 'jeonggi'); pg.locator('[data-jgm="f"]').click(); pg.wait_for_timeout(400)
    pg.locator('#jg-fr').fill('오후 회의에서 내 안이 받아들여지지 않자 얼굴이 굳고 말이 짧아졌다. 돌아보니 안이 옳고 그름보다 내 안이 꺾인 것이 서운했던 것이다. 다음 회의에서는 다른 사람 안의 좋은 점부터 하나 찾아 말하기로 했다.')
    pg.wait_for_timeout(300); shot(pg, 'j3_free', '#jg', height=560, marks=['자유롭게 적기', '적는 법 다섯 가지'])
    pg.locator('[data-jgm="g"]').click(); pg.wait_for_timeout(300)
    go(pg, 'cal')
    tag(pg, "document.querySelector('#view .htab').parentElement.querySelectorAll('.card2')[0]", 'calA')
    tag(pg, "document.querySelector('#view .htab').parentElement.querySelectorAll('.card2')[1]", 'calB')
    shot(pg, 'c1_cal', '.htab', ('#calA', 'bottom'), marks=['내 지난 일기', '씨앗 심은 날', '+ 일정', '분류', '연꽃은'])
    shot(pg, 'c2_date', '#calB', ('#calB', 'bottom'), marks=['11월 16일', '단회 날', '입선 기간 넣기', '그날 일기 열기'])
    pg.locator('[data-cx=add]').first.click(); dlg(pg, 'c3_ev')
    pg.locator('[data-cx=sun]').first.click(); dlg(pg, 'c4_sun')

def dlg(pg, name, marks=()):  # 열린 창만 찍는다
    pg.wait_for_timeout(700); d = pg.locator('dialog[open]')
    d.evaluate("d=>{d.style.maxHeight='none';d.style.height='max-content';d.scrollTop=0;for(const e of d.querySelectorAll('*')){if(getComputedStyle(e).overflowY==='auto'&&e.tagName!=='TEXTAREA'){e.style.maxHeight='none'}}}")
    h = d.evaluate('d=>d.scrollHeight'); pg.set_viewport_size({'width': W, 'height': max(H, int(h) + 80)}); pg.wait_for_timeout(300)
    r = d.bounding_box(); pg.screenshot(path=f'{OUT}/{name}.png', clip=r)
    META[name] = pg.evaluate(FIND, [list(marks), r['x'], r['y'], r['width'], r['height'], True]); print(name, round(r['width']), round(r['height']), META[name])
    d.evaluate('d=>d.close()'); pg.set_viewport_size({'width': W, 'height': H}); pg.wait_for_timeout(300)

def band(pg, attr): pg.locator(f'.wkbtn[{attr}]').first.click(); pg.wait_for_timeout(900)

def seonjin(pg):  # 이달의 선진님 일기(seonjin.json은 file://에서 못 읽어 응답을 직접 넣음)
    J = open('/home/claude/sik/MindLog_beta/seonjin.json', encoding='utf-8').read()
    pg.add_init_script("(()=>{const f=window.fetch;window.fetch=(u,o)=>String(u).endsWith('seonjin.json')?Promise.resolve(new Response(" + json.dumps(J) + ")):f(u,o)})()"); cap.open_(pg)
    go(pg, 'share'); pg.wait_for_timeout(1500)
    shot(pg, 'r3_sj', '.sjn', ('.sjn', 'bottom'), marks=['이달의 선진님 일기', '청타원 박길선'])

def week(pg):
    go(pg, 'weekly')
    tag(pg, "[...document.querySelectorAll('h3')].find(h=>h.textContent.includes('주의사항'))", 'wkh1')
    shot(pg, 'w1_week', 'h2', height=1330, marks=['1조', '2조', '3조', '5조', '6조'])
    band(pg, 'data-wkopen'); dlg(pg, 'w2_sum', ['이번 주 법회에서', '유념', '교당내왕', '정기일기', '복사'])

def month(pg):
    go(pg, 'monthly')
    shot(pg, 'm1_top', 'h2', height=530, marks=['설명 접기', '11월', '이달 단회 날', '달력에서 정하기'])
    pg.evaluate("document.querySelectorAll('#view details').forEach(d=>{if(d.querySelector('summary')?.textContent.includes('내 계문 보기'))d.open=true})")
    tag(pg, "[...document.querySelectorAll('#view details')].find(d=>d.querySelector('summary')?.textContent.includes('내 계문 보기'))", 'kbm')
    shot(pg, 'm2_kye', '#kbm', height=520, marks=['이달 많이 적힌 계문', '범계의 원인 · 대치방법'])
    pg.evaluate("[...document.querySelectorAll('section.sheet fieldset')].forEach((f,k)=>f.id='fs'+k)")
    pg.evaluate("(document.querySelector('#fs0 details')||{}).open=true")
    tag(pg, "document.querySelector('section.sheet')", 'sheet')
    pg.evaluate("(()=>{const t=document.createElement('style');t.id='nowk';t.textContent='.wkbtn{visibility:hidden!important}';document.head.append(t)})()")
    shot(pg, 'm3_sheet', '#sheet', ('#fs3', 'bottom'), marks=['일기로 채움', '세는 기준', '일기 값으로 채우기', '일기 26일', '2. 교당내왕시', '3. 계문', '4. 유무념', '유념·무념 번수'])
    pg.evaluate("document.getElementById('nowk').remove()")
    band(pg, 'data-msave'); pg.wait_for_timeout(1500); band(pg, 'data-mdopen')
    pg.locator('#b-pe').click(); pg.wait_for_timeout(600)
    dlg(pg, 'm5_say', ['이달 단회에서 나눌 것', '이미지 내려받기', '단회 발표 예문', '괄호로 남은 칸', '복사'])

def year(pg):
    pg.on('dialog', lambda d: d.accept())
    go(pg, 'yearly')
    shot(pg, 'y1_top', 'h2', height=1080, marks=['원기 113년', '당연등급', '신심', '원문 설명', '진리를 믿고'])
    pg.evaluate("document.querySelectorAll('#view details').forEach(d=>{const t=d.querySelector('summary')?.textContent||'';if(t.includes('열매 · 유념')||t.includes('올해 계문 흐름'))d.open=true})")
    tag(pg, "[...document.querySelectorAll('#view summary')].find(e=>e.textContent.includes('열매 · 유념'))", 'ylook')
    tag(pg, "[...document.querySelectorAll('#view summary')].find(e=>e.textContent.includes('12개월 요약'))", 'y12s')
    shot(pg, 'y_look', '#ylook', height=1100, marks=['열매 · 유념', '법위 말로 보면', '달마다 유념 비율', '올해 계문 흐름'])
    pg.evaluate("document.getElementById('y12s').parentElement.open=true")
    for t, k, mk in [('부당등급', 'bu', ['일기로 미리 고른 값', '일기 기준']), ('수지대조', 'suji', ['전년도까지 계를', '혜시 전년도까지 계', '혜시 본년분']), ('자기평가', 'self', ['해 보면서', '내년에 날마다', '가장 키우고', '종합 평가'])]:
        go(pg, 'yearly'); pg.get_by_role('button', name=t).first.click(); pg.wait_for_timeout(500)
        pg.evaluate("t=>{[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t).id='ytab'}", t)
        shot(pg, 'y_' + k, '#ytab', height=900, marks=mk)
    go(pg, 'yearly'); tag(pg, "[...document.querySelectorAll('#view summary')].find(e=>e.textContent.includes('12개월 요약'))", 'y12s')
    pg.evaluate("document.getElementById('y12s').parentElement.open=true"); pg.wait_for_timeout(400)
    shot(pg, 'y5_12', '#y12s', height=560, marks=['월 점검표 12개월', '1조'])
    go(pg, 'yearly'); pg.get_by_role('button', name='부당등급').first.click(); pg.wait_for_timeout(400)
    pg.locator('button', has_text='법마상전급').first.click(); pg.wait_for_timeout(400)
    pg.locator('[data-yb="28"][data-v="1"]').click(); pg.wait_for_timeout(500)
    pg.evaluate("document.querySelector('[data-yb=\"28\"]').closest('div').parentElement.id='jin'")
    shot(pg, 'y_diff', '#jin', ('#jin', 'bottom'), marks=['일기 기준', '일기보다'])
    pg.locator('[data-yb="28"][data-v="3"]').click(); pg.wait_for_timeout(300)
    harvest(pg); dlg(pg, 'y6_hv', ['증서 이미지 내려받기', '내려받기가 안 되면'])

def harvest(pg):  # 지금 보는 해: 저장 → 수확 증서 만들기
    band(pg, 'data-ysave'); band(pg, 'data-hv'); pg.wait_for_timeout(1500)

def hv_all(pg):  # 세 해를 모두 거둠
    pg.on('dialog', lambda d: d.accept())
    for y in ['0', '1', '2']:
        go(pg, 'yearly'); pg.evaluate(f"document.querySelector('[data-hvgo=\"{y}\"]').click()"); pg.wait_for_timeout(500)
        harvest(pg); pg.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())"); pg.wait_for_timeout(300)

def three(pg):
    hv_all(pg)
    go(pg, 'three'); pg.locator('[data-t3="0"]').click(); pg.wait_for_timeout(500)
    shot(pg, 't1_top', 'h2', height=1000, marks=['곳간·안내', '기초조사서', '문답할 거리', '사정 설정', '원기 114년'])
    pg.locator('[data-t3="1"]').click(); pg.wait_for_timeout(500)
    tag(pg, "[...document.querySelectorAll('#view *')].find(e=>e.children.length===0&&e.textContent.trim()==='양식 1')", 'form1')
    shot(pg, 't1_form', '#form1', height=820, marks=['양식 1', '참고', '18점'])
    tag(pg, "[...document.querySelectorAll('td,th')].find(e=>e.textContent.trim().startsWith('1. 법마상전급'))", 'bm1')
    shot(pg, 't2_bm', '#bm1', height=820, marks=['천만 경계', '10×0.2+20×0.3+40×0.5'])
    pg.locator('[data-t3="2"]').click(); pg.wait_for_timeout(500)
    shot(pg, 't3_flags', '#t-flags', height=640, marks=['문답할 거리', '일기 기재 일수', '당연등급이 기록과'])
    pg.locator('[data-t3="1"]').click(); pg.wait_for_timeout(500)
    band(pg, 'data-gsave'); pg.wait_for_timeout(1200); dlg(pg, 't4_img', ['이미지 내려받기', 'PDF로 저장'])

# 가입 신청 창: 서버 대신 흉내(가입 승인·아이디 가입·확인 메일 끔이 켜진 서버의 모습). 기록은 넣지 않음
STUB = """window.supabase={createClient:()=>{const ok=d=>Promise.resolve({data:d,error:null});const auth={getSession:()=>ok({session:null}),onAuthStateChange:()=>({data:{subscription:{unsubscribe(){}}}}),signOut:()=>ok(null),getUser:()=>ok({user:null}),refreshSession:()=>ok({session:null})};const q={select(){return q},eq(){return q},order(){return q},limit(){return q},maybeSingle:()=>ok(null),single:()=>ok(null),then:r=>r({data:[],error:null})};return {auth,rpc:n=>ok(n==='pw_on'||n==='join_on'?true:null),from:()=>q,channel:()=>({on(){return this},subscribe(){return this}}),removeChannel(){}}}}"""
def join():
    with sync_playwright() as p:
        c, pg = cap.page(p, dt.datetime(2028, 11, 16, 21)); pg.set_viewport_size({'width': W, 'height': H})
        c.route('**/auth/v1/settings', lambda r: r.fulfill(status=200, content_type='application/json', body='{"mailer_autoconfirm":true}'))
        c.route('**/@supabase/**', lambda r: r.fulfill(status=200, content_type='application/javascript', body=STUB))
        pg.goto('file:///home/claude/cap/app.html'); pg.wait_for_timeout(1200)
        for b in pg.get_by_role('button', name='닫기').all():
            if b.is_visible(): b.click(); pg.wait_for_timeout(300); break
        pg.locator('[data-mlin]').first.click(); pg.wait_for_timeout(600)
        pg.locator('[data-mltab=up]').first.click(); pg.wait_for_timeout(500)
        d = pg.locator('dialog[open]'); r = d.bounding_box(); pg.screenshot(path=f'{OUT}/r0_join.png', clip=r)
        META['r0_join'] = pg.evaluate(FIND, [['가입 신청', '영문 소문자', '법명(관리자', '관리자가 승인하면', '가입 신청하기'], r['x'], r['y'], r['width'], r['height'], True]); print('r0_join', META['r0_join'])
    f = f'{OUT}/meta.json'; m = json.load(open(f)); m.update(META); json.dump(m, open(f, 'w'), ensure_ascii=False, indent=0); META.clear()
    from PIL import Image
    Image.open(f'{OUT}/r0_join.png').convert('RGB').save(f'{OUT}/r0_join.webp', 'WEBP', quality=82, method=4); os.remove(f'{OUT}/r0_join.png')

def guide(pg):  # 감정 기준 · 본보기 일기 칸(오른쪽에 열리는 것)을 통째로
    go(pg, 'jeonggi'); pg.locator('[data-gdopen]').first.click(); pg.wait_for_timeout(700)
    pg.evaluate("(()=>{const d=document.querySelector('#gdrw');d.style.cssText='height:max-content;max-height:none;bottom:auto';d.querySelector('.gdb').style.cssText='max-height:none;overflow:visible'})()")
    pg.set_viewport_size({'width': W, 'height': int(pg.evaluate("document.querySelector('#gdrw').scrollHeight")) + 120}); pg.wait_for_timeout(500)
    r = pg.locator('#gdrw').bounding_box(); pg.screenshot(path=f'{OUT}/j5_gd.png', clip=r)
    META['j5_gd'] = pg.evaluate(FIND, [['감정 기준 · 본보기 일기', '오늘 있었던 일과', '오늘 알아진 것', '감정은 이렇게', '본보기 일기 '], r['x'], r['y'], r['width'], r['height'], True]); print(META['j5_gd'])

def phone(pg):  # 휴대폰 폭: 떠 있는 유무념 단추와 창
    global W
    pg.set_viewport_size({'width': 400, 'height': 860}); W = 400; pg.evaluate(EV); go(pg, 'daily'); pg.wait_for_timeout(600)
    vpnow(pg, 'd4_ymfab', ['오늘의 유무념', '유념']); pg.locator('#ymfab').click(); pg.wait_for_timeout(900)
    vpnow(pg, 'd5_ymopen', ['오늘의 유무념', '총 유념', '', '말하기 전에', '닫기', '상시일기에서 관리']); W = 1280

if __name__ == '__main__':
    a = sys.argv[1:]
    if 'day' in a: run(dt.datetime(2028, 11, 16, 21), day)
    if 'guide' in a: run(dt.datetime(2028, 11, 16, 21), guide)
    if 'phone' in a: run(dt.datetime(2028, 11, 16, 21), phone)
    if 'sj' in a: run(dt.datetime(2028, 11, 16, 21), seonjin)
    if 'week' in a: run(dt.datetime(2028, 11, 18, 22), week)
    if 'month' in a: run(dt.datetime(2028, 11, 30, 21), month)
    if 'year' in a: run(dt.datetime(2028, 12, 31, 12), year)
    if 'three' in a: run(dt.datetime(2028, 12, 31, 12), three)
    if 'join' in a: join()
