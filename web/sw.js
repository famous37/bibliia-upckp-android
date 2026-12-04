'use strict';
const CACHE='bibliia-web-__REVISION__',FILES=__FILES__;
const urls=FILES.map(p=>new URL(p,self.registration.scope).href),known=new Set(urls);
self.addEventListener('install',event=>event.waitUntil((async()=>{
  const cache=await caches.open(CACHE);
  for(let i=0;i<urls.length;i+=8)await cache.addAll(urls.slice(i,i+8).map(url=>new Request(url,{cache:'reload'})));
  await self.skipWaiting();
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  for(const key of await caches.keys())if(key.startsWith('bibliia-web-')&&key!==CACHE)await caches.delete(key);
  await self.clients.claim();
})()));
self.addEventListener('fetch',event=>{
  const req=event.request,url=new URL(req.url);
  if(req.method!=='GET'||url.origin!==location.origin||!url.href.startsWith(self.registration.scope))return;
  if(req.mode==='navigate'){
    event.respondWith(caches.open(CACHE).then(c=>c.match(new URL('index.html',self.registration.scope).href)).then(r=>r||fetch(req)));return;
  }
  if(known.has(url.href))event.respondWith(caches.open(CACHE).then(c=>c.match(req)).then(r=>r||fetch(req)));
});
