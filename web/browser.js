'use strict';
const nativeEnter=enter,nativeOpen=openChapter,nativeMark=markOrSend,nativeAbout=about,nativeApply=apply;
let routing=false,ready=false;
function decodeRoute(){
 const [path,query='']=location.hash.slice(1).split('?');
 const lang=new URLSearchParams(query).get('lang')==='en'?'en':'uk';
 const m=/^read\/(\d+)\/(\d+)(?:\/(\d+))?$/.exec(path);
 if(m)return {view:'reader',b:+m[1],c:+m[2],r:m[3]===undefined?null:+m[3],lang};
 return ['books','search','saved','fathers'].includes(path)?{view:path,lang:path==='fathers'?'uk':lang}:null;
}
function languageRoute(hash){return hash+'?lang='+language;}
function setRoute(hash,replace=false){const next='#'+languageRoute(hash);if(ready&&!routing&&location.hash!==next)history[replace?'replaceState':'pushState'](null,'',next);}
function chapterRoute(b,c,r){return 'read/'+b+'/'+c+(r==null?'':'/'+r);}
enter=function(v){nativeEnter(v);if(['books','search','saved','fathers'].includes(v))setRoute(v);};
openChapter=async function(id,n,r=null,opts={}){
 const b=byId.get(Number(id))||byId.get(0);if(b){n=Math.max(1,Math.min(b.count,Number(n)||1));setRoute(chapterRoute(b.id,n,r));}
 await nativeOpen(id,n,r,opts);
 if(current&&['reader','article'].includes(view))document.title=ref(current.b,current.ch.n,0)+' — '+tr('Біблія','Bible');
};
apply=function(){nativeApply();document.querySelector('meta[name="theme-color"]').content=document.documentElement.dataset.theme==='amoled'?'#000000':document.documentElement.dataset.dark==='1'?'#17201c':'#faf8f2';};
if(darkMedia.addEventListener)darkMedia.addEventListener('change',apply);else darkMedia.addListener(apply);
about=function(){
 nativeAbout();const p=document.createElement('p');p.className='web-links';
 for(const [href,label] of [['https://github.com/famous37/bibliia-upckp-android/releases/latest','Android'],['https://github.com/famous37/bibliia-upckp-android/issues',tr('Відгуки','Feedback')]]){const a=document.createElement('a');a.href=href;a.textContent=label;p.append(a);}
 sheet.querySelector('.sheet-body').append(p);
};
async function copyText(text){
 if(navigator.clipboard?.writeText){try{await navigator.clipboard.writeText(text);return true;}catch(_){}}
 const t=document.createElement('textarea');t.value=text;t.className='clipboard-fallback';t.readOnly=true;sheet.append(t);t.select();let ok=false;try{ok=document.execCommand('copy');}catch(_){}t.remove();return ok;
}
markOrSend=async function(a){
 if(a==='mark')return nativeMark(a);
 if(!current)return;
 const {b,ch}=current,r=selectedRow,[v,t]=ch.rows[r],clip=t+'\n'+ref(b,ch.n,v)+(b.id===CANON_ARTICLE_ID?' · '+ch.author:b.section==='app'?'':' · '+editionName(b));
 const url=new URL(location.href);url.hash=languageRoute(chapterRoute(b.id,ch.n,r));
 if(a==='share'&&navigator.share){try{await navigator.share({text:clip,url:url.href});closeSheet();return;}catch(e){if(e.name==='AbortError')return;}}
 const value=a==='share'?clip+'\n'+url.href:clip;
 if(await copyText(value)){closeSheet();showToast('Уривок скопійовано');}
 else{const t=document.createElement('textarea');t.className='manual-copy';t.readOnly=true;t.value=value;sheet.querySelector('.sheet-body').append(t);t.focus();t.select();}
};
async function restoreRoute(route){
 if(!route||!ready)return;
 if(route.lang&&route.lang!==language){savePlace();put('language',route.lang);location.reload();return;}
 routing=true;
 try{closeSheet(false);if(focusReading)setFocusReading(false);
 if(route.view==='reader'){const b=byId.get(route.b);if(b)await openChapter(b.id,route.c,route.r,{flash:route.r!==null});else await openChapter(place.b,place.c,place.r,{y:place.y});}
 else goTab(route.view);
 }finally{routing=false;}
}
window.addEventListener('popstate',()=>restoreRoute(decodeRoute()||{view:'reader',b:place.b,c:place.c,r:place.r,lang:language}));
async function boot(){
 const initial=decodeRoute();
 if(initial?.lang)put('language',initial.lang);
 await start();if(!catalog.length)return;ready=true;
 if(initial)await restoreRoute(initial);
 setRoute(['reader','article'].includes(view)&&current?chapterRoute(current.b.id,current.ch.n,initial?.view==='reader'?initial.r:null):view,true);
}
boot();
if('serviceWorker' in navigator){
 const controlled=Boolean(navigator.serviceWorker.controller);let reloading=false,registration=null,lastCheck=0;
 navigator.serviceWorker.addEventListener('controllerchange',()=>{if(controlled&&!reloading){reloading=true;savePlace();location.reload();}});
 async function checkUpdate(force=false){
  if(!registration||!navigator.onLine||(!force&&Date.now()-lastCheck<60000))return;
  lastCheck=Date.now();
  try{await registration.update();}catch(_){}
 }
 navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'}).then(r=>{registration=r;checkUpdate(true);}).catch(()=>{});
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)checkUpdate();});
 window.addEventListener('online',()=>checkUpdate(true));
 window.addEventListener('focus',()=>checkUpdate());
}
