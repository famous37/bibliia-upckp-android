import {chromium} from 'playwright';
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {setTimeout as sleep} from 'node:timers/promises';
const server=spawn('python3',['-m','http.server','8765','--bind','127.0.0.1','--directory','dist-web'],{stdio:'ignore'});
const base='http://127.0.0.1:8765/';
let browser;
try{
 for(let i=0;i<50;i++){try{if((await fetch(base)).ok)break;}catch{}await sleep(100);}
 browser=await chromium.launch({headless:true});
 for(const [width,height] of [[320,640],[393,852],[844,390],[768,1024],[1440,900]]){
  const ctx=await browser.newContext({viewport:{width,height}}),p=await ctx.newPage(),errors=[];
  p.on('pageerror',e=>errors.push(e.message));
  await p.goto(base);await p.locator('.verse').first().waitFor();
  assert.equal(await p.locator('.hero h1').textContent(),'Буття');
  assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
  const counts=await p.evaluate(()=>Object.fromEntries(commentaryAuthors(commentaryEntries.filter(isOffline)).map(g=>[g.key,g.entries.length])));
  assert.ok(counts.chrysostom>0&&counts.theophylact>0,JSON.stringify(counts));
  await p.getByRole('button',{name:'Отці',exact:true}).click();
  assert.equal(await p.locator('.father-group').count(),2);
  await p.locator('[data-action="father-select:theophylact"]').click();
  await p.locator('.father-group').first().click();
  await p.locator('.work-row').first().click();
  await p.locator('.commentary-text p').first().waitFor();
  assert.ok((await p.locator('.commentary-text').textContent()).trim().length>100);
  await p.getByRole('button',{name:'Читання',exact:true}).click();
  await p.locator('.verse').first().waitFor();
  await p.locator('.chapter-commentary').click();
  await p.locator('#sheet .father-group').first().click();
  await p.locator('#sheet .work-row').first().click();
  await p.locator('#sheet .commentary-text p').first().waitFor();
  await p.locator('#sheet [data-action="close"]').click();
  await p.getByRole('button',{name:'Пошук',exact:true}).click();
  await p.locator('#query').fill('Ін 3:16');await p.locator('[data-open="60"]').first().click();
  await p.locator('.verse').first().waitFor();
  await p.locator('.verse').filter({has:p.locator('.num',{hasText:/^16$/})}).first().click();
  await p.getByRole('button',{name:'Додати до закладок'}).click();
  await p.getByRole('button',{name:'Закладки',exact:true}).click();
  assert.equal(await p.locator('[data-open="60"]').count(),1);
  await p.getByRole('button',{name:'Читання',exact:true}).click();
  await p.locator('.verse').first().waitFor();
  await p.locator('#appearance').click();await p.getByRole('button',{name:'AMOLED',exact:true}).click();
  assert.equal(await p.locator('html').getAttribute('data-theme'),'amoled');
  await p.locator('#sheet [data-action="close"]').click();
  await p.locator('#fullscreen').click();assert.equal(await p.locator('#nav').isVisible(),false);
  await p.keyboard.press('Escape');assert.equal(await p.locator('#nav').isVisible(),true);
  await p.waitForFunction(()=>!!navigator.serviceWorker.controller,{},{timeout:90000});
  await ctx.setOffline(true);await p.reload();await p.locator('.verse').first().waitFor();
  await p.getByRole('button',{name:'Отці',exact:true}).click();assert.equal(await p.locator('.father-group').count(),2);
  assert.deepEqual(errors,[]);console.log('Verified '+width+'x'+height,counts);await ctx.close();
 }
}finally{await browser?.close();server.kill();}
