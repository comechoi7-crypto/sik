// MindLog 앱(홈 화면 설치)용: 화면은 늘 최신을 받고, 인터넷이 끊겼을 때만 마지막으로 받은 화면을 엽니다.
// 서버(로그인·저장·AI)와 다른 주소의 요청은 건드리지 않습니다.
const C='mindlog-v1';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(['./','icon-192.png'])));self.skipWaiting()});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  e.respondWith(fetch(r).then(res=>{if(res.ok&&r.mode==='navigate')caches.open(C).then(c=>c.put('./',res.clone()));return res}).catch(()=>caches.match(r.mode==='navigate'?'./':r)))});
