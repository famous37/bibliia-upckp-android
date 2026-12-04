'use strict';
const nativeEnter=enter,nativeOpen=openChapter,nativeMark=markOrSend,nativeAbout=about,nativeApply=apply;
let routing=false,ready=false;
function decodeRoute(){
 const m=/^#read\/(\d+)\/(\d+)(?:\/(\d+))?$/.exec(location.hash);
 if(m)return {view:'reader',b:+m[1],c:+m[2],r:m[3]===undefined?null:+m[3]};
 const v=location.hash.slice(1);return ['books','search','saved','fathers'].includes(v)?{view:v}:null;
}
function setRoute(hash,replace=false){if(ready&&!routing&&location.hash!=='#'+hash)history[replace?'replaceState':'pushState'](null,'','#'+hash);}
function chapterRoute(b,c,r){return 'read/'+b+'/'+c+(r==null?'':'/'+r);}
enter=function(v){nativeEnter(v);if(['books','search','saved','fathers'].includes(v))setRoute(v);};
openChapter=async function(id,n,r=null,opts={}){
 const b=byId.get(Number(id))||byId.get(0);if(b&&b.section!=='app'){n=Math.max(1,Math.min(b.count,Number(n)||1));setRoute(chapterRoute(b.id,n,r));}
 await nativeOpen(id,n,r,opts);
 if(current&&view==='reader')document.title=ref(current.b,current.ch.n,0)+' — Біблія УПЦ КП';
};
apply=function(){nativeApply();document.querySelector('meta[name="theme-color"]').content=document.documentElement.dataset.theme==='amoled'?'#000000':document.documentElement.dataset.dark==='1'?'#17201c':'#faf8f2';};
if(darkMedia.addEventListener)darkMedia.addEventListener('change',apply);else darkMedia.addListener(apply);
about=function(){
 nativeAbout();const p=document.createElement('p');p.className='web-links';
 for(const [href,label] of [['https://github.com/famous37/bibliia-upckp-android/releases/latest','Android'],['https://github.com/famous37/bibliia-upckp-android/issues','Відгуки']]){const a=document.createElement('a');a.href=href;a.textContent=label;p.append(a);}
 sheet.querySelector('.sheet-body').append(p);
};
async function copyText(text){
 if(navigator.clipboard?.writeText){try{await navigator.clipboard.writeText(text);return true;}catch(_){}}
 const t=document.createElement('textarea');t.value=text;t.className='clipboard-fallback';t.readOnly=true;sheet.append(t);t.select();let ok=false;try{ok=document.execCommand('copy');}catch(_){}t.remove();return ok;
}
markOrSend=async function(a){
 if(a==='mark')return nativeMark(a);
 if(!current)return;
 const {b,ch}=current,r=selectedRow,[v,t]=ch.rows[r],clip=t+'\n'+ref(b,ch.n,v)+(b.section==='app'?'':' · Переклад Патріарха Філарета');
 const url=new URL(location.href);url.hash=chapterRoute(b.id,ch.n,r);
 if(a==='share'&&navigator.share){try{await navigator.share({text:clip,url:url.href});closeSheet();return;}catch(e){if(e.name==='AbortError')return;}}
 const value=a==='share'?clip+'\n'+url.href:clip;
 if(await copyText(value)){closeSheet();showToast('Скопійовано');}
 else{const t=document.createElement('textarea');t.className='manual-copy';t.readOnly=true;t.value=value;sheet.querySelector('.sheet-body').append(t);t.focus();t.select();}
};
async function restoreRoute(route){
 if(!route||!ready)return;routing=true;
 try{closeSheet(false);if(focusReading)setFocusReading(false);
 if(route.view==='reader'){const b=byId.get(route.b);if(b)await openChapter(b.id,route.c,route.r,{flash:route.r!==null});else await openChapter(place.b,place.c,place.r,{y:place.y});}
 else goTab(route.view);
 }finally{routing=false;}
}
window.addEventListener('popstate',()=>restoreRoute(decodeRoute()||{view:'reader',b:place.b,c:place.c,r:place.r}));
async function boot(){const initial=decodeRoute();await start();if(!catalog.length)return;ready=true;if(initial)await restoreRoute(initial);setRoute(view==='reader'&&current?chapterRoute(current.b.id,current.ch.n,initial?.view==='reader'?initial.r:null):view,true);}
boot();
if('serviceWorker' in navigator){const controlled=Boolean(navigator.serviceWorker.controller);let reloading=false;navigator.serviceWorker.addEventListener('controllerchange',()=>{if(controlled&&!reloading){reloading=true;savePlace();location.reload();}});navigator.serviceWorker.register('./sw.js').catch(()=>{});}
