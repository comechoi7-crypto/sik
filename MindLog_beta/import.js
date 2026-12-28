// 원불교 일기(wondiary.com)의 '정기일기 PDF'를 읽어 이 일기장에 넣기. PDF는 이 기기에서만 읽고 어디에도 올리지 않음
(()=>{const X=s=>String(s??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const CDN='https://cdn.jsdelivr.net/npm/pdfjs-dist@4.10.38/legacy/build/';
const META=/^(\d{4})\.(\d\d)\.(\d\d) · /;
// shortcut: 원불교 일기 PDF의 지금 모양(여백 20pt, 본문 10pt)에 맞춤. 그쪽 양식이 바뀌면 여기를 고쳐야 함
// 다음 줄 첫 낱말이 들어갈 자리가 없었으면 자동 줄바꿈(이어 붙임), 자리가 남았으면 글쓴이가 바꾼 줄
const join=(L,right)=>L.reduce((s,l,i)=>{if(!i)return l.text;const p=L[i-1],w=l.text.split(' ')[0].length*9.5;
  if(p.right+3+w<=right)return s+'\n'+l.text;return /-$/.test(s)?s.slice(0,-1)+l.text:s+' '+l.text},'');
console.assert(join([{text:'가나',right:574},{text:'다라',right:40},{text:'마',right:30}],575)==='가나 다라\n마','줄 잇기');
async function read(file){const pdf=await import(CDN+'pdf.min.mjs');pdf.GlobalWorkerOptions.workerSrc=CDN+'pdf.worker.min.mjs';
  const doc=await pdf.getDocument({data:await file.arrayBuffer(),cMapUrl:CDN.replace('legacy/build/','cmaps/'),cMapPacked:true}).promise;
  const L=[];let total=null,name='',right=575;
  for(let n=1;n<=doc.numPages;n++){const page=await doc.getPage(n),rows=[];right=page.view[2]-20;let y=null;
    for(const it of (await page.getTextContent()).items){if(!it.str)continue;const ny=it.transform[5];
      if(y===null||Math.abs(ny-y)>2){rows.push({text:'',right:0});y=ny}const r=rows[rows.length-1];r.text+=it.str;r.right=Math.max(r.right,it.transform[4]+it.width)}
    const P=rows.map(r=>({text:r.text.trim(),right:r.right})).filter(r=>r.text&&!/^\d+ \/ \d+$/.test(r.text));
    if(!P.length)continue;
    if(P[0].text==='정기일기 목록'){const h=P[1]?.text||'';total??=+(h.match(/총 (\d+)건/)?.[1]??NaN);name||=h.match(/법명 (.+?) ·/)?.[1]||'';continue}
    const m=P.findIndex((r,i)=>i<4&&META.test(r.text));
    if(m<1){L[L.length-1]?.lines.push(...P);continue}  // 한 편이 다음 장으로 넘어감
    const d=P[m].text.match(META),kind=P[m].text.split(' · ')[1]||'';
    L.push({date:`${d[1]}-${d[2]}-${d[3]}`,t:/감상|감각/.test(kind)?'g':'c',title:P.slice(0,m).map(r=>r.text).join(' '),lines:P.slice(m+1)})}
  return{name,total,list:L.map(({lines,...e})=>({...e,body:join(lines,right)})).reverse()}}  // PDF는 최근 글이 위 → 옛 글부터
window.mlImportRead=read;
function show(html){document.getElementById('impd')?.remove();const d=document.createElement('dialog');d.id='impd';d.setAttribute('aria-label','원불교 일기 가져오기');
  d.style.cssText='width:min(400px,calc(100vw - 24px));border:1.5px solid var(--line);border-radius:18px;padding:20px;background:var(--bg);color:var(--ink);line-height:1.7';
  d.innerHTML='<b style="font-size:18px">원불교 일기 가져오기</b>'+html;d.addEventListener('click',e=>{if(e.target.closest('[data-x]'))d.close()});d.addEventListener('close',()=>d.remove());document.body.append(d);d.showModal();return d}
const btns=go=>`<div style="display:flex;gap:8px;justify-content:flex-end;margin-top:14px"><button type="button" class="btn ghost" data-x>${go?'취소':'닫기'}</button>${go?`<button type="button" class="btn" data-go>${go}</button>`:''}</div>`;
async function preview(file){show('<p>PDF를 읽는 중입니다…</p>');let R;
  try{R=await read(file)}catch(e){console.warn(e);show('<p>PDF를 읽지 못했습니다. 인터넷 연결을 확인하고 다시 해 주세요.</p>'+btns());return}
  const n=R.list.length;if(!n){show('<p>정기일기를 찾지 못했습니다. 원불교 일기의 ‘내 데이터 → 정기일기’에서 받은 PDF를 골라 주세요.</p>'+btns());return}
  const days=new Set(R.list.map(e=>e.date)).size;
  const d=show(`<p style="margin:10px 0">${R.name?`법명 ${X(R.name)}의 `:''}<b>${n}편</b>을 <b>${days}일</b>에 넣습니다.<br>이미 적은 글은 지우지 않고 그 아래에 붙입니다.</p>
    ${R.total&&R.total!==n?`<p><b>PDF에는 ${R.total}건이라 적혀 있는데 ${n}편만 읽었습니다.</b></p>`:''}
    <p class="small muted">원불교 일기의 공개 범위(비공개 등)는 옮겨지지 않습니다. 단장님과 나누는 중이면 최근 5주 글은 함께 보입니다.</p>${btns('넣기')}`);
  d.querySelector('[data-go]').onclick=()=>{const r=window.mlImport(R.list);
    show(r.ok?`<p><b>${r.n}편을 넣었습니다.</b>${r.skip?`<br>이미 있는 ${r.skip}편은 건너뛰었습니다.`:''}${r.out?`<br>2026년 이전 등 담을 수 없는 날짜 ${r.out}편은 넣지 못했습니다.`:''}${r.off?'<br>정기일기가 꺼져 있습니다. ‘설정 → 내 일기장 설정’에서 켜야 보입니다.':''}</p>`+btns():'<p>저장하지 못했습니다. 기기의 저장 공간을 확인해 주세요.</p>'+btns())}}
document.addEventListener('click',e=>{if(!e.target.closest('[data-imp]'))return;const f=document.createElement('input');f.type='file';f.accept='application/pdf,.pdf';f.onchange=()=>f.files[0]&&preview(f.files[0]);f.click()});
})();
