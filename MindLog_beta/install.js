// MindLog 앱 설치 도우미 (입구 페이지·앱 화면 공용)
// 1) 카카오톡 안에서 열리면 휴대폰 브라우저(크롬·Safari)로 넘깁니다. 카톡 브라우저에서는 설치할 수 없기 때문입니다.
// 2) 페이지에 <div id="mlinst"></div>가 있으면 '앱 설치' 칸을 그립니다.
//    data-banner가 붙은 칸(앱 화면)은 휴대폰에서만 보이고, ×로 닫으면 30일 동안 숨깁니다.
//    안드로이드·컴퓨터 크롬: 버튼 한 번에 설치 창 / 아이폰: 공유 → 홈 화면에 추가 그림 안내 / 이미 설치했으면 숨김
(()=>{
const ua=navigator.userAgent,
  ios=/iPhone|iPad|iPod/.test(ua)||(/Macintosh/.test(ua)&&navigator.maxTouchPoints>1),
  kakao=/KAKAOTALK/i.test(ua),
  inapp=kakao||/NAVER\(|Instagram|FBAN|FBAV|Line\/|DaumApps/i.test(ua),
  mobile=ios||/Android/i.test(ua),
  app=()=>matchMedia('(display-mode: standalone)').matches||navigator.standalone===true;
const out=()=>{location.href='kakaotalk://web/openExternal?url='+encodeURIComponent(location.href)};

// 카톡이면 한 번만 자동으로 넘깁니다(되돌아왔을 때 다시 튕기지 않도록)
try{if(kakao&&!sessionStorage.getItem('ml-out')){sessionStorage.setItem('ml-out','1');out()}}catch(_){}

let ev=null,done=false;
addEventListener('beforeinstallprompt',e=>{e.preventDefault();ev=e;paint()});
addEventListener('appinstalled',()=>{ev=null;done=true;paint()});

const IC='<img src="'+new URL('icon.svg',document.currentScript.src)+'" alt="" width="52" height="52">';
const SHARE='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m8 7 4-4 4 4"/><path d="M6 11H5a1 1 0 0 0-1 1v8a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-8a1 1 0 0 0-1-1h-1"/></svg>';
const ADD='<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="4" y="4" width="16" height="16" rx="4"/><path d="M12 8.5v7M8.5 12h7"/></svg>';

function sheet(){
  const d=document.createElement('div');d.className='mli-sh';d.setAttribute('role','dialog');d.setAttribute('aria-modal','true');d.setAttribute('aria-label','앱 설치 방법');
  d.innerHTML=ios
   ?`<div class="mli-c"><b class="mli-t">아이폰에 설치하기</b>
     <ol class="mli-st"><li><span class="mli-no">1</span><span>Safari 아래쪽 <b class="mli-k">${SHARE} 공유</b> 버튼을 누릅니다</span></li>
     <li><span class="mli-no">2</span><span>목록을 올려 <b class="mli-k">${ADD} 홈 화면에 추가</b>를 누릅니다</span></li>
     <li><span class="mli-no">3</span><span>오른쪽 위 <b>추가</b>를 누르면 홈 화면에 MindLog가 생깁니다</span></li></ol>
     <p class="mli-s">공유 버튼이 안 보이면 화면을 살짝 아래로 내려 보세요.</p><button type="button" class="mli-x">확인</button></div>`
   :`<div class="mli-c"><b class="mli-t">홈 화면에 설치하기</b>
     <ol class="mli-st"><li><span class="mli-no">1</span><span>브라우저 오른쪽 위 <b class="mli-k">⋮ 메뉴</b>를 누릅니다</span></li>
     <li><span class="mli-no">2</span><span><b class="mli-k">${ADD} 앱 설치</b> 또는 <b>홈 화면에 추가</b>를 누릅니다</span></li></ol>
     <p class="mli-s">이미 설치했다면 홈 화면의 MindLog 아이콘으로 여세요.</p><button type="button" class="mli-x">확인</button></div>`;
  const close=()=>d.remove();
  d.addEventListener('click',e=>{if(e.target===d||e.target.closest('.mli-x'))close()});
  document.body.append(d);d.querySelector('.mli-x').focus();
}

function paint(){
  const el=document.getElementById('mlinst');if(!el)return;
  const ban=el.hasAttribute('data-banner');let off=0;try{off=+localStorage.getItem('ml-inst-off')||0}catch(_){}
  if(app()||(ban&&(!mobile||Date.now()-off<30*864e5))){el.hidden=true;return}
  let t,s,b;
  if(done){t='설치했습니다';s='이제 홈 화면의 MindLog 아이콘으로 여세요.';b=''}
  else if(inapp){t='휴대폰 브라우저에서 열어 주세요';s=kakao?'카톡 안에서는 앱을 설치할 수 없습니다. 아래 버튼을 누르거나, 오른쪽 아래 ⋯에서 <b>다른 브라우저로 열기</b>를 고르세요.':'이 앱 안의 브라우저에서는 설치할 수 없습니다. 메뉴에서 <b>다른 브라우저로 열기</b>를 고르세요.';b=kakao?'<button type="button" class="mli-b" data-a="out">브라우저로 열기</button>':''}
  else if(ev&&!ios){t='휴대폰에 앱으로 설치';s='누르면 바로 설치 창이 뜹니다.';b='<button type="button" class="mli-b" data-a="go">앱 설치</button>'}
  else if(mobile){t='휴대폰에 앱으로 설치';s='홈 화면에 아이콘을 두고 앱처럼 씁니다.';b='<button type="button" class="mli-b" data-a="how">앱 설치</button>'}
  else{el.hidden=true;return}  // 컴퓨터에서 설치 창을 띄울 수 없는 브라우저는 칸을 숨김
  el.hidden=false;
  el.innerHTML=`<div class="mli${inapp&&!done?' mli-w':''}">${IC}<div class="mli-tx"><b>${t}</b><small>${s}</small></div>${b}${ban?'<button type="button" class="mli-off" data-a="off" aria-label="설치 안내 닫기">×</button>':''}</div>`;
}
document.addEventListener('click',async e=>{
  const a=e.target.closest('#mlinst [data-a]');if(!a)return;
  if(a.dataset.a==='off'){try{localStorage.setItem('ml-inst-off',Date.now())}catch(_){}paint()}
  else if(a.dataset.a==='out')out();
  else if(a.dataset.a==='how')sheet();
  else if(a.dataset.a==='go'&&ev){ev.prompt();const r=await ev.userChoice;ev=null;if(r.outcome==='accepted')done=true;paint()}
});

const css=document.createElement('style');
css.textContent=`#mlinst[hidden]{display:none}
.mli{display:flex;align-items:center;gap:14px;background:var(--bg,#fff);border:1.5px solid var(--line,#E4DFD3);border-radius:18px;padding:14px 16px}
.mli{position:relative}.mli img{flex:none;border-radius:12px}
.mli-off{position:absolute;top:2px;right:4px;border:0;background:none;color:var(--sub,#5E625D);font-size:20px;line-height:1;padding:6px 8px;cursor:pointer}
[data-banner] .mli{padding-right:30px}[data-banner]{margin:14px 0 0}
.mli-tx{flex:1;min-width:0}.mli-tx>b{display:block;font-size:17px}.mli-tx small{display:block;font-size:13px;color:var(--sub,#5E625D);line-height:1.45}
.mli-b{flex:none;border:0;border-radius:999px;background:var(--sun,#2E6B57);color:#fff;font:inherit;font-weight:700;font-size:15px;padding:10px 18px;cursor:pointer}
.mli-sh{position:fixed;inset:0;z-index:80;background:rgba(10,20,16,.5);display:flex;align-items:flex-end;justify-content:center}
.mli-c{width:min(480px,100%);background:var(--bg,#fff);color:var(--ink,#1E2421);border-radius:22px 22px 0 0;padding:22px 22px calc(18px + env(safe-area-inset-bottom))}
.mli-t{display:block;font-size:19px;margin-bottom:12px}
.mli-st{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.mli-st li{display:flex;gap:12px;align-items:flex-start;font-size:15.5px;line-height:1.5}
.mli-no{flex:none;width:26px;height:26px;border-radius:50%;background:var(--sun,#2E6B57);color:#fff;font-weight:800;font-size:14px;display:flex;align-items:center;justify-content:center}
.mli-k{display:inline-flex;align-items:center;gap:4px;padding:1px 8px;border-radius:8px;background:var(--paper,#F6F3EC);white-space:nowrap}
.mli-k svg{color:#1a73e8}
.mli-s{margin:14px 0 0;font-size:13px;color:var(--sub,#5E625D)}
.mli-x{display:block;width:100%;margin-top:16px;border:0;border-radius:14px;background:var(--sun,#2E6B57);color:#fff;font:inherit;font-weight:700;padding:12px;cursor:pointer}
.mli-w{flex-wrap:wrap}.mli-w .mli-tx{flex-basis:calc(100% - 66px)}.mli-w .mli-b{width:100%}
@media(max-width:380px){.mli{flex-wrap:wrap}.mli-b{width:100%}}`;
document.head.append(css);
document.readyState==='loading'?document.addEventListener('DOMContentLoaded',paint):paint();
})();
