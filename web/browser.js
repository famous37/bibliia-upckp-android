'use strict';
// Browser adapter for the Android reader. The edition and core reader stay shared.
const nativeEnter=enter,nativeOpen=openChapter,nativeNav=markNav,nativeApply=apply,nativeSettings=settings,nativeMark=markOrSend,nativeAbout=about;
let routing=false,ready=false;
function decodeRoute(){
  const raw=location.hash.slice(1),m=/^read\/(\d+)\/(\d+)(?:\/(\d+))?$/.exec(raw);
  if(m)return {view:'reader',b:+m[1],c:+m[2],r:m[3]===undefined?null:+m[3]};
  return ['books','search','saved','scans'].includes(raw)?{view:raw}:null;
}
function setRoute(hash,replace=false){
  if(!ready||routing||location.hash==='#'+hash)return;
  history[replace?'replaceState':'pushState'](null,'','#'+hash);
}
function chapterRoute(b,c,r){return 'read/'+b+'/'+c+(r===null||r===undefined?'':'/'+r);}
enter=function(v){nativeEnter(v);if(v!=='reader')setRoute(v);};
openChapter=async function(id,n,r=null,opts={}){
  const b=byId.get(Number(id))||byId.get(0);
  if(b){n=Math.max(1,Math.min(b.count,Number(n)||1));setRoute(chapterRoute(b.id,n,r));}
  await nativeOpen(id,n,r,opts);
  if(current&&view==='reader')document.title=ref(current.b,current.ch.n,0)+' — Біблія УПЦ КП';
};
markNav=function(){nativeNav();nav.querySelectorAll('[data-tab]').forEach(b=>{b.title=tabs[b.dataset.tab];b.setAttribute('aria-label',b.title);});};
apply=function(){
  nativeApply();
  const root=document.documentElement,black=pref.theme==='amoled';
  root.dataset.amoled=black?'1':'0';if(black)root.dataset.dark='1';
  document.querySelector('meta[name="theme-color"]').content=black?'#000000':root.dataset.dark==='1'?'#17201c':'#faf8f2';
};
if(darkMedia.addEventListener)darkMedia.addEventListener('change',apply);else darkMedia.addListener(apply);
settings=function(){
  nativeSettings();
  const dark=sheet.querySelector('[data-theme="dark"]'),b=document.createElement('button');
  b.dataset.theme='amoled';b.textContent='AMOLED';b.setAttribute('aria-pressed',String(pref.theme==='amoled'));dark.after(b);
};
about=function(){
  nativeAbout();
  const labels=sheet.querySelectorAll('.label');
  for(const el of labels)if(el.textContent==='Версія')el.nextElementSibling.textContent='Вебверсія';
  const p=document.createElement('p');p.className='web-links';
  for(const [href,label] of [['https://github.com/famous37/bibliia-upckp-android/releases/latest','Android'],['https://github.com/famous37/bibliia-upckp-android/issues','Відгуки'],['https://famous37.github.io/kalendar-upckp-android/privacy-bibliia.html','Конфіденційність']]){
    const a=document.createElement('a');a.href=href;a.textContent=label;p.append(a);
  }
  sheet.querySelector('.sheet-body').append(p);
};
async function copyText(text){
  if(navigator.clipboard?.writeText){try{await navigator.clipboard.writeText(text);return true;}catch(_){}}
  const t=document.createElement('textarea');t.value=text;t.className='clipboard-fallback';t.readOnly=true;sheet.append(t);t.select();let ok=false;
  try{ok=document.execCommand('copy');}catch(_){}t.remove();return ok;
}
markOrSend=async function(a){
  if(a==='mark')return nativeMark(a);
  if(!current)return;
  const {b,ch}=current,r=selectedRow,[v,t]=ch.rows[r];
  const clip=t+'\n'+ref(b,ch.n,v)+' · Переклад Патріарха Філарета';
  const url=new URL(location.href);url.hash=chapterRoute(b.id,ch.n,r);
  if(a==='share'&&navigator.share){try{await navigator.share({text:clip,url:url.href});closeSheet();return;}catch(e){if(e.name==='AbortError')return;}}
  const ok=await copyText(a==='share'?clip+'\n'+url.href:clip);
  if(ok){closeSheet();showToast(a==='share'?'Уривок і посилання скопійовано':'Уривок скопійовано');}
  else{const t=document.createElement('textarea');t.className='manual-copy';t.readOnly=true;t.value=a==='share'?clip+'\n'+url.href:clip;sheet.querySelector('.sheet-body').append(t);t.focus();t.select();}
};
function focusMode(on){
  document.documentElement.classList.toggle('focus-mode',on);
  $('focus-mode').setAttribute('aria-pressed',String(on));$('exit-focus').hidden=!on;
}
$('focus-mode').addEventListener('click',()=>{if(view!=='reader')goTab('reader');focusMode(true);});
$('exit-focus').addEventListener('click',()=>focusMode(false));
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&overlay.hidden&&document.documentElement.classList.contains('focus-mode')){e.stopImmediatePropagation();e.preventDefault();focusMode(false);}
},true);
async function restoreRoute(route){
  if(!route||!ready)return;
  routing=true;
  try{
    closeSheet(false);
    if(route.view==='reader'){
      const b=byId.get(route.b);
      if(b)await openChapter(b.id,route.c,route.r,{flash:route.r!==null});
      else await openChapter(place.b,place.c,place.r,{y:place.y});
    }else if(route.view==='scans'){enter('scans');showScans();}
    else goTab(route.view);
  }finally{routing=false;}
}
window.addEventListener('popstate',()=>restoreRoute(decodeRoute()||{view:'reader',b:place.b,c:place.c,r:place.r}));
async function boot(){
  const initial=decodeRoute();
  await start();
  if(!catalog.length)return;
  ready=true;
  if(initial)await restoreRoute(initial);
  const hash=view==='reader'&&current?chapterRoute(current.b.id,current.ch.n,initial?.view==='reader'?initial.r:null):view;
  setRoute(hash,true);
}
boot();
if('serviceWorker' in navigator){
  const controlled=Boolean(navigator.serviceWorker.controller);let reloading=false;
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(controlled&&!reloading){reloading=true;savePlace();location.reload();}});
  navigator.serviceWorker.register('./sw.js').catch(()=>{});
}
