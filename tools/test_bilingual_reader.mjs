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
 // Both languages share the same canonical group sequence. English source-only
 // divisions stay available and are assigned to their corresponding groups.
 await p.click('[data-tab="books"]');
 await p.click('[data-section="old"]');
 assert.deepEqual(await p.locator('#list > .label').allTextContents(),['Pentateuch','Historical Books','Wisdom Books','Major Prophets','Minor Prophets']);
 assert.equal(await p.locator('#list [data-book]').count(),52);
 const groups=await p.evaluate(()=>Object.fromEntries(catalog.filter(b=>b.section==='old').map(b=>[b.id,b.group])));
 assert.equal(groups[102],groups[14]);
 assert.equal(groups[100],groups[40]);
 await p.click('[data-section="new"]');
 assert.deepEqual(await p.locator('#list > .label').allTextContents(),['The Holy Gospels','Historical Book','Catholic Epistles','Pauline Epistles','Prophetic Book']);
 assert.equal(await p.locator('#list [data-book]').count(),27);
 await p.fill('#filter','Nehemiah');
 assert.equal(await p.locator('#list [data-book="15"]').count(),1);
 await p.fill('#filter','');
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='uk'&&view==='books');
 await p.click('[data-section="old"]');
 assert.equal(await p.locator('#list > .label').count(),5);
 assert.equal(await p.locator('#list [data-book]').count(),50);
 await p.click('[data-section="new"]');
 assert.equal(await p.locator('#list > .label').count(),5);
 assert.equal(await p.locator('#list [data-book]').count(),27);
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='en'&&view==='books');
 await p.click('[data-tab="reader"]');
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing);

 assert.ok(await p.locator('details.notes summary').count());
 await p.evaluate(()=>openChapter(13,11));
 await p.waitForFunction(()=>current?.b.id===13&&current?.ch.n===11&&!freezing);
 await p.locator('details.notes summary').click();
 const compact=p.locator('details.notes .compact-notes');
 assert.equal(await compact.count(),1);
 assert.match(await compact.textContent(),/\[1\]\s*2 Sam\. 5:1/);
 assert.doesNotMatch(await compact.textContent(),/\(2 Kingdoms\)/);
 assert.equal(await compact.locator('[data-bible-ref="10:5:1:1"]').count(),1);
 assert.ok(await compact.locator('.inline-note-group').count()>5);
 assert.ok(await compact.evaluate(el=>[...el.querySelectorAll('.inline-note-group')].every(n=>getComputedStyle(n).display==='inline'&&getComputedStyle(n).borderBottomWidth==='0px')));
 for(const width of [320,393,768]){
   await p.setViewportSize({width,height:852});
   assert.ok(await compact.evaluate(el=>el.scrollWidth<=el.clientWidth+1));
 }
 await p.setViewportSize({width:393,height:852});
 await p.evaluate(()=>openChapter(60,3));
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing);
 await p.evaluate(()=>selectVerse(current.ch.rows.findIndex(([v])=>v===16)));
 assert.match(await p.locator('#sheet .verse-note-links').textContent(),/Notes and cross-references/);
 assert.ok(await p.locator('#sheet [data-bible-ref="60:6:40:40"]').count());
 await p.locator('#sheet [data-bible-ref="60:6:40:40"]').click();
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===6&&!freezing);
 assert.equal(await p.locator('.reference-origin').textContent(),'To notes');
 await p.locator('.reference-return').click();
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing&&!overlay.hidden);
 assert.ok(await p.locator('#sheet [data-bible-ref="60:6:40:40"]').count());
 await p.click('[data-action="close"]');
 assert.match(await p.locator('[data-turn="-1"]').getAttribute('aria-label'),/^Previous: /);
 assert.match(await p.locator('[data-turn="1"]').getAttribute('aria-label'),/^Next: /);
 assert.equal(await p.locator('[data-tab="fathers"]').count(),1);
 assert.deepEqual(await p.evaluate(()=>[...new Set(commentaryEntries.map(e=>e.authorId))].sort()),['chrysostom','jerome']);
 assert.ok(await p.evaluate(()=>commentaryMatches(60,3,16).some(e=>e.authorId==='chrysostom')));
 assert.ok(await p.evaluate(()=>commentaryMatches(0,1,4).some(e=>e.authorId==='chrysostom')));
 assert.ok(await p.evaluate(()=>commentaryMatches(0,1,1).some(e=>e.authorId==='jerome')));
 await p.evaluate(()=>openChapter(0,1));
 await p.waitForFunction(()=>current?.b.id===0&&current?.ch.n===1&&!freezing);
 assert.equal(await p.locator('[data-action="chapter-commentary"]').count(),1);
 await p.evaluate(()=>selectVerse(current.ch.rows.findIndex(([v])=>v===4)));
 assert.equal(await p.locator('#sheet [data-action="verse-commentary"]').count(),1);
 assert.equal(await p.locator('#sheet [data-action="chapter-from-verse"], #sheet [data-action="chapter-commentary"]').count(),0);
 assert.equal(await p.locator('.hero + [data-action="chapter-commentary"]').count(),1);
 await p.locator('#sheet [data-action="verse-commentary"]').click();
 await p.locator('#sheet [data-action="commentary-author:chrysostom"]').click();
 if(await p.locator('#sheet .work-row').count())await p.locator('#sheet .work-row').first().click();
 await p.waitForSelector('#sheet .commentary-text');
 assert.match(await p.locator('#sheet .commentary-text').textContent(),/Maker of all things/);
 assert.ok(await p.locator('#sheet [data-bible-ref="0:1:3:5"]').count());
 await p.click('[data-action="close"]');
 await p.evaluate(()=>openChapter(60,3));
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing);
 assert.ok(await p.evaluate(()=>commentaryMatches(61,5).some(e=>e.authorId==='jerome')));
 assert.equal(await p.evaluate(()=>commentaryMatches(40,1,1).some(e=>e.authorId==='hippolytus')),false);
 assert.equal(await p.evaluate(()=>commentaryMatches(40,2).some(e=>e.authorId==='hippolytus')),false);
 await p.click('[data-tab="fathers"]');
 await p.waitForSelector('.father-author-list');
 assert.equal(await p.locator('.father-author-list .father-group').count(),2);
 assert.deepEqual(await p.locator('.father-author-list .row-title').allTextContents(),['St John Chrysostom','St Jerome of Stridon']);
 assert.equal(await p.locator('#father-query').count(),1);
 assert.equal(await p.locator('#father-list').count(),1);
 await p.locator('#father-query').fill('Homilies on John');
 assert.ok(await p.locator('#father-list .work-row').count()>0);
 assert.equal(await p.locator('.father-author-list').isVisible(),false);
 await p.locator('#father-query').fill('');
 assert.equal(await p.locator('#father-list .work-row').count(),0);
 assert.equal(await p.locator('.father-author-list').isVisible(),true);
 await p.locator('.father-author-list .father-group').filter({hasText:'John Chrysostom'}).click();
 assert.ok(await p.locator('.father-section').filter({hasText:'New Testament'}).count());
 await p.locator('#father-list .father-group').filter({hasText:'Homilies on John'}).click();
 await p.locator('#father-list .work-row').first().click();
 await p.waitForSelector('.commentary-text');
 assert.ok((await p.locator('.commentary-text').textContent()).length>500);
 const firstPath=await p.evaluate(()=>fatherPath.slice());
 assert.ok(await p.evaluate(()=>linkifyRefs('John 3:16',{entry:commentaryEntries.find(e=>e.authorId==='chrysostom')}).includes('data-bible-ref="60:3:16:16"')));
 assert.equal(await p.evaluate(()=>linkifyRefs('Psalm 40:6',{entry:{}}).includes('data-bible-ref')),false);
 await p.locator('.father-turn').last().click();
 assert.notDeepEqual(await p.evaluate(()=>fatherPath.slice()),firstPath);
 await p.click('[data-action="father-back"]');
 assert.ok(await p.locator('#father-list .work-row').count()>0);
 await p.click('[data-tab="reader"]');
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing);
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
 assert.match(await p.locator('#sheet').textContent(),/eight-pointed Orthodox cross.*footrest.*repentant thief/s);
 assert.equal(await p.locator('.info-section .bible-ref-link').count(),3);
 await p.locator('.info-section .bible-ref-link[data-bible-ref="60:19:19:19"]').click();
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===19&&!freezing);
 assert.equal(await p.locator('.reference-origin').textContent(),'To information');
 await p.locator('.reference-return').click();
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing&&!overlay.hidden&&document.querySelector('#sheet-title')?.textContent==='About');
 assert.equal(await p.locator('.info-section h3').count(),5);
 assert.match(await p.locator('#sheet').textContent(),/John Chrysostom.*Jerome of Stridon/s);
 await p.click('[data-action="sources"]');
 assert.equal(await p.locator('#sheet-title').textContent(),'Sources');
 assert.doesNotMatch(await p.locator('#sheet').textContent(),/Hippolytus of Rome/);
 assert.match(await p.locator('#sheet').textContent(),/Jerome editions/);
 assert.equal(await p.locator('[data-action="about-back"]').count(),1);
 assert.equal(await p.locator('.sheet-head [data-action="about-back"]').count(),1);
 await p.click('[data-action="about-back"]');
 await p.click('[data-action="privacy"]');
 assert.equal(await p.locator('#sheet-title').textContent(),'Privacy policy');
 assert.equal(await p.locator('.sheet-head [data-action="about-back"]').count(),1);
 await p.evaluate(()=>window.readerBack());
 assert.equal(await p.locator('#sheet-title').textContent(),'About');
 await p.click('[data-action="close"]');
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='uk'&&current?.b.id===60&&current?.ch.n===3&&!freezing);
 assert.equal(await p.locator('[data-tab="fathers"]').count(),1);
 assert.match(await p.locator('[data-turn="-1"]').getAttribute('aria-label'),/^Назад: /);
 assert.match(await p.locator('[data-turn="1"]').getAttribute('aria-label'),/^Далі: /);
 await p.click('[data-tab="fathers"]');
 await p.waitForSelector('.father-author-list');
 const authorRows=p.locator('.father-author-list .father-group');
 assert.equal(await authorRows.count(),3);
 assert.equal(await p.locator('#father-query').count(),1);
 await p.locator('#father-query').fill('Тертуліан');
 assert.ok(await p.locator('#father-list .work-row').count()>0);
 assert.equal(await p.locator('.father-author-list').isVisible(),false);
 await p.locator('#father-query').fill('');
 assert.equal(await authorRows.count(),3);
 assert.equal(await p.locator('.father-author-list').isVisible(),true);
 assert.deepEqual(await p.evaluate(()=>[...new Set(commentaryEntries.map(e=>e.authorId))].sort()),['chrysostom','hippolytus','tertullian']);
 assert.ok(await p.evaluate(()=>commentaryMatches(60,3,5).some(e=>e.authorId==='tertullian'&&directCommentary(e,60,3,5))));
 assert.ok(await p.evaluate(()=>commentaryEntries.some(e=>e.authorId==='tertullian'&&e.biblicalParallels.some(r=>r.evidence==='source-note'&&r.contextEnd-r.contextStart>1))));
 assert.ok(await p.evaluate(()=>commentaryMatches(61,5,39).some(e=>e.authorId==='tertullian'&&e.cycleTitle==='Про терпіння')));
 assert.ok(await p.evaluate(()=>commentaryEntries.filter(e=>e.authorId==='tertullian').every(e=>e.biblicalParallels.length&&e.biblicalParallels.every(r=>r.contextStart<=r.paragraph&&r.paragraph<r.contextEnd&&r.contextEnd<=e.paragraphs.length)&&new Set(e.biblicalParallels.flatMap(r=>Array.from({length:r.contextEnd-r.contextStart},(_,i)=>i+r.contextStart))).size===e.paragraphs.length)));
 assert.match(await authorRows.filter({hasText:'Тертуліан'}).textContent(),/II–III ст\./);
 assert.ok(await p.evaluate(()=>commentaryEntries.filter(e=>e.authorId==='tertullian').length>100));
 assert.ok(await p.evaluate(()=>commentaryMatches(74,1,27).some(e=>e.authorId==='tertullian')));
 assert.ok(await p.evaluate(()=>commentaryMatches(61,5,44).some(e=>e.authorId==='tertullian'&&directCommentary(e,61,5,44))));
 assert.ok(await p.evaluate(()=>commentaryMatches(74,1,27).filter(e=>e.authorId==='tertullian').every(e=>!directCommentary(e,74,1,27))));
 await authorRows.filter({hasText:'Тертуліан'}).click();
 await p.waitForSelector('#father-list .father-group');
 await p.locator('#father-list .father-group').filter({hasText:'До Скапули'}).click();
 await p.locator('#father-list .work-row').filter({hasText:'5:44'}).first().click();
 await p.waitForSelector('.commentary-text');
 assert.ok((await p.locator('.commentary-passage').allTextContents()).some(s=>s.includes('5:44')));
 await p.click('[data-action="father-back"]');
 await p.click('[data-action="father-back"]');
 await p.click('[data-action="father-back"]');
 await p.waitForSelector('.father-author-list');
 assert.match(await authorRows.filter({hasText:'Іполит'}).textContent(),/II–III ст\./);
 assert.equal(await p.evaluate(()=>commentaryEntries.filter(e=>e.authorId==='hippolytus').reduce((n,e)=>n+e.paragraphs.length,0)),861);
 assert.ok(await p.evaluate(()=>commentaryMatches(40,1,3).some(e=>e.authorId==='hippolytus')));
 const genesis22=await p.evaluate(()=>commentaryMatches(0,1,22).filter(e=>e.authorId==='chrysostom'&&directCommentary(e,0,1,22)).map(e=>({id:e.id,title:e.title,authorId:e.authorId})));
 console.log('Genesis 1:22 direct matches:',JSON.stringify(genesis22));
 assert.ok(genesis22.length>0,'Genesis 1:22 must have a direct Chrysostom match');
 assert.ok(await p.evaluate(()=>commentaryEntries.filter(e=>e.authorId==='chrysostom').some(e=>e.biblicalParallels?.length)));
 const indexed=await p.evaluate(()=>commentaryMatches(0,2).filter(e=>e.authorId==='hippolytus').flatMap(e=>hippolytusSections(e,0,2).map(x=>x.p.section)));
 assert.deepEqual(indexed,['1.18.1','1.18.4','1.18.7','1.18.8','1.18.9','1.18.10','1.18.11','2.27.8','4.23.4']);
 assert.deepEqual(await p.evaluate(()=>commentaryMatches(0,2,2).filter(e=>e.authorId==='hippolytus').flatMap(e=>hippolytusSections(e,0,2,2).map(x=>[x.p.section,hippolytusRelations(x.refs)]))),[['4.23.4','Алюзія']]);
 assert.equal(await p.evaluate(()=>commentaryMatches(0,2,1).some(e=>e.authorId==='hippolytus')),false);
 assert.equal(await authorRows.filter({hasText:'Феофілакт'}).count(),0);
 assert.ok(await p.evaluate(()=>commentaryEntries.filter(e=>e.authorId==='chrysostom'&&checkedRanges(e).length).every(e=>passageLabel(e).includes('Тлумачення:'))));
 assert.match(await authorRows.filter({hasText:'Золотоустий'}).textContent(),/IV–V ст\./);
 await authorRows.filter({hasText:'Іполит'}).click();
 assert.deepEqual(await p.locator('#father-list .row-title').allTextContents(),['Книга I','Книга II','Книга III','Книга IV']);
 await p.locator('#father-list .father-group').first().click();
 assert.equal(await p.locator('#father-list .work-row').count(),34);
 await p.locator('#father-list .work-row').first().click();
 await p.waitForSelector('.hippolytus-paragraph');
 assert.ok(await p.locator('.commentary-passage').count()>0);
 assert.equal(await p.locator('.hippolytus-number').first().textContent(),'1');
 assert.equal(await p.locator('.hippolytus-paragraph').first().textContent().then(t=>t.includes('Бажаючи')),true);
 assert.ok(!(await p.locator('main').textContent()).includes('остаточна наукова редакція'));
 await p.click('[data-action="father-back"]');
 await p.click('[data-action="father-back"]');
 assert.equal(await p.locator('[data-action="hippolytus-edition"]').count(),0);
 await p.click('[data-action="father-back"]');
 await p.waitForSelector('.father-author-list');
 await p.click('#about');
 assert.equal(await p.locator('#sheet-title').textContent(),'Про застосунок');
 assert.match(await p.locator('#sheet').textContent(),/Восьмикінцевий православний хрест.*підніжжя.*розбійника, який покаявся/s);
 assert.equal(await p.locator('.info-section .bible-ref-link').count(),3);
 await p.locator('.info-section .bible-ref-link[data-bible-ref="59:23:39:43"]').click();
 await p.waitForFunction(()=>current?.b.id===59&&current?.ch.n===23&&!freezing);
 assert.equal(await p.locator('.reference-origin').textContent(),'До інформації');
 assert.equal(await p.locator('.flash').count(),5);
 await p.locator('.reference-return').click();
 await p.waitForFunction(()=>view==='fathers'&&!overlay.hidden&&document.querySelector('#sheet-title')?.textContent==='Про застосунок');
 for(const [width,height] of [[320,568],[393,852],[852,393]]){
   await p.setViewportSize({width,height});
   const info=await p.evaluate(()=>{const panel=sheet.getBoundingClientRect(),body=sheet.querySelector('.sheet-body');body.scrollTop=body.scrollHeight;return {top:panel.top,bottom:panel.bottom,width:body.clientWidth,scrollWidth:body.scrollWidth,end:body.scrollTop+body.clientHeight>=body.scrollHeight-2};});
   assert.ok(info.top>=0&&info.bottom<=height+1&&info.scrollWidth<=info.width+1&&info.end,JSON.stringify(info));
 }
 await p.setViewportSize({width:393,height:852});
 assert.match(await p.locator('#sheet').textContent(),/Іполит Римський.*Даниїла, 4 книги.*Іоан Золотоустий.*Єронім Стридонський/s);
 await p.click('[data-action="sources"]');
 assert.equal(await p.locator('#sheet-title').textContent(),'Джерела');
 assert.match(await p.locator('#sheet').textContent(),/Patristic Text Archive.*CC BY 4.0/s);
 assert.doesNotMatch(await p.locator('#sheet').textContent(),/попередн[яь]|верифікац|критичний апарат|Ліцензія цифрового джерела/i);
 assert.equal(await p.locator('[data-action="hippolytus-source"]').count(),1);
 assert.equal(await p.locator('[data-action="hippolytus-license"]').count(),1);
 await p.click('[data-action="close"]');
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
 // Verify the original reported missing verse and clean menu.
 await p.evaluate(()=>openChapter(0,1));
 await p.waitForFunction(()=>current?.b.id===0&&current?.ch.n===1&&!freezing);
 await p.evaluate(()=>selectVerse(current.ch.rows.findIndex(([v])=>v===22)));
 assert.equal(await p.locator('[data-action="verse-commentary"]').textContent().then(t=>t.trim()),'Тлумачення вірша');
 assert.equal(await p.locator('#sheet [data-action="chapter-from-verse"], #sheet [data-action="chapter-commentary"]').count(),0);
 assert.doesNotMatch(await p.locator('#sheet').textContent(),/індексовано/i);
 await p.click('[data-action="close"]');
 // Verify actual Filaret notes, inherited book names, verse-specific links and exact return.
 assert.ok(await p.evaluate(()=>referenceTargets.has('uk')&&referenceTargets.has('en')));
 assert.equal(await p.evaluate(()=>refTarget(60,3,999,999)),false);
 assert.equal(await p.evaluate(()=>refTarget(60,3,16,16)),true);
 await p.evaluate(()=>openChapter(60,3));
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing);
 await p.evaluate(()=>selectVerse(current.ch.rows.findIndex(([v])=>v===16)));
 assert.ok(await p.locator('#sheet .verse-note-links [data-bible-ref="60:6:40:40"]').count());
 await p.locator('#sheet [data-bible-ref="60:6:40:40"]').click();
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===6&&!freezing);
 assert.equal(await p.locator('.flash .num').first().textContent(),'40');
 assert.match(await p.locator('.reference-destination').textContent(),/6:40/);
 // Linked verse placement and a common scrolling-chrome transition.
 const anchor=await p.evaluate(()=>{
   const verse=document.querySelector('.flash'),r=verse.getBoundingClientRect(),style=getComputedStyle(verse);
   const surfaces=['#reader-chrome','#nav'].map(s=>getComputedStyle(document.querySelector(s)).transitionDuration);
   return {top:r.top,edge:readingTop(),bottom:r.bottom,nav:document.querySelector('#nav').getBoundingClientRect().top,outline:style.outlineStyle,shadow:style.boxShadow,surfaces};
 });
 assert.ok(anchor.top>=anchor.edge+10&&anchor.bottom<=anchor.nav&&anchor.outline==='none'&&anchor.shadow.includes('inset'),JSON.stringify(anchor));
 assert.ok(anchor.surfaces.every(s=>s===anchor.surfaces[0]),JSON.stringify(anchor.surfaces));
 for(const [width,height] of [[320,568],[393,852],[852,393]]){
   await p.setViewportSize({width,height});
   const bounds=await p.evaluate(()=>{
     const box=s=>document.querySelector(s).getBoundingClientRect();
     const top=box('.top'),bar=box('.reference-bar'),main=box('#main'),nav=box('#nav');
     return {top:top.bottom,barTop:bar.top,barBottom:bar.bottom,barHeight:bar.height,readingTop:readingTop(),paddingTop:parseFloat(getComputedStyle(page).paddingTop),paddingBottom:parseFloat(getComputedStyle(page).paddingBottom),navTop:nav.top,navBottom:nav.bottom,width:document.documentElement.scrollWidth,close:box('.reference-dismiss').width,chrome:getComputedStyle(document.querySelector('#reader-chrome')).backgroundColor,navChrome:getComputedStyle(document.querySelector('#nav')).backgroundColor};
   });
   assert.ok(bounds.top<=bounds.barTop+1&&Math.abs(bounds.barBottom-bounds.readingTop)<=1&&bounds.paddingTop>=bounds.barBottom&&bounds.paddingBottom>=bounds.navBottom-bounds.navTop&&bounds.navBottom<=height+1&&bounds.width<=width+1&&bounds.close>=44&&bounds.barHeight<=46,JSON.stringify(bounds));
   assert.match(bounds.chrome,/^rgba\(/);assert.match(bounds.navChrome,/^rgba\(/);
    const layers=await p.evaluate(()=>{
      const header=document.querySelector('#reader-chrome'),top=document.querySelector('.top'),bar=document.querySelector('.reference-bar'),nav=document.querySelector('#nav');
      const style=e=>getComputedStyle(e),h=header.getBoundingClientRect(),t=top.getBoundingClientRect(),b=bar.getBoundingClientRect();
      return {nested:top.parentElement===header&&bar.parentElement===header,headerBlur:style(header).backdropFilter,navBlur:style(nav).backdropFilter,topBlur:style(top).backdropFilter,barBlur:style(bar).backdropFilter,topBg:style(top).backgroundColor,barBg:style(bar).backgroundColor,headerBottom:h.bottom,barBottom:b.bottom,seam:b.top-t.bottom};
    });
    assert.ok(layers.nested&&layers.headerBlur==='blur(12px)'&&layers.headerBlur===layers.navBlur&&layers.topBlur==='none'&&layers.barBlur==='none'&&layers.topBg==='rgba(0, 0, 0, 0)'&&layers.barBg===layers.topBg&&Math.abs(layers.headerBottom-layers.barBottom)<=1&&Math.abs(layers.seam)<=1,JSON.stringify(layers));
 }
 await p.setViewportSize({width:393,height:852});
 // Test the moving surface and the settled surface in every theme.
 const chromeThemes=await p.evaluate(async()=>{
   const original=pref.theme,results=[];
   const sample=()=>{const read=s=>getComputedStyle(document.querySelector(s));return {header:read('#reader-chrome').backgroundColor,nav:read('#nav').backgroundColor,top:read('.top').backgroundColor,bar:read('.reference-bar').backgroundColor};};
   try{
     for(const theme of ['light','dark','amoled']){
       pref.theme=theme;apply();resetNavSurface();
       await new Promise(resolve=>setTimeout(resolve,190));
       const still=sample();
       main.scrollTop+=24;
       await new Promise(resolve=>setTimeout(resolve,185));
       const moving=sample(),active=document.body.classList.contains('is-scrolling');
       results.push({theme,still,moving,active});
       main.scrollTop-=24;resetNavSurface();
     }
     return results;
   }finally{pref.theme=original;apply();resetNavSurface();}
 });
 assert.ok(chromeThemes.every(x=>[x.still,x.moving].every(y=>y.header===y.nav&&y.top==='rgba(0, 0, 0, 0)'&&y.bar===y.top)),JSON.stringify(chromeThemes));

 await p.locator('.reference-return').click();
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing&&!overlay.hidden);
 assert.match(await p.locator('#sheet-title').textContent(),/3:16/);
 await p.click('[data-action="close"]');
 await p.evaluate(()=>openChapter(0,1));
 await p.waitForFunction(()=>current?.b.id===0&&current?.ch.n===1&&!freezing);
 await p.locator('details.notes summary').click();
 assert.ok(await p.locator('details.notes [data-bible-ref="27:135:5:5"]').count());
 await p.locator('details.notes [data-bible-ref="27:135:5:5"]').first().click();
 await p.waitForFunction(()=>current?.b.id===27&&current?.ch.n===135&&!freezing);
 await p.locator('.reference-dismiss').click();
 assert.equal(await p.locator('.reference-bar').isVisible(),false);
  assert.ok(await p.evaluate(()=>Math.abs(document.querySelector('#reader-chrome').getBoundingClientRect().bottom-document.querySelector('.top').getBoundingClientRect().bottom)<=1));
 assert.ok(await p.evaluate(()=>current.b.id===27&&current.ch.n===135&&historyStack.at(-1).linkDismissed));
 // Dismissal keeps reading and preserves the system Back path.
 await p.evaluate(()=>window.readerBack());
 await p.waitForFunction(()=>current?.b.id===0&&current?.ch.n===1&&!freezing&&document.querySelector('details.notes')?.open);
 // Patristic index links go to the same Bible and restore the commentary sheet.
 await p.evaluate(()=>openChapter(61,6));
 await p.waitForFunction(()=>current?.b.id===61&&current?.ch.n===6&&!freezing);
 await p.evaluate(()=>{selectVerse(current.ch.rows.findIndex(([v])=>v===11));showCommentaries(true,'tertullian');});
 const prayerEntry=await p.evaluate(()=>commentaryEntries.findIndex(e=>e.authorId==='tertullian'&&e.cycleTitle==='Про молитву'&&e.title==='Розділ VI'&&e.biblicalParallels.some(r=>r.book===60&&r.chapter===6&&r.first<=35&&r.last>=35)));
 assert.ok(prayerEntry>=0,'Missing De oratione VI with John 6:35');
 await p.locator('#sheet [data-action="commentary-text:'+prayerEntry+'"]').click();
 await p.waitForSelector('#sheet .commentary-text');
 const johnLink=await p.locator('#sheet .commentary-text [data-bible-ref]').evaluateAll(els=>els.map(e=>e.dataset.bibleRef).find(s=>{const [b,c,f,l]=s.split(':').map(Number);return b===60&&c===6&&f<=35&&l>=35;}));
 assert.ok(johnLink,'De oratione VI must contain a clickable reference covering John 6:35');
 await p.locator('#sheet .commentary-text [data-bible-ref="'+johnLink+'"]').first().click();
 await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===6&&!freezing);
 assert.ok(await p.evaluate(()=>document.querySelector('.flash').getBoundingClientRect().top>=readingTop()+10));
 await p.locator('.reference-return').click();
 await p.waitForFunction(()=>current?.b.id===61&&current?.ch.n===6&&!freezing&&!overlay.hidden&&sheet.classList.contains('reading-sheet'));
 assert.match(await p.locator('#sheet-title').textContent(),/Про молитву/);
 // Verify full-height commentary, safe-area insets, long headers and scrollable actions.
 for(const [width,height] of [[320,568],[393,852],[852,393],[768,1024]]){
   await p.setViewportSize({width,height});
   await p.evaluate(()=>window.readerInsets(24,20));
   const layout=await p.evaluate(()=>{
     const rect=s=>document.querySelector(s).getBoundingClientRect();
     const panel=rect('#sheet'),header=rect('.sheet-head'),content=rect('.sheet-body'),close=rect('.sheet-close'),back=rect('.sheet-back');
     const body=document.querySelector('.sheet-body');
     body.scrollTop=body.scrollHeight;
     return {top:panel.top,bottom:panel.bottom,left:panel.left,right:panel.right,headBottom:header.bottom,bodyTop:content.top,bodyBottom:content.bottom,bodyHeight:content.height,close:close.width,back:back.width,bodyWidth:body.clientWidth,scrollWidth:body.scrollWidth,end:body.scrollTop+body.clientHeight>=body.scrollHeight-2};
   });
   assert.ok(layout.top>=23&&layout.bottom<=height-19&&layout.left>=-1&&layout.right<=width+1&&layout.headBottom<=layout.bodyTop+1&&layout.bodyBottom<=layout.bottom+1&&layout.bodyHeight>80&&layout.close>=44&&layout.back>=44&&layout.scrollWidth<=layout.bodyWidth+1&&layout.end,JSON.stringify(layout));
 }
 await p.evaluate(()=>window.readerInsets(0,0));
 await p.setViewportSize({width:393,height:852});

 await p.click('[data-action="close"]');
 // Shared chapter and verse menus, without the old author-specific action.
 await p.evaluate(()=>openChapter(0,2));
 await p.waitForFunction(()=>current?.b.id===0&&current?.ch.n===2&&!freezing);
 assert.equal(await p.locator('.chapter-commentary').count(),1);
 assert.equal(await p.locator('[data-action="hippolytus-chapter"]').count(),0);
 await p.click('[data-action="chapter-commentary"]');
 assert.equal(await p.locator('#sheet [data-action="commentary-back"]').count(),0);
 assert.equal(await p.locator('[data-action="commentary-author:hippolytus"] .sub').textContent(),'II–III ст.');
 await p.locator('[data-action="commentary-author:hippolytus"]').click();
 assert.deepEqual(await p.locator('#sheet .work-row .row-title').allTextContents(),['Глава 18','Глава 27','Глава 23']);
 await p.locator('#sheet .work-row').first().click();
 assert.deepEqual(await p.locator('#sheet .hippolytus-number').allTextContents(),indexed.slice(0,7));
 assert.match(await p.locator('#sheet .hippolytus-parallel').first().textContent(),/Тлумачення/);
 await p.click('[data-action="commentary-list-back"]');
 await p.click('[data-action="commentary-authors"]');
 await p.click('[data-action="close"]');
 await p.evaluate(()=>selectVerse(current.ch.rows.findIndex(([v])=>v===2)));
 assert.equal(await p.locator('[data-action="hippolytus-verse"]').count(),0);
 assert.equal(await p.locator('[data-action="verse-commentary"]').count(),1);
 await p.click('[data-action="verse-commentary"]');
 assert.equal(await p.locator('#sheet [data-action="commentary-back"]').count(),1);
 assert.equal(await p.locator('[data-action="commentary-author:hippolytus"] .sub').textContent(),'II–III ст.');
 await p.locator('[data-action="commentary-author:hippolytus"]').click();
 assert.deepEqual(await p.locator('#sheet .hippolytus-number').allTextContents(),['4.23.4']);
 assert.match(await p.locator('#sheet .hippolytus-parallel').textContent(),/Алюзія/);
 assert.doesNotMatch(await p.locator('#sheet .hippolytus-parallel').textContent(),/Тлумачення/);
 await p.click('[data-action="commentary-list-back"]');
 await p.click('[data-action="commentary-authors"]');
 await p.click('[data-action="commentary-back"]');
 await p.click('[data-action="close"]');
 await p.click('[data-tab="books"]');
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='en'&&view==='books');
 assert.equal(await p.locator('h1').textContent(),'Books');
 await p.click('[data-section="app"]');
 assert.equal(await p.locator('#list [data-book]').first().getAttribute('data-book'),'94');
 assert.equal(await p.locator('#list [data-appendix]').count(),5);
 assert.deepEqual(await p.locator('#list [data-book]').evaluateAll(els=>els.map(e=>Number(e.dataset.book))),[94,92,93,90,89]);
 for(const id of [89,90,92,93]){
   await p.locator('[data-book="'+id+'"]').click();
   await p.waitForFunction(id=>view==='article'&&current?.b.id===id&&!freezing,id);
   assert.ok((await p.locator('.passage').textContent()).length>400);
   assert.doesNotMatch(await p.locator('.passage').textContent(),/[А-Яа-яІіЇїЄє]/);
   if(id===89)assert.ok(await p.locator('.passage [data-bible-ref="61:26:15:15"]').count());
   await p.click('#language-switch');
   await p.waitForFunction(id=>language==='uk'&&view==='article'&&current?.b.id===id&&!freezing,id);
   await p.click('#language-switch');
   await p.waitForFunction(id=>language==='en'&&view==='article'&&current?.b.id===id&&!freezing,id);
   await p.locator('[data-action="contents"]').first().click();
   await p.waitForFunction(()=>view==='books'&&section==='app');
 }
 for(const id of ['apostol','paremii','harmony','calendar','psalms']){
   await p.locator('[data-appendix="'+id+'"]').click();
   await p.waitForFunction(id=>view==='scans'&&appendixId===id&&!!document.querySelector('.appendix-document'),id);
   if(id!=='psalms')assert.ok(await p.locator('.appendix-document .bible-ref-link').count()>0,id+' English links');
   if(id==='apostol'||id==='paremii'){
     const body=await p.locator('.appendix-document').textContent();
     assert.doesNotMatch(body,/[А-Яа-яІіЇїЄєҐґ\uFFFD]/);
     assert.doesNotMatch(body,/\b(?:Kingdoms 2:1|Hebrews\. Mark)\b/);
     assert.equal(await p.locator('.appendix-document .appendix-part').count(),id==='apostol'?53:17);
   }
   if(id==='apostol'){
     const link=p.locator('.appendix-document [data-bible-ref="60:1:1:17"]').first();
     await link.click();
     await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===1&&!freezing);
     await p.locator('.reference-return').click();
     await p.waitForFunction(()=>view==='scans'&&appendixId==='apostol'&&!!document.querySelector('.appendix-document'));
     await p.click('#language-switch');
     await p.waitForFunction(()=>language==='uk'&&view==='scans'&&!!document.querySelector('.appendix-document'));
     await p.click('#language-switch');
     await p.waitForFunction(()=>language==='en'&&view==='scans'&&!!document.querySelector('.appendix-document'));
   }
   await p.locator('[data-action="contents"]').first().click();
   await p.waitForFunction(()=>view==='books'&&section==='app');
 }
 await p.click('[data-book="94"]');
 await p.waitForFunction(()=>view==='article'&&current?.b.id===94&&!freezing);
 assert.equal(await p.locator('.canon-source').count(),14);
 assert.match(await p.locator('.passage').textContent(),/Author: Vasyl Shlemko/);
 assert.deepEqual(await p.evaluate(()=>appendixRefs('Hebrews 11:35 — 2 Maccabees 6–7').map(({book,chapter,first,last,endChapter})=>[book,chapter,first,last,endChapter])),[[86,11,35,35,11],[23,6,0,0,7]]);
 assert.ok(await p.locator('.passage [data-bible-ref="86:11:35:35"]').count());
 assert.ok(await p.locator('.passage [data-bible-ref="23:6:0:0:7"]').count());
 assert.equal(await p.locator('.passage [data-bible-ref="27:40:6:6"]').count(),0);
 await p.click('#language-switch');
 await p.waitForFunction(()=>language==='uk'&&view==='article'&&current?.b.id===94&&!freezing);
 assert.match(await p.locator('.passage').textContent(),/Автор: Василь Шлемко/);
 assert.ok(await p.locator('.passage [data-bible-ref="86:11:21:21"]').count());
 assert.ok(await p.locator('.passage [data-bible-ref="23:7:9:9"]').count());
 assert.ok(await p.locator('.passage [data-bible-ref="71:1:14:15"]').count());
 assert.equal(await p.locator('button button').count(),0);
 const canonLink=p.locator('.passage [data-bible-ref="86:11:35:35"]').first();
 await canonLink.scrollIntoViewIfNeeded();
 const canonScroll=await p.evaluate(()=>main.scrollTop);
 await canonLink.click();
 await p.waitForFunction(()=>current?.b.id===86&&current?.ch.n===11&&!freezing);
 assert.equal(await p.locator('.reference-origin').textContent(),'До додатка');
 await p.locator('.reference-return').click();
 await p.waitForFunction(s=>view==='article'&&current?.b.id===94&&!freezing&&Math.abs(main.scrollTop-s)<=2,canonScroll);
 assert.ok(await p.evaluate(()=>appendixRefs('Ін. 5, 30-6, 2')[0]?.endChapter===6));
 assert.ok(await p.evaluate(()=>appendixRefs('1, 1-18',60)[0]?.book===60));
 assert.ok(await p.evaluate(()=>appendixRefs('Вих. гл. 12')[0]?.chapter===12));
 assert.deepEqual(await p.evaluate(()=>appendixRefs('Левит 26, 3–12, 14–17, 19–20, 22, 33, 40–41').map(r=>[r.chapter,r.first,r.last])),[[26,3,12],[26,14,17],[26,19,20],[26,22,22],[26,33,33],[26,40,41]]);
 assert.deepEqual(await p.evaluate(()=>appendixRefs('Євр. 11:35 — 2 Мак. 6–7').map(r=>[r.book,r.chapter,r.first,r.last,r.endChapter])),[[86,11,35,35,11],[23,6,0,0,7]]);
 assert.deepEqual(await p.evaluate(()=>appendixRefs('5, 1 – 7, 29',61).map(r=>[r.chapter,r.first,r.last,r.endChapter])),[[5,1,29,7]]);
 await p.locator('[data-action="contents"]').first().click();
 await p.waitForFunction(()=>view==='books'&&section==='app');
 assert.deepEqual(await p.locator('#list [data-book]').evaluateAll(els=>els.map(e=>Number(e.dataset.book))),[94,92,93,90,89]);
 // Test the actual imported church appendices, including real table columns and exact scroll restoration.
 for(const id of ['apostol','paremii','harmony','calendar','psalms']){
   await p.locator('[data-appendix="'+id+'"]').click();
   await p.waitForFunction(id=>view==='scans'&&appendixId===id&&!!document.querySelector('.appendix-document'),id);
   if(id!=='psalms')assert.ok(await p.locator('.appendix-document .bible-ref-link').count()>0,id+' has no internal links');
   if(id==='apostol'){
     assert.ok(await p.locator('.appendix-document [data-bible-ref="60:1:1:17"]').count());
     const link=p.locator('.appendix-document [data-bible-ref="60:5:30:2:6"]').first();
     await link.scrollIntoViewIfNeeded();
     const oldScroll=await p.evaluate(()=>main.scrollTop);
     await link.click();
     await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===5&&!freezing);
     assert.equal(await p.locator('.reference-origin').textContent(),'До додатка');
     await p.locator('.reference-return').click();
     await p.waitForFunction(s=>view==='scans'&&appendixId==='apostol'&&!!document.querySelector('.appendix-document')&&Math.abs(main.scrollTop-s)<=2,oldScroll);
   }
   if(id==='paremii')assert.ok(await p.locator('.appendix-document [data-bible-ref="34:61:1:9"]').count());
   if(id==='harmony')for(const target of ['61:1:1:1','62:1:1:3','59:1:1:4','60:1:1:18'])assert.ok(await p.locator('.appendix-table [data-bible-ref="'+target+'"]').count(),target);
   if(id==='calendar')assert.ok(await p.locator('.appendix-document [data-bible-ref="1:12:0:0"]').count());
   await p.locator('[data-action="contents"]').first().click();
   await p.waitForFunction(()=>view==='books'&&section==='app');
 }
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
