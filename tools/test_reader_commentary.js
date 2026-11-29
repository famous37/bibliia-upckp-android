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
