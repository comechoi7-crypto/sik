# 활용 가이드용 '함께 공부하기' 장면: 서버 대신 흉내 낸 응답(가상 단원·단장)으로 우리 단(r4_dan)과 초대 봉투(r5_join)를 찍는다. 쓰기: python3 shots_dan.py lead join (mkapp.py 먼저)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cap, datetime as dt, json, os
from playwright.sync_api import sync_playwright
OUT='/home/claude/sik/MindLogTour/img'
FIND=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots2.py')).read().split('FIND = """')[1].split('"""')[0]
FIND_D=FIND.replace('createTreeWalker(document.body','createTreeWalker(document.querySelector("dialog[open]")')  # 창을 찍을 때는 뒤 화면의 글자를 잡지 않게
MOCK=r"""(mode)=>{const D=(a)=>{const o={};a.forEach(([d,n,b])=>o[d]={f:[n,b]});return o};
const MM=(...g)=>({'2028-11':{n:23,done:true,g}});const mates=[{id:'m1',name:'한결',since:'2028-10-02',scope:1,data:{days:D([['2028-11-20',5,0],['2028-11-21',3,0],['2028-11-22',6,1],['2028-11-23',4,0]]),months:MM(0,0,1,1,3,0,1)}},
 {id:'m2',name:'도원',since:'2028-10-02',scope:2,data:{days:D([['2028-11-20',2,0],['2028-11-22',4,0],['2028-11-23',2,0]]),months:MM(1,1,2,3,4,1,2)}},
 {id:'m3',name:'은산',since:'2028-11-06',scope:1,data:{days:D([['2028-11-21',3,1],['2028-11-23',5,1]]),months:MM(0,2,1,2,1,0,0)}},
 {id:'m4',name:'정월',since:'2028-11-20',scope:1,data:null}];
mates.forEach(m=>m.notes=[]);mates[0].at='2028-11-23T20:40:00';const HG=mates[0].data.days;for(const[d,t,u,n]of [['2028-11-20','할 일을 미루고 싶은 마음을 알아차렸다.',5,1],['2028-11-21','회의에서 끝까지 듣고 말했다.',4,0],['2028-11-22','작은 부탁을 기쁘게 들어 주었다.',6,1],['2028-11-23','바쁜 날일수록 심고를 챙기니 하루가 덜 흔들렸다.',4,2]])Object.assign(HG[d],{l:[t],la:['x'],u,n});
const LK={name:'정산',scope:1,since:'2028-10-02'};
const ME={lead:{leader:true,link:{name:'도산',id:'L',kind:'dan',scope:1,since:'2028-10-02'},admin:false,manager:null,notes:[]},mem:{leader:false,link:LK,admin:false,manager:null,notes:[]},word:{leader:true,link:null,admin:false,manager:null,notes:[]},set:{leader:true,link:null,admin:false,manager:null,notes:[]},hoe1:{leader:true,link:null,admin:false,manager:null,notes:[]},hoe2:{leader:true,link:null,admin:false,manager:null,notes:[]},hoe:{leader:true,link:null,admin:false,manager:null,notes:[]},join:{leader:false,link:null,admin:false,manager:null,notes:[]},
 ask:{leader:false,link:LK,admin:false,manager:null,notes:[]},mgr:{leader:false,link:null,admin:false,manager:false,want:0,notes:[]},adm:{leader:false,link:null,admin:true,manager:true,notes:[]},bell:{leader:false,link:LK,admin:false,manager:null,notes:[]}};
const me1=ME[mode].leader,HO=mode==='hoe2'?{day:'2028-11-26',talk:'한 호흡 쉬자는 이야기를 나눔',next_gong:'먼저 묻고 나중에 말하기',line:'듣는 것이 가장 큰 말이다.',rep:'1. 절부합절\n2. 개회\n3. 입정\n4. 설명기도\n5. 법문합독(종법사 법문) 및 교화단보 숙지\n6. 상위단 전달사항 공유\n - 12월 총단회 일정 안내\n7. 문답·감정·해오\n 1) 일기점검: 공동유무념 23번, 일기 발표 은산(듣지 못한 단회)\n 2) 회화(공부): 말이 앞설 때 어떻게 챙길까\n - 말이 나가기 전에 한 호흡을 두면 줄일 말이 많음\n - 상담 때 조언보다 물음을 먼저 하기로 함\n8. 법의문답 및 의견제출안 협의\n9. 기타\n - 한결 근황: 교당 어린이 법회를 새로 맡았습니다.\n - 다음 달 공동유무념: 먼저 묻고 나중에 말하기\n10. 절부분급\n11. 폐회'}:null;
const R={dan_me:ME[mode],
 news_list:mode==='bell'?[{id:5,ico:'say-dan',tag:'say-1',title:'정산 단장님의 한마디',body:'회의에서 끝까지 듣고 말한 날이 늘었네요. 그 마음 그대로 이어 가요.',go:'n:5',at:'2028-11-23T20:10:00',seen:false},
  {id:4,ico:'pen-dan',tag:'ask',title:'정산 단장님이 여쭌 글에 답했습니다',body:'멈추지 못한 것을 알아차린 것도 챙긴 것입니다.',go:'q:2028-11-20',at:'2028-11-22T19:00:00',seen:false},
  {id:3,ico:'moon-dan',tag:'hoe',title:'11월 단회 날이 정해졌습니다',body:'11월 26일(일) · 나누고 싶은 글을 골라 보세요',go:'month',at:'2028-11-20T09:00:00',seen:true},
  {id:2,ico:'gong-dan',tag:'gong',title:'이달 공동유무념',body:'말하기 전에 한 번 멈추기',go:'daily',at:'2028-11-12T21:30:00',seen:true},
  {id:1,ico:'ilwon',tag:'msg',title:'관리자 소식',body:'소식 알림은 설정에서 따로 켭니다.',go:'msg',at:'2028-11-02T10:00:00',seen:true}]:null,
 news_seen:true,news_words:[],
 dan_ask_me:[{id:11,src:'q',day:'2028-11-20',name:'정산',body:'말하기 전에 멈추려 해도 회의가 빨라지면 놓칩니다. 어떻게 챙기면 좋을까요?',reply:'멈추지 못한 것을 알아차린 것도 챙긴 것입니다. 회의 전에 한 번 심고를 올리고 들어가 보세요.',seen:true},{id:12,src:'q',day:'2028-11-22',name:'정산',body:'의두를 붙들다 보면 일이 손에 안 잡힙니다.',reply:null}],
 dan_hoe_me:mode==='lead'?{cur:null,top:{ym:'2028-11',kind:'교화',theme:'새로 온 분과 어떻게 함께할까',day:'2028-11-29',due:'2028-11-28',care:true,place:'교당',mine:null},days:{'2028-11':'2028-11-29'},shares:[]}:mode==='mem'?{cur:{ym:'2028-10',line:'멈추는 것만큼, 다시 묻는 것도 챙김이다.',gong:'말하기 전에 한 번 멈추기',sent:'2028-10-29',next:'2028-11-26',tree:10},top:{ym:'2028-11',kind:'공부',theme:'말이 앞설 때 어떻게 챙길까',day:'2028-11-26',due:'2028-11-25',care:true,place:'교당',mine:null},days:{'2028-11':'2028-11-26'},shares:[]}:null,
 dan_info_me:{mine:me1?{name:'건항 1단 3각단',kind:'각단',mid:'m2',past:[{id:1,name:'건항 2단 1각단',kind:'각단',from:'2025-12-01',to:'2028-09-30',n:7}]}:null,up:me1?(mode==='lead'?{name:'건항 1단',kind:'항단'}:null):{name:'건항 1단 3각단',kind:'각단'}},
 dan_gong_lead:me1?{ym:'2028-10',line:'',gong:'말하기 전에 한 번 멈추기',sent:'2028-10-29',next:'2028-11-26',tree:10}:null,mgr_board:{wait:[{id:'w1'},{id:'w2'}],apps:[{status:'wait'}],links:[{},{},{}]},
 dan_members:[{id:'a',name:'한결',leader:false,manager:false,wait:true},{id:'b',name:'도원',leader:false,manager:false,pw:true},{id:'c',name:'은산',leader:false,manager:false,ask:true},{id:'d',name:'정산',leader:true,manager:false},{id:'e',name:'정월',leader:false,manager:true,app:false}],
 adm_list:{},adm_join:{},adm_me:{},dan_mates:mates,dan_ask_lead:[],dan_peek:'정산',
 dan_hoe_lead:{v:31,ym:'2028-11',hoe:{day:'2028-11-26',place:'소법당',theme:'말이 앞설 때 어떻게 챙길까',say:'말이 나가기 전에 한 호흡을 두는 공부를 함께 살펴봅시다.',top_at:'2028-11-20T10:00:00',away:'',next_gong:'',line:'',ask:'',
   x:{kind:'공부',t0:'10:00',t1:'13:00',due:'2028-11-25',notice:'12월 총단회 일정 안내'},...(HO||{})},
  shares:[{id:2,ok:1,pick:1,member:'m3',name:'은산',src:'j',title:'듣지 못한 단회',note:'말할 것을 내려놓고 듣는 힘은 어떻게 길러지나요?',gam:HO?'할 말을 고치고 있던 그 마음을 알아차린 것이 귀합니다.\n듣는 동안 마음이 어디에 가 있었는지 한 번 더 살펴보세요.\n다음 단회에는 첫 발표 하나만 끝까지 들어 봅시다.':'',body:'단회에서 내 차례가 오기 전에 할 말을 고치느라 다른 단원의 발표를 듣지 못했다. 잘 보이고 싶은 마음이 듣는 자리를 빼앗았다.',day:'2028-11-23',ym:'2028-11'},{id:1,ok:1,pick:0,member:'m1',name:'한결',src:'l',body:'회의에서 끝까지 듣고 말했다.',note:'',gam:'',day:'2028-11-21',ym:'2028-11'}],
  talks:[{member:'m1',name:'한결',body:'회의가 빨라질 때 말이 먼저 나간다. 한 호흡을 두면 절반은 하지 않아도 될 말이었다.',news:'교당 어린이 법회를 새로 맡았습니다.',care:'새해 기도를 준비하며 늘 하던 분들만 애쓰는 것이 마음에 걸립니다.',stuck:'부담 없이 함께하자고 권하는 길을 찾고 있습니다.'},{member:'m2',name:'도원',body:'상담하다 보면 조언이 앞선다. 먼저 묻는 연습을 하고 있다.',news:'',care:'',stuck:'마음을 다 듣기 전에 답을 드리려는 습관을 살피는 중입니다.'}],
  places:{m1:'교당',m2:'기관 상담',m3:'학교'},now:{ym:'2028-10',gong:'말하기 전에 한 번 멈추기',n:23},list:[{ym:'2028-11',day:'2028-11-26',done:false},{ym:'2028-10',day:'2028-10-29',done:true}],prev:{ym:'2028-10',gong:'말하기 전에 한 번 멈추기',n:23},asks:[]}};
window.mlIn=()=>true;if(mode==='mem')window.mlGong=()=>6;window.mlRpc=async(f,a)=>{if(f in R)return R[f];throw new Error('mock')};
if(mode==='join')localStorage.setItem('ml-dancode','0123456789abcdef0123');return window.mlDanOn()}"""
HM={'hoe':['준비','우리 단 공부 살펴보기','이번 단회 회화 주제','회화 미리 연마','단장의 지도 말씀','단회 날','공부·교화 살핌 순서','말하기 전에','단원이 나누고','전할 감정','지도인께 여쭙기로'],
 'hoe1':['11월 단회','절부합절','못 오신 분','단장의 지도 말씀','상위단 전달사항','공부·교화 살핌','회화에서 함께'],
 'hoe1b':['일기점검','은산님이 여쭙고','누구와 이어','단원들이 미리','남기고 싶은','법의문답','다음 달 공동유무념','절부분급','상황보고 만들기'],
 'hoe2':['단회 상황보고','활동일자','보고사항','다시 만들기','감정 보내기','단회에서 정한','단회에서 풀리지','오늘 회화 한 줄','단원들에게 보내기','단회 마치기'],
 'set':['단 이름과','각단','종류','중앙','새로 편성될 때','건항 2단'],
 'mem':['공부·교화 살핌','맡은 자리','내 생각과 경험','근황 한 줄','단장님께 전하기']}
def go(pg,h): pg.evaluate(f"location.hash='{h}'"); pg.wait_for_timeout(600)
def fin(name,m):
    print(name,m); f=f'{OUT}/meta.json'; M=json.load(open(f)); M[name]=m; json.dump(M,open(f,'w'),ensure_ascii=False,indent=0)
    from PIL import Image; Image.open(f'{OUT}/{name}.png').convert('RGB').save(f'{OUT}/{name}.webp','WEBP',quality=82,method=4); os.remove(f'{OUT}/{name}.png')
def cap_dlg(pg,name,marks,col=False,cut=None):
    pg.wait_for_timeout(900); d=pg.locator('dialog[open]')
    d.evaluate("d=>{d.style.height='max-content';d.style.maxHeight='none'}"); h=d.evaluate('d=>d.scrollHeight')
    pg.set_viewport_size({'width':1280,'height':max(860,int(h)+40)}); pg.wait_for_timeout(400); r=d.bounding_box()
    if col: r={**r,'x':236,'width':808}
    if name=='r16_word': r={'x':528,'y':246,'width':696,'height':662}
    if cut:
        y=pg.evaluate("t=>[...document.querySelectorAll('#dn .dnhn h3')].find(h=>h.textContent.includes(t)).closest('.dnhw,.dnhp').getBoundingClientRect().top",cut[0]); r={**r,'y':y,'height':r['height']-y} if cut[1] else {**r,'height':y}
    pg.screenshot(path=f'{OUT}/{name}.png', clip=r); m=pg.evaluate(FIND_D,[marks,r['x'],r['y'],r['width'],r['height'],True]); print(name, r, m)
    f=f'{OUT}/meta.json'; M=json.load(open(f)); M[name]=m; json.dump(M,open(f,'w'),ensure_ascii=False,indent=0)
    from PIL import Image; Image.open(f'{OUT}/{name}.png').convert('RGB').save(f'{OUT}/{name}.webp','WEBP',quality=82,method=4); os.remove(f'{OUT}/{name}.png')
with sync_playwright() as p:
    for mode in sys.argv[1:]:
        c,pg=cap.page(p, dt.datetime(2028,11,23,21)); pg.set_viewport_size({'width':1280,'height':860})
        pg.context.route('**/JDH/assets/*.mp4',lambda r:r.fulfill(path='/home/claude/wrk/JDH/assets/'+r.request.url.split('/')[-1],content_type='video/mp4')); cap.open_(pg); pg.evaluate(cap.FILL, cap.F); cap.open_(pg)
        pg.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())")
        pg.evaluate(MOCK, mode); pg.wait_for_timeout(1200)
        if mode=='lead':
            pg.locator('#b-dan').click(); pg.wait_for_timeout(1200)
            cap_dlg(pg,'r4_dan',['내 일기','건항 1단 3각단','이번 주 함께 보기','한결','단원 초대','나누고 싶어 한 글','다른 달','내가 단원으로','단 이름과 설정'])
        elif mode in('hoe','hoe1','hoe2'):
            pg.locator('#b-dan').click(); pg.wait_for_timeout(1200); pg.locator('[data-dn="hoe"]').first.click(); pg.wait_for_timeout(900)
            if mode=='hoe':
                pg.locator('[data-dn=hpick][data-k="1"]').first.scroll_into_view_if_needed(); cap_dlg(pg,'r6_hoe',HM['hoe'],True)
            else:
                pg.locator('.dnhs [data-v="%s"]'%mode[3]).click(); pg.wait_for_timeout(5500); 
                if mode=='hoe2': cap_dlg(pg,'r12_hoe2',HM[mode],True)
                else: cap_dlg(pg,'r11_hoe1',HM['hoe1'],True,('문답·감정',0)); cap_dlg(pg,'r11_hoe1b',HM['hoe1b'],True,('문답·감정',1))
        elif mode=='word':
            pg.locator('#b-dan').click(); pg.wait_for_timeout(1200); pg.locator('#dn button',has_text='한결').first.click(); pg.wait_for_timeout(700); pg.locator('[data-dn=word][data-top]').click(); pg.wait_for_timeout(500)
            cap_dlg(pg,'r16_word',['한마디 보내기','고생했어요','직접 쓰기','이번 주','단회에서 나누자고'])
        elif mode=='set':
            pg.locator('#b-dan').click(); pg.wait_for_timeout(1200); pg.locator('[data-dn=dset]').click(); pg.wait_for_timeout(600); cap_dlg(pg,'r13_set',HM['set'],True)
        elif mode=='mem':
            go(pg,'daily'); pg.wait_for_timeout(700)
            HIDE=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'shots2.py')).read().split('HIDE = """')[1].split('"""')[0]
            pg.evaluate(HIDE); b=pg.evaluate("(()=>{const L=[...document.querySelectorAll('.dangp,.dngt')].map(e=>e.getBoundingClientRect());return [Math.min(...L.map(r=>r.left)),Math.min(...L.map(r=>r.top))+scrollY,Math.max(...L.map(r=>r.right)),Math.max(...L.map(r=>r.bottom))+scrollY]})()")
            r={'x':b[0]-24,'y':b[1]-14,'width':b[2]-b[0]+48,'height':b[3]-b[1]+28}; pg.screenshot(path=f'{OUT}/r15_day.png',full_page=True,clip=r)
            fin('r15_day',pg.evaluate(FIND,[['건항','단회에 가져갈 것','우리 단 공동','멈추는 것만큼','님께 여쭙기'],r['x'],r['y'],r['width'],r['height'],False]))
            pg.locator('[data-dn=tk]').first.click(); cap_dlg(pg,'r14_tk',HM['mem'])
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
