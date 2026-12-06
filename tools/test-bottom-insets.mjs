import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const server=spawn('python3',['-m','http.server','8765','--bind','127.0.0.1','--directory','app/src/main/assets/reader'],{stdio:'ignore'});
let browser;
try{
 for(let i=0;i<50;i++){try{if((await fetch('http://127.0.0.1:8765')).ok)break;}catch{}await sleep(100);}
 browser=await chromium.launch({headless:true});
 for(const [width,height,top,bottom] of [[320,640,24,24],[393,852,28,24],[393,852,28,48],[640,360,0,24],[844,390,0,24],[768,1024,24,24],[393,852,0,0]]){
  const ctx=await browser.newContext({viewport:{width,height}}),p=await ctx.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto('http://127.0.0.1:8765/');await p.locator('.verse').first().waitFor();
  await p.evaluate(([t,b])=>{window.readerInsets(t,b);window.BibleAndroid={appVersion:()=> '3.2.1-beta.3',automaticUpdates:()=>true,playDistribution:()=>false,updateStatus:()=> 'Оновлення ще не перевірялися'};},[top,bottom]);
  for(const lang of ['uk','en']){
   if(lang==='en'){await p.locator('#language-switch').click();await p.waitForFunction(()=>language==='en'&&!switchingLanguage&&!freezing);}
   for(const theme of ['light','dark','amoled']){
    await p.locator('#appearance').click();
    await p.locator('#sheet [data-theme="'+theme+'"]').click();
    await p.locator('#sheet [data-action="close"]').click();
    for(const dialog of ['about','verse','commentary']){
     if(dialog==='about')await p.locator('#about').click();
     else if(dialog==='commentary'){
      await p.locator('.chapter-commentary').click();
      await p.locator('#sheet .father-group').first().click();
      if(await p.locator('#sheet .work-row').count())await p.locator('#sheet .work-row').first().click();
      await p.locator('#sheet.reading-sheet .commentary-text').first().waitFor();
     }
     else {await p.waitForFunction(()=>performance.now()-lastSelectionChange>350&&!freezing);await p.locator('.verse .num').first().click();}
     await p.locator('#sheet').waitFor({state:'visible'});
     const m=await p.evaluate(()=>{const s=document.querySelector('#sheet'),b=s.querySelector('.sheet-body'),h=s.querySelector('.sheet-head'),r=s.getBoundingClientRect(),br=b.getBoundingClientRect();return {bottom:r.bottom,top:r.top,bodyBottom:br.bottom,bodyTop:br.top,headBottom:h.getBoundingClientRect().bottom,padding:parseFloat(getComputedStyle(s).paddingBottom),bodyPadding:parseFloat(getComputedStyle(b).paddingBottom),overflow:document.documentElement.scrollWidth>innerWidth};});
     assert.ok(!m.overflow&&m.top>=top-1&&m.bodyTop>=m.headBottom-1&&m.bodyBottom<=height+1,JSON.stringify({width,height,lang,theme,dialog,m}));
     if(width<700){const reserve=bottom+Math.min(bottom,8);assert.ok(Math.abs(m.bottom-height)<=1&&m.padding===0&&Math.abs(m.bodyBottom-height)<=1&&m.bodyPadding>=24+reserve-1,JSON.stringify(m));}
     else{assert.ok(m.bottom<=height-bottom+1&&m.bodyBottom<=height-bottom+1,JSON.stringify(m));}
     await p.locator('.sheet-body').evaluate(e=>e.scrollTop=e.scrollHeight/2);
     if(width<700)assert.ok(await p.locator('.sheet-body').evaluate(e=>Math.abs(e.getBoundingClientRect().bottom-innerHeight)<=1));
     await p.locator('.sheet-body').evaluate(e=>e.scrollTop=e.scrollHeight);
      assert.ok(await p.locator('.sheet-body').evaluate(e=>Math.abs(e.scrollHeight-e.clientHeight-e.scrollTop)<=2));
     if(width===393&&bottom===24&&lang==='en'&&theme==='dark')await p.screenshot({path:'diagnostics/'+dialog+'-en-dark-inset.png'});
     await p.locator('#sheet [data-action="close"]').click();
    }
   }
  }
  assert.deepEqual(errors,[]);await p.screenshot({path:'diagnostics/insets-'+width+'-'+height+'-'+bottom+'.png'});await ctx.close();
  console.log('Verified '+width+'x'+height+' safe bottom '+bottom);
 }
}finally{await browser?.close();server.kill();}
