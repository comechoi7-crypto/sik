# 캡처용 사본(app.html)에 한결 3년치를 넣고, 로그인된 상태처럼 띄워 화면을 찍는다. 서버 접속은 막는다.
import json, sys, datetime as dt
from playwright.sync_api import sync_playwright

F = json.load(open('fill.json'))
FILL = """F=>{const M=window.__ML;
 M.CH.splice(0,2,...F.CH); M.SIM.splice(0,M.SIM.length,...F.SIM);
 for(const x of F.days){const i=x.i; M.yu[i]=x.yu; M.mu[i]=x.mu; M.bum[i].splice(0,M.bum[i].length,...x.bum);
  M.cy[i]=x.cy; M.cm[i]=x.cm; M.sb[i].splice(0,M.sb[i].length,...x.sb); M.ST[i]=x.st;
  if(x.l1)M.L1[i]=x.l1; if(x.jg)M.JG[i]=Object.assign({c0:1,c1:1,c2:1,c3:1,c4:1},x.jg); if(x.pl)M.PL[i]=x.pl;}
 for(let y=0;y<3;y++)for(let m=0;m<12;m++){const[a,b]=M.mr(y,m);let n=0;for(let i=a;i<b;i++)if((M.yu[i]||0)>(M.mu[i]||0))n++;if(!n)continue;const st=M.SHEET(y,m),SG=M.sug(y,m);['j1','j2','j3','j4','j5','j6','pray'].forEach(k=>st.g[k]=M.dGrade(SG[k]));st.v[3]=String(SG.beop);[0,1,2,4].forEach(q=>st.v[q]=String(SG['v'+q]))} // 단원이 달마다 '일기 값으로 채우기'를 누른 것처럼
 M.SELF.slice(0,3).forEach((S,y)=>{S.d=F.selfd[y];S.dq={};M.DQ.forEach(q=>{const v=S.d[q.gi];S.dq[q.id]=q.s==='seowon'?(v>=10?20:v>=8?15:v>=6?10:5):M.qp(q,v)});Object.assign(S.suji,F.suji[y])});
 localStorage.setItem('yeongye-stk',JSON.stringify({on:['ye','jw','gj','ui','sg','mdh','sd','kye','yumu','sim','pre','wt','mn','jg'],lv:2,br:['ye','jw','ui','sg','mdh','sd','yumu','pre','wt','tl','mn','ch','kye','sim','jg'],v2:1,v3:1})); // 내 급: 법마상전급
 Object.assign(M.PROFILE,F.profile,{cy:[{sa:114,f:[111,1],t:[113,12]}]}); // 가상 단원 기간(원기111~113)에 맞춘 사정 주기
  M.saveP(); return M.saveD()}"""

def page(p, when):
    c = p.chromium.launch().new_context(viewport={'width': 400, 'height': 860}, device_scale_factor=2, locale='ko-KR')
    c.route('**/*', lambda r: r.abort() if ('supabase' in r.request.url or 'jsdelivr' in r.request.url) else r.continue_())
    pg = c.new_page(); pg.on('pageerror', lambda e: print('ERR', e))
    pg.clock.install(time=when)
    return c, pg

def open_(pg, hash_=''):
    pg.goto('file:///home/claude/cap/app.html' + hash_); pg.wait_for_timeout(900)
    pg.evaluate("document.documentElement.dataset.ml='in'")  # 로그인된 상태처럼(서버는 막힘)
    pg.evaluate("render&&render()"); pg.wait_for_timeout(400)
    for b in pg.get_by_role('button', name='닫기').all():  # 일기법 안내 창 닫기
        if b.is_visible(): b.click(); pg.wait_for_timeout(300); break
    pg.add_style_tag(content='#mlauth{visibility:hidden}#view::before{display:none}')  # 서버 없이 띄워 생기는 로그인 단추와, 긴 화면을 찍을 때 엉뚱한 자리에 걸리는 고정 워터마크는 감춤

if __name__ == '__main__':
    when = dt.datetime(2028, 12, 20, 20) if sys.argv[1] == 'end' else dt.datetime(2028, 11, 16, 21)
    with sync_playwright() as p:
        c, pg = page(p, when)
        open_(pg); print('saved', pg.evaluate(FILL, F))
        if sys.argv[1] == 'end':
            json.dump(pg.evaluate("({d:localStorage.getItem('yeongye-diary'),p:localStorage.getItem('yeongye-profile')})"), open('ls.json', 'w'), ensure_ascii=False)
        for h in sys.argv[2:]:
            if h.startswith('map'):
                for v in h[3:].split(','):
                    open_(pg, '#' + v); print('==', v)
                    print(pg.evaluate("""[...document.querySelectorAll('#view h2,#view h3,#view summary,#view .hS,#view section,#view details')].map(e=>(e.tagName+'|'+(e.id||e.className||'')+'|'+e.textContent.trim().slice(0,30).replace(/\\s+/g,' ')+'|'+Math.round(e.getBoundingClientRect().top+scrollY))).join('\\n')"""))
                continue
            open_(pg, '#' + h); pg.screenshot(path=f'full_{sys.argv[1]}_{h}.png', full_page=True)
            print(h, pg.evaluate('document.body.scrollHeight'))
