// 오류가 나면 '방금 문제가 생겼어요'를 띄움. 본인이 누를 때만 보내고, 일기 내용은 담지 않음(보내는 창은 feedback.js)
(()=>{const K='ml-errs';let L=[],box,quiet=false,old='';
try{old=localStorage.getItem(K)||''}catch(e){}   // 지난번에 보내지도 닫지도 못한 오류
const keep=v=>{try{v?localStorage.setItem(K,v):localStorage.removeItem(K)}catch(e){}};
window.mlErrs=()=>L.join('\n');
window.mlErrDone=()=>{L=[];keep('');box?.remove()};   // 보낸 뒤
const shut=()=>{quiet=true;window.mlErrDone()};   // 닫으면 이번에는 다시 띄우지 않음
const bar=(title,text)=>{if(quiet)return;if(box?.isConnected)return;
  box=document.createElement('div');box.setAttribute('role','alert');box.style.cssText='position:fixed;left:8px;right:8px;bottom:80px;max-width:520px;margin:0 auto;z-index:2147483647;background:#fff;color:#111;border:2px solid #2E6B57;border-radius:14px;padding:14px;font-size:14px;line-height:1.6;box-shadow:0 6px 24px rgba(0,0,0,.25)';
  const can=window.mlIn?.();
  box.innerHTML='<b></b><div></div><div style="display:flex;gap:6px;justify-content:flex-end;flex-wrap:wrap;margin-top:8px"></div>';
  box.children[0].textContent=title;box.children[1].textContent=can?'오류 내용은 자동으로 담깁니다. 적지 않아도 보낼 수 있어요.':'화면을 캡처해 문의처로 알려 주세요. '+text;
  const btn=(t,f,on)=>{const b=document.createElement('button');b.type='button';b.textContent=t;b.style.cssText='min-height:40px;padding:6px 14px;border-radius:999px;border:1px solid #2E6B57;font:inherit;cursor:pointer;background:'+(on?'#2E6B57;color:#fff':'#fff;color:#111');b.onclick=f;box.children[2].append(b)};
  btn('닫기',shut);
  if(can){btn('한마디 덧붙이기',()=>{box.remove();window.mlFbOpen?.(text)});
    btn('바로 보내기',async e=>{e.target.disabled=true;try{await window.mlFbSend('불편해요','',text,[]);window.mlErrDone()}catch(x){e.target.disabled=false;box.children[1].textContent='보내지 못했습니다. 인터넷을 확인하고 다시 눌러 주세요.'}},true)}
  (document.querySelector('dialog[open]')||document.body).append(box)};
const show=m=>{if(!document.body)return addEventListener('DOMContentLoaded',()=>show(m),{once:true});
  L.push(new Date().toLocaleTimeString('sv')+' '+String(m).slice(0,300));if(L.length>6)L.shift();
  if(!quiet){keep(L.join('\n'));bar('방금 문제가 생겼어요',L.join('\n'))}};
if(old)addEventListener('load',()=>(window.mlReady||Promise.resolve()).then(()=>{if(!L.length&&window.mlIn?.())bar('지난번에 문제가 있었어요',old)}));
const at=s=>String(s||'').replace(/https?:\/\/[^\s)]*\//g,'');
addEventListener('error',e=>e.message&&show('오류: '+e.message+' @'+at(e.filename)+':'+e.lineno+':'+e.colno));
addEventListener('unhandledrejection',e=>{const r=e.reason;show('처리 안 된 오류: '+(r?.message||r?.code||r)+' '+at(r?.stack).split('\n').slice(1,3).join(' '))});
const ce=console.error;console.error=(...a)=>{show('기록된 오류: '+a.map(x=>x?.message||x).join(' '));ce.apply(console,a)};
const tag=e=>e?e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).join('.'):''):'없음';
// 탭 자리에 손이 닿았는데 0.9초 뒤에도 그 탭이 안 열려 있으면 알림
let p;addEventListener('pointerdown',e=>{const t=[...document.querySelectorAll('[data-stab]')].find(b=>{const r=b.getBoundingClientRect();return r.width&&e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom});
  if(!t)return;const q=p={y:scrollY,id:t.dataset.stab,name:t.textContent.trim(),hit:e.target,in:t.contains(e.target),got:[]};
  setTimeout(()=>{if(Math.abs(scrollY-q.y)>24)return;// 화면을 민 것은 누른 것이 아니므로 알리지 않음
    if(q.got.includes('pointercancel'))return;// 태블릿이 밀기 등으로 보고 누르기를 취소한 것은 오류가 아님
    if(document.querySelector('[data-stab="'+q.id+'"][aria-selected=true]'))return;
    show('탭 안 열림: '+q.name+' / 닿은 것: '+tag(q.hit)+(q.in?'':' (탭을 가림)')+' / 받은 신호: '+(q.got.join(',')||'없음')+' / 화면: '+location.hash+' '+innerWidth+'x'+innerHeight)},900)},true);
['pointerup','pointercancel','click'].forEach(n=>addEventListener(n,()=>p&&p.got.push(n),true));
})();
