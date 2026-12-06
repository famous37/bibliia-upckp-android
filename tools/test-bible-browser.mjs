import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const server=spawn('python3',['-m','http.server','8765','--bind','127.0.0.1','--directory','dist-web'],{stdio:'ignore'});
const base='http://127.0.0.1:8765/';
const expectedVersion=process.env.BIBLE_VERSION||'3.2.0';
assert.match(expectedVersion,/^\d+\.\d+\.\d+$/);
let browser;
try{
 for(let i=0;i<50;i++){try{if((await fetch(base)).ok)break;}catch{}await sleep(100);}
 browser=await chromium.launch({headless:true});
 for(const [width,height] of [[320,640],[393,852],[844,390],[768,1024],[1440,900]]){
  const ctx=await browser.newContext({viewport:{width,height}}),p=await ctx.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(base);await p.locator('.verse').first().waitFor();
  assert.equal(await p.locator('.hero h1').textContent(),'Буття');
  assert.equal(await p.locator('meta[name="bible-version"]').getAttribute('content'),expectedVersion);
  await p.locator('#about').click();
  await p.locator('#sheet .about-brand .sub').waitFor({state:'visible'});
  assert.equal(await p.locator('#sheet .about-brand .sub').textContent(),expectedVersion);
  await p.locator('#sheet [data-action="close"]').click();
  assert.equal(await p.locator('#language-switch').count(),1);
  const layout=await p.evaluate(()=>({viewport:innerWidth,document:document.documentElement.scrollWidth,body:document.body.scrollWidth,mainRight:document.querySelector('#main').getBoundingClientRect().right,navRight:document.querySelector('#nav').getBoundingClientRect().right}));
  assert.ok(layout.document<=width&&layout.body<=width&&layout.mainRight<=width+1&&layout.navRight<=width+1,JSON.stringify(layout));
  if(width>=1000&&height>=540){
    const desktop=await p.evaluate(()=>({main:document.querySelector('#main').getBoundingClientRect().left,nav:document.querySelector('#nav').getBoundingClientRect().right}));
    assert.ok(desktop.main>=desktop.nav-1,'Desktop sidebar overlaps the reading area: '+JSON.stringify(desktop));
  }
  const counts=await p.evaluate(()=>Object.fromEntries(commentaryAuthors(commentaryEntries.filter(isOffline)).map(g=>[g.key,g.entries.length])));
  assert.ok(counts.chrysostom===299&&counts.tertullian>100&&counts.hippolytus===162&&!counts.theophylact,JSON.stringify(counts));
  if(['3.2.0','3.2.1'].includes(expectedVersion)){
   const hip=await p.evaluate(()=>fetch('data/hippolytus-daniel.json').then(r=>r.json()));
   assert.equal(hip.sourceCommit,'5749a3a9b7da0f006abc5504cfa5adeea02acabc');
   assert.equal(hip.entries.flatMap(e=>e.sections).filter(s=>s.note).length,353);
  }
  await p.getByRole('button',{name:'Отці',exact:true}).click();
  assert.equal(await p.locator('.father-group').count(),3);
  await p.locator('[data-action="father-select:hippolytus"]').click();
  assert.deepEqual(await p.locator('#father-list .row-title').allTextContents(),['Книга I','Книга II','Книга III','Книга IV']);
  await p.locator('.father-group').first().click();
  await p.locator('.work-row').first().click();
  await p.locator('.hippolytus-paragraph').first().waitFor();
  await p.locator('[data-action="father-back"]').click();
  await p.locator('[data-action="father-back"]').click();
  await p.locator('[data-action="father-back"]').click();
  await p.locator('[data-action="father-select:tertullian"]').click();
  await p.locator('.father-group').first().click();
  await p.locator('.work-row').first().click();
  await p.locator('.commentary-text p').first().waitFor();
  assert.ok((await p.locator('.commentary-text').textContent()).trim().length>100);
  await p.getByRole('button',{name:'Читання',exact:true}).click();
  await p.locator('.verse').first().waitFor();
  await p.locator('.chapter-commentary').click();
  await p.locator('#sheet .father-group').first().click();
  if(await p.locator('#sheet .work-row').count())await p.locator('#sheet .work-row').first().click();
  await p.locator('#sheet .commentary-text p').first().waitFor();
  await p.locator('#sheet [data-action="close"]').click();
  await p.getByRole('button',{name:'Пошук',exact:true}).click();
  await p.locator('#query').fill('Ін 3:16');await p.locator('[data-open="60"]').first().click();
  await p.waitForFunction(()=>current?.b.id===60&&current?.ch.n===3&&!freezing);
  // The reader intentionally suppresses verse taps briefly after selection changes.
  // Wait for the chapter transition and selection guard rather than bypassing them.
  await p.evaluate(async()=>{await Promise.all(page.getAnimations({subtree:true}).filter(a=>a.effect?.getTiming().iterations!==Infinity).map(a=>a.finished.catch(()=>{})));});
  await p.waitForFunction(()=>!window.getSelection()?.toString().trim()&&performance.now()-lastSelectionChange>350);
  const verse16=p.locator('.verse').filter({has:p.locator('.num',{hasText:/^16$/})}).first();
  await verse16.locator('.num').click();
  // A click can itself clear an earlier text selection; allow a real second tap.
  if(!await p.locator('#sheet [data-action="mark"]').isVisible()){
    await p.waitForFunction(()=>!window.getSelection()?.toString().trim()&&performance.now()-lastSelectionChange>350);
    await verse16.locator('.num').click();
  }
  await p.locator('#sheet [data-action="mark"]').waitFor({state:'visible'});
  assert.equal(await p.locator('#sheet [data-action="chapter-from-verse"],#sheet [data-action="chapter-commentary"]').count(),0);
  assert.match(await p.locator('#sheet-title').textContent(),/3:16/);
  await p.getByRole('button',{name:'Додати до закладок'}).click();
  await p.getByRole('button',{name:'Закладки',exact:true}).click();
  assert.equal(await p.locator('[data-open="60"]').count(),1);
  await p.getByRole('button',{name:'Читання',exact:true}).click();
  await p.locator('.verse').first().waitFor();
  await p.click('#language-switch');
  await p.waitForFunction(()=>language==='en'&&current?.b.id===60&&!freezing&&!switchingLanguage);
  assert.equal(await p.locator('.hero h1').textContent(),'John');
  assert.match(new URL(p.url()).hash,/lang=en$/);
  assert.equal(await p.locator('[data-tab="fathers"]').count(),1);
  await p.click('[data-tab="fathers"]');
  assert.deepEqual(await p.locator('.father-author-list .row-title').allTextContents(),['St John Chrysostom','St Jerome of Stridon']);
  await p.click('[data-tab="reader"]');
  await p.waitForFunction(()=>current?.b.id===60&&!freezing);
  await p.reload();
  await p.waitForFunction(()=>language==='en'&&current?.b.id===60&&!freezing);
  await p.click('#language-switch');
  await p.waitForFunction(()=>language==='uk'&&current?.b.id===60&&!freezing&&!switchingLanguage);
  assert.match(new URL(p.url()).hash,/lang=uk$/);
  await p.locator('#appearance').click();await p.getByRole('button',{name:'AMOLED',exact:true}).click();
  assert.equal(await p.locator('html').getAttribute('data-theme'),'amoled');
  await p.locator('#sheet [data-action="close"]').click();
  await p.locator('#fullscreen').click();assert.equal(await p.locator('#nav').isVisible(),false);
  await p.keyboard.press('Escape');assert.equal(await p.locator('#nav').isVisible(),true);
  assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth&&document.querySelector('#main').getBoundingClientRect().right<=innerWidth+1),'Overflow after leaving fullscreen');
  await p.waitForFunction(()=>!!navigator.serviceWorker.controller,{},{timeout:90000});
  const cached=await p.evaluate(async()=>{const r=await caches.match(new URL('version.json',location.href).href);return r?await r.json():null;});
  assert.equal(cached?.version,expectedVersion);
  await ctx.setOffline(true);await p.reload();await p.locator('.verse').first().waitFor();
  assert.equal(await p.locator('meta[name="bible-version"]').getAttribute('content'),expectedVersion);
  await p.locator('#about').click();
  await p.locator('#sheet .about-brand .sub').waitFor({state:'visible'});
  assert.equal(await p.locator('#sheet .about-brand .sub').textContent(),expectedVersion);
  await p.locator('#sheet [data-action="close"]').click();
  await p.getByRole('button',{name:'Отці',exact:true}).click();assert.equal(await p.locator('.father-group').count(),3);
  assert.deepEqual(errors,[]);console.log('Verified '+width+'x'+height,counts);await ctx.close();
 }
}finally{await browser?.close();server.kill();}
