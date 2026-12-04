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
 await p.evaluate(async()=>{await Promise.all(document.getElementById('page').getAnimations().map(a=>a.finished.catch(()=>{})));});
 const before=await p.evaluate(()=>current.ch.rows[currentPosition().r]?.[0]);
 console.log('Source visible verse:',before);
 assert.equal(before,16);
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='en'&&current?.b.id===60&&current?.ch.n===3&&!freezing);
 const after=await p.evaluate(()=>current.ch.rows[currentPosition().r]?.[0]);
 console.log('Target visible verse:',after);
 assert.equal(after,16);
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
 await p.click('[data-tab="fathers"]');
 await p.waitForSelector('.father-author-list');
 const authorRows=p.locator('.father-author-list .father-group');
 assert.equal(await authorRows.count(),3);
 assert.match(await authorRows.filter({hasText:'Іполит'}).textContent(),/II–III ст\./);
 assert.equal(await p.evaluate(()=>commentaryEntries.filter(e=>e.authorId==='hippolytus').reduce((n,e)=>n+e.paragraphs.length,0)),861);
 assert.ok(await p.evaluate(()=>hippolytusMatches(40,1,3).length>0));
 assert.ok(await p.evaluate(()=>commentaryMatches(40,1,3).every(e=>e.authorId!=='hippolytus')));
 assert.match(await authorRows.filter({hasText:'Феофілакт'}).textContent(),/XI–XII ст\./);
 assert.match(await authorRows.filter({hasText:'Золотоустий'}).textContent(),/IV–V ст\./);
 await authorRows.filter({hasText:'Іполит'}).click();
 assert.deepEqual(await p.locator('#father-list .row-title').allTextContents(),['Книга I','Книга II','Книга III','Книга IV']);
 await p.locator('#father-list .father-group').first().click();
 assert.equal(await p.locator('#father-list .work-row').count(),34);
 await p.locator('#father-list .work-row').first().click();
 await p.waitForSelector('.hippolytus-paragraph');
 assert.equal(await p.locator('.hippolytus-number').first().textContent(),'1');
 assert.equal(await p.locator('.hippolytus-paragraph').first().textContent().then(t=>t.includes('Бажаючи')),true);
 assert.ok(!(await p.locator('main').textContent()).includes('остаточна наукова редакція'));
 await p.click('[data-action="father-back"]');
 await p.click('[data-action="father-back"]');
 await p.locator('[data-action="hippolytus-edition"]').click();
 await p.waitForSelector('#sheet-title');
 assert.equal(await p.locator('#sheet-title').textContent(),'Про видання');
 assert.match(await p.locator('#sheet').textContent(),/CC BY 4.0/);
 await p.click('[data-action="close"]');
 await p.click('[data-action="father-back"]');
 await p.waitForSelector('.father-author-list');
 await authorRows.filter({hasText:'Золотоустий'}).click();
 await p.waitForSelector('.father-century');
 assert.equal(await p.locator('.father-century').textContent(),'IV–V ст.');

 // Actual packaged works: seven homilies must follow their published sequence.
 await p.evaluate(()=>{fatherGo('I');fatherGo('Сім слів про багача і Лазаря');});
 await p.waitForSelector('.work-row');
 assert.deepEqual(await p.locator('.work-row .row-title').allTextContents(),['Слово перше','Слово друге','Слово третє','Слово четверте','Слово п’яте','Слово шосте','Слово сьоме']);
 assert.deepEqual(await p.evaluate(()=>['Слово сьоме','Слово перше','Бесіда дев’яносто перша','Бесіда двадцять третя','Бесіда 10','Глава 2'].map(title=>titleOrder({title}))),[7,1,91,23,10,2]);
 await p.evaluate(()=>{fatherBack();fatherBack();});
 await p.click('[data-action="father-back"]');
 await p.waitForSelector('.father-author-list');
 await p.click('[data-tab="books"]');
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='en'&&view==='books');
 assert.equal(await p.locator('h1').textContent(),'Books');
 await p.click('[data-section="app"]');
 assert.equal(await p.locator('#list [data-book]').first().getAttribute('data-book'),'94');
 await p.click('[data-book="94"]');
 await p.waitForFunction(()=>view==='article'&&current?.b.id===94&&!freezing);
 assert.equal(await p.locator('.canon-source').count(),14);
 assert.match(await p.locator('.passage').textContent(),/Author: Vasyl Shlemko/);
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='uk'&&view==='article'&&current?.b.id===94&&!freezing);
 assert.match(await p.locator('.passage').textContent(),/Автор: Василь Шлемко/);
 await p.locator('[data-action="contents"]').first().click();
 await p.waitForFunction(()=>view==='books'&&section==='app');
 assert.equal(await p.locator('#list [data-book]').first().getAttribute('data-book'),'94');
 // All visible toolbar buttons use the same touch area and vertical center.
 for(const width of [320,355,393,768]){
   await p.setViewportSize({width,height:852});
   for(const lang of ['uk','en']){
     if(await p.evaluate(()=>language)!==lang){await p.click('#language-switch');await p.waitForFunction(l=>language===l&&!switchingLanguage,lang);}
     const metrics=await p.evaluate(()=>{
       const buttons=[...document.querySelectorAll('.tools>button')].filter(b=>b.getClientRects().length);
       const rects=buttons.map(b=>{const r=b.getBoundingClientRect();return {w:r.width,h:r.height,y:r.y+r.height/2,l:r.left,r:r.right};});
       const label=document.querySelector('.language-glyph');
       const brand=document.querySelector('.brand').getBoundingClientRect();
       return {rects,font:parseFloat(getComputedStyle(label).fontSize),weight:Number(getComputedStyle(label).fontWeight),label:label.textContent,brandRight:brand.right,viewport:innerWidth};
     });
     const a=metrics.rects[0];
     assert.ok(a.w>=44&&a.h>=44);
     assert.ok(metrics.rects.every(r=>Math.abs(r.w-a.w)<1&&Math.abs(r.h-a.h)<1&&Math.abs(r.y-a.y)<1&&r.r<=width+1));
     assert.ok(metrics.font>=17);
     assert.equal(metrics.weight,500);
     const sameTypography=await p.evaluate(()=>{
       const a=getComputedStyle(document.querySelector('#language-switch .toolbar-letter'));
       const b=getComputedStyle(document.querySelector('#appearance .toolbar-letter'));
       return ['fontFamily','fontSize','fontWeight','letterSpacing','lineHeight','color'].every(k=>a[k]===b[k]);
     });
     assert.ok(sameTypography,'Language and font controls must share typography');
     assert.equal(await p.locator('#appearance').getAttribute('aria-label'),lang==='en'?'Reading appearance':'Вигляд читання');
     assert.equal(await p.locator('#about').getAttribute('aria-label'),lang==='en'?'About':'Про застосунок');
     assert.equal(metrics.label,lang==='uk'?'UA':'EN');
     assert.ok(metrics.brandRight<=a.l+1,'Brand overlaps toolbar at '+width+'px');
   }
 }
 assert.deepEqual(errors,[]);
 console.log('Bilingual reader, seamless chapter navigation, selection citation and shared About passed');
}finally{await browser?.close();server.kill();}
