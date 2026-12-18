# 사용법: sik 폴더에서 python3 -m http.server 8766 을 켠 뒤 python3 MindLog_beta/tools/sync_test.py (playwright 필요)
# 두 기기(A·B) 동기화 시험: 가짜 Supabase(서버 한 곳)를 두고 MindLog_beta를 두 브라우저 문맥에서 엶
import asyncio,json
from playwright.async_api import async_playwright
SERVER={}
FAKE="""window.supabase={createClient:()=>{const me={id:'u1',email:'h@x',user_metadata:{name:'한결'}};
 const q=t=>({_f:null,select(f){this._f=f;return this},eq(){return this},async maybeSingle(){if(t==='members')return{data:{is_admin:false}};const r=await window.srvGet();if(!r)return{data:null};const o={};for(const k of this._f.split(','))o[k]=r[k];return{data:o}},
   async upsert(o){await window.srvPut(o);return{error:null}}});
 return{auth:{getSession:async()=>({data:{session:{user:me,access_token:'t'}}}),onAuthStateChange(){},signOut:async()=>{}},from:q,rpc:async()=>({data:[]})}}};"""
INIT="(()=>{const d=new Date(),p=n=>String(n).padStart(2,'0');localStorage.setItem('gv-skip',d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate()))})()"
async def dev(b,name,log):
  c=await b.new_context(service_workers='block');await c.add_init_script(INIT)
  await c.expose_function('srvGet',lambda: SERVER.get('row'))
  def put(o): SERVER['row']={'data':o['data'],'updated_at':o['updated_at']};log.append(name+' 올림')
  await c.expose_function('srvPut',put)
  await c.route('**/supabase-js@2',lambda r:r.fulfill(body=FAKE,content_type='application/javascript'))
  pg=await c.new_page();pg.on('pageerror',lambda e:log.append(name+' ERR '+str(e)))
  pg.on('dialog',lambda d:(log.append(name+' 물음: '+d.message.split(chr(10))[0]),asyncio.ensure_future(d.accept())))
  await pg.goto('http://localhost:8766/MindLog_beta/');await pg.wait_for_timeout(1500);return pg
async def note(pg,txt):  # 오늘 한 줄을 적은 것처럼 일기 기록을 바꿈
  await pg.evaluate("t=>{const d=JSON.parse(localStorage.getItem('yeongye-diary')||'{\"v\":1,\"z\":1,\"a\":{},\"o\":{\"L1\":{}}}');d.o=d.o||{};d.o.L1=d.o.L1||{};d.o.L1['999']=t;d.at=Date.now();localStorage.setItem('yeongye-diary',JSON.stringify(d))}",txt)
l1=lambda pg:pg.evaluate("JSON.parse(localStorage.getItem('yeongye-diary')||'{}')?.o?.L1?.['999']||null")
async def main():
  log=[]
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox'])
    A=await dev(b,'A',log);B=await dev(b,'B',log)
    # 1) B가 적음 → A는 안 건드린 채 화면으로 돌아옴 → B 기록을 불러와야 함
    await note(B,'B가 적은 한 줄');await B.wait_for_timeout(6500)  # 자동 저장은 5초 뒤
    await A.wait_for_timeout(8000)  # 같은 화면 복귀 확인은 10초에 한 번
    await A.evaluate("document.dispatchEvent(new Event('visibilitychange'))");await A.wait_for_timeout(2500)
    r1=await l1(A);print('1) A가 돌아오자 불러옴:',r1);assert r1=='B가 적은 한 줄'
    # 2) B가 또 적어 올림, 그사이 A도 옛 상태에서 더 늦게 적음 → 묻지 않고 더 최근(A) 것으로 올리고, 서버(B) 것은 A에 따로 보관
    await note(B,'B가 또 적음');await B.wait_for_timeout(6500)
    await A.wait_for_timeout(10000);await note(A,'A가 적음');await A.wait_for_timeout(6500)
    r2=await l1(A);bk=await A.evaluate("localStorage.getItem('yeongye-bak-server')||''")
    print('2) 충돌 뒤 A:',r2,'| 서버(B) 기록 따로 보관:','B가 또 적음' in bk);assert r2=='A가 적음' and 'B가 또 적음' in bk
    assert json.loads(SERVER['row']['data']['yeongye-diary'])['o']['L1']['999']=='A가 적음'
    print('서버 최종:',json.loads(SERVER['row']['data']['yeongye-diary'])['o']['L1']['999'])
    print('\n'.join(log));assert not any('ERR' in x or '물음' in x for x in log)
    await b.close()
asyncio.run(main())
