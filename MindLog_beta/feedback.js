// 의견 보내기(가입자)와 받은 의견(관리자, 연구 과제 점검 창의 탭). 서버: supabase/32_feedback.sql
(()=>{const $=s=>document.querySelector(s),X=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const KIND=['불편해요','바라요','궁금해요'],ST=['접수','검토','반영','보류'];
const rpc=(f,a)=>window.mlRpc(f,a||{});
const NM={daily:'매일 · 오늘',sangsi:'매일 · 상시',jeonggi:'매일 · 정기',cal:'매일 · 달력',hist:'매일 · 지난 일기',share:'매일 · 이달의 일기',weekly:'매주',monthly:'매월',yearly:'매년',three:'3년'};
const screen=()=>NM[document.body.dataset.v]||'';
window.mlFbSend=(kind,body,errs,imgs)=>rpc('fb_add',{p_kind:kind,p_body:body,p_screen:screen(),p_device:`${navigator.userAgent} · ${innerWidth}x${innerHeight}`,p_errs:errs||'',p_imgs:imgs});
// 캡처는 긴 변 1600px 안의 JPEG으로 줄여 올림
const shrink=async f=>{const b=await createImageBitmap(f),k=Math.min(1,1600/Math.max(b.width,b.height)),c=document.createElement('canvas');c.width=b.width*k;c.height=b.height*k;c.getContext('2d').drawImage(b,0,0,c.width,c.height);
  for(let q=.8;q>.25;q-=.15){const u=c.toDataURL('image/jpeg',q);if(u.length<=600000)return u}throw new Error('big')};
const css=document.createElement('style');css.textContent=`#fbd{width:min(460px,calc(100vw - 24px));border:1.5px solid var(--line);border-radius:18px;padding:18px;background:var(--bg);color:var(--ink);line-height:1.6}#fbd::backdrop,#fbx::backdrop{background:rgba(0,0,0,.45)}
#fbx{width:min(520px,calc(100vw - 24px));max-height:85vh;border:1.5px solid var(--line);border-radius:18px;padding:18px;background:var(--bg);color:var(--ink);line-height:1.6}
#fbd textarea,.fbc textarea{width:100%;box-sizing:border-box;font:inherit;padding:10px;border:1.5px solid var(--line);border-radius:12px;background:transparent;color:inherit}
.fbp{min-height:40px;padding:6px 14px;border-radius:999px;border:1.5px solid var(--line);background:transparent;color:inherit;font:inherit;font-size:14px;cursor:pointer}.fbp[aria-pressed=true],.fbp.go{background:#2E6B57;border-color:#2E6B57;color:#fff}
.fbr{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}.fbth{display:flex;gap:8px;flex-wrap:wrap}.fbth img{height:96px;border-radius:8px;border:1px solid var(--line)}
.fbc{border-bottom:1px solid var(--line);padding:12px 0}.fbc p{margin:4px 0;white-space:pre-wrap;overflow-wrap:anywhere}.fbc pre{white-space:pre-wrap;word-break:break-all;font-size:11.5px}.fbc img{max-width:100%;border-radius:8px;margin-top:6px}`;document.head.append(css);
// 쓰는 창
window.mlFbOpen=errs=>{if(!window.mlIn?.()){alert('로그인하면 의견을 보낼 수 있습니다.');return}
  $('#fbd')?.remove();errs=errs||window.mlErrs?.()||'';let kind=KIND[0],imgs=[];const d=document.createElement('dialog');d.id='fbd';d.setAttribute('aria-label','의견 보내기');
  d.innerHTML=`<b style="font-size:18px">의견 보내기</b><div class="small muted">써 보면서 불편한 점, 바라는 점, 궁금한 점을 보내 주세요.</div>
  <div class="fbr">${KIND.map((k,i)=>`<button type="button" class="fbp" data-k="${k}" aria-pressed="${!i}">${k}</button>`).join('')}</div>
  <textarea rows="3" maxlength="2000" aria-label="내용" placeholder="적지 않고 화면만 올려도 됩니다"></textarea>
  <div class="fbr"><label class="fbp" style="display:inline-flex;align-items:center">화면 캡처 올리기 (3장까지)<input type="file" accept="image/*" multiple hidden></label></div>
  <div class="small muted">캡처에 일기 글이 보이면 함께 전해집니다. 올리기 전에 확인해 주세요.</div><div class="fbth"></div>
  <div class="small muted" style="margin-top:8px">자동으로 담김: 보던 화면(${X(screen())}), 기기·브라우저${errs?', 최근 오류':''}. 관리자만 봅니다.</div>
  ${errs?`<details class="small"><summary>담기는 오류 내용 보기</summary><pre style="white-space:pre-wrap;word-break:break-all">${X(errs)}</pre></details>`:''}
  <p class="small" role="status"></p><div class="fbr" style="justify-content:flex-end"><button type="button" class="fbp" data-x>닫기</button><button type="button" class="fbp go" data-s>보내기</button></div>`;
  const msg=d.querySelector('[role=status]'),th=d.querySelector('.fbth'),file=d.querySelector('input'),ta=d.querySelector('textarea');
  const thumbs=()=>th.innerHTML=imgs.map((u,i)=>`<button type="button" class="fbp" style="border-radius:12px;padding:4px;height:auto" data-rm="${i}" aria-label="${i+1}번째 캡처 빼기"><img src="${u}" alt=""> ✕</button>`).join('');
  file.parentElement.tabIndex=0;file.parentElement.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();file.click()}};
  file.onchange=async()=>{msg.textContent='';for(const f of [...file.files]){if(imgs.length>=3){msg.textContent='3장까지 올릴 수 있습니다.';break}try{imgs.push(await shrink(f))}catch(e){msg.textContent='이 그림은 올릴 수 없습니다. 화면 캡처 그림으로 올려 주세요.'}}file.value='';thumbs()};
  d.onclick=async e=>{const t=e.target.closest('button');if(!t)return;
    if(t.dataset.k){kind=t.dataset.k;d.querySelectorAll('[data-k]').forEach(b=>b.setAttribute('aria-pressed',b===t))}
    else if(t.dataset.rm){imgs.splice(+t.dataset.rm,1);thumbs()}
    else if('x' in t.dataset)d.close();
    else if('s' in t.dataset){if(!ta.value.trim()&&!imgs.length&&!errs){msg.textContent='한마디를 적거나 화면을 올려 주세요.';return}
      t.disabled=true;msg.textContent='보내는 중…';try{await window.mlFbSend(kind,ta.value,errs,imgs);if(errs)window.mlErrDone?.();d.innerHTML='<b style="font-size:18px">보냈습니다. 고맙습니다.</b><div class="fbr" style="justify-content:flex-end"><button type="button" class="fbp go" data-x>닫기</button></div>';window.mlPop?.('감사해요','의견을 잘 받았습니다')}
      catch(x){t.disabled=false;msg.textContent=/too_many/.test(x?.message)?'하루에 20건까지 보낼 수 있습니다.':/not_granted/.test(x?.message)?'관리자 승인 뒤에 보낼 수 있습니다.':'보내지 못했습니다. 적은 것은 그대로 있으니 다시 눌러 주세요.'}}};
  d.onclose=()=>d.remove();document.body.append(d);d.showModal()};
// 관리자: 받은 의견
let L=[];
const when=s=>{const d=new Date(s);return `${d.getMonth()+1}/${d.getDate()} ${d.toTimeString().slice(0,5)}`};
const card=f=>`<div class="fbc" data-id="${f.id}"><div class="small muted">${X(f.kind)} · ${X(f.screen)} · ${X(f.name)} · ${when(f.at)}</div><p>${X(f.body)||'<span class="muted">(글 없이 보냄)</span>'}</p>
 ${f.n?`<button type="button" class="fbp" data-img>캡처 ${f.n}장 보기</button><div class="fbim"></div>`:''}
 <details class="small"><summary>${f.errs?'오류·기기 정보':'기기 정보'}</summary><pre>${X(f.errs)}${f.errs?'\n':''}${X(f.device)}</pre></details>
 <div class="fbr">${ST.map(s=>`<button type="button" class="fbp" data-st="${s}" aria-pressed="${f.status===s}">${s}</button>`).join('')}</div>
 <div class="fbr"><button type="button" class="fbp" data-re>답하기</button><button type="button" class="fbp" data-task aria-pressed="${f.task}">${f.task?'과제에 올림':'과제로 올리기'}</button><button type="button" class="fbp" data-del>지우기</button></div><div class="fbre"></div></div>`;
const fresh=()=>L.filter(f=>f.status==='접수').length;
// 설정의 관리자 칸에 넣는 '받은 의견' 칸(dan.js)
window.mlFbTile=()=>window.mlFbN==null?'':`<button type="button" class="dat" data-fbbox="1"><span>받은 의견<i aria-hidden="true">›</i></span><b data-fbnew>${fresh()}</b><small>새 의견 <i data-fbnew style="font-style:normal">${fresh()}</i><br>모두 <i data-fball style="font-style:normal">${L.length}</i></small></button>`;
const count=()=>{document.querySelectorAll('[data-fbnew]').forEach(e=>e.textContent=fresh());document.querySelectorAll('[data-fball]').forEach(e=>e.textContent=L.length)};
const open=async()=>{$('#fbx')?.remove();const d=document.createElement('dialog');d.id='fbx';d.setAttribute('aria-label','받은 의견');
  d.innerHTML='<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:18px">받은 의견</b><button type="button" class="fbp" data-x>닫기</button></div><div class="fbl"><p class="muted">불러오는 중…</p></div>';
  d.querySelector('[data-x]').onclick=()=>d.close();d.onclose=()=>d.remove();document.body.append(d);d.showModal();
  if(await window.mlFbLoad()){paint();count()}else d.querySelector('.fbl').innerHTML='<p>불러오지 못했습니다. 로그인과 인터넷을 확인해 주세요.</p>'};
const paint=()=>{const b=$('#fbx .fbl')||$('#rq .fbl');if(b)b.innerHTML=`<div class="fbr"><button type="button" class="fbp" data-copy>모아 복사</button></div><p class="small" role="status"></p>${L.length?L.map(card).join(''):'<p class="muted">아직 받은 의견이 없습니다.</p>'}`;
  window.mlFbN=L.length;const n=$('#rq [data-fbtab="1"]');if(n)n.textContent='받은 의견 '+L.length};
const tasks=()=>window.mlFbTasks=L.filter(f=>f.task).map(f=>({id:'fb'+f.id,t:`${f.kind} · ${f.body||'(글 없이 보냄)'} (${f.screen})`}));
window.mlFbBox=open;
window.mlFbLoad=async()=>{try{L=await rpc('fb_list')||[];window.mlFbN=L.length;tasks();return true}catch(e){return false}};
document.addEventListener('click',async e=>{const t=e.target.closest('button');if(!t)return;
  if(t.dataset.fbopen){window.mlFbOpen();return}
  if(t.dataset.fbbox){open();return}
  const p=t.closest('#rq, #fbx');if(!p)return;
  if(t.dataset.fbtab!=null){const on=t.dataset.fbtab==='1';p.querySelectorAll('[data-fbtab]').forEach(b=>b.setAttribute('aria-pressed',b===t));p.querySelector('.fbl')?.remove();p.querySelector('.rqb:not(.fbl)').hidden=on;
    if(on){const b=document.createElement('div');b.className='rqb fbl';b.innerHTML='<p class="muted">불러오는 중…</p>';p.append(b);if(await window.mlFbLoad())paint();else b.innerHTML='<p>불러오지 못했습니다. 로그인과 인터넷을 확인해 주세요.</p>'}else window.mlRqPaint?.();return}
  if(!t.closest('.fbl'))return;const say=m=>{const s=p.querySelector('.fbl [role=status]');if(s)s.textContent=m};
  if('copy' in t.dataset){const x=L.map(f=>`- [${f.status}] ${f.kind} · ${f.screen} · ${f.name} · ${when(f.at)}\n  ${f.body||'(글 없음)'}${f.n?`\n  캡처 ${f.n}장`:''}${f.errs?'\n  오류: '+f.errs.replace(/\n/g,' / '):''}`).join('\n');
    try{await navigator.clipboard.writeText(x);say('모두 복사했습니다.')}catch(x){say('복사하지 못했습니다.')}return}
  const c=t.closest('.fbc'),f=c&&L.find(f=>f.id===+c.dataset.id);if(!f)return;
  try{
    if('img' in t.dataset){const a=await rpc('fb_imgs',{p_id:f.id});c.querySelector('.fbim').innerHTML=(a||[]).map(u=>`<img src="${X(u)}" alt="보낸 화면">`).join('');t.remove()}
    else if(t.dataset.st){await rpc('fb_set',{p_id:f.id,p_status:t.dataset.st,p_task:null});f.status=t.dataset.st;c.querySelectorAll('[data-st]').forEach(b=>b.setAttribute('aria-pressed',b===t));count()}
    else if('task' in t.dataset){await rpc('fb_set',{p_id:f.id,p_status:null,p_task:!f.task});f.task=!f.task;tasks();t.setAttribute('aria-pressed',f.task);t.textContent=f.task?'과제에 올림':'과제로 올리기'}
    else if('re' in t.dataset){const b=c.querySelector('.fbre');b.innerHTML=b.innerHTML?'':`<textarea rows="2" aria-label="답" placeholder="${X(f.name)}님께 보낼 답"></textarea><button type="button" class="fbp go" data-send>답 보내기</button>`}
    else if('send' in t.dataset){const v=c.querySelector('.fbre textarea').value.trim();if(!v)return;t.disabled=true;await rpc('adm_send',{p_user:f.member,p_body:v});c.querySelector('.fbre').textContent='답을 보냈습니다.'}
    else if('del' in t.dataset){if(!confirm('이 의견과 올린 캡처를 지울까요? 되돌릴 수 없습니다.'))return;await rpc('fb_del',{p_id:f.id});L=L.filter(x=>x!==f);tasks();paint();count()}
  }catch(x){t.disabled=false;say('되지 않았습니다. 다시 눌러 주세요.')}});
})();
