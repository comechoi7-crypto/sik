// 우리 단: 단장 지정(관리자) → 초대 링크(단장) → 수락(단원) → 함께 보기 → 한마디. 서버(supabase/8_dan.sql)가 준비되기 전에는 아무것도 보이지 않음
// 단원의 앱이 mlSnap(본문)으로 '나누기로 한 것'만 골라 올리고, 단장은 그것만 봄
(()=>{
const $=s=>document.querySelector(s),esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const LS={get:k=>{try{return localStorage.getItem(k)}catch(e){return null}},set:(k,v)=>{try{v==null?localStorage.removeItem(k):localStorage.setItem(k,v)}catch(e){}}};
let me=null,mates=[],W=0,timer=0,busy=false,last='';
const rpc=(f,a={})=>window.mlRpc(f,a),SC={1:['공부 나누기','오늘 한 줄, 유무념, 정기일기, 씨앗·꽃, 월 점검표'],2:['계문까지 나누기','위의 것 + 계문 범과와 메모, 점검표의 계문 칸']};
const WD='일월화수목금토',iso=d=>`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`,pd=s=>{const[y,m,d]=s.split('-');return new Date(+y,m-1,+d)},md=s=>{const d=pd(s);return `${d.getMonth()+1}월 ${d.getDate()}일(${WD[d.getDay()]})`};
const KO={bad_code:'이 초대 링크는 더 쓸 수 없습니다. 단장님께 새 링크를 받아 주세요.',self:'내가 만든 초대 링크입니다. 단원에게 보내 주세요.',already:'이미 함께 보는 단장님이 있습니다. 설정에서 연결을 끊은 뒤 다시 눌러 주세요.',not_linked:'연결이 끊긴 단원입니다.'};
const bad=e=>KO[e?.message]||'연결하지 못했습니다. 잠시 뒤 다시 해 주세요.';
document.head.insertAdjacentHTML('beforeend',`<style>
.dn{width:min(560px,100vw);height:100dvh;max-width:none;max-height:none;margin:0 auto;padding:0;border:0;background:light-dark(#F6F3EB,#171a18);color:var(--ink)}.dn::backdrop{background:rgba(10,20,16,.5)}
.dnw{padding:16px 16px 40px;font-size:15px;line-height:1.65}.dnw h2{margin:4px 0 12px;font-family:'Gowun Batang',serif;font-size:24px}.dnw h3{margin:22px 0 8px;font-size:15px}.dnw p{margin:0 0 8px}.dns{font-size:13px;color:var(--sub)}
.dnt{display:flex;justify-content:space-between;align-items:center}.dnt button,.dnl{min-height:44px;border:0;background:none;color:var(--accent);font:inherit;font-weight:700;cursor:pointer;padding:0 4px}
.dnc{display:block;width:100%;box-sizing:border-box;text-align:left;background:light-dark(#fff,#1f2421);border:1.5px solid var(--line);border-radius:14px;padding:12px 14px;margin:0 0 10px;font:inherit;color:inherit}button.dnc{cursor:pointer}.dnc[aria-pressed=true]{border-color:light-dark(#3E6B57,#a8d5c4);background:light-dark(#E8F0EA,#20332b)}.dnc b{display:block}.dnc small{color:var(--sub);font-size:13px}
.dnb{min-height:48px;border:1.5px solid light-dark(#3E6B57,#a8d5c4);border-radius:12px;background:none;color:light-dark(#3E6B57,#a8d5c4);font:inherit;font-weight:700;padding:0 16px;cursor:pointer}.dnb.p{background:light-dark(#3E6B57,#a8d5c4);color:light-dark(#fff,#16241d)}.dnb.r{border-color:light-dark(#A3341F,#e79a88);color:light-dark(#A3341F,#e79a88)}.dnb:disabled{opacity:.45;cursor:default}.dng{display:flex;gap:8px;flex-wrap:wrap}.dng .p{flex:1}
.dnr{display:flex;align-items:center;gap:8px}.dnr>b{flex:1;min-width:0}.dnf{display:flex;gap:2px}.dnf svg{width:24px;height:24px}.dnw textarea,.dnw input{width:100%;box-sizing:border-box;border:1.5px solid var(--line);border-radius:10px;background:var(--bg);color:inherit;font:inherit;font-size:16px;padding:10px}
.dny{margin:6px 0 0;padding:8px 12px;border-radius:10px;background:light-dark(#D3DCEE,#2a3350);color:light-dark(#26325A,#d9e1f2);white-space:pre-wrap;overflow-wrap:anywhere}.dny b{display:block;font-size:13px}.dny button{float:right;border:0;background:none;color:inherit;font:inherit;font-size:12px;text-decoration:underline;min-height:28px;cursor:pointer}
.dnk{color:light-dark(#8A3B22,#e79a88)}.dntx{white-space:pre-wrap;overflow-wrap:anywhere}#dan-set .dnc{background:none}
</style>`);
// 창 하나로 모든 화면을 그림
function show(h){let d=$('#dn');if(!d){d=document.createElement('dialog');d.id='dn';d.className='dn';d.setAttribute('aria-label','우리 단');document.body.append(d);d.addEventListener('close',()=>d.remove())}
  d.innerHTML=`<div class="dnw">${h}<p class="dns" id="dnm" role="status"></p></div>`;if(!d.open)d.showModal();d.scrollTop=0;return d}
const say=t=>{const m=$('#dnm');if(m)m.textContent=t;else alert(t)},top=(t,b)=>`<div class="dnt">${b?`<button type="button" data-dn="${b}">‹ 우리 단</button>`:'<span class="dns">교화단 MindLog</span>'}<button type="button" data-dn="x">닫기</button></div><h2>${t}</h2>`;
const run=async(f,after)=>{if(busy)return;busy=true;try{const r=await f();await after?.(r)}catch(e){say(bad(e))}finally{busy=false}};
// 단원: 초대 수락
let CODE='',SCOPE=0,LNAME='';
const joinV=()=>show(top(`${esc(LNAME||'단장')} 단장님이 초대했습니다`)+`<p>수락하면 이분을 내 공부의 지도인으로 모십니다. 서로의 공부를 돕기 위해 나누는 것입니다. 어디까지 보여 드릴지 골라 주세요.</p>${[1,2].map(k=>`<button type="button" class="dnc" data-dn="pick" data-v="${k}" aria-pressed="${SCOPE===k}"><b>${SC[k][0]}</b><small>${SC[k][1]}</small></button>`).join('')}
<p class="dns">일기는 연결한 날부터의 것만, 월 점검표는 이달 전체가 보입니다. 적을 때마다 따로 보내지 않아도 됩니다. 범위 바꾸기와 연결 끊기는 설정에서 언제든 할 수 있습니다.</p><div class="dng"><button type="button" class="dnb p" data-dn="join" ${SCOPE?'':'disabled'}>${SCOPE?'수락하기':'범위를 고르면 누를 수 있어요'}</button><button type="button" class="dnb" data-dn="later">나중에</button></div>`);
async function invited(){CODE=LS.get('ml-dancode')||'';if(!CODE||!window.mlIn())return;if(me.link){LS.set('ml-dancode',null);return}
  try{LNAME=await rpc('dan_peek',{p_code:CODE})}catch(e){return}if(!LNAME&&LNAME!==''){LS.set('ml-dancode',null);show(top('초대 링크')+`<p>${KO.bad_code}</p>`);return}SCOPE=0;joinV()}
// 설정 안: 함께 보는 분, 가입자(관리자)
function setV(){const b=$('#dan-set');if(!b||!me)return;const o=$('#mp-open')?.closest('div');if(o)o.hidden=true;const l=me.link;
  b.innerHTML=(l?`<div class="dnc"><b>함께 보는 분 · ${esc(l.name)} 단장님</b><small>${md(l.since)}부터 · 지금은 “${SC[l.scope][0]}”</small><div class="dng" style="margin-top:8px"><button type="button" class="dnb" data-dn="scope" data-v="${3-l.scope}">“${SC[3-l.scope][0]}”로 바꾸기</button><button type="button" class="dnb r" data-dn="leave">연결 끊기</button></div></div>`:'<p class="small mpn" style="margin:0 0 8px">함께 보는 단장님이 아직 없습니다. 단장님이 보내신 초대 링크를 누르면 연결됩니다.</p>')
   +(me.admin?'<button type="button" class="mplk" data-dn="admin">관리자 · 가입자와 단장 지정 ›</button>':'')}
function btn(){let b=$('#b-dan');if(!me?.leader){b?.remove();return}if(!b){b=document.createElement('button');b.type='button';b.id='b-dan';b.className='mebtn';b.dataset.dn='mates';b.textContent='우리 단';$('#setm')?.before(b)}}
// 단장: 우리 단
const mon=o=>{const d=new Date();d.setDate(d.getDate()-(d.getDay()+6)%7+7*o);return d},week=o=>{const a=mon(o);return[0,1,2,3,4,5,6].map(k=>{const d=new Date(a);d.setDate(a.getDate()+k);return iso(d)})};
const has=x=>x&&((x.l||[]).length||x.u||x.n||x.j||(x.k||[]).length);
function matesV(){const w=week(0),td=iso(new Date());show(top('우리 단')+(mates.length?`<div class="dnr dns"><b style="font-weight:400">${md(w[0])} ~ ${md(w[6])}</b></div>${mates.map(m=>`<button type="button" class="dnc" data-dn="mate" data-v="${m.id}"><span class="dnr"><b>${esc(m.name||'이름 없음')}</b><span class="dnf" aria-hidden="true">${w.map(d=>d<=td?window.mlPlant((m.data?.days?.[d]||{}).f||0):'').join('')}</span></span><small>${m.data?`${w.filter(d=>has(m.data.days?.[d])).length}일 적음`:'아직 올라온 일기가 없습니다'}</small></button>`).join('')}`:'<p>아직 연결된 단원이 없습니다. 아래 링크를 단원에게 보내 주세요.</p>')
  +`<h3>단원 초대</h3><p class="dns">링크를 받은 분이 로그인하고 수락하면 여기에 나타납니다. 처음이신 분은 가입부터 하면 됩니다.</p><div class="dng"><button type="button" class="dnb p" data-dn="invite">초대 링크 보내기</button><button type="button" class="dnb" data-dn="renew">새 링크로 바꾸기</button></div><p class="dns" style="margin-top:14px">순위와 점수는 두지 않습니다. 매주 문답감정은 교당에서 교무님께 받는 것이라 여기서 체크되지 않습니다.</p>`)}
const GR='甲乙丙丁戊否',KH=['無犯','一戒犯','二戒犯','三戒犯','四戒犯','五戒以上犯'];
function sheet(m){const s=m.data?.months,k=s&&Object.keys(s).sort().reverse();if(!k?.length)return '';return '<h3>월 점검표</h3>'+k.map(q=>{const x=s[q],g=i=>GR[x.g?.[i]]||'—';return `<div class="dnc"><b>${+q.slice(5)}월${x.done?'':' · 아직 적는 중'}</b>상시 1~6조 ${[0,1,2,3,4,5].map(g).join(' ')} · 심고·기도 ${g(6)}<br>유무념 첨1 ${g(7)} · 첨2 ${g(8)}<br>${['문답','감정','해오','법회','소득'].map((t,i)=>`${t} ${x.v?.[i]||'—'}`).join(' · ')}${x.k?`<br><span class="dnk">${['보통급','특신급','상전급','심계'].map((t,i)=>`${t} ${KH[x.k[i]]||'—'}`).join(' · ')}</span>`:''}</div>`}).join('')}
function mateV(){const m=mates.find(x=>x.id===mateV.id);if(!m){matesV();return}const w=week(W),td=iso(new Date()),D=m.data?.days||{};
  show(top(esc(m.name||'이름 없음'),'back')+`<p class="dns">${SC[m.scope][0]} · ${md(m.since)}부터</p><div class="dnt"><button type="button" data-dn="wk" data-v="-1" ${w[0]<=m.since||W<=-4?'disabled style="opacity:.35"':''}>‹ 지난주</button><span>${md(w[0])} ~ ${md(w[6])}</span><button type="button" data-dn="wk" data-v="1" ${W>=0?'disabled style="opacity:.35"':''}>다음 주 ›</button></div>`
  +(w.filter(d=>d<=td&&(has(D[d])||m.notes.some(n=>n.day===d))).reverse().map(d=>{const x=D[d]||{};return `<div class="dnc"><div class="dnr"><span class="dnf" aria-hidden="true">${window.mlPlant(x.f||0)}</span><b>${md(d)}</b><small>유념 ${x.u||0} · 무념 ${x.n||0}</small></div>${(x.l||[]).map(t=>`<div class="dntx">${esc(t)}</div>`).join('')}${x.j?`<details><summary>정기일기</summary>${x.j.map(([t,b])=>`<p class="dntx"><b>${esc(t)}</b>${esc(b)}</p>`).join('')}</details>`:''}${(x.k||[]).map(([t,n,a])=>`<div class="dnk">계문 · ${esc(t)} ${+n}${a.length?' — '+a.map(esc).join(' / '):''}</div>`).join('')}
   ${m.notes.filter(n=>n.day===d).map(n=>`<div class="dny"><button type="button" data-dn="unsay" data-v="${+n.id}">지우기</button>${esc(n.body)}</div>`).join('')}<div class="dng" style="margin-top:8px"><button type="button" class="dnb" data-dn="word" data-v="${d}">한마디</button></div></div>`}).join('')||'<p>이 주에는 올라온 일기가 없습니다.</p>')
  +sheet(m)+`<div class="dng" style="margin-top:20px"><button type="button" class="dnb r" data-dn="drop">이 단원과 연결 끊기</button></div>`)}
const loadM=async()=>{mates=await rpc('dan_mates')};
// 관리자: 가입자와 단장 지정
let MB=[],Q='';const admL=()=>MB.filter(x=>((x.name||'')+(x.email||'')).includes(Q.trim())).map(x=>`<div class="dnc"><div class="dnr"><b>${esc(x.name||'이름 없음')}</b><button type="button" class="dnb${x.leader?' r':''}" data-dn="lead" data-v="${x.id}">${x.leader?'단장 해제':'단장 지정'}</button></div><small>${esc(x.email)}${x.leader?` · 단장 · 단원 ${+x.n}명`:''}</small></div>`).join('')||'<p>해당하는 분이 없습니다.</p>';
const admV=()=>{show(top('가입자')+`<p class="dns">단장으로 지정하면 그분 앱에 “우리 단”이 생기고 단원을 초대할 수 있습니다.</p><input id="dnq" placeholder="이름이나 이메일로 찾기" value="${esc(Q)}" style="margin-bottom:10px"><div id="dnl">${admL()}</div>`)};
document.addEventListener('input',e=>{if(e.target.id==='dnq'){Q=e.target.value;$('#dnl').innerHTML=admL()}});
const link=c=>location.origin+location.pathname+'?dan='+c;
document.addEventListener('click',e=>{const t=e.target.closest('[data-dn]');if(!t||t.disabled)return;const a=t.dataset.dn,v=t.dataset.v,mate=()=>mates.find(x=>x.id===mateV.id);
  if(a==='x'){$('#dn')?.close();return}if(a==='pick'){SCOPE=+v;joinV();return}if(a==='later'){LS.set('ml-dancode',null);$('#dn')?.close();return}
  if(a==='join')run(()=>rpc('dan_join',{p_code:CODE,p_scope:SCOPE}),async()=>{LS.set('ml-dancode',null);await refresh();show(top('연결됐습니다')+`<p>${esc(LNAME)} 단장님과 오늘부터 함께 봅니다. 설정에서 언제든 범위를 바꾸거나 끊을 수 있습니다.</p>`)});
  if(a==='scope')run(()=>rpc('dan_scope',{p_scope:+v}),()=>{last='';return refresh()});
  if(a==='leave'&&confirm('연결을 끊을까요? 단장님은 더 이상 내 일기를 볼 수 없고, 나눈 사본도 지워집니다. 내 일기는 그대로 있습니다.'))run(()=>rpc('dan_leave'),refresh);
  if(a==='mates')run(loadM,matesV);if(a==='back')matesV();if(a==='mate'){mateV.id=v;W=0;mateV()}if(a==='wk'){W+=+v;mateV()}
  if(a==='invite')run(()=>rpc('dan_invite',{p_new:false}),async c=>{const x={title:'교화단 MindLog',text:'교화단 MindLog에서 일기를 함께 나누려고 초대합니다.',url:link(c)};if(navigator.share){try{await navigator.share(x)}catch(_){}}else{try{await navigator.clipboard.writeText(x.url);say('링크를 복사했습니다. 단원에게 붙여 넣어 보내 주세요.')}catch(_){say(x.url)}}});
  if(a==='renew'&&confirm('새 링크를 만들까요? 전에 보낸 링크는 더 쓸 수 없습니다. 이미 연결된 단원은 그대로입니다.'))run(()=>rpc('dan_invite',{p_new:true}),()=>say('새 링크로 바꿨습니다. “초대 링크 보내기”를 눌러 주세요.'));
  if(a==='word'){const g=t.parentNode;g.innerHTML=`<textarea rows="3" maxlength="1000" aria-label="한마디" placeholder="한마디를 적어 주세요"></textarea><button type="button" class="dnb p" data-dn="send" data-v="${v}">보내기</button>`;g.querySelector('textarea').focus()}
  if(a==='send'){const b=t.parentNode.querySelector('textarea').value.trim();if(b)run(()=>rpc('dan_say',{p_member:mateV.id,p_day:v,p_body:b}),async()=>{await loadM();const s=$('#dn').scrollTop;mateV();$('#dn').scrollTop=s})}
  if(a==='unsay'&&confirm('이 한마디를 지울까요?'))run(()=>rpc('dan_unsay',{p_id:+v}),async()=>{await loadM();mateV()});
  if(a==='drop'&&confirm(`${mate()?.name||'이 단원'} 님과 연결을 끊을까요?`))run(()=>rpc('dan_drop',{p_member:mateV.id}),async()=>{await loadM();matesV()});
  if(a==='admin')run(()=>rpc('dan_members'),r=>{MB=r;Q='';admV()});
  if(a==='lead'){const x=MB.find(y=>y.id===v);if(confirm(x.leader?`${x.name||x.email} 님을 단장에서 해제할까요? 단원 ${x.n}명과의 연결이 끊깁니다.`:`${x.name||x.email} 님을 단장으로 지정할까요?`))run(()=>rpc('dan_set_leader',{p_user:v,p_on:!x.leader}),async()=>{MB=await rpc('dan_members');$('#dnl').innerHTML=admL();refresh()})}
  if(a==='goday'){rpc('dan_seen',{p_day:v}).catch(()=>{});me.notes.forEach(n=>{if(n.day===v)n.seen=true});window.mlGo(v)}});
// 단원: 매일 화면에 뜨는 한마디(본문이 부름)
window.mlNotes=d=>{if(!me)return '';const N=me.notes,here=N.filter(n=>n.day===d),un=[...new Set(N.filter(n=>!n.seen&&n.day!==d).map(n=>n.day))].sort();
  if(here.some(n=>!n.seen)){here.forEach(n=>n.seen=true);rpc('dan_seen',{p_day:d}).catch(()=>{})}
  return here.map(n=>`<div class="dny"><b>${esc(n.name)} 단장</b>${esc(n.body)}</div>`).join('')+un.slice(-3).map(q=>`<button type="button" class="dny" data-dn="goday" data-v="${q}" style="display:block;width:100%;border:0;font:inherit;text-align:left;cursor:pointer;min-height:44px">${md(q)} 일기에 한마디가 왔어요 ›</button>`).join('')};
// 나누기로 한 것만 올림(바뀌었을 때만)
async function put(){if(!me?.link)return;const l=me.link,s=JSON.stringify(window.mlSnap(l.since,l.scope)),k=l.since+l.scope+s;if(k===last)return;try{await rpc('dan_put',{p_scope:l.scope,p_data:JSON.parse(s)});last=k}catch(e){}}
window.mlSaved=()=>{if(!me?.link)return;clearTimeout(timer);timer=setTimeout(put,8000)};
document.addEventListener('visibilitychange',()=>{if(document.hidden){if(me?.link){clearTimeout(timer);put()}}else if(me&&Date.now()-at>60000)refresh()});
let at=0;async function refresh(){at=Date.now();if(!window.mlIn?.()){me=null;btn();return}let r;try{r=await rpc('dan_me')}catch(e){return}me=r;if(!r.link)last='';setV();btn();window.mlRe?.();put()}
window.mlDanOn=async()=>{await refresh();if(me)invited()};
const q=new URLSearchParams(location.search).get('dan');if(q&&/^[0-9a-f]{20}$/.test(q)){LS.set('ml-dancode',q);history.replaceState(null,'',location.pathname+location.hash)}
window.mlReady?.then(async()=>{if(LS.get('ml-dancode')&&!window.mlIn())setTimeout(()=>{if(!window.mlIn()){show(top('단장님의 초대')+'<p>로그인하면 초대를 볼 수 있습니다. 처음이시면 가입부터 해 주세요.</p><button type="button" class="dnb p" data-dn="x" data-mlin>로그인 · 가입</button>')}},300);window.mlDanOn()});
})();
