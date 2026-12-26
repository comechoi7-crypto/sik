// MindLog 앱(홈 화면 설치)용: 화면은 늘 최신을 받고, 인터넷이 끊겼을 때만 마지막으로 받은 화면을 엽니다.
// 서버(로그인·저장·AI)와 다른 주소의 요청은 건드리지 않습니다.
const C='mindlog-v1';
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(['./','icon-192.png'])));self.skipWaiting()});
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('fetch',e=>{const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
  e.respondWith(fetch(r).then(res=>{if(res.ok&&r.mode==='navigate')caches.open(C).then(c=>c.put('./',res.clone()));return res}).catch(()=>caches.match(r.mode==='navigate'?'./':r)))});
// 저녁·일정 알림(push-evening)과 소식 알림(push-news)을 띄움. 소식은 종류마다 그림(news/)이 다르고, 같은 분의 한마디·올라온 글은 한 장에 모아 (2건)으로 보이되 올 때마다 울림
self.addEventListener('push',e=>{let d={};try{d=e.data.json()}catch(x){}
  e.waitUntil((async()=>{if(!d.tag)return self.registration.showNotification(d.title||'교화단 MindLog',{body:d.body||'',icon:d.ico?`news/${d.ico}.png`:'icon-192.png',badge:'badge.png',tag:'mindlog-evening'});
    let n=1;if(/^(say-|share$|ask$)/.test(d.tag))try{const o=await self.registration.getNotifications({tag:d.tag});if(o.length)n=(o[o.length-1].data?.n||1)+1}catch(x){}
    return self.registration.showNotification(d.title+(n>1?` (${n}건)`:''),{body:d.body||'',icon:`news/${d.ico}.png`,badge:'badge.png',tag:d.tag,renotify:true,data:{n,go:d.go}})})())});
self.addEventListener('notificationclick',e=>{e.notification.close();const go=e.notification.data?.go;
  e.waitUntil(self.clients.matchAll({type:'window',includeUncontrolled:true}).then(l=>{const w=l.find(c=>c.url.startsWith(self.registration.scope));if(!w)return self.clients.openWindow('./'+(go?'?go='+encodeURIComponent(go):''));if(go)w.postMessage({go});return w.focus()}))});
