import { chromium } from 'playwright';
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
    const context=await browser.newContext({viewport:{width,height}});
    const p=await context.newPage();
    const errors=[];p.on('pageerror',e=>errors.push(e.message));
    await p.goto(base);
    await p.locator('.verse').first().waitFor();
    assert.equal(await p.locator('.hero h1').textContent(),'Буття');
    assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);
    await p.getByRole('button',{name:'Пошук',exact:true}).click();
    await p.locator('#query').fill('Ін 3:16');
    await p.locator('[data-open="60"]').first().click();
    await p.locator('.hero h1').waitFor();
    await p.locator('.verse').filter({has:p.locator('.num',{hasText:/^16$/})}).first().waitFor();
    await p.locator('.verse').filter({has:p.locator('.num',{hasText:/^16$/})}).first().click();
    await p.getByRole('button',{name:'Додати до закладок'}).click();
    await p.getByRole('button',{name:'Закладки',exact:true}).click();
    assert.equal(await p.locator('[data-open="60"]').count(),1);
    await p.goBack();await p.locator('.verse').first().waitFor();
    await p.locator('#appearance').click();
    await p.getByRole('button',{name:'AMOLED',exact:true}).click();
    assert.equal(await p.locator('html').getAttribute('data-amoled'),'1');
    await p.locator('[data-action="close"]').click();
    await p.locator('#focus-mode').click();
    assert.equal(await p.locator('nav').isVisible(),false);
    await p.locator('#exit-focus').click();
    assert.equal(await p.locator('nav').isVisible(),true);
    await p.evaluate(()=>navigator.serviceWorker.ready);
    await p.waitForFunction(()=>!!navigator.serviceWorker.controller,{},{timeout:60000});
    await context.setOffline(true);
    await p.reload();
    await p.locator('.verse').first().waitFor();
    await p.getByRole('button',{name:'Книги',exact:true}).click();
    await p.locator('[data-section="old"]').click();
    await p.locator('[data-book="0"]').click();
    await p.locator('[data-chapter="1"]').click();
    await p.locator('.verse').first().waitFor();
    assert.equal(await p.locator('.hero h1').textContent(),'Буття');
    assert.deepEqual(errors,[]);
    await context.close();
    console.log('Verified '+width+'x'+height);
  }
}finally{await browser?.close();server.kill();}
