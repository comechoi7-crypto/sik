# 활용 가이드용 '함께 공부하기' 장면: 서버 대신 흉내 낸 응답(가상 단원·단장)으로 우리 단(r4_dan)과 초대 봉투(r5_join)를 찍는다. 쓰기: python3 shots_dan.py lead join (mkapp.py 먼저)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cap, datetime as dt, json, os
from playwright.sync_api import sync_playwright
OUT='/home/claude/sik/MindLogTour/img'
FIND=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots2.py')).read().split('FIND = """')[1].split('"""')[0]
MOCK=r"""(mode)=>{const D=(a)=>{const o={};a.forEach(([d,n,b])=>o[d]={f:[n,b]});return o};
const mates=[{id:'m1',name:'한결',since:'2028-10-02',scope:1,data:{days:D([['2028-11-20',5,0],['2028-11-21',3,0],['2028-11-22',6,1],['2028-11-23',4,0]])}},
 {id:'m2',name:'도원',since:'2028-10-02',scope:2,data:{days:D([['2028-11-20',2,0],['2028-11-22',4,0],['2028-11-23',2,0]])}},
 {id:'m3',name:'은산',since:'2028-11-06',scope:1,data:{days:D([['2028-11-21',3,1],['2028-11-23',5,1]])}},
 {id:'m4',name:'정월',since:'2028-11-20',scope:1,data:null}];
const LK={name:'정산',scope:1,since:'2028-10-02'};
const ME={lead:{leader:true,link:null,admin:false,manager:null,notes:[]},hoe:{leader:true,link:null,admin:false,manager:null,notes:[]},join:{leader:false,link:null,admin:false,manager:null,notes:[]},
 ask:{leader:false,link:LK,admin:false,manager:null,notes:[]},mgr:{leader:false,link:null,admin:false,manager:false,want:0,notes:[]},adm:{leader:false,link:null,admin:true,manager:true,notes:[]},bell:{leader:false,link:LK,admin:false,manager:null,notes:[]}};
const R={dan_me:ME[mode],
 news_list:mode==='bell'?[{id:5,ico:'say-dan',tag:'say-1',title:'정산 단장님의 한마디',body:'회의에서 끝까지 듣고 말한 날이 늘었네요. 그 마음 그대로 이어 가요.',go:'n:5',at:'2028-11-23T20:10:00',seen:false},
  {id:4,ico:'pen-dan',tag:'ask',title:'정산 단장님이 여쭌 글에 답했습니다',body:'멈추지 못한 것을 알아차린 것도 챙긴 것입니다.',go:'q:2028-11-20',at:'2028-11-22T19:00:00',seen:false},
  {id:3,ico:'moon-dan',tag:'hoe',title:'11월 단회 날이 정해졌습니다',body:'11월 26일(일) · 나누고 싶은 글을 골라 보세요',go:'month',at:'2028-11-20T09:00:00',seen:true},
  {id:2,ico:'gong-dan',tag:'gong',title:'이달 공동유무념',body:'말하기 전에 한 번 멈추기',go:'daily',at:'2028-11-12T21:30:00',seen:true},
  {id:1,ico:'ilwon',tag:'msg',title:'관리자 소식',body:'소식 알림은 설정에서 따로 켭니다.',go:'msg',at:'2028-11-02T10:00:00',seen:true}]:null,
 news_seen:true,news_words:[],
 dan_ask_me:[{id:11,src:'q',day:'2028-11-20',name:'정산',body:'말하기 전에 멈추려 해도 회의가 빨라지면 놓칩니다. 어떻게 챙기면 좋을까요?',reply:'멈추지 못한 것을 알아차린 것도 챙긴 것입니다. 회의 전에 한 번 심고를 올리고 들어가 보세요.',seen:true},{id:12,src:'q',day:'2028-11-22',name:'정산',body:'의두를 붙들다 보면 일이 손에 안 잡힙니다.',reply:null}],
 dan_hoe_me:null,mgr_board:{wait:[{id:'w1'},{id:'w2'}],apps:[{status:'wait'}],links:[{},{},{}]},
 dan_members:[{id:'a',name:'한결',leader:false,manager:false,wait:true},{id:'b',name:'도원',leader:false,manager:false,pw:true},{id:'c',name:'은산',leader:false,manager:false,ask:true},{id:'d',name:'정산',leader:true,manager:false},{id:'e',name:'정월',leader:false,manager:true,app:false}],
 adm_list:{},adm_join:{},adm_me:{},dan_mates:mates,dan_ask_lead:[],dan_peek:'정산',
 dan_hoe_lead:{ym:'2028-11',hoe:{day:'2028-11-26'},shares:[{id:1,ok:1,pick:0,name:'한결',src:'l',body:'회의에서 끝까지 듣고 말했다.',day:'2028-11-21',ym:'2028-11'},{id:2,ok:1,pick:1,name:'은산',src:'j',body:'단회에서 내 차례가 오기 전에 할 말을 고치느라 다른 단원의 발표를 듣지 못했다.',day:'2028-11-23',ym:'2028-11'}],prev:{gong:'말하기 전에 한 번 멈추기',n:23},asks:[]}};
window.mlIn=()=>true;window.mlRpc=async(f,a)=>{if(f in R)return R[f];throw new Error('mock')};
if(mode==='join')localStorage.setItem('ml-dancode','0123456789abcdef0123');return window.mlDanOn()}"""
def go(pg,h): pg.evaluate(f"location.hash='{h}'"); pg.wait_for_timeout(600)
def fin(name,m):
    print(name,m); f=f'{OUT}/meta.json'; M=json.load(open(f)); M[name]=m; json.dump(M,open(f,'w'),ensure_ascii=False,indent=0)
    from PIL import Image; Image.open(f'{OUT}/{name}.png').convert('RGB').save(f'{OUT}/{name}.webp','WEBP',quality=82,method=4); os.remove(f'{OUT}/{name}.png')
def cap_dlg(pg,name,marks):
    pg.wait_for_timeout(900); d=pg.locator('dialog[open]')
    d.evaluate("d=>{d.style.height='max-content';d.style.maxHeight='none'}"); h=d.evaluate('d=>d.scrollHeight')
    pg.set_viewport_size({'width':1280,'height':max(860,int(h)+40)}); pg.wait_for_timeout(400); r=d.bounding_box()
    pg.screenshot(path=f'{OUT}/{name}.png', clip=r); m=pg.evaluate(FIND,[marks,r['x'],r['y'],r['width'],r['height'],True]); print(name, r, m)
    f=f'{OUT}/meta.json'; M=json.load(open(f)); M[name]=m; json.dump(M,open(f,'w'),ensure_ascii=False,indent=0)
    from PIL import Image; Image.open(f'{OUT}/{name}.png').convert('RGB').save(f'{OUT}/{name}.webp','WEBP',quality=82,method=4); os.remove(f'{OUT}/{name}.png')
with sync_playwright() as p:
    for mode in sys.argv[1:]:
        c,pg=cap.page(p, dt.datetime(2028,11,23,21)); pg.set_viewport_size({'width':1280,'height':860})
        cap.open_(pg); pg.evaluate(cap.FILL, cap.F); cap.open_(pg)
        pg.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
        pg.evaluate(MOCK, mode); pg.wait_for_timeout(1200)
        if mode=='lead':
            pg.locator('#b-dan').click(); pg.wait_for_timeout(1200)
            cap_dlg(pg,'r4_dan',['우리 단','11월 단회','이번 주 함께 보기','한결','단원 초대','초대 링크 보내기'])
        elif mode=='hoe':
            pg.locator('#b-dan').click(); pg.wait_for_timeout(1200); pg.locator('[data-dn="hoe"][data-v="0"]').click(); pg.wait_for_timeout(900)
            cap_dlg(pg,'r6_hoe',['단회 준비','준비','이번 단회에서 지도할 것','공동유무념','단원이 나누고','단회 순서 보기'])
        elif mode=='ask':
            go(pg,'weekly'); pg.wait_for_timeout(800)
            HIDE=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots2.py')).read().split('HIDE = """')[1].split('"""')[0]
            pg.evaluate("(()=>{const e=document.querySelector('.dask');let p=e;for(let k=0;k<6&&p;k++){if((p.textContent||'').includes('3조'))break;p=p.parentElement}(p||e).id='askz'})()")
            el=pg.locator('#askz'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(500); pg.evaluate(HIDE); el.screenshot(path=f'{OUT}/r7_ask.png'); r=el.bounding_box()
            m=pg.evaluate(FIND,[['해오','답 받음','정산 단장','답을 기다리는 중','님께 여쭙기'],r['x'],r['y'],r['width'],r['height'],True]); fin('r7_ask',m)
        elif mode in('mgr','adm'):
            pg.locator('#setm summary').click(); pg.wait_for_timeout(300); pg.locator('#b-me').click(); pg.wait_for_timeout(900)
            if mode=='mgr':
                pg.locator('[data-dn="wantv"]').first.click(); cap_dlg(pg,'r8_mgr',['일기 매니저','공부 나누기','계문까지 나누기','관리자가 매니저를'])
            else:
                el=pg.locator('#dan-adm'); el.scroll_into_view_if_needed(); pg.wait_for_timeout(400); el.screenshot(path=f'{OUT}/r9_adm.png'); r=el.bounding_box()
                m=pg.evaluate(FIND,[['관리자','후보 · 매칭','가입자'],r['x'],r['y'],r['width'],r['height'],False if False else True]); fin('r9_adm',m)
        elif mode=='bell':
            pg.locator('#nwb').click(); pg.wait_for_timeout(1200)
            HIDE=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots2.py')).read().split('HIDE = """')[1].split('"""')[0]; pg.evaluate(HIDE)
            r=pg.locator('#nw-panel').bounding_box(); r={'x':130,'y':0,'width':1020,'height':r['y']+r['height']+16}
            pg.set_viewport_size({'width':1280,'height':int(r['height'])+10}); pg.wait_for_timeout(400)
            pg.screenshot(path=f'{OUT}/r10_bell.png', clip=r)
            m=pg.evaluate(FIND,[['소식','전체','받은 말씀','오늘','이번 주','지난 소식','소식은 석 달'],r['x'],r['y'],r['width'],r['height'],True]); fin('r10_bell',m)
        else:
            cap_dlg(pg,'r5_join',['정산 단장님이','공부 나누기','계문까지 나누기','범위를 고르면'])
        c.close()
