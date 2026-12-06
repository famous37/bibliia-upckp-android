// Run on a debuggable build of the same reader/native Activity on real Android WebView.
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const adb=(...args)=>execFileSync('adb',args,{encoding:'utf8',timeout:30000}).trim();
adb('shell','am','start','-W','-n','ua.shlemko.bibliia/.ReaderActivity');
let targets=[];
for(let i=0;i<60;i++){
 try{
  const pid=adb('shell','pidof','ua.shlemko.bibliia').split(/\s+/)[0];
  if(pid){adb('forward','tcp:9222','localabstract:webview_devtools_remote_'+pid);
   const r=await fetch('http://127.0.0.1:9222/json/list');targets=await r.json();
   if(targets.some(t=>t.webSocketDebuggerUrl&&t.url.includes('/reader/index.html')))break;}
 }catch{}
 await sleep(500);
}
const target=targets.find(t=>t.webSocketDebuggerUrl&&t.url.includes('/reader/index.html'));
assert.ok(target,'Native WebView debugging target unavailable');
const ws=new WebSocket(target.webSocketDebuggerUrl);
await new Promise((resolve,reject)=>{ws.onopen=resolve;ws.onerror=reject;});
let id=0;const pending=new Map();
ws.onmessage=e=>{const m=JSON.parse(e.data);if(pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);m.error?p.reject(m.error):p.resolve(m.result);}};
async function evaluate(expression){
 const result=await new Promise((resolve,reject)=>{const n=++id;pending.set(n,{resolve,reject});ws.send(JSON.stringify({id:n,method:'Runtime.evaluate',params:{expression,returnByValue:true,awaitPromise:true}}));});
 if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));
 return result.result.value;
}
async function until(expr){for(let i=0;i<100;i++){if(await evaluate(expr))return;await sleep(150);}throw Error('Native state timeout: '+expr);}
try{
 await until("!!document.querySelector('.verse') && !!window.BibleAndroid && JSON.parse(BibleAndroid.safeInsets())[1]>0");
 const inset=await evaluate('JSON.parse(BibleAndroid.safeInsets())');console.log('Actual Android safe insets:',inset);
 for(const lang of ['uk','en']){
  if(lang==='en'){await evaluate("document.querySelector('#language-switch').click()");await until("language==='en'&&!switchingLanguage&&!freezing");}
  for(const theme of ['light','dark','amoled']){
   await evaluate("pref.theme="+JSON.stringify(theme)+";apply()");
   for(const dialog of ['about','verse','commentary']){
    if(dialog==='about')await evaluate('about()');
    else if(dialog==='verse')await evaluate('selectVerse(0)');
    else await evaluate("showCommentaries(); const g=commentaryAuthors(commentaryMatches(current.b.id,current.ch.n,0)); showCommentaries(false,g[0].key);");
    if(dialog==='commentary'){
     await until("!!document.querySelector('#sheet .work-row')");
     await evaluate("document.querySelector('#sheet .work-row').click()");
     await until("!!document.querySelector('#sheet.reading-sheet .commentary-text')");
    }
    await sleep(250);
    for(const position of [0,.5,1]){
     const m=await evaluate("(()=>{const s=document.querySelector('#sheet'),b=s.querySelector('.sheet-body');b.scrollTop=(b.scrollHeight-b.clientHeight)*"+position+";const safe=JSON.parse(BibleAndroid.safeInsets())[1];return {safe,css:parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--safe-bottom')),viewport:innerHeight,width:innerWidth,sheet:s.getBoundingClientRect().bottom,body:b.getBoundingClientRect().bottom,padding:parseFloat(getComputedStyle(s).paddingBottom),scroll:b.scrollTop,extent:b.scrollHeight-b.clientHeight};})()");
     assert.ok(m.safe>0&&m.css>=m.safe-1,JSON.stringify(m));
     if(m.width<700){const reserve=m.css+Math.min(m.css,8);assert.ok(Math.abs(m.sheet-m.viewport)<=1&&m.body<=m.viewport-reserve+1&&Math.abs(m.padding-reserve)<=1,JSON.stringify(m));}
     else assert.ok(m.body<=m.viewport-m.css+1,JSON.stringify(m));
     if(position===1)assert.ok(Math.abs(m.scroll-m.extent)<=2,JSON.stringify(m));
    }
    execFileSync('adb',['exec-out','screencap','-p'],{encoding:'buffer',timeout:30000,maxBuffer:12*1024*1024}).length;
    const {writeFileSync}=await import('node:fs');
    writeFileSync('diagnostics/native-'+lang+'-'+theme+'-'+dialog+'.png',execFileSync('adb',['exec-out','screencap','-p'],{maxBuffer:12*1024*1024,timeout:30000}));
    await evaluate('closeSheet()');
   }
  }
 }
 console.log('Native WebView: both languages, three themes, three dialogs, three scroll positions passed');
}finally{ws.close();adb('forward','--remove','tcp:9222');}
