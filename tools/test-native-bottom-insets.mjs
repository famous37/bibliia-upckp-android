// Run on a debuggable build of the same reader/native Activity on real Android WebView.
import assert from 'node:assert/strict';
import WebSocket from 'ws';
import {execFileSync} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const adb=(...args)=>execFileSync('adb',args,{encoding:'utf8',timeout:30000}).trim();
adb('shell','am','start','-W','-n','ua.shlemko.bibliia/.ReaderActivity');
let ws,id=0;
const pending=new Map();
function rejectPending(error){
 for(const p of pending.values()){clearTimeout(p.timer);p.reject(error);}
 pending.clear();
}
async function connect(){
 const pid=adb('shell','pidof','ua.shlemko.bibliia').split(/\s+/)[0];
 assert.ok(pid,'Reader process not running');
 adb('forward','tcp:9222','localabstract:webview_devtools_remote_'+pid);
 const r=await fetch('http://127.0.0.1:9222/json/list',{signal:AbortSignal.timeout(5000)});
 const targets=await r.json();
 const target=targets.find(t=>t.webSocketDebuggerUrl&&t.url.includes('/reader/index.html'));
 assert.ok(target,'Native WebView debugging target unavailable');
 const url=new URL(target.webSocketDebuggerUrl);
 url.hostname='127.0.0.1';url.port='9222';
 const socket=new WebSocket(url,{handshakeTimeout:5000,perMessageDeflate:false});
 ws=socket;
 socket.on('error',e=>{console.error('CDP socket error:',e.message);if(ws===socket)rejectPending(e);});
 socket.on('close',(code,reason)=>{console.error('CDP socket closed:',code,reason.toString());if(ws===socket)rejectPending(Error('CDP closed: '+code));});
 socket.on('message',data=>{const m=JSON.parse(data.toString());if(pending.has(m.id)){const p=pending.get(m.id);pending.delete(m.id);clearTimeout(p.timer);m.error?p.reject(Error(JSON.stringify(m.error))):p.resolve(m.result);}});
 await new Promise((resolve,reject)=>{socket.once('open',resolve);socket.once('error',reject);socket.once('close',code=>reject(Error('CDP closed during handshake: '+code)));});
}
async function evaluate(expression){
 assert.ok(ws?.readyState===WebSocket.OPEN,'CDP connection not open');
 const result=await new Promise((resolve,reject)=>{
  const n=++id;
  const timer=setTimeout(()=>{pending.delete(n);reject(Error('CDP Runtime.evaluate timed out: '+expression.slice(0,100)));},8000);
  pending.set(n,{resolve,reject,timer});
  ws.send(JSON.stringify({id:n,method:'Runtime.evaluate',params:{expression,returnByValue:true,awaitPromise:true}}),error=>{if(error&&pending.has(n)){clearTimeout(timer);pending.delete(n);reject(error);}});
 });
 if(result.exceptionDetails)throw Error(JSON.stringify(result.exceptionDetails));
 return result.result.value;
}
async function until(expr){for(let i=0;i<100;i++){if(await evaluate(expr))return;await sleep(150);}throw Error('Native state timeout: '+expr);}
try{
 let ready=false,lastError;
 // WebView may replace its initial renderer while the local edition is loading.
 // Re-discover the process and page before starting actual assertions.
 for(let i=0;i<18;i++){
  try{
   if(ws?.readyState!==WebSocket.OPEN)await connect();
   ready=!!(await evaluate("!!document.querySelector('.verse') && !!window.BibleAndroid && JSON.parse(BibleAndroid.safeInsets())[1]>0"));
   if(ready)break;
  }catch(e){lastError=e;console.error('CDP readiness attempt',i+1,e.message);ws?.terminate();ws=undefined;}
  await sleep(1000);
 }
 assert.ok(ready,'Native WebView did not become ready: '+(lastError?.message||'missing verse or safe inset'));
 const inset=await evaluate('JSON.parse(BibleAndroid.safeInsets())');console.log('Actual Android safe insets:',inset);
 for(const lang of ['uk','en']){
  if(lang==='en'){await evaluate("document.querySelector('#language-switch').click()");await until("language==='en'&&!switchingLanguage&&!freezing");}
  for(const theme of ['light','dark','amoled']){
   await evaluate("pref.theme="+JSON.stringify(theme)+";apply()");
   for(const dialog of ['about','verse','commentary']){
    if(dialog==='about')await evaluate('about()');
    else if(dialog==='verse')await evaluate('selectVerse(0)');
    else await evaluate("(()=>{const g=commentaryAuthors(commentaryMatches(current.b.id,current.ch.n,0));if(!g.length)throw Error('Missing commentary');showCommentaries(false,g[0].key);})()");
    if(dialog==='commentary'){
     await until("!!document.querySelector('#sheet .work-row')");
     await evaluate("document.querySelector('#sheet .work-row').click()");
     await until("!!document.querySelector('#sheet.reading-sheet .commentary-text')");
    }
    await sleep(250);
    for(const position of [0,.5,1]){
     const m=await evaluate("(()=>{const s=document.querySelector('#sheet'),b=s.querySelector('.sheet-body');b.scrollTop=(b.scrollHeight-b.clientHeight)*"+position+";const safe=JSON.parse(BibleAndroid.safeInsets())[1];return {safe,css:parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--safe-bottom')),viewport:innerHeight,width:innerWidth,sheet:s.getBoundingClientRect().bottom,body:b.getBoundingClientRect().bottom,padding:parseFloat(getComputedStyle(s).paddingBottom),bodyPadding:parseFloat(getComputedStyle(b).paddingBottom),scroll:b.scrollTop,extent:b.scrollHeight-b.clientHeight};})()");
     assert.ok(m.safe>0&&m.css>=m.safe-1,JSON.stringify(m));
     if(m.width<700){const reserve=m.css+Math.min(m.css,8);assert.ok(Math.abs(m.sheet-m.viewport)<=1&&Math.abs(m.body-m.viewport)<=1&&m.padding===0&&m.bodyPadding>=24+reserve-1,JSON.stringify(m));}
     else assert.ok(m.body<=m.viewport-m.css+1,JSON.stringify(m));
     if(position===1)assert.ok(Math.abs(m.scroll-m.extent)<=2,JSON.stringify(m));
    }
    const {writeFileSync}=await import('node:fs');
    writeFileSync('diagnostics/native-'+lang+'-'+theme+'-'+dialog+'.png',execFileSync('adb',['exec-out','screencap','-p'],{maxBuffer:12*1024*1024,timeout:30000}));
    await evaluate('closeSheet()');
   }
  }
 }
 console.log('Native WebView: both languages, three themes, three dialogs, three scroll positions passed');
}finally{ws?.terminate();rejectPending(Error('Test finished'));adb('forward','--remove','tcp:9222');}
