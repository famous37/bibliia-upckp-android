'use strict';
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync('app/src/main/assets/reader/reader.js','utf8');
const start=source.indexOf('const CYCLE_NAMES='),end=source.indexOf('function openCommentarySource',start);
assert(start>=0&&end>start);
const range=(book,chapter,first,last)=>({book,chapter,first,last,evidence:'editorial-lemma',anchor:'Бут. 1:14'});
const entry=(id,extra)=>({id,title:id,number:1,paragraphs:['Текст'],license:'test',referenceSchema:1,...extra});
const ctx=vm.createContext({
  byId:new Map([[0,{id:0,count:50,title:'Буття'}],[61,{id:61,count:28,title:'Від Матфея'}]]),
  commentaryEntries:[
    entry('exact',{verseRanges:[range(0,1,14,15)],seriesVerified:true,seriesBook:0,volume:'Том IV, книга 1'}),
    entry('wrong-verse',{verseRanges:[range(0,1,1,5)]}),
    entry('chapter-only',{verseRanges:[],chapterReference:{book:0,chapter:1,evidence:'explicit-heading'}}),
    entry('legacy',{referenceSchema:undefined,book:0,from:1,to:50,verses:[1,31]}),
    entry('other-book',{verseRanges:[range(61,1,14,15)]}),
    entry('unverified',{verseRanges:[{...range(0,1,14,15),evidence:'body-mention'}]})
  ],
  isOffline:e=>Array.isArray(e.paragraphs)&&e.paragraphs.length>0&&!!e.license,
  ref:(b,c,v)=>b.title+' '+c+(v?':'+v:'')
});
vm.runInContext(source.slice(start,end),ctx);
function ids(expr){return JSON.parse(vm.runInContext('JSON.stringify(('+expr+').map(e=>e.id))',ctx));}
assert.deepEqual(ids('commentaryMatches(0,1,14)'),['exact']);
assert.deepEqual(ids('commentaryMatches(0,1,16)'),[]);
assert.deepEqual(ids('commentaryMatches(0,2,14)'),[]);
assert.deepEqual(ids('commentaryMatches(61,1,14)'),['other-book']);
assert.deepEqual(ids('commentaryMatches(0,1,0)').sort(),['chapter-only','exact','wrong-verse']);
assert.equal(vm.runInContext('volumeGroup(commentaryEntries[0])',ctx),'IV');
assert.equal(vm.runInContext('workCycle(commentaryEntries[0])',ctx),'Бесіди на книгу Буття');
assert.equal(vm.runInContext('workCycle(commentaryEntries[3])',ctx),'Інші твори');
assert(source.includes("theme:'system'"));
console.log('Strict verse filtering, volume/cycle labels, and system theme checks passed');

const catalog=JSON.parse(fs.readFileSync('app/src/main/assets/reader/data/catalog.json','utf8'));
const expected=catalog.filter(b=>b.section==='new'&&b.id!==88).map(b=>b.id).sort((a,b)=>a-b);
const links=JSON.parse(vm.runInContext('JSON.stringify([...THEOPHYLACT_LINKS])',ctx));
assert.deepEqual(links.map(([id])=>id).sort((a,b)=>a-b),expected);
assert.equal(links.length,26);
assert.equal(new Set(links.map(([,url])=>url)).size,26);
for(const [id,url] of links){
  const parsed=new URL(url);
  assert.equal(parsed.protocol,'https:');
  assert.equal(parsed.hostname,'blagovist.info');
  assert(parsed.pathname.includes('tlumachennia'));
  assert.equal(vm.runInContext('theophylactAvailable('+id+')',ctx),true);
}
assert.equal(vm.runInContext('theophylactAvailable(88)',ctx),false);
assert.equal(vm.runInContext('theophylactAvailable(0)',ctx),false);
// Book-level online links must not become verified offline verse matches.
assert.deepEqual(ids('commentaryMatches(61,1,16)'),[]);
console.log('Theophylact online index: 26 books, correct canonical IDs, separate from exact verse matches');

// Exercise the real appearance function with all four modes and live system changes.
const appearanceStart=source.indexOf('const darkMedia='),appearanceEnd=source.indexOf('let marks=',appearanceStart);
const dataset={},nativeModes=[];let systemDark=false,listener;
const bridge={systemDark:()=>systemDark,themeMode:m=>nativeModes.push(m)};
const themes=vm.createContext({matchMedia:()=>({matches:false,addEventListener:(_,f)=>listener=f}),get:()=>({}),put:()=>{},document:{documentElement:{dataset}},window:{BibleAndroid:bridge}});
vm.runInContext(source.slice(appearanceStart,appearanceEnd),themes);
const setMode=m=>vm.runInContext('pref.theme='+JSON.stringify(m)+';apply()',themes);
setMode('system');assert.equal(dataset.theme,'light');systemDark=true;listener();assert.equal(dataset.theme,'dark');
setMode('light');assert.equal(dataset.dark,'0');setMode('dark');assert.equal(dataset.dark,'1');setMode('amoled');assert.equal(dataset.theme,'amoled');assert.equal(nativeModes.at(-1),'amoled');systemDark=false;listener();assert.equal(dataset.theme,'amoled');
setMode('system');assert.equal(dataset.theme,'light');
const styles=fs.readFileSync('app/src/main/assets/reader/style.css','utf8');assert.match(styles,/data-theme="amoled"[^\n]*--paper:#000;--panel:#000/);
console.log('All four themes, native system changes, and AMOLED surfaces passed');

vm.runInContext(source.slice(source.indexOf('function esc('),source.indexOf('function fold(')),ctx);
assert.equal(vm.runInContext('workBody({paragraphs:["<слово>"],quoteSpans:{"0":[[0,7]]}})',ctx),'<article class="commentary-text"><p>&lt;слово&gt;</p></article>');
assert(!source.includes('scripture-quote'));
assert(!source.includes('quoteParagraph'));
console.log('Commentary text preserved without automatic quote styling');

ctx.commentaryEntries.push(entry('disjoint',{verseRanges:[range(0,1,2,3),range(0,1,8,9),range(61,2,1,2)]}));
assert.equal(vm.runInContext('workCitation(commentaryEntries.at(-1))',ctx),'Буття 1:2–3; Буття 1:8–9; Від Матфея 2:1–2');
assert(!ids('commentaryMatches(0,1,5)').includes('disjoint'));
ctx.sample=entry('section-test',{authorId:'theophylact',paragraphs:['wrong chapter','correct chapter'],verseSections:[{start:0,end:1,ranges:[range(61,1,2,3)]},{start:1,end:2,ranges:[range(61,2,2,3)]}]});
assert.equal(vm.runInContext('workBody(sample,2,61,2)',ctx),'<article class="commentary-text"><p>correct chapter</p></article>');
console.log('Disjoint references and book/chapter-aware commentary section checks passed');

ctx.badChapter=entry('bad',{chapterReference:{book:0,chapter:51,evidence:'explicit-heading'}});
assert.equal(vm.runInContext('workCitation(badChapter)',ctx),'');
ctx.noSection=entry('no-section',{authorId:'theophylact',paragraphs:['Do not show unrelated text'],verseSections:[]});
assert(!vm.runInContext('workBody(noSection,2,61,2)',ctx).includes('Do not show unrelated text'));
const iconStart=source.indexOf('const icons = '),iconEnd=source.indexOf('const APPENDICES=',iconStart);
const iconCtx=vm.createContext({});
vm.runInContext(source.slice(iconStart,iconEnd)+';globalThis.iconSet=icons',iconCtx);
assert.equal(Object.keys(iconCtx.iconSet).length,18);
assert.match(iconCtx.iconSet.fathers,/M2 12C/);
assert.equal(iconCtx.iconSet.cross,iconCtx.iconSet.logo);
assert.match(iconCtx.iconSet.cross,/M11\.05 2H12\.95/);
assert.match(iconCtx.iconSet.cross,/fill="currentColor" stroke="none"/);
assert(source.includes('const top=readingTop()'));
assert(source.includes("case 'retry':openChapter("));
console.log('Icon set, chapter bounds, exact excerpt fallback and reader recovery checks passed');

 // Regression: Romans 1 must never display 32 repeated chapter references.
ctx.romans=entry('romans',{authorId:'theophylact',seriesBook:73,paragraphs:['First passage','Second passage'],verseRanges:Array.from({length:32},(_,i)=>range(73,1,i+1,i+1)),verseSections:[{start:0,end:1,ranges:[range(73,1,1,1)]},{start:1,end:2,ranges:[range(73,1,2,2)]}]});
vm.runInContext("byId.set(73,{id:73,count:16,title:'До римлян'});commentaryEntries.push(romans)",ctx);
assert.equal(vm.runInContext('workCitation(romans)',ctx),'До римлян 1:1–32');
assert.equal(vm.runInContext('workCitation(romans,{book:73,chapter:1,verse:1})',ctx),'');
assert.deepEqual(ids('commentaryMatches(73,1,1)'),['romans']);
assert.deepEqual(ids('commentaryMatches(73,1,3)'),[]);
assert.equal(vm.runInContext('workBody(romans,1,73,1)',ctx),'<article class="commentary-text"><p>First passage</p></article>');
ctx.romans.verseSections.push({start:0,end:99,ranges:[range(73,1,3,3)]});
assert.deepEqual(ids('commentaryMatches(73,1,3)'),[]);
assert(!vm.runInContext('JSON.stringify(compactRanges(romans.verseRanges))',ctx).includes('"first":2'));
assert(source.includes("openSingle&&selected?.entries.length===1"));
console.log('Compact Romans references, no unrelated verse sections, no invalid paragraph ranges, direct single-work opening passed');


// RC16: canonical reading order must never depend on appendix order or object identity.
const navStart=source.indexOf('function chapterNeighbor('),navEnd=source.indexOf('function pageNeighbor(',navStart);
assert(navStart>=0&&navEnd>navStart);
const navCtx=vm.createContext({catalog});
vm.runInContext(source.slice(navStart,navEnd),navCtx);
const neighbor=(b,c,d)=>JSON.parse(vm.runInContext('JSON.stringify(chapterNeighbor(catalog,'+b+','+c+','+d+'))',navCtx));
const bible=catalog.filter(b=>b.section!=='app');
let visited=0;
for(const [i,b] of bible.entries()){
  for(let c=1;c<=b.count;c++){
    visited++;
    const prev=c>1?[b.id,c-1]:i>0?[bible[i-1].id,bible[i-1].count]:null;
    const next=c<b.count?[b.id,c+1]:i+1<bible.length?[bible[i+1].id,1]:null;
    assert.deepEqual(neighbor(b.id,c,-1),prev);
    assert.deepEqual(neighbor(b.id,c,1),next);
    if(next)assert.deepEqual(neighbor(next[0],next[1],-1),[b.id,c]);
  }
}
assert.equal(visited,1361);
for(const b of catalog.filter(b=>b.section==='app')){
  assert.equal(neighbor(b.id,1,-1),null);
  assert.equal(neighbor(b.id,b.count,1),null);
}
assert.equal(neighbor(0,1,0),null);
assert.equal(neighbor(0,0,1),null);
assert(source.includes("enter(b.section==='app'?'article':'reader')"));
assert(source.includes("if(view!=='reader'||current?.b.section==='app')return"));
assert(source.includes("function syncAppendixScroll()"));
console.log('All 1361 canonical chapter pairs, testament boundary, appendix isolation and reading position guards passed');

assert.match(styles,/\.focus-reading \.hero,\.focus-reading \.chapter-commentary,\.focus-reading #exit-fullscreen\{display:none!important\}/);
assert.match(iconCtx.iconSet.logo,/M11\.05 2H12\.95/);
assert(source.includes("icons.logo+'</svg>'"));
console.log('Unified Orthodox cross logo and immersive chrome suppression passed');

const tapStart=source.indexOf('function canExitByTap('),tapEnd=source.indexOf('function immersiveReadingAnchor(',tapStart);
assert(tapStart>=0&&tapEnd>tapStart);
const tapCtx=vm.createContext({});
vm.runInContext(source.slice(tapStart,tapEnd),tapCtx);
assert.equal(vm.runInContext('canExitByTap({blocked:false,released:true,elapsed:130},1)',tapCtx),true);
assert.equal(vm.runInContext('canExitByTap({blocked:true,released:true,elapsed:130},1)',tapCtx),false);
assert.equal(vm.runInContext('canExitByTap({blocked:false,released:true,elapsed:700},1)',tapCtx),false);
assert.equal(vm.runInContext('canExitByTap({blocked:false,released:false,elapsed:0},1)',tapCtx),false);
assert.equal(vm.runInContext('canExitByTap(null,0)',tapCtx),true);
assert(!source.includes('Для виходу —'));
assert(source.includes("e.preventDefault();e.stopImmediatePropagation();"));
console.log('Single tap, drag cancellation, long press and accessibility exit checks passed');

assert(source.includes('class="brand-tile"'));
assert(!source.includes('src="bibliia-brand.webp"'));
assert.match(styles,/\.about-brand \.brand-tile\{/);
console.log('Launcher brand and internal cross identity verified');
