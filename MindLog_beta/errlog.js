// 임시(원인을 찾으면 지움): 오류가 나거나 상시일기 탭이 눌려도 안 넘어갈 때만 화면 아래에 내용을 보여 줌. 어디에도 보내지 않고, 일기 내용은 담지 않음
(()=>{const L=[];let box;
const show=m=>{if(!document.body)return addEventListener('DOMContentLoaded',()=>show(m),{once:true});
  L.push(new Date().toLocaleTimeString('sv')+' '+String(m).slice(0,300));if(L.length>6)L.shift();
  if(!box){box=document.createElement('div');box.style.cssText='position:fixed;left:8px;right:8px;bottom:80px;z-index:2147483647;background:#fff;color:#111;border:2px solid #c0392b;border-radius:12px;padding:10px;font:12px/1.5 monospace;max-height:45vh;overflow:auto;white-space:pre-wrap;word-break:break-all'}
  box.textContent='[임시 오류 표시] 이 화면을 사진으로 보내 주세요\n'+L.join('\n');
  const b=document.createElement('button');b.type='button';b.textContent='닫기';b.style.cssText='display:block;margin-top:6px;padding:6px 16px';b.onclick=()=>{box.remove();L.length=0};box.append(b);
  (document.querySelector('dialog[open]')||document.body).append(box)};
const at=s=>String(s||'').replace(/https?:\/\/[^\s)]*\//g,'');
addEventListener('error',e=>e.message&&show('오류: '+e.message+' @'+at(e.filename)+':'+e.lineno+':'+e.colno));
addEventListener('unhandledrejection',e=>{const r=e.reason;show('처리 안 된 오류: '+(r?.message||r?.code||r)+' '+at(r?.stack).split('\n').slice(1,3).join(' '))});
const ce=console.error;console.error=(...a)=>{show('기록된 오류: '+a.map(x=>x?.message||x).join(' '));ce.apply(console,a)};
const tag=e=>e?e.tagName.toLowerCase()+(e.id?'#'+e.id:'')+(typeof e.className==='string'&&e.className?'.'+e.className.trim().split(/\s+/).join('.'):''):'없음';
// 탭 자리에 손이 닿았는데 0.9초 뒤에도 그 탭이 안 열려 있으면 알림
let p;addEventListener('pointerdown',e=>{const t=[...document.querySelectorAll('[data-stab]')].find(b=>{const r=b.getBoundingClientRect();return r.width&&e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom});
  if(!t)return;const q=p={y:scrollY,id:t.dataset.stab,name:t.textContent.trim(),hit:e.target,in:t.contains(e.target),got:[]};
  setTimeout(()=>{if(Math.abs(scrollY-q.y)>24)return;// 화면을 민 것은 누른 것이 아니므로 알리지 않음
    if(document.querySelector('[data-stab="'+q.id+'"][aria-selected=true]'))return;
    show('탭 안 열림: '+q.name+' / 닿은 것: '+tag(q.hit)+(q.in?'':' (탭을 가림)')+' / 받은 신호: '+(q.got.join(',')||'없음')+' / 화면: '+location.hash+' '+innerWidth+'x'+innerHeight)},900)},true);
['pointerup','pointercancel','click'].forEach(n=>addEventListener(n,()=>p&&p.got.push(n),true));
})();
