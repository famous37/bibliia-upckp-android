import { chromium } from 'playwright';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
const server=spawn('python3',['-m','http.server','8765','--bind','127.0.0.1','--directory','app/src/main/assets/reader'],{stdio:'ignore'});
let browser;
try{
 browser=await chromium.launch({headless:true});
 const p=await browser.newPage({viewport:{width:393,height:852}});
 const errors=[];p.on('pageerror',e=>errors.push(e.message));
 for(let i=0;i<20;i++){try{await p.goto('http://127.0.0.1:8765/index.html');break;}catch(e){if(i===19)throw e;await new Promise(r=>setTimeout(r,250));}}
 await p.waitForFunction(()=>document.querySelector('.passage .words'));
 await p.evaluate(()=>openChapter(60,3));
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing);
 await p.evaluate(()=>{const i=current.ch.rows.findIndex(([v])=>v===16);return openChapter(60,3,i);});
 await p.waitForFunction(()=>!freezing);
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='en'&&current?.b.id===60&&current?.ch.n===3&&!freezing);
 assert.equal(await p.locator('[data-tab="fathers"]').count(),0);
 assert.equal(await p.locator('#copy-selection').count(),0);
 await p.evaluate(()=>{const words=document.querySelectorAll('.passage .words');const r=document.createRange();r.setStart(words[1].firstChild,0);r.setEnd(words[3].firstChild,5);const s=getSelection();s.removeAllRanges();s.addRange(r);});
 const quote=await p.evaluate(()=>window.copySelectionWithSource());
 assert.match(quote,/John 3:2–4 · American Standard Version Byzantine Text/);
 const clip=await p.evaluate(()=>{const data=new DataTransfer();document.dispatchEvent(new ClipboardEvent('copy',{clipboardData:data,cancelable:true}));return data.getData('text/plain');});
 assert.equal(clip,quote);
 await p.click('#about');
 await p.waitForSelector('#sheet-title');
 assert.equal(await p.locator('#sheet-title').textContent(),'About');
 assert.match(await p.locator('#sheet').textContent(),/Ukrainian edition.*English edition.*Developer/s);
 await p.click('[data-action="close"]');
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='uk'&&current?.b.id===60&&current?.ch.n===3&&!freezing);
 assert.equal(await p.locator('[data-tab="fathers"]').count(),1);
 await p.click('[data-tab="books"]');
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='en'&&view==='books');
 assert.equal(await p.locator('h1').textContent(),'Books');
 assert.deepEqual(errors,[]);
 console.log('Bilingual reader, seamless chapter navigation, selection citation and shared About passed');
}finally{await browser?.close();server.kill();}
