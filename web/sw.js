'use strict';
const CACHE='bibliia-web-__REVISION__',FILES=__FILES__,CHECKSUMS=__CHECKSUMS__;
const urls=FILES.map(p=>new URL(p,self.registration.scope).href),known=new Set(urls);
async function installFile(cache,path){
  const key=new URL(path,self.registration.scope);
  const fresh=new URL(key);fresh.searchParams.set('revision',CACHE);
  const response=await fetch(fresh,{cache:'no-store',credentials:'same-origin'});
  if(!response.ok)throw Error('Unable to download '+path);
  const bytes=await response.clone().arrayBuffer();
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
  if(hash!==CHECKSUMS[path])throw Error('Stale or incomplete asset: '+path);
  await cache.put(key.href,response);
}
self.addEventListener('install',event=>event.waitUntil((async()=>{
  const cache=await caches.open(CACHE);
  try{
    for(let i=0;i<FILES.length;i+=8)await Promise.all(FILES.slice(i,i+8).map(path=>installFile(cache,path)));
  }catch(error){await caches.delete(CACHE);throw error;}
  await self.skipWaiting();
})()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  for(const key of await caches.keys())if(key.startsWith('bibliia-web-')&&key!==CACHE)await caches.delete(key);
  await self.clients.claim();
})()));
self.addEventListener('fetch',event=>{
  const req=event.request,url=new URL(req.url);
  if(req.method!=='GET'||url.origin!==location.origin||!url.href.startsWith(self.registration.scope))return;
  // Allow explicit network probes without returning a previously cached version.
  if(url.pathname.endsWith('/version.json')&&url.searchParams.has('check'))return;
  if(req.mode==='navigate'){
    event.respondWith(caches.open(CACHE).then(c=>c.match(new URL('index.html',self.registration.scope).href)).then(r=>r||fetch(req)));return;
  }
  if(known.has(url.href))event.respondWith(caches.open(CACHE).then(c=>c.match(req)).then(r=>r||fetch(req)));
});
