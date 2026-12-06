'use strict';

const $ = id => document.getElementById(id);
const page = $('page'), main = $('main'), nav = $('nav'), overlay = $('overlay'), sheet = $('sheet');
let language='uk';
const sections = {old:'Старий Завіт',new:'Новий Завіт',app:'Додатки'};
const tabs = {reader:'Читання',books:'Книги',search:'Пошук',saved:'Закладки',fathers:'Отці'};
const icons = {
  "cross": "<path d=\"M11.05 2H12.95V4.4H15.3V6.3H12.95V8.4H18.6V10.3H12.95V15.3L14.9 16.42V18.32L12.95 17.2V22H11.05V16.1L9.1 14.98V13.08L11.05 14.2V10.3H5.4V8.4H11.05V6.3H8.7V4.4H11.05Z\" fill=\"currentColor\" stroke=\"none\"/>",
  "exit": "<path d=\"M3.5 9H9V3.5M20.5 9H15V3.5M20.5 15H15v5.5M3.5 15H9v5.5\"/>",
  "fullscreen": "<path d=\"M3.5 9V3.5H9M15 3.5h5.5V9M20.5 15v5.5H15M9 20.5H3.5V15\"/>",
  "fathers": "<path d=\"M2 12C7.5 5.8 13.7 5.5 21.5 17.2M2 12C7.5 18.2 13.7 18.5 21.5 6.8\"/>",
  "reader": "<path d=\"M12 5.5C9.2 3.8 6.1 3.5 3 4.5v14.8c3.1-1 6.2-.6 9 1.2 2.8-1.8 5.9-2.2 9-1.2V4.5c-3.1-1-6.2-.7-9 1Zm0 0v15M6 8.5l3 .7M6 12l3 .7M6 15.5l3 .7M15 9.2l3-.7M15 12.7l3-.7M15 16.2l3-.7\"/>",
  "books": "<rect x=\"3\" y=\"4\" width=\"5\" height=\"16\" rx=\"1.2\"/><rect x=\"9.5\" y=\"4\" width=\"4.5\" height=\"16\" rx=\"1.2\"/><path d=\"m16 5 4-1 3 15-4 1zM3 8h5M3 16h5M9.5 8H14M9.5 16H14\"/>",
  "search": "<circle cx=\"10.6\" cy=\"10.6\" r=\"6.8\"/><path d=\"m15.5 15.5 5.2 5.2\"/>",
  "saved": "<path d=\"M7 3.5h10a1.5 1.5 0 0 1 1.5 1.5v15L12 15.5 5.5 20V5A1.5 1.5 0 0 1 7 3.5Z\"/>",
  "info": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M11 11h1v5.5m-1.5 0h3\"/><circle cx=\"12\" cy=\"7.5\" r=\".8\" fill=\"currentColor\" stroke=\"none\"/>",
  "next": "<path d=\"m9 5.5 6.5 6.5L9 18.5\"/>",
  "prev": "<path d=\"M15 5.5 8.5 12l6.5 6.5\"/>",
  "down": "<path d=\"m5.5 9 6.5 6.5L18.5 9\"/>",
  "close": "<path d=\"m6 6 12 12M18 6 6 18\"/>",
  "copy": "<rect x=\"8.5\" y=\"7.5\" width=\"11.5\" height=\"13\" rx=\"2\"/><path d=\"M15.5 7.5V5a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v9.5a2 2 0 0 0 2 2h2.5\"/>",
  "share": "<path d=\"m7.6 10.9 8.4-4.6m-8.4 6.8 8.4 4.6\"/><circle cx=\"5.3\" cy=\"12\" r=\"2.6\"/><circle cx=\"18.3\" cy=\"5\" r=\"2.6\"/><circle cx=\"18.3\" cy=\"19\" r=\"2.6\"/>",
  "scan": "<path d=\"M6.5 3.5h7l5.5 5.5v9.5a2 2 0 0 1-2 2h-10a2 2 0 0 1-2-2V5.5a2 2 0 0 1 2-2ZM13.5 3.5V9H19M8.5 13h7M8.5 16.5h7\"/>",
  "logo": "<path d=\"M11.05 2H12.95V4.4H15.3V6.3H12.95V8.4H18.6V10.3H12.95V15.3L14.9 16.42V18.32L12.95 17.2V22H11.05V16.1L9.1 14.98V13.08L11.05 14.2V10.3H5.4V8.4H11.05V6.3H8.7V4.4H11.05Z\" fill=\"currentColor\" stroke=\"none\"/>",
  "appearance": "<path d=\"M3 18 8 5l5 13M4.7 13.7h6.6M16 11.5h2.5a2.5 2.5 0 0 1 2.5 2.5v4h-3.5a2 2 0 1 1 0-4H21\"/>"
};
const EN_APPENDICES=[["paremii","Index of Old Testament readings","Church lectionary"],["apostol","Index of Gospel and Epistle readings","Liturgical readings"],["harmony","Harmony of the four Gospels","Gospel chronology"],["psalms","Psalm numbering and book names","Comparative numbering"],["calendar","Biblical calendar","Months and feasts"]];
function appendixList(){return language==='en'?EN_APPENDICES:APPENDICES;}
const APPENDICES=[["paremii","Покажчик старозавітних читань","Паремії · повний церковний покажчик"],["apostol","Покажчик євангельських і апостольських читань","Богослужбові читання"],["harmony","Послідовність євангельських подій за чотирма євангелістами","Зіставлення Євангелій"],["psalms","Про нумерацію псалмів і назви книг","Порівняльна нумерація"],["calendar","Біблійний календар","Місяці та свята"]];
const artwork='<svg class="hero-art" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width=".85" stroke-linecap="round" stroke-linejoin="round">'+icons.logo+'</svg>';
const additionalIcons={
  refresh:'<path d="M20 8a8 8 0 1 0 .1 7M20 3v5h-5"/>',
  bell:'<path d="M18 8a6 6 0 0 0-12 0c0 6-2 7-2 9h16c0-2-2-3-2-9M9.5 20a2.5 2.5 0 0 0 5 0"/>'
};
function icon(id,extra=''){return '<svg class="ico '+extra+'" aria-hidden="true" focusable="false" viewBox="0 0 24 24">'+(icons[id]||additionalIcons[id]||'')+'</svg>';}
function esc(s){return String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function fold(s){const normalized=String(s).toLowerCase().normalize('NFC');return (language==='uk'?normalized.replace(/i/g,'і').replace(/h/g,'н'):normalized).replace(/['’ʼ‘]/g,'').replace(/\u00ad/g,'').replace(/\s+/g,' ').trim();}
function get(key,fallback){try{const v=JSON.parse(localStorage.getItem('bibliia.'+((language==='en'&&['marks','position'].includes(key))?'en.':'')+key));return v===null?fallback:v;}catch(_){return fallback;}}
function put(key,value){try{localStorage.setItem('bibliia.'+((language==='en'&&['marks','position'].includes(key))?'en.':'')+key,JSON.stringify(value));}catch(_){}}
function plural(n,one,few,many){if(language==='en'){const word=one==='псалом'?'psalm':one==='глава'?'chapter':'match';return n+' '+word+(n===1?'':word==='match'?'es':'s');}return n+' '+(n%10===1&&n%100!==11?one:n%10>=2&&n%10<=4&&(n%100<12||n%100>14)?few:many);}
function ref(b,c,v){return b.section==='app'?b.title:(b.id===27?(language==='en'?'Psalm':'Псалом'):b.title)+' '+c+(parseInt(v,10)>0?':'+v:'');}
function chap(b,n){return (language==='en'?(b.id===27?'Psalm ':'Chapter '):(b.id===27?'Псалом ':'Глава '))+n;}
function actButton(a,label,cls='btn',ico=''){return '<button class="'+cls+'" data-action="'+a+'">'+(ico?icon(ico):'')+esc(label)+'</button>';}
function segments(entries,chosen,attr){return '<div class="seg">'+Object.keys(entries).map(k=>'<button data-'+attr+'="'+k+'" aria-pressed="'+(k===chosen)+'">'+esc(entries[k])+'</button>').join('')+'</div>';}
function field(id,label,val){return '<div class="field">'+icon('search')+'<input id="'+id+'" aria-label="'+label+'" placeholder="'+label+'" type="text" inputmode="search" enterkeyhint="search" autocomplete="off" value="'+esc(val)+'"><button class="icon-button" data-clear="'+id+'" aria-label="Очистити поле" '+(val?'':'hidden')+'>'+icon('close')+'</button></div>';}
function empty(ico,title,sub){return '<div class="empty"><span class="badge">'+icon(ico)+'</span><h2>'+esc(title)+'</h2><p class="sub">'+esc(sub)+'</p></div>';}
function heading(t){return '<header class="view-head"><h1>'+esc(t)+'</h1></header>';}
function showToast(s){$('toast').textContent=language==='en'?(englishLabels.get(s)||s):s;$('toast').classList.add('on');clearTimeout(toastTimer);toastTimer=setTimeout(()=>$('toast').classList.remove('on'),1900);}
const darkMedia=matchMedia('(prefers-color-scheme: dark)');
const pref=Object.assign({theme:'system',face:'serif',size:22,spacing:'normal'},get('settings',{}));
if(!pref.readingScale12){if(pref.size===24||pref.size===21)pref.size=22;pref.readingScale12=true;put('settings',pref);}
if(!['system','light','dark','amoled'].includes(pref.theme))pref.theme='system';
if(!['serif','sans'].includes(pref.face))pref.face='serif';
if(!['compact','normal','wide'].includes(pref.spacing))pref.spacing='normal';
function apply(){
  pref.size=Math.min(34,Math.max(16,Number(pref.size)||22));
  const bridge=window.BibleAndroid;
  const systemDark=bridge&&typeof bridge.systemDark==='function'?bridge.systemDark():darkMedia.matches;
  const mode=pref.theme==='system'?(systemDark?'dark':'light'):pref.theme,root=document.documentElement;
  const dark=mode!=='light';
  root.dataset.theme=mode;root.dataset.dark=dark?'1':'0';root.dataset.face=pref.face;root.dataset.size=String(pref.size);root.dataset.spacing=pref.spacing;
  if(bridge&&typeof bridge.themeMode==='function')bridge.themeMode(mode);
  else if(bridge&&typeof bridge.theme==='function')bridge.theme(dark);
}
window.refreshSystemTheme=apply;
if(darkMedia.addEventListener)darkMedia.addEventListener('change',apply);else darkMedia.addListener(apply);
let marks=get('marks',[]);if(!Array.isArray(marks))marks=[];
let place=get('position',{b:0,c:1,r:null,y:0});
let catalog=[],byId=new Map(),current=null,view='reader',version=0,freezing=false,pendingChapter=null;
let section='old',filter='',query='',limit=45;
let searchRun=0,searchTimer,placeTimer,toastTimer,lastSearch=null;
let sheetFocus,selectedRow,pickerBook,scan=0,appendixId='paremii',appendixCache=new Map(),commentaryFromVerse=false,commentaryAuthorSelected=null;
const historyStack=[], books=new Map(), indexed=new Map();
let commentaryEntries=[], commentaryIndex=[], fatherQuery='', fatherLimit=60, fatherPath=[], fatherScroll=[], commentaryAuthor='Святитель Іоан Золотоустий';

async function jsonFile(path){const res=await fetch(path);if(!res.ok)throw Error('Missing edition asset');return res.json();}
function byWorkAuthor(id){return language==='en'||id==='tertullian';}
function shortPathAuthor(id){return id==='hippolytus'||byWorkAuthor(id);}
function isOffline(e){return Array.isArray(e.paragraphs)&&e.paragraphs.length>0&&!!e.license;}
function normalizePack(pack){
  if(!pack||pack.schema!==1||!['chrysostom','hippolytus','tertullian','jerome'].includes(pack.authorId)||!Array.isArray(pack.entries))return [];
  return pack.entries.filter(e=>e&&typeof e.id==='string'&&typeof e.title==='string'&&typeof e.edition==='string'&&isOffline(e)&&e.paragraphs.every(p=>typeof p==='string'&&p.trim())&&
    (e.book==null||(byId.has(e.book)&&Number.isInteger(e.from)&&Number.isInteger(e.to)&&e.from>=1&&e.to>=e.from&&e.to<=byId.get(e.book).count))&&
    (!e.verses||(e.from===e.to&&Array.isArray(e.verses)&&e.verses.length===2&&e.verses.every(Number.isInteger)&&e.verses[0]>=1&&e.verses[0]<=e.verses[1]))&&
    (!e.chapters||(Array.isArray(e.chapters)&&e.chapters.every(c=>Number.isInteger(c)&&c>=e.from&&c<=e.to)))).filter(e=>!e.authorId||e.authorId===pack.authorId).map(e=>({...e,authorId:pack.authorId}));
}
async function loadOffline(){
  if(language==='en'){const packs=await Promise.all(['chrysostom','jerome'].map(id=>jsonFile('data/en/fathers-'+id+'.json').catch(()=>null)));commentaryEntries=packs.flatMap(normalizePack).filter(e=>['chrysostom','jerome'].includes(e.authorId));return;}
  const packs=await Promise.all(['data/offline-commentaries.json','data/hippolytus-daniel.json','data/tertullian-commentaries.json'].map(p=>jsonFile(p).catch(()=>null)));
  const chrys=normalizePack(packs[0]).filter(e=>e.authorId==='chrysostom'&&e.language==='Українська'&&['Наша Парафія','Благовіст'].includes(e.source)&&e.translation!=='machine'&&!e.translationModel&&!e.id.startsWith('historical-'));
  commentaryEntries=[...chrys,...normalizePack(packs[1]),...normalizePack(packs[2]).filter(e=>e.biblicalParallels?.length)];
}
window.commentaryImportComplete=async ok=>{
  if(!ok){showToast('Не вдалося імпортувати збірку.');return;}
  await loadOffline();goTab('fathers');showToast('Збірку збережено на пристрої');
};
const CYCLE_NAMES={0:'Бесіди на книгу Буття',27:'Тлумачення псалмів',34:'Тлумачення на книгу пророка Ісаї',40:'Тлумачення на книгу пророка Даниїла',61:'Бесіди на Євангеліє від Матфея',60:'Бесіди на Євангеліє від Іоана',87:'Бесіди на Діяння апостолів',73:'Бесіди на Послання до римлян',74:'Бесіди на Перше послання до коринф’ян',75:'Бесіди на Друге послання до коринф’ян',76:'Тлумачення на Послання до галатів',77:'Бесіди на Послання до ефесян',78:'Бесіди на Послання до филип’ян',79:'Тлумачення на Послання до колосян',80:'Тлумачення на Перше послання до солунян',81:'Тлумачення на Друге послання до солунян',82:'Тлумачення на Перше послання до Тимофія',83:'Тлумачення на Друге послання до Тимофія',84:'Тлумачення на Послання до Тита',85:'Тлумачення на Послання до Филимона',86:'Бесіди на Послання до євреїв'};
// Published Ukrainian edition: link metadata only; no offline redistribution licence established.
// Keep online book-level references separate from the verified offline verse index.
function fatherName(id){if(language==='en')return ({chrysostom:'St John Chrysostom',jerome:'St Jerome of Stridon'})[id]||id;return id==='tertullian'?'Тертуліан':id==='hippolytus'?'Священномученик Іполит Римський':commentaryAuthor;}
function fatherCentury(id){const centuries={tertullian:['II–III ст.','2nd–3rd century'],hippolytus:['II–III ст.','2nd–3rd century'],chrysostom:['IV–V ст.','4th–5th century'],jerome:['IV–V ст.','4th–5th century']};return centuries[id]?.[language==='en'?1:0]||'';}
const VOLUME_ORDER=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'];
function workVolume(e){
  if(language==='en')return '';
  if(/^Том\s+[IVX]+(?:,\s*книга\s*\d+)?$/i.test(e.volume||''))return e.volume;
  const v={61:'VII',60:'VIII'};
  return v[e.seriesBook]?'Том '+v[e.seriesBook]:'';
}
function volumeGroup(e){return (workVolume(e).match(/^Том\s+([IVX]+)/i)||[])[1]||'other';}
function workCycle(e){return e.cycleTitle||(e.seriesVerified===true?CYCLE_NAMES[e.seriesBook]:'')||tr('Інші твори','Other works');}
const FATHER_ORDER=['tertullian','hippolytus','chrysostom','jerome'];
function authorRank(id){const i=FATHER_ORDER.indexOf(id);return i<0?99:i;}
function workLocale(){return language==='en'?'en':'uk';}
function sectionLabel(s){return s==='old'?tr('Старий Завіт','Old Testament'):s==='new'?tr('Новий Завіт','New Testament'):tr('Інші твори','Other works');}
function seriesSection(entries){
  const ids=new Set(entries.map(e=>byId.get(e.seriesBook)?.section).filter(s=>s==='old'||s==='new'));
  return ids.size===1?[...ids][0]:'other';
}
function libraryPath(e){return byWorkAuthor(e.authorId)?[e.authorId,workCycle(e),e.id]:e.authorId==='hippolytus'?['hippolytus',volumeGroup(e),e.id]:[e.authorId||'chrysostom',volumeGroup(e),workCycle(e),e.id];}
function checkedRanges(e){
  if(e.referenceSchema!==1||!Array.isArray(e.verseRanges))return [];
  return e.verseRanges.filter(r=>r&&r.evidence==='editorial-lemma'&&byId.has(r.book)&&Number.isInteger(r.chapter)&&r.chapter>=1&&r.chapter<=byId.get(r.book).count&&Number.isInteger(r.first)&&Number.isInteger(r.last)&&r.first>=1&&r.last>=r.first&&typeof r.anchor==='string'&&r.anchor.trim()&&refTarget(r.book,r.chapter,r.first,r.last));
}
function checkedChapter(e){
  const r=e.chapterReference;
  return e.referenceSchema===1&&r?.evidence==='explicit-heading'&&byId.has(r.book)&&Number.isInteger(r.chapter)&&r.chapter>=1&&r.chapter<=byId.get(r.book).count?r:null;
}
function compactRanges(ranges){
  const sorted=ranges.slice().sort((a,b)=>a.book-b.book||a.chapter-b.chapter||a.first-b.first||a.last-b.last);
  const merged=[];
  for(const r of sorted){
    const p=merged.at(-1);
    if(p&&p.book===r.book&&p.chapter===r.chapter&&r.first<=p.last+1)p.last=Math.max(p.last,r.last);
    else merged.push({...r});
  }
  return merged;
}
function rangeCitation(r){const b=byId.get(r.book);return ref(b,r.chapter,r.first)+(r.endChapter&&r.endChapter!==r.chapter?'–'+r.endChapter+(r.last?':'+r.last:''):r.first===r.last?'':'–'+r.last);}
// Unified passage labels; chapter-level evidence is not promoted to verse-level evidence.
function passageRefs(e,context=null,paragraph=null){
  let ranges=[];
  if(e.authorId==='hippolytus'&&language==='uk'){
    ranges=(e.sections||[]).flatMap((s,i)=>paragraph===null||paragraph===i?(s.refs||[]).filter(r=>r.numbering==='filaret_app').map(r=>({book:r.book_id,chapter:r.chapter,first:r.verse_start,last:r.verse_end,relation:r.relation})):[]);
  }else{
    if(paragraph===null)ranges.push(...checkedRanges(e).map(r=>({...r,relation:'commentary'})));
    ranges.push(...(e.biblicalParallels||[]).filter(r=>['explicit-citation','source-note'].includes(r.evidence)&&(paragraph===null||r.paragraph===paragraph)).map(r=>({...r,relation:r.relation==='commentary'?'commentary':'parallel'})));
  }
  return ranges.filter(r=>byId.has(r.book)&&Number.isInteger(r.chapter)&&Number.isInteger(r.first)&&Number.isInteger(r.last)&&r.first>0&&r.last>=r.first&&refTarget(r.book,r.chapter,r.first,r.last)&&(!context||r.book===context.book&&r.chapter===context.chapter&&(!context.verse||r.first<=context.verse&&context.verse<=r.last)));
}

// All internal Bible links share one validated destination and preserve their reading origin.
let refAliasCache=null,refBusy=false;
const referenceTargets=new Map();
function refAliases(){
  if(refAliasCache?.catalog===catalog)return refAliasCache;
  const aliases=new Map();
  const key=s=>s.toLocaleLowerCase().replace(/\s+/g,' ').trim();
  for(const b of catalog.filter(b=>b.section!=='app')){
    for(const a of [b.title,...b.aliases])if(a)aliases.set(key(a.replace(/\.$/,'')),b.id);
  }
  if(language==='uk')for(const [a,b] of Object.entries({'Іоан':60,'Йо':60,'Матф':61,'Марк':62,'Лук':59,'Римл':73,'Флмн':85,'Євр':86,'Об':88,'Йоіл':46,'Іона':49,'Іон':49}))if(byId.has(b))aliases.set(key(a),b);
  const quote=s=>s.replace(/[.*+?^$(){}|[\]\\]/g,ch=>'\\'+ch).replace(/ /g,'\\s+');
  const names=[...aliases.keys()].sort((a,b)=>b.length-a.length).map(quote).join('|');
  refAliasCache={catalog,aliases,key,pattern:new RegExp('(^|[^\\p{L}\\p{N}])('+names+')\\.?\\s+(\\d{1,3})\\s*[:,]\\s*(\\d{1,3})(?:\\s*[–—-]\\s*(\\d{1,3}))?','giu')};
  return refAliasCache;
}
function refTarget(book,chapter,first,last=first){
  const b=byId.get(book);
  if(!(b&&b.section!=='app'&&Number.isInteger(chapter)&&chapter>=1&&chapter<=b.count&&Number.isInteger(first)&&Number.isInteger(last)&&first>=0&&last>=first&&(first>0||last===0)))return false;
  if(first===0)return true;
  const table=referenceTargets.get(language);
  if(!table)return true; // Older development checkout: still validate at navigation.
  const ranges=table[String(book)]?.[String(chapter)]||[];
  return ranges.some(([lo,hi])=>lo<=first&&last<=hi);
}
function referenceButton(book,chapter,first,last,label){
  return refTarget(book,chapter,first,last)?'<button type="button" class="bible-ref-link" data-bible-ref="'+[book,chapter,first,last].join(':')+'" aria-label="'+esc(tr('Перейти: ','Go to: ')+rangeCitation({book,chapter,first,last}))+'">'+esc(label)+'</button>':esc(label);
}
function rangeLink(r){return referenceButton(r.book,r.chapter,r.first,r.last,rangeCitation(r));}
function appendixRefValid(r){
  const end=r.endChapter||r.chapter;
  return end===r.chapter?refTarget(r.book,r.chapter,r.first,r.last):
    end>r.chapter&&refTarget(r.book,r.chapter,r.first,r.first)&&refTarget(r.book,end,r.last,r.last)&&Boolean(r.first)===Boolean(r.last);
}
function appendixRefButton(r,label,html=null){
  if(!appendixRefValid(r))return html??esc(label);
  const data=[r.book,r.chapter,r.first,r.last,...(r.endChapter&&r.endChapter!==r.chapter?[r.endChapter]:[])].join(':');
  return '<button type="button" class="bible-ref-link" data-bible-ref="'+data+'" aria-label="'+esc(tr('Перейти: ','Go to: ')+rangeCitation(r))+'">'+(html??esc(label))+'</button>';
}
// Appendix documents explicitly name books or supply the book in a Gospel table column.
// Keep comparison-edition numbering and incomplete citations plain rather than guessing.
let appendixAliasCache=null;
function appendixAliases(){
  if(appendixAliasCache?.catalog===catalog)return appendixAliasCache;
  const {aliases:original,key}=refAliases(),aliases=new Map(original);
  const extras=language==='uk'?{'Числ':3,'Второзак':4,'Суддів':7,'Єрем':35,'Єзек':39,'Іоїль':46,'Захарія':55,'Софонія':53,'Малах':56,'Варух':38,'1 Сал':80,'Премудр. Соломона':31,'Премудр Соломона':31,'Премудр':31,'Ісая':34,'Юд':71,'Іуд':71,'Флп':78,'Іс Нав':6,'Прем. Сол':31,'Премудр. Ісуса сина Сирахового':32,'Посл. Єр':37}: {'Matt':61,'Matthew':61,'Psalm':27,'Wisdom':31,'Song of Songs':30,'Letter of Jeremiah':37,'1 Samuel':9,'2 Samuel':10,'1 Kings':11,'2 Kings':12,'Mk':62,'Lk':59,'Jn':60,'Isa':34,'Heb':86,'Gen':0,'Ps':27,'2 Macc':23,'1 Macc':22,'3 Macc':24,'Tob':19,'Jude':71,'1 Tim':82,'2 Thess':81,'Acts':87,'Amos':47};
  for(const [name,id] of Object.entries(extras))if(byId.has(id))aliases.set(key(name),id);
  const quote=s=>s.replace(/[.*+?^$\{\}()|[\]\\]/g,ch=>'\\'+ch).replace(/ /g,'\\s+');
  const names=[...aliases.keys()].sort((a,b)=>b.length-a.length).map(quote).join('|');
  const pattern=new RegExp('(^|[^\\p{L}\\p{N}])('+names+')\\.?\\s*(?=\\d|гл\\.|ch\\.)','giu');
  return appendixAliasCache={catalog,aliases,key,pattern};
}
function appendixRefs(text,bookHint=null,articleId=null){
  const {aliases,key,pattern}=appendixAliases(),named=new RegExp(pattern.source,pattern.flags),out=[];
  // Em dashes in prose separate citations, not verses. Parse a verse list separately
  // from a chapter-spanning range (colon notation, or liturgical comma notation).
  const chapterOnly=/^(?:(?:гл\.|ch\.)\s*)?(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?/i;
  function readPassage(book,s){
    const m=/^(\d{1,3})\s*([:,])\s*(\d{1,3})/.exec(s);
    if(!m)return null;
    const chapter=+m[1],first=+m[3],r={book,chapter,first,last:first,endChapter:chapter};
    let length=m[0].length;
    const tail=s.slice(length),dash=/^(\s*[-–]\s*)(\d{1,3})(?!\d)/.exec(tail);
    if(dash){
      const number=+dash[2],rest=tail.slice(dash[0].length);
      const endpoint=/^\s*([:,])\s*(\d{1,3})(?!\d)/.exec(rest);
      const explicitCross=endpoint&&number>chapter&&(endpoint[1]===':'||(m[2]===','&&(number<first||/\s[-–]\s/.test(dash[1]))));
      if(explicitCross){
        r.endChapter=number;r.last=+endpoint[2];length+=dash[0].length+endpoint[0].length;
      }else if(number>=first){
        r.last=number;length+=dash[0].length;
      }
    }
    return {r,length};
  }
  function add(start,end,r){
    if(end<=start||/^\d/.test(text.slice(end)))return false;
    // Do not connect the KJV comparison Psalm to the LXX numbering of this edition.
    if(articleId===94&&r.book===27&&r.chapter===40&&r.first===6&&/\bKJV\b/.test(text))return false;
    if(!appendixRefValid(r))return false;
    out.push({start,end,...r});return true;
  }
  function at(book,start,num,allowChapter){
    const parsed=readPassage(book,text.slice(num));let m,end,r;
    if(parsed){
      end=num+parsed.length;r=parsed.r;
      // Reject an interrupted digit sequence from PDF extraction rather than mislink it.
      if(/^\s+\d(?:[.;,)]|$)/.test(text.slice(end)))return num;
    }else if(allowChapter&&(m=chapterOnly.exec(text.slice(num)))){
      end=num+m[0].length;
      if(byId.get(book)?.count===1&&!/^(?:гл\.|ch\.)/i.test(m[0]))r={book,chapter:1,first:+m[1],last:+(m[2]||m[1])};
      else r={book,chapter:+m[1],first:0,last:0,endChapter:+(m[2]||m[1])};
    }else return num;
    add(start,end,r);
    let c=r.endChapter||r.chapter;
    // Same-book continuation: semicolon + chapter/verse, comma + additional verses.
    if(!r.first)return end;
    for(let i=0;i<30;i++){
      const tail=text.slice(end);
      const semi=/^\s*;\s*/.exec(tail);
      if(semi){
        const begin=end+semi[0].length,next=readPassage(book,text.slice(begin));
        if(!next)break;
        const finish=begin+next.length;
        add(begin,finish,next.r);c=next.r.endChapter||next.r.chapter;end=finish;continue;
      }
      const same=/^\s*[,\.]\s*(\d{1,3})(?:\s*[-–]\s*(\d{1,3}))?/.exec(tail);
      if(!same||/^\s*:/.test(tail.slice(same[0].length)))break;
      const begin=end+same[0].search(/\d/),finish=end+same[0].length;
      const rr={book,chapter:c,first:+same[1],last:+(same[2]||same[1])};
      add(begin,finish,rr);end=finish;
    }
    return end;
  }
  if(bookHint!==null){
    const numbers=/\d{1,3}\s*[:,]\s*\d{1,3}/g;let m;
    while((m=numbers.exec(text))){const end=at(bookHint,m.index,m.index,false);numbers.lastIndex=Math.max(numbers.lastIndex,end);}
  }else{
    let m;while((m=named.exec(text))){
      const book=aliases.get(key(m[2])),start=m.index+m[1].length,num=named.lastIndex;
      const end=at(book,start,num,true);named.lastIndex=Math.max(named.lastIndex,end);
    }
  }
  return out.sort((a,b)=>a.start-b.start).filter((r,i,a)=>!i||r.start>=a[i-1].end);
}
function appendixText(text,articleId=null){
  let html='',at=0;
  for(const r of appendixRefs(text,null,articleId)){html+=esc(text.slice(at,r.start))+appendixRefButton(r,text.slice(r.start,r.end));at=r.end;}
  return html+esc(text.slice(at));
}
// Preserve original punctuation; recognize named references and unambiguous same-book continuations.
function parsedRefs(text,{notes=false,entry=null,paragraph=null}={}){
  const {aliases,key,pattern}=refAliases(),out=[];
  const rx=new RegExp(pattern.source,pattern.flags);
  let m;
  while((m=rx.exec(text))){
    const start=m.index+m[1].length,book=aliases.get(key(m[2])),chapter=Number(m[3]),first=Number(m[4]),last=Number(m[5]||m[4]),end=rx.lastIndex;
    const accept=(s,e,c,f,l)=>{
      if(/^[\d:]|^\s*[–—-]\s*\d+\s*:/.test(text.slice(e)))return;
      if(!refTarget(book,c,f,l))return;
      // Patristic texts may use a different Psalter/Daniel numbering. Only aligned index links are safe there.
      if(entry&&[17,21,27,35,40].includes(book)&&!passageRefs(entry,null,paragraph).some(r=>r.book===book&&r.chapter===c&&r.first<=f&&r.last>=l))return;
      out.push({start:s,end:e,book,chapter:c,first:f,last:l});
    };
    accept(start,end,chapter,first,last);
    let cursor=end,c=chapter;
    for(let n=0;n<20;n++){
      const tail=text.slice(cursor);
      const next=tail.match(/^\s*;\s*(\d{1,3})\s*[:,]\s*(\d{1,3})(?:\s*[–—-]\s*(\d{1,3}))?/);
      const same=next?null:tail.match(/^\s*,\s*(\d{1,3})(?:\s*[–—-]\s*(\d{1,3}))?(?!\d|\s*:)/);
      if(!next&&!same)break;
      const z=next||same,raw=z[0],digits=raw.search(/\d/);
      if(next)c=Number(next[1]);
      const f=Number(next?next[2]:same[1]),l=Number((next?next[3]:same[2])||f);
      accept(cursor+digits,cursor+raw.length,c,f,l);
      cursor+=raw.length;
    }
    rx.lastIndex=Math.max(rx.lastIndex,cursor);
  }
  return out;
}
function linkifyRefs(text,options={}){
  let html='',at=0;
  // Both editions use validated destinations and the same reading-position return stack.
  const refs=language==='en'?appendixRefs(text).filter(r=>!options.entry||![17,21,27,35,40].includes(r.book)||r.first>0&&(!r.endChapter||r.endChapter===r.chapter)&&passageRefs(options.entry).some(p=>p.book===r.book&&p.chapter===r.chapter&&p.first<=r.first&&p.last>=r.last)):parsedRefs(text,options);
  for(const r of refs){
    if(r.start<at)continue;
    html+=esc(text.slice(at,r.start))+(language==='en'?appendixRefButton(r,text.slice(r.start,r.end)):referenceButton(r.book,r.chapter,r.first,r.last,text.slice(r.start,r.end)));
    at=r.end;
  }
  return html+esc(text.slice(at));
}
function noteGroups(text){
  const marks=[...text.matchAll(/\[(\d+)\]/g)];
  return marks.map((m,i)=>({v:Number(m[1]),text:text.slice(m.index+m[0].length,marks[i+1]?.index??text.length)}));
}
function noteMarkup(text,b,ch){
  const groups=noteGroups(text);
  if(!groups.length)return linkifyRefs(text,{notes:true});
  const first=text.indexOf('[');
  return esc(text.slice(0,first))+groups.map(g=>referenceButton(b.id,ch.n,g.v,g.v,'['+g.v+']')+linkifyRefs(g.text,{notes:true})).join('');
}
// Conventional short book names are used only in compact annotations.
// The destination toolbar, accessibility labels, and copied Scripture retain full names.
const EN_NOTE_BOOKS={0:'Gen.',1:'Exod.',2:'Lev.',3:'Num.',4:'Deut.',6:'Josh.',7:'Judg.',8:'Ruth',9:'1 Sam.',10:'2 Sam.',11:'1 Kgs.',12:'2 Kgs.',13:'1 Chr.',14:'2 Chr.',15:'Ezra',16:'1 Esd.',17:'2 Esd.',19:'Tob.',20:'Jdt.',21:'Esth.',22:'1 Macc.',23:'2 Macc.',24:'3 Macc.',26:'Job',27:'Ps.',28:'Prov.',29:'Eccl.',30:'Song',31:'Wis.',32:'Sir.',34:'Isa.',35:'Jer.',36:'Lam.',37:'Ep. Jer.',38:'Bar.',39:'Ezek.',40:'Dan.',45:'Hos.',46:'Joel',47:'Amos',48:'Obad.',49:'Jonah',50:'Mic.',51:'Nah.',52:'Hab.',53:'Zeph.',54:'Hag.',55:'Zech.',56:'Mal.',59:'Luke',60:'John',61:'Matt.',62:'Mark',65:'Jas.',66:'1 Pet.',67:'2 Pet.',68:'1 John',69:'2 John',70:'3 John',71:'Jude',73:'Rom.',74:'1 Cor.',75:'2 Cor.',76:'Gal.',77:'Eph.',78:'Phil.',79:'Col.',80:'1 Thess.',81:'2 Thess.',82:'1 Tim.',83:'2 Tim.',84:'Titus',85:'Phlm.',86:'Heb.',87:'Acts',88:'Rev.',100:'Sus.',101:'Bel',102:'Pr. Man.'};
function compactEnglishReference(book,chapter,first,last){
  const name=EN_NOTE_BOOKS[book]||byId.get(book)?.title||'';
  return name+' '+chapter+':'+first+(first===last?'':'–'+last);
}
function englishNotesMarkup(c,verse=null){
  const native=c.ch.nativeNotes||{},filaret=c.ch.filaretRefs||{},keys=[...new Set([...Object.keys(native),...Object.keys(filaret)])];
  const active=keys.filter(key=>verse===null||verseIncludes(key,Number(verse))||verseIncludes(verse,Number(key)));
  active.sort((a,b)=>parseInt(a,10)-parseInt(b,10));
  const groups=active.map(key=>{
    const paragraphs=(native[key]||[]).map(n=>linkifyRefs(n.text,{notes:true}));
    const references=(filaret[key]||[]).filter(r=>refTarget(...r)).map(([book,chapter,first,last])=>referenceButton(book,chapter,first,last,compactEnglishReference(book,chapter,first,last)));
    const first=parseInt(key,10),last=parseInt(key.split(/[-–]/).at(-1),10)||first;
    const heading=verse===null?referenceButton(c.b.id,c.ch.n,first,last,'['+key+']')+' ':'';
    const body=[...paragraphs,...(references.length?[references.join('; ') + '.']:[])].join(' ');
    return body?'<span class="inline-note-group">'+heading+body+'</span>':'';
  }).filter(Boolean);
  return groups.length?'<p class="note compact-notes">'+groups.join(' ')+'</p>':'';
}
function verseNotesMarkup(c,v,t){
  if(language==='en'){
    const html=englishNotesMarkup(c,v);
    return html?'<section class="verse-note-links"><p class="label">'+esc(tr('Примітки й паралельні місця','Notes and cross-references'))+'</p>'+html+'</section>':'';
  }
  const notes=c.ch.rows.filter(([n])=>n<0).map(([,s])=>s),groups=notes.flatMap(noteGroups).filter(g=>g.v===Number(v));
  const marks=[...new Set((t.match(/\*+/g)||[]))];
  const foot=notes.filter(s=>marks.includes(s.match(/^\s*(\*+)/)?.[1]));
  if(!groups.length&&!foot.length)return '';
  return '<section class="verse-note-links"><p class="label">'+esc(tr('Примітки й паралельні місця','Notes and cross-references'))+'</p>'+foot.map(s=>'<p class="note">'+linkifyRefs(s,{notes:true})+'</p>').join('')+groups.map(g=>'<p class="note">'+linkifyRefs(g.text.trim(),{notes:true})+'</p>').join('')+'</section>';
}
// A second toolbar row inside the single translucent reading header.
const referenceBar=document.createElement('section');
referenceBar.className='reference-bar';referenceBar.hidden=true;referenceBar.setAttribute('aria-label','Біблійна навігація');
const referenceReturn=document.createElement('button');
referenceReturn.type='button';referenceReturn.className='reference-return';referenceReturn.dataset.action='reference-return';
const referenceCaption=document.createElement('div');referenceCaption.className='reference-caption';
const referenceDestination=document.createElement('strong');referenceDestination.className='reference-destination';
const referenceOrigin=document.createElement('span');referenceOrigin.className='reference-origin';
referenceCaption.append(referenceDestination,referenceOrigin);
const referenceDismiss=document.createElement('button');
referenceDismiss.type='button';referenceDismiss.className='reference-dismiss icon-button';referenceDismiss.dataset.action='reference-dismiss';
referenceDismiss.innerHTML='<svg class="ico" aria-hidden="true" viewBox="0 0 24 24"><path d="m6 15 6-6 6 6"/></svg>';
referenceBar.append(referenceReturn,referenceCaption,referenceDismiss);
$('reader-chrome').append(referenceBar);
function syncReferenceReturn(){
  const prev=historyStack.at(-1),origin=prev?.linkOrigin,active=!!origin&&!prev.linkDismissed&&view==='reader';
  referenceBar.hidden=!active;
  document.body.classList.toggle('has-reference',active);
  referenceBar.inert=!overlay.hidden;
  if(!active)return;
  referenceBar.setAttribute('aria-label',tr('Біблійна навігація','Passage navigation'));
  const kind=origin.sheet?.info?tr('До інформації','To information'):prev.view==='article'||prev.view==='scans'?tr('До додатка','To appendix'):origin.sheet?.reading||(!origin.sheet&&prev.view==='fathers')?tr('До тлумачення','To commentary'):origin.sheet||origin.openNotes?.some(Boolean)?tr('До приміток','To notes'):tr('До попереднього місця','To previous passage');
  referenceReturn.innerHTML=icon('prev')+'<span>'+esc(tr('Назад','Back'))+'</span>';
  referenceReturn.setAttribute('aria-label',kind);
  referenceReturn.title=kind;
  referenceDismiss.setAttribute('aria-label',tr('Згорнути панель переходу','Dismiss passage bar'));
  referenceDismiss.title=tr('Згорнути панель переходу','Dismiss passage bar');
  const target=prev.linkTarget;
  const same=current&&target&&current.b.id===target.book&&current.ch.n>=target.chapter&&current.ch.n<=(target.endChapter||target.chapter);
  const destination=current?(same?rangeCitation(target):ref(current.b,current.ch.n,0)):target?rangeCitation(target):'';
  referenceDestination.textContent=destination;referenceDestination.title=destination;
  referenceOrigin.textContent=kind;
  if(!overlay.hidden)referenceBar.setAttribute('aria-hidden','true');else referenceBar.removeAttribute('aria-hidden');
}
function dismissReferenceBar(){
  const prev=historyStack.at(-1);
  if(!prev?.linkOrigin||prev.linkDismissed)return;
  const edge=readingTop(),anchor=immersiveReadingAnchor(edge);
  const offset=anchor?anchor.getBoundingClientRect().top-edge:0;
  prev.linkDismissed=true;
  syncReferenceReturn();
  if(anchor?.isConnected)main.scrollTop+=anchor.getBoundingClientRect().top-readingTop()-offset;
  main.focus({preventScroll:true});
  savePlace();
}
function captureReferenceOrigin(){
  const openNotes=[...page.querySelectorAll('details.notes')].map(n=>n.open);
  const snapshot={openNotes,selectedRow,commentaryFromVerse,commentaryAuthorSelected,chapterCommentaryFromVerse,focusReading,scroll:main.scrollTop};
  if(!overlay.hidden)snapshot.sheet={title:sheet.querySelector('#sheet-title')?.textContent||'',body:sheet.querySelector('.sheet-body')?.innerHTML||'',scroll:sheet.querySelector('.sheet-body')?.scrollTop||0,reading:sheet.classList.contains('reading-sheet'),info:!!sheet.querySelector('.info-menu'),backAction:sheet.querySelector('.sheet-back')?.dataset.action||''};
  return snapshot;
}
async function followBibleRef(raw){
  if(refBusy||switchingLanguage||freezing)return;
  const parts=raw.split(':').map(Number);
  if(parts.length!==4&&parts.length!==5)return;
  const [book,chapter,first,last,endChapter=chapter]=parts;
  if(!appendixRefValid({book,chapter,first,last,endChapter}))return;
  refBusy=true;
  const startVersion=version,wasOpen=!overlay.hidden,source=sheet.querySelector('.sheet-body');
  try{
    const chapters=await getBook(book),ch=chapters.find(c=>c.n===chapter);
    if(version!==startVersion||switchingLanguage||wasOpen!==!overlay.hidden||(wasOpen&&source!==sheet.querySelector('.sheet-body')))return;
    const row=first?ch?.rows.findIndex(([v])=>verseIncludes(v,first)):-1;
    const end=first?(endChapter===chapter?ch?.rows.findIndex(([v])=>verseIncludes(v,last)):ch?.rows.findLastIndex(([v])=>parseInt(v,10)>0)):-1;
    if(!ch||(first&&(row<0||end<row))){showToast(tr('Посилання відсутнє в цій редакції','Reference not available in this edition'));return;}
    const origin=captureReferenceOrigin();
    pushHistory();
    historyStack.at(-1).linkOrigin=origin;
    historyStack.at(-1).linkTarget={book,chapter,first,last,endChapter};
    if(focusReading)setFocusReading(false);
    await openChapter(book,chapter,first?row:null,{flash:!!first,rangeEnd:first?end:null});
    syncReferenceReturn();
  }catch(_){showToast(tr('Не вдалося відкрити уривок','Unable to open passage'));}
  finally{refBusy=false;}
}
function restoreReferenceOrigin(origin){
  // Wait for openChapter's deferred scroll restoration, then restore the original sheet and exact scroll.
  requestAnimationFrame(()=>requestAnimationFrame(()=>{
    [...page.querySelectorAll('details.notes')].forEach((d,i)=>{d.open=!!origin.openNotes[i];});
    syncReferenceReturn();
    main.scrollTop=origin.scroll;
    selectedRow=origin.selectedRow;commentaryFromVerse=origin.commentaryFromVerse;commentaryAuthorSelected=origin.commentaryAuthorSelected;chapterCommentaryFromVerse=!!origin.chapterCommentaryFromVerse;
    if(origin.focusReading&&!focusReading)setFocusReading(true);
    if(origin.sheet){
      sheetOpen(origin.sheet.title,origin.sheet.body,{reading:origin.sheet.reading,scroll:origin.sheet.scroll,backAction:origin.sheet.backAction});
    }
    syncReferenceReturn();
  }));
}

function passageLabel(e,context=null,paragraph=null){
  const rs=passageRefs(e,context,paragraph),labels=[];
  const direct=compactRanges(rs.filter(r=>r.relation==='commentary'));
  const other=compactRanges(rs.filter(r=>r.relation!=='commentary'));
  if(direct.length)labels.push(tr('Тлумачення: ','Commentary: ')+direct.map(rangeCitation).join('; '));
  if(paragraph===null&&!direct.length){
    const ch=checkedChapter(e);
    if(ch&&(!context||ch.book===context.book&&ch.chapter===context.chapter))labels.push(tr('Тлумачення глави: ','Chapter commentary: ')+ref(byId.get(ch.book),ch.chapter,0));
  }
  if(other.length)labels.push(tr('Біблійні паралелі: ','Biblical parallels: ')+other.map(rangeCitation).join('; '));
  return labels.join(' · ');
}
function passageMarkup(e,context=null,paragraph=null){
  const rs=passageRefs(e,context,paragraph),labels=[];
  const direct=compactRanges(rs.filter(r=>r.relation==='commentary')),other=compactRanges(rs.filter(r=>r.relation!=='commentary'));
  if(direct.length)labels.push(tr('Тлумачення: ','Commentary: ')+direct.map(rangeLink).join('; '));
  if(paragraph===null&&!direct.length){
    const ch=checkedChapter(e);
    if(ch&&(!context||ch.book===context.book&&ch.chapter===context.chapter))labels.push(tr('Тлумачення глави: ','Chapter commentary: ')+referenceButton(ch.book,ch.chapter,0,0,ref(byId.get(ch.book),ch.chapter,0)));
  }
  if(other.length)labels.push(tr('Біблійні паралелі: ','Biblical parallels: ')+other.map(rangeLink).join('; '));
  return labels.length?'<p class="ref commentary-passage">'+labels.join(' · ')+'</p>':'';
}
function workCitation(e,context=null){
  const parts=[workVolume(e)];
  if(context){
    if(context.verse>0)return parts.filter(Boolean).join(' · ');
    const ranges=compactRanges(checkedRanges(e).filter(r=>r.book===context.book&&r.chapter===context.chapter));
    if(ranges.length&&e.authorId!=='theophylact'){
      const short=ranges.slice(0,3).map(r=>r.first+(r.first===r.last?'':'–'+r.last)).join(', ');
      parts.push(tr('Вірші ','Verses ')+short+(ranges.length>3?'…':''));
    }
    return parts.filter(Boolean).join(' · ');
  }
  const ranges=compactRanges(checkedRanges(e));
  if(ranges.length){
    // Full references remain in the index; the presentation never enumerates every verse.
    parts.push(ranges.slice(0,3).map(rangeCitation).join('; ')+(ranges.length>3?'…':''));
  }else if(checkedChapter(e)){
    const r=checkedChapter(e);parts.push(ref(byId.get(r.book),r.chapter,0));
  }
  return parts.filter(Boolean).join(' · ');
}
function workTitle(e){return (e.title||'').trim().replace(/\.$/,'');}
// Published sequence, not lexical ordering of Ukrainian ordinal words.
const ORDINAL_FORMS=[
  ['перший','перша','перше'],['другий','друга','друге'],['третій','третя','третє'],['четвертий','четверта','четверте'],
  ['пятий','пята','пяте'],['шостий','шоста','шосте'],['сьомий','сьома','сьоме'],['восьмий','восьма','восьме'],
  ['девятий','девята','девяте'],['десятий','десята','десяте'],['одинадцятий','одинадцята','одинадцяте'],['дванадцятий','дванадцята','дванадцяте'],
  ['тринадцятий','тринадцята','тринадцяте'],['чотирнадцятий','чотирнадцята','чотирнадцяте'],['пятнадцятий','пятнадцята','пятнадцяте'],
  ['шістнадцятий','шістнадцята','шістнадцяте'],['сімнадцятий','сімнадцята','сімнадцяте'],['вісімнадцятий','вісімнадцята','вісімнадцяте'],
  ['девятнадцятий','девятнадцята','девятнадцяте'],['двадцятий','двадцята','двадцяте']
];
const ORDINAL_LOOKUP=new Map(ORDINAL_FORMS.flatMap((forms,i)=>forms.map(w=>[w,i+1])));
const TENS_ORDER=new Map([['двадцять',20],['тридцять',30],['сорок',40],['пятдесят',50],['шістдесят',60],['сімдесят',70],['вісімдесят',80],['девяносто',90]]);
for(const [word,n] of [['тридцят',30],['сороков',40],['пятдесят',50],['шістдесят',60],['сімдесят',70],['вісімдесят',80],['девяност',90]]){
  for(const suffix of ['ий','а','е'])ORDINAL_LOOKUP.set(word+suffix,n);
}
function titleOrder(e){
  const title=workTitle(e).toLocaleLowerCase('uk').replace(/['’ʼ‘]/g,'');
  if(/^(?:передмова|вступ|введення)\b/u.test(title)||/^(?:передмова|вступ|введення)(?:\s|$|[.:])/u.test(title))return 0;
  let m=title.match(/^(?:бесіда|слово|глава|розділ|тлумачення)\s+(\d+)(?!\d)/u);
  if(!m&&workCycle(e)==='Тлумачення псалмів')m=title.match(/(?:^|[\s-])псалом\s+(\d+)(?!\d)/u);
  if(m)return Number(m[1]);
  m=title.match(/^(?:бесіда|слово|глава|розділ)\s+([а-яіїєґ]+)(?:\s+([а-яіїєґ]+))?/u);
  if(m){
    const tens=TENS_ORDER.get(m[1]),units=ORDINAL_LOOKUP.get(m[2]);
    if(tens&&units>=1&&units<=9)return tens+units;
    if(ORDINAL_LOOKUP.has(m[1]))return ORDINAL_LOOKUP.get(m[1]);
  }
  return Number.isInteger(e.number)&&e.number>=0?e.number:Number.MAX_SAFE_INTEGER;
}
function naturalWorks(a,b){
  // Group before comparing ordinal values to avoid inconsistent pairwise sorting.
  const author=authorRank(a.authorId)-authorRank(b.authorId);
  const vol=volumeRank(a)-volumeRank(b);
  const canonical=language==='en'?canonicalBookRank(a.seriesBook)-canonicalBookRank(b.seriesBook):0;
  const cycle=workCycle(a).localeCompare(workCycle(b),workLocale(),{numeric:true});
  return author||vol||canonical||cycle||titleOrder(a)-titleOrder(b)||workTitle(a).localeCompare(workTitle(b),workLocale(),{numeric:true,sensitivity:'base'})||String(a.id).localeCompare(String(b.id));
}
function volumeRank(e){
  const i=VOLUME_ORDER.indexOf(volumeGroup(e));
  return i<0?99:i;
}
function canonicalBookRank(id){
  const i=[...byId.values()].filter(b=>b.section!=='app').findIndex(b=>b.id===id);
  return i<0?999:i;
}
function groupOrder(a,b,groups){
  const other=tr('Інші твори','Other works');
  if(a===other)return b===a?0:1;
  if(b===other)return -1;
  const aa=groups.get(a),bb=groups.get(b);
  if(byWorkAuthor(fatherPath[0]))return Math.min(...aa.map(e=>canonicalBookRank(e.seriesBook)))-Math.min(...bb.map(e=>canonicalBookRank(e.seriesBook)))||a.localeCompare(b,workLocale(),{numeric:true});
  const part=es=>Math.min(...es.map(e=>Number(workVolume(e).match(/книга\s+(\d+)/i)?.[1]||0)));
  return part(aa)-part(bb)||a.localeCompare(b,'uk',{numeric:true});
}
function workRow(e,withCycle=false,context=null){
  const citation=[withCycle&&!context?fatherName(e.authorId)+' · '+workCycle(e):'',e.authorId==='hippolytus'&&language==='uk'?'Книга '+volumeGroup(e):workVolume(e),passageLabel(e,context)].filter(Boolean).join(' · ');
  const title=context&&(e.authorId==='tertullian'||language==='en')?workCycle(e)+' · '+workTitle(e):workTitle(e);
  return '<button class="row work-row" data-action="commentary-text:'+commentaryEntries.indexOf(e)+'"><span class="row-main"><span class="row-title">'+esc(title)+'</span>'+(citation?'<span class="sub work-citation">'+esc(citation)+'</span>':'')+'</span>'+icon('next','end')+'</button>';
}
function fatherGroupRow(action,title,subtitle,count){
  return '<button class="row father-group" data-action="'+esc(action)+'"><span class="row-main"><span class="row-title">'+esc(title)+'</span>'+(subtitle?'<span class="sub">'+esc(subtitle)+'</span>':'')+'</span>'+(count===undefined?'':'<span class="count">'+count+'</span>')+icon('next','end')+'</button>';
}
function scopedFathers(){
  let items=commentaryEntries.filter(isOffline);
  if(fatherPath.length>=1)items=items.filter(e=>(e.authorId||'chrysostom')===fatherPath[0]);
  if(fatherPath.length>=2)items=items.filter(e=>byWorkAuthor(fatherPath[0])?workCycle(e)===fatherPath[1]:volumeGroup(e)===fatherPath[1]);
  if(fatherPath.length>=3&&!shortPathAuthor(fatherPath[0]))items=items.filter(e=>workCycle(e)===fatherPath[2]);
  return items;
}
function fatherGo(value,targetPath=null){
  fatherScroll.push({path:fatherPath.slice(),query:fatherQuery,limit:fatherLimit,scroll:main.scrollTop});
  fatherPath=targetPath||fatherPath.concat(value);
  fatherQuery='';fatherLimit=60;showFathers();main.scrollTop=0;animateReading(page);
}
function fatherBack(){
  if(!fatherPath.length)return false;
  const prev=fatherScroll.pop();
  if(prev){fatherPath=prev.path;fatherQuery=prev.query;fatherLimit=prev.limit;}
  else{fatherPath=fatherPath.slice(0,-1);fatherQuery='';fatherLimit=60;}
  showFathers();main.scrollTop=prev?.scroll||0;animateReading(page);return true;
}
function fatherTurns(e){
  const sequence=scopedFathers().slice().sort(naturalWorks),i=sequence.findIndex(x=>x.id===e.id);
  if(i<0||sequence.length<2)return '';
  const button=(target,label,ico)=>target?'<button class="btn father-turn" data-action="father-turn:'+commentaryEntries.indexOf(target)+'" aria-label="'+esc(label+': '+workTitle(target))+'">'+icon(ico)+'<span class="row-main"><span>'+esc(label)+'</span><span class="sub">'+esc(workTitle(target))+'</span></span></button>':'<span></span>';
  return '<div class="buttons father-turns">'+button(sequence[i-1],tr('Назад','Previous'),'prev')+button(sequence[i+1],tr('Далі','Next'),'next')+'</div>';
}
function showFathers(){
  const depth=fatherPath.length,all=scopedFathers();
  const back=depth?actButton('father-back',depth===1?tr('Отці','Fathers'):depth===2?fatherName(fatherPath[0]):byWorkAuthor(fatherPath[0])?fatherPath[1]:fatherPath[0]==='hippolytus'?'Книга '+fatherPath[1]:depth===4?fatherPath[2]:(fatherPath[1]==='other'?'Інші видання':'Том '+fatherPath[1]),'btn father-back','prev'):'';
  if(depth===4||(shortPathAuthor(fatherPath[0])&&depth===3)){
    const e=commentaryEntries.find(x=>x.id===fatherPath[depth-1]&&isOffline(x));
    if(!e){fatherBack();return;}
    page.innerHTML=back+'<header class="work-head">'+(e.authorId==='hippolytus'&&language==='uk'?'<p class="sub">'+esc(workCycle(e)+' · Книга '+volumeGroup(e))+'</p><h1>'+esc(workTitle(e))+'</h1>':'<h1>'+esc(workTitle(e))+'</h1><p class="sub">'+esc(workCycle(e))+'</p>' )+'</header>'+passageMarkup(e)+workBody(e)+fatherTurns(e);
    syncFullscreenControl();return;
  }
  const title=depth===0?tr('Отці та церковні письменники','Church Fathers'):depth===1?fatherName(fatherPath[0]):depth===2?(byWorkAuthor(fatherPath[0])?fatherPath[1]:fatherPath[0]==='hippolytus'?'Книга '+fatherPath[1]:fatherPath[1]==='other'?'Інші видання':'Том '+fatherPath[1]):fatherPath[2];
  const authors=depth===0?'<div class="father-author-list">'+commentaryAuthors(all).map(g=>fatherGroupRow('father-select:'+encodeURIComponent(g.key),g.name,fatherCentury(g.key),g.entries.length)).join('')+'</div>':'';
  const century=depth===1&&fatherCentury(fatherPath[0])?'<p class="sub father-century">'+esc(fatherCentury(fatherPath[0]))+'</p>':'';
  const introduction=depth===1&&fatherPath[0]==='hippolytus'&&language==='uk'?'<p class="ref">'+esc(HIPPOLYTUS_TITLE)+'</p>':'';
  const search=field('father-query',depth?tr('Знайти твір або уривок','Find a work or passage'):tr('Пошук у всій бібліотеці','Search the library'),fatherQuery);
  page.innerHTML=back+heading(title)+century+introduction+search+authors+'<div id="father-list"></div>';
  listFathers();
  syncFullscreenControl();
}
function listFathers(){
  const out=$('father-list');if(!out)return;
  const term=fold(fatherQuery).trim(),all=scopedFathers(),depth=fatherPath.length;
  const rootAuthors=page.querySelector('.father-author-list');
  if(rootAuthors)rootAuthors.hidden=!!term;
  if(!depth&&!term){out.innerHTML='';return;}
  if(term||depth>=3||(shortPathAuthor(fatherPath[0])&&depth===2)){
    const matched=(term?all.filter(e=>fold(fatherName(e.authorId)+' '+workTitle(e)+' '+workCycle(e)+' '+passageLabel(e)).includes(term)||e.paragraphs.some(p=>fold(p).includes(term))):all).sort(naturalWorks);
    const visible=matched.slice(0,fatherLimit);
    let previous='',html=term?'<p class="sub father-results">'+esc(tr('Знайдено: ','Results: ')+matched.length)+'</p>':'';
    for(const e of visible){
      // Keep source order; chapter dividers only when the source explicitly supplies it.
      const ch=checkedChapter(e),group=!term&&language==='en'&&e.authorId==='jerome'&&ch?tr('Глава ','Chapter ')+ch.chapter:'';
      if(group&&group!==previous)html+='<h2 class="father-section">'+esc(group)+'</h2>';
      previous=group;html+=workRow(e,depth<2||!!term&&depth===1);
    }
    out.innerHTML=html+(matched.length>fatherLimit?actButton('father-more','Показати ще','btn more'):'')+(!matched.length?'<p class="sub">'+tr('Немає збігів.','No matches.')+'</p>':'');
    return;
  }
  const groups=new Map();
  for(const e of all){
    const key=byWorkAuthor(fatherPath[0])?workCycle(e):fatherPath.length===1?volumeGroup(e):workCycle(e);
    if(!groups.has(key))groups.set(key,[]);groups.get(key).push(e);
  }
  const order=[...groups.keys()].sort((a,b)=>fatherPath.length===1&&!byWorkAuthor(fatherPath[0])?(a==='other'?99:VOLUME_ORDER.indexOf(a))-(b==='other'?99:VOLUME_ORDER.indexOf(b)):groupOrder(a,b,groups));
  const volume=depth===1&&!byWorkAuthor(fatherPath[0]);
  const row=key=>{
    const works=groups.get(key);
    const names=volume?[...new Set(works.map(workCycle))].filter(n=>n!=='Інші твори').join(' · '):'';
    return fatherGroupRow((volume?'father-volume:':'father-cycle:')+encodeURIComponent(key),volume?(key==='other'?'Інші видання':(fatherPath[0]==='hippolytus'?'Книга ':'Том ')+key):key,fatherPath[0]==='hippolytus'?'':names,works.length);
  };
  if(language==='en'&&depth===1){
    out.innerHTML=['old','new','other'].map(s=>{
      const keys=order.filter(k=>seriesSection(groups.get(k))===s);
      return keys.length?'<section class="father-series"><h2 class="father-section">'+esc(sectionLabel(s))+'</h2>'+keys.map(row).join('')+'</section>':'';
    }).join('');
  }else out.innerHTML=order.map(row).join('');
  if(!out.innerHTML)out.innerHTML='<p class="sub">'+tr('Немає творів.','No works.')+'</p>';
}
function matchingSections(e,b,c,v){
  if(!Array.isArray(e.verseSections))return [];
  return e.verseSections.filter(s=>s&&Number.isInteger(s.start)&&Number.isInteger(s.end)&&s.start>=0&&s.end>s.start&&s.end<=e.paragraphs.length&&checkedRanges({referenceSchema:1,verseRanges:s.ranges}).some(r=>r.book===b&&r.chapter===c&&v>=r.first&&v<=r.last));
}
function chrysostomParallels(e,b,c,v=0){
  if((!['chrysostom','tertullian'].includes(e.authorId||'chrysostom'))||!Array.isArray(e.biblicalParallels))return [];
  return e.biblicalParallels.filter(r=>['explicit-citation','source-note'].includes(r.evidence)&&r.book===b&&r.chapter===c&&Number.isInteger(r.first)&&Number.isInteger(r.last)&&r.first>0&&r.last>=r.first&&refTarget(b,c,r.first,r.last)&&(!v||r.first<=v&&v<=r.last)&&Number.isInteger(r.paragraph)&&r.paragraph>=0&&r.paragraph<e.paragraphs.length);
}
function directCommentary(e,b,c,v=0){
  if(e.authorId==='tertullian')return chrysostomParallels(e,b,c,v).some(r=>r.relation==='commentary');
  if(e.authorId==='hippolytus'&&language==='uk')return hippolytusSections(e,b,c,v).some(x=>x.refs.some(r=>r.relation==='commentary'));
  const exact=checkedRanges(e).some(r=>r.book===b&&r.chapter===c&&(!v||r.first<=v&&v<=r.last));
  const chapter=checkedChapter(e);
  return exact||!v&&(!!chapter&&chapter.book===b&&chapter.chapter===c||language==='en'&&e.englishChapters?.some(([book,n])=>book===b&&n===c));
}
function commentaryMatches(b,c,v=0){const bookId=b;
  return commentaryEntries.filter(e=>{
    if(!isOffline(e))return false;
    // Hippolytus has a section-level provisional index, not editorial-lemma ranges.
    if(e.authorId==='hippolytus'&&language==='uk')return hippolytusSections(e,b,c,v).length>0;
    if(e.authorId==='tertullian')return chrysostomParallels(e,b,c,v).length>0;
    if(e.editorialStatus==='draft')return false;
    return directCommentary(e,b,c,v)||chrysostomParallels(e,b,c,v).length>0;
  }).sort((a,b)=>Number(directCommentary(b,bookId,c,v))-Number(directCommentary(a,bookId,c,v))||naturalWorks(a,b));
}
function commentaryHeading(entries,b,c,v=0){
  // A citation or allusion alone must not be presented as a direct commentary.
  const direct=entries.some(e=>directCommentary(e,b,c,v));
  return direct?(v?tr('Тлумачення вірша','Verse commentary'):tr('Тлумачення глави','Chapter commentary')):tr('Біблійні паралелі','Biblical parallels');
}
function commentaryAuthors(entries){
  const groups=new Map();
  for(const e of entries){
    const key=e.authorId||'chrysostom',name=fatherName(key);
    if(!groups.has(key))groups.set(key,{key,name,entries:[]});
    groups.get(key).entries.push(e);
  }
  return [...groups.values()].sort((a,b)=>authorRank(a.key)-authorRank(b.key)||a.name.localeCompare(b.name,workLocale()));
}
let chapterCommentaryFromVerse=false;
function showCommentaries(verse=false,author=null,openSingle=false){
  if(!current)return;
  const {b,ch}=current;
  commentaryFromVerse=verse;
  const v=verse?current.ch.rows[selectedRow]?.[0]:0;
  if(verse&&(!Number.isInteger(v)||v<=0)){closeSheet();return;}
  const entries=commentaryMatches(b.id,ch.n,v);
  if(!entries.length){if(verse)selectVerse(selectedRow);else closeSheet();return;}
  const groups=commentaryAuthors(entries).sort((a,z)=>Number(z.entries.some(e=>directCommentary(e,b.id,ch.n,v)))-Number(a.entries.some(e=>directCommentary(e,b.id,ch.n,v)))),selected=groups.find(g=>g.key===author);
  commentaryAuthorSelected=selected?selected.key:null;
  const context={book:b.id,chapter:ch.n,verse:v};
  if(openSingle&&selected?.entries.length===1){showCommentaryText(commentaryEntries.indexOf(selected.entries[0]));return;}
  let html='<p class="ref commentary-reference">'+esc(ref(b,ch.n,v))+'</p>';
  if(selected){
    html+=actButton('commentary-authors','До отців','action','prev')+selected.entries.map(e=>workRow(e,false,context)).join('');
  }else{
    html+=groups.map(g=>fatherGroupRow('commentary-author:'+encodeURIComponent(g.key),g.name,fatherCentury(g.key),g.entries.length)).join('');

    if(verse||chapterCommentaryFromVerse)html+=actButton('commentary-back','До вірша','action','prev');
  }
  sheetOpen(selected?selected.name:commentaryHeading(entries,b.id,ch.n,v),html);
}
const HIPPOLYTUS_TITLE='Тлумачення на книгу пророка Даниїла';
function hippolytusParagraph(e,i,fullNumber=false){
  const section=e.sections[i].section;
  const number=fullNumber?section:section.split('.').at(-1);
  const prefix=section+' ';
  const raw=e.paragraphs[i];
  const text=raw.startsWith(prefix)?raw.slice(prefix.length):raw;
  return '<p class="hippolytus-paragraph"><span class="hippolytus-number" aria-label="Параграф '+esc(section)+'">'+esc(number)+'</span> '+linkifyRefs(text,{entry:e,paragraph:i})+'</p>';
}
// Match only explicit, indexed ranges in the bundled Filaret numbering.
const HIPPOLYTUS_RELATIONS={commentary:'Тлумачення',quotation:'Цитата',paraphrase:'Парафраз',allusion:'Алюзія'};
function hippolytusSections(e,b,c,v=0){
  if(e.authorId!=='hippolytus'||!Array.isArray(e.sections)||e.sections.length!==e.paragraphs.length||!byId.has(b)||!Number.isInteger(c)||c<1||c>byId.get(b).count||!Number.isInteger(v)||v<0)return [];
  return e.sections.map((p,i)=>({p,i,refs:(Array.isArray(p.refs)?p.refs:[]).filter(r=>r.numbering==='filaret_app'&&Object.hasOwn(HIPPOLYTUS_RELATIONS,r.relation)&&r.book_id===b&&r.chapter===c&&Number.isInteger(r.verse_start)&&Number.isInteger(r.verse_end)&&r.verse_start>=1&&r.verse_end>=r.verse_start&&refTarget(b,c,r.verse_start,r.verse_end)&&(!v||r.verse_start<=v&&v<=r.verse_end))})).filter(x=>x.refs.length);
}
function hippolytusRelations(refs){
  return Object.keys(HIPPOLYTUS_RELATIONS).filter(k=>refs.some(r=>r.relation===k)).map(k=>HIPPOLYTUS_RELATIONS[k]).join(' · ');
}
function workBody(e,verse=0,book=null,chapter=null){
  let indices=e.paragraphs.map((_,i)=>i);
  if(book!==null&&chapter!==null&&chrysostomParallels(e,book,chapter,verse).length&&(e.authorId==='tertullian'||!directCommentary(e,book,chapter,verse))){
    indices=[...new Set(chrysostomParallels(e,book,chapter,verse).flatMap(r=>e.authorId==='tertullian'?Array.from({length:(r.contextEnd??r.paragraph+1)-(r.contextStart??r.paragraph)},(_,i)=>(r.contextStart??r.paragraph)+i):[r.paragraph]))].sort((a,b)=>a-b);
  }
  if(e.authorId==='hippolytus'&&language==='uk'){
    // Library reading remains complete; contextual reading shows matching paragraphs only.
    if(book!==null&&chapter!==null)return hippolytusSections(e,book,chapter,verse).map(({p,i,refs})=>'<section class="hippolytus-parallel"><p class="sub">'+esc(hippolytusRelations(refs))+'</p>'+passageMarkup(e,null,i)+'<article class="commentary-text hippolytus-text" data-citation="'+esc(e.author+' · '+e.cycleTitle+' · '+p.section)+'">'+hippolytusParagraph(e,i,true)+'</article></section>').join('');
    return '<article class="commentary-text hippolytus-text" data-citation="'+esc(e.author+' · '+e.cycleTitle+' · Книга '+volumeGroup(e)+' · '+e.title)+'">'+e.paragraphs.map((_,i)=>passageMarkup(e,null,i)+hippolytusParagraph(e,i)).join('')+'</article>';
  }
  return '<article class="commentary-text" data-citation="'+esc([e.author||fatherName(e.authorId||'chrysostom'),(e.authorId==='tertullian')?workCycle(e):'',workTitle(e),workVolume(e)].filter(Boolean).join(' · '))+'">'+indices.map(i=>(e.authorId==='tertullian'?passageMarkup(e,null,i):'')+'<p>'+linkifyRefs(e.paragraphs[i],{entry:e,paragraph:i})+'</p>').join('')+'</article>'+(language==='en'?'<p class="sub">'+esc(e.edition)+'</p>':'')+(e.translator?'<p class="sub">'+esc('Переклад: '+e.translator)+'</p>':'')+(e.excerpt?'<p class="sub">'+esc(e.source+' · '+workCycle(e)+' · '+e.sourceSection)+'</p>':'');
}
function openCommentarySource(i){
  const entry=commentaryEntries[i];if(!entry)return;
  if(window.BibleAndroid&&typeof BibleAndroid.openCommentarySource==='function')BibleAndroid.openCommentarySource(entry.url);
  else if(/^https:\/\/(?:parafia\.org\.ua|blagovist\.info)\//.test(entry.url))window.open(entry.url,'_blank','noopener,noreferrer');
}
function showCommentaryText(i){
  const e=commentaryEntries[i];if(!e||!isOffline(e))return;
  if(view==='fathers'&&overlay.hidden){
    fatherGo(e.id,libraryPath(e));return;
  }
  const v=commentaryFromVerse&&current?current.ch.rows[selectedRow]?.[0]:0;
  if(commentaryFromVerse&&(!Number.isInteger(v)||v<=0)){closeSheet();return;}
  const context=current?{book:current.b.id,chapter:current.ch.n,verse:v}:null;
  const title=(e.authorId==='tertullian'||language==='en')?workCycle(e)+' · '+workTitle(e):workTitle(e);
  const citation=context?ref(current.b,current.ch.n,v):workCitation(e);
  const metadata=[e.author||fatherName(e.authorId||'chrysostom'),e.authorId==='hippolytus'&&language==='uk'?'Книга '+volumeGroup(e):workVolume(e),(e.authorId==='tertullian'||language==='en')&&context?(directCommentary(e,context.book,context.chapter,context.verse)?tr('Тлумачення','Commentary'):tr('Біблійні паралелі','Biblical parallels')):''].filter(Boolean).join(' · ');
  sheetOpen(title,'<p class="ref commentary-reference">'+(context?referenceButton(context.book,context.chapter,context.verse,context.verse,citation):esc(citation))+'</p><p class="sub commentary-author">'+esc(metadata)+'</p>'+(e.authorId==='tertullian'?'':passageMarkup(e,context))+workBody(e,v,current?.b.id??null,current?.ch.n??null)+actButton('commentary-list-back','До тлумачень','action','prev'),{reading:true});
}
const CANON_ARTICLE_ID=94;
function loadCatalogFor(lang){
  const root=lang==='en'?'data/en/':'data/';
  return Promise.all([jsonFile(root+'catalog.json'),jsonFile(root+'reference-targets.json').catch(()=>null)]).then(([list,targets])=>{
    if(targets?.schema===1&&targets.books)referenceTargets.set(lang,targets.books);
    const title=lang==='en'?'The Orthodox Bible: Text and Canon':'Православна Біблія: текст і канон';
    return list.map(b=>b.section==='app'?{...b,group:lang==='en'?'Appendices':'Додатки'}:b).concat([{id:CANON_ARTICLE_ID,title,original:title,aliases:lang==='en'?['Septuagint','Canon','Orthodox Bible']:['Септуагінта','Канон','Православна Біблія'],section:'app',group:lang==='en'?'Appendices':'Додатки',count:1}]);
  });
}
function getBook(id){
  if(!books.has(id)){
    const job=jsonFile((language==='en'?'data/en/':'data/')+id+'.json').catch(e=>{books.delete(id);throw e;});
    books.set(id,job);
  }
  return books.get(id);
}
let focusReading=false;
let immersiveGesture=null;
function canExitByTap(gesture,detail){
  // Keyboard / accessibility clicks also exit. Ignore drags, long presses and multi-touch.
  return detail===0||!gesture||(!gesture.blocked&&gesture.released&&gesture.elapsed<=450);
}
function immersiveReadingAnchor(edge){
  if(freezing||main.scrollTop<=2)return null;
  const nodes=page.querySelectorAll('[data-row],.commentary-text p,.appendix-document p,.appendix-document h2,.appendix-document .appendix-table');
  return Array.from(nodes).find(e=>e.offsetHeight&&e.getBoundingClientRect().bottom>edge+1)||null;
}
main.addEventListener('pointerdown',e=>{
  if(!focusReading||!overlay.hidden)return;
  if(immersiveGesture&&!immersiveGesture.released){immersiveGesture.blocked=true;return;}
  immersiveGesture={id:e.pointerId,x:e.clientX,y:e.clientY,start:performance.now(),blocked:!e.isPrimary||e.button!==0,released:false,elapsed:0};
},{passive:true,capture:true});
main.addEventListener('pointermove',e=>{
  if(immersiveGesture&&e.pointerId===immersiveGesture.id&&Math.hypot(e.clientX-immersiveGesture.x,e.clientY-immersiveGesture.y)>12)immersiveGesture.blocked=true;
},{passive:true,capture:true});
function finishImmersiveGesture(e,cancelled){
  if(!immersiveGesture||e.pointerId!==immersiveGesture.id)return;
  immersiveGesture.blocked=immersiveGesture.blocked||cancelled||Math.hypot(e.clientX-immersiveGesture.x,e.clientY-immersiveGesture.y)>12;
  immersiveGesture.released=true;immersiveGesture.elapsed=performance.now()-immersiveGesture.start;
}
main.addEventListener('pointerup',e=>finishImmersiveGesture(e,false),{passive:true,capture:true});
main.addEventListener('pointercancel',e=>finishImmersiveGesture(e,true),{passive:true,capture:true});
main.addEventListener('click',e=>{
  if(!focusReading||!overlay.hidden)return;
  // Consume the first tap: never also open the underlying verse or navigation action.
  e.preventDefault();e.stopImmediatePropagation();
  const leave=canExitByTap(immersiveGesture,e.detail);immersiveGesture=null;
  if(leave)setFocusReading(false);
},true);
window.readerInsets=(top,bottom)=>{
  const root=document.documentElement;
  const t=Math.max(0,Number(top)||0)+'px',b=Math.max(0,Number(bottom)||0)+'px';
  if(root.style.getPropertyValue('--safe-top')===t&&root.style.getPropertyValue('--safe-bottom')===b)return;
  const edge=readingTop(),row=immersiveReadingAnchor(edge);
  const offset=row?row.getBoundingClientRect().top-edge:0;
  root.style.setProperty('--safe-top',t);
  root.style.setProperty('--safe-bottom',b);
  if(row&&row.isConnected)main.scrollTop+=row.getBoundingClientRect().top-readingTop()-offset;
};
function readingTop(){
  if(focusReading)return main.getBoundingClientRect().top+(parseFloat(document.documentElement.style.getPropertyValue('--safe-top'))||0);
  return $('reader-chrome').getBoundingClientRect().bottom;
}
function setFocusReading(enabled){
  if(focusReading===!!enabled)return;
  const previousTop=readingTop(),row=immersiveReadingAnchor(previousTop);
  const offset=row?row.getBoundingClientRect().top-previousTop:0;
  focusReading=!!enabled;immersiveGesture=null;
  const enter=$('fullscreen'),exit=$('exit-fullscreen');
  // Move keyboard/accessibility focus before removing the currently focused control.
  if(focusReading)main.focus({preventScroll:true});
  document.body.classList.toggle('focus-reading',focusReading);
  enter.setAttribute('aria-pressed',String(focusReading));
  exit.hidden=true;
  if(!focusReading)enter.focus({preventScroll:true});
  else{clearTimeout(toastTimer);$('toast').classList.remove('on');$('toast').textContent='';}
  const bridge=window.BibleAndroid;
  if(bridge&&typeof bridge.immersive==='function')bridge.immersive(focusReading);
  if(row)main.scrollTop+=row.getBoundingClientRect().top-readingTop()-offset;
  else if(main.scrollTop<=2)main.scrollTop=0;
  // Preserve the visible reading anchor while chrome and insets change.
  savePlace();
}
function animateReading(element,kind='page'){
  if(!element?.animate)return;
  for(const a of element.getAnimations())a.cancel();
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  // Shared motion curve; no translation or scale that could clip content.
  element.animate([{opacity:kind==='shade'?0:.94},{opacity:1}],{duration:160,easing:'cubic-bezier(.2,.75,.25,1)',fill:'none'});
}
function activeTab(){return view==='scans'||view==='article'?'books':view;}
function syncFullscreenControl(){
  const readable=view==='reader'||view==='article'||view==='scans'||(view==='fathers'&&!!page.querySelector('.commentary-text'));
  $('fullscreen').hidden=!readable;
}
function markNav(){
  syncFullscreenControl();
  if(!nav.children.length)nav.innerHTML=Object.keys(tabs).map(k=>'<button class="nav-item" data-tab="'+k+'" aria-label="'+esc(tabs[k])+'" title="'+esc(tabs[k])+'" '+(activeTab()===k?'aria-current="page"':'')+'><span class="nav-symbol">'+icon(k)+'</span></button>').join('');
  for(const el of nav.querySelectorAll('[data-tab]')){if(el.dataset.tab===activeTab())el.setAttribute('aria-current','page');else el.removeAttribute('aria-current');}
}
function currentPosition(){
  if(!current||freezing)return null;
  const top=readingTop();
  const row=main.scrollTop<=2?null:Array.from(page.querySelectorAll('[data-row]')).find(e=>e.offsetHeight&&e.getBoundingClientRect().bottom>top+2);
  return {b:current.b.id,c:current.ch.n,r:row?Number(row.dataset.row):null,y:row?Math.round(row.getBoundingClientRect().top-top):0};
}
function savePlace(){
  if(view!=='reader'||current?.b.section==='app')return;
  const position=currentPosition();if(!position)return;
  place=position;put('position',place);
}
window.savePlace=savePlace;
let navScrollTimer;
function resetNavSurface(){
  clearTimeout(navScrollTimer);
  document.body.classList.remove('is-scrolling');
}
main.addEventListener('scroll',()=>{
  clearTimeout(placeTimer);placeTimer=setTimeout(savePlace,120);
  if(!document.body.classList.contains('is-scrolling'))document.body.classList.add('is-scrolling');
  clearTimeout(navScrollTimer);
  navScrollTimer=setTimeout(()=>{resetNavSurface();syncAppendixScroll();},220);
},{passive:true});
document.addEventListener('visibilitychange',()=>{if(document.hidden)savePlace();});
function pushHistory(){
  savePlace();historyStack.push({view,place:Object.assign({},place),article:current?.b.section==='app'?currentPosition():null,section,filter,query,scan,appendixId,scroll:main.scrollTop,fatherPath:fatherPath.slice(),fatherScroll:fatherScroll.slice(),fatherQuery,fatherLimit});
  if(historyStack.length>25)historyStack.shift();
}
function enter(v){
  clearTimeout(placeTimer);clearTimeout(searchTimer);searchRun++;version++;view=v;current=null;freezing=false;syncReferenceReturn();main.scrollTop=0;resetNavSurface();markNav();
}
function goTab(v){
  if(!catalog.length||v===view)return;
  if(focusReading)setFocusReading(false);
  if(v==='books'&&(view==='article'||view==='scans')){returnToAppendices();return;}
  savePlace();closeSheet(false);historyStack.length=0;syncReferenceReturn();
  if(v==='reader'){openChapter(place.b,place.c,place.r,{y:place.y});return;}
  enter(v);
  if(v==='books'){const last=byId.get(place.b);section=last?last.section:'old';filter='';showBooks();}
  if(v==='search'){showSearch();$('query').focus();}
  if(v==='saved')showMarks();
  if(v==='fathers'){fatherPath=[];fatherScroll=[];fatherQuery='';fatherLimit=60;showFathers();}
  animateReading(page);
}
function sheetOpen(title,body,{reading=false,scroll=0,backAction=''}={}){
  window.getSelection()?.removeAllRanges();
  const fresh=overlay.hidden;
  if(fresh)sheetFocus=document.activeElement;
  // Apply final geometry before showing or focusing the dialog.
  sheet.classList.toggle('reading-sheet',reading);
  const back=backAction||(/(?:data-action="(?:commentary-list-back|commentary-authors|commentary-back)")/.test(body)?'sheet-back':'');
  sheet.innerHTML='<header class="sheet-head">'+(back?'<button class="icon-button sheet-back" data-action="'+esc(back)+'" aria-label="'+esc(tr('Назад','Back'))+'">'+icon('prev')+'</button>':'')+'<h2 id="sheet-title">'+esc(title)+'</h2><button class="icon-button sheet-close" data-action="close" aria-label="'+esc(tr('Закрити','Close'))+'">'+icon('close')+'</button></header><div class="sheet-body">'+body+'</div>';
  overlay.hidden=false;syncReferenceReturn();sheet.scrollTop=0;
  sheet.querySelector('.sheet-close').focus({preventScroll:true});
  sheet.querySelector('.sheet-body').scrollTop=scroll;
  animateReading(sheet);
  if(fresh)animateReading($('shade'),'shade');
  [$('reader-chrome'),main,nav,$('exit-fullscreen')].forEach(e=>{e.inert=true;e.setAttribute('aria-hidden','true');});
}
function closeSheet(restore=true){
  if(overlay.hidden)return;
  window.getSelection()?.removeAllRanges();
  for(const el of [sheet,$('shade')])for(const animation of el.getAnimations())animation.cancel();
  overlay.hidden=true;sheet.innerHTML='';syncReferenceReturn();
  [$('reader-chrome'),main,nav,$('exit-fullscreen')].forEach(e=>{e.inert=false;e.removeAttribute('aria-hidden');});
  if(restore&&sheetFocus&&sheetFocus.isConnected)sheetFocus.focus({preventScroll:true});
}
function chapterNeighbor(list,bookId,chapter,direction){
  if(direction!==-1&&direction!==1)return null;
  const book=list.find(b=>b.id===bookId);
  if(!book||!Number.isInteger(chapter)||chapter<1||chapter>book.count)return null;
  const nextChapter=chapter+direction;
  if(nextChapter>=1&&nextChapter<=book.count)return [bookId,nextChapter];
  // A document is independent; never jump to a different appendix.
  if(book.section==='app')return null;
  const bible=list.filter(b=>b.section!=='app');
  const next=bible[bible.findIndex(b=>b.id===bookId)+direction];
  return next?[next.id,direction>0?1:next.count]:null;
}
function pageNeighbor(direction){
  return current?chapterNeighbor(catalog,current.b.id,current.ch.n,direction):null;
}
function returnToAppendices(){
  closeSheet(false);
  const previous=historyStack.at(-1);
  if(previous?.view==='books'&&previous.section==='app')historyStack.pop();
  else historyStack.length=0;
  enter('books');section='app';filter='';showBooks();
  if(previous?.view==='books'&&previous.section==='app')main.scrollTop=previous.scroll||0;
  animateReading(page);
}
function turns(){
  const app=current.b.section==='app';
  if(app&&current.b.count===1)return '<div class="buttons appendix-footer">'+actButton('contents','До додатків','btn','prev')+'</div>';
  function button(d,name,ico){
    const p=pageNeighbor(d);
    const label=p?ref(byId.get(p[0]),p[1],0):'';
    return '<button class="btn turn-button" data-turn="'+d+'" '+(p?'aria-label="'+esc(name+': '+label)+'"':'disabled')+'>'+(d<0?icon(ico):'')+'<span class="turn-copy"><span>'+name+'</span>'+(p?'<small>'+esc(label)+'</small>':'')+'</span>'+(d>0?icon(ico):'')+'</button>';
  }
  return '<div class="buttons chapter-turns">'+button(-1,tr('Назад','Previous'),'prev')+button(1,tr('Далі','Next'),'next')+'</div>';
}
async function openChapter(id,n,r=null,opts={}){
  if(opts.push)pushHistory();else if(!opts.seamless)savePlace();
  const b=byId.get(Number(id))||byId.get(0);
  closeSheet(false);enter(b.section==='app'?'article':'reader');freezing=true;
  const token=version;
  n=Math.max(1,Math.min(b.count,Number(n)||1));
  pendingChapter={id:b.id,n,r,opts:{y:opts.y,flash:opts.flash}};
  if(!opts.seamless)page.innerHTML='<p class="msg">Відкриваємо текст…</p>';
  try{
    const data=await getBook(b.id);if(version!==token)return;
    const ch=data[n-1];current={b,ch};syncReferenceReturn();
    const app=b.section==='app',title=b.id===27?(language==='en'?'Psalm ':'Псалом ')+n:b.title;
    const saved=new Set(marks.filter(x=>x.b===b.id&&x.c===n).map(x=>x.r));
    let content='',inNotes=false;
    ch.rows.forEach(([v,t],i)=>{
      if(app&&b.id===CANON_ARTICLE_ID){
        if(ch.headings?.includes(i)){content+='<h2 class="canon-heading" data-row="'+i+'">'+esc(t)+'</h2>';return;}
        if(ch.sources?.[i]){content+='<button class="row canon-source" data-row="'+i+'" data-canon-source="'+i+'"><span class="row-main"><span class="row-text">'+esc(t)+'</span></span>'+icon('next','end')+'</button>';return;}
      }
      if(v<0){
        if(!inNotes){inNotes=true;content+='<details class="notes"><summary>Примітки й паралельні місця</summary>';}
        content+='<p class="note" data-row="'+i+'">'+noteMarkup(t,b,ch)+'</p>';return;
      }
      if(inNotes){content+='</details>';inNotes=false;}
      if(app&&i===0)return; // the article title is already rendered in the shared hero
      if(app&&!(v>0)){
        content+='<p class="para appendix-paragraph'+(saved.has(i)?' marked':'')+'" data-row="'+i+'"><span class="words">'+appendixText(t,b.id)+'</span></p>';return;
      }
      content+='<button class="'+(v?'verse':'para')+(saved.has(i)?' marked':'')+'" data-row="'+i+'" data-select="'+i+'">'+(v?'<span class="num">'+v+'</span>':'')+'<span class="words">'+esc(t)+'</span></button>';
    });
    if(inNotes)content+='</details>';
    if(language==='en'&&!app){
      const annotations=englishNotesMarkup(current);
      if(annotations)content+='<details class="notes"><summary>Notes and cross-references</summary>'+annotations+'</details>';
    }
    page.innerHTML='<section class="hero">'+artwork+'<p class="eyebrow">'+icon('reader')+sections[b.section]+'</p><h1>'+esc(title)+'</h1><button class="hero-button" data-action="'+(app?'contents':'picker')+'">'+(app?'Усі додатки':b.id===27?(language==='en'?'Psalm '+n+' · Select':'Псалом '+n+' · Обрати'):chap(b,n)+esc(ch.mark))+' '+icon('down')+'</button></section>'+(commentaryMatches(b.id,n).length?actButton('chapter-commentary',commentaryHeading(commentaryMatches(b.id,n),b.id,n),'action chapter-commentary','fathers'):'')+'<article class="passage'+(app?' appendix':'')+'">'+content+'</article>'+turns();
    const row=r!==null&&Number(r)>=0?page.querySelector('[data-row="'+Number(r)+'"]'):null;
    if(row&&row.closest('details'))row.closest('details').open=true;
    requestAnimationFrame(()=>{
      if(token!==version)return;
      if(row){
        if(opts.flash){
          const highlighted=[...page.querySelectorAll('[data-row]')].filter(el=>Number(el.dataset.row)>=Number(r)&&Number(el.dataset.row)<=Number(opts.rangeEnd??r)&&!el.closest('details'));
          highlighted.forEach(el=>el.classList.add('flash'));
          setTimeout(()=>highlighted.forEach(el=>el.classList.remove('flash')),2000);
        }
        // Keep explicit targets below translucent chrome; preserve saved-position offsets.
        const gap=opts.flash?12:-2;
        main.scrollTop+=row.getBoundingClientRect().top-readingTop()-(Number(opts.y)||0)-gap;
      }else main.scrollTop=0;
      freezing=false;savePlace();syncReferenceReturn();if(!opts.seamless)animateReading(page);
    });
  }catch(_){
    if(version===token){freezing=false;page.innerHTML=empty('reader','Не вдалося відкрити книгу','Спробуйте відкрити її ще раз.')+actButton('retry','Повторити');}
  }
}
function picker(b,mode='chapter'){
  pickerBook=b.id;
  const same=current&&current.b===b,canVerse=same&&b.section!=='app';
  const segment=canVerse?segments({chapter:b.id===27?'Псалми':'Глави',verse:'Вірші'},mode,'pick'):'';
  let grid='';
  if(mode==='verse'&&same){
    const active=currentPosition()?.r;
    current.ch.rows.forEach(([v],r)=>{if(parseInt(v,10)>0)grid+='<button data-jump="'+r+'" aria-label="Вірш '+v+'" aria-pressed="'+(r===active)+'">'+v+'</button>';});
  }else{
    for(let i=1;i<=b.count;i++)grid+='<button data-chapter="'+i+'" aria-label="'+chap(b,i)+'" aria-pressed="'+Boolean(same&&current.ch.n===i)+'">'+i+'</button>';
  }
  sheetOpen(b.title,segment+'<div class="grid">'+grid+'</div>'+actButton('contents','До переліку книг','action','books'));
  const selected=sheet.querySelector('.grid [aria-pressed="true"]');
  if(selected){
    const body=sheet.querySelector('.sheet-body'),r=selected.getBoundingClientRect(),b=body.getBoundingClientRect();
    if(r.bottom>b.bottom||r.top<b.top)body.scrollTop+=r.top-b.top-(body.clientHeight-r.height)/2;
  }
}
function selectVerse(r){
  if(!current||!current.ch.rows[r])return;
  selectedRow=r;chapterCommentaryFromVerse=false;
  const c=current,[v,t]=c.ch.rows[r];
  const found=marks.some(x=>x.b===c.b.id&&x.c===c.ch.n&&x.r===r);
  sheetOpen(ref(c.b,c.ch.n,v),'<blockquote>'+(c.b.section==='app'?appendixText(t,c.b.id):esc(t))+'</blockquote>'+verseNotesMarkup(c,v,t)+actButton('mark',found?'Прибрати із закладок':'Додати до закладок','action','saved')+actButton('copy','Скопіювати уривок','action','copy')+actButton('share','Поділитися','action','share')+(v>0&&commentaryMatches(c.b.id,c.ch.n,v).length?actButton('verse-commentary',commentaryHeading(commentaryMatches(c.b.id,c.ch.n,v),c.b.id,c.ch.n,v),'action','fathers'):'')+(v>0&&commentaryMatches(c.b.id,c.ch.n).length?actButton('chapter-from-verse',commentaryHeading(commentaryMatches(c.b.id,c.ch.n),c.b.id,c.ch.n),'action','fathers'):''));
}
function markOrSend(a){
  const {b,ch}=current,r=selectedRow,[v,t]=ch.rows[r], title=ref(b,ch.n,v);
  if(a==='mark'){
    const exists=marks.some(x=>x.b===b.id&&x.c===ch.n&&x.r===r);
    marks=marks.filter(x=>!(x.b===b.id&&x.c===ch.n&&x.r===r));
    if(!exists)marks.unshift({b:b.id,c:ch.n,r,v,text:t});
    put('marks',marks);page.querySelector('[data-row="'+r+'"]')?.classList.toggle('marked',!exists);showToast(exists?'Закладку прибрано':'Додано до закладок');
  }else{
    const clip=t+'\n'+title+(b.id===CANON_ARTICLE_ID?' · '+ch.author:b.section==='app'?'':' · '+editionName(b));
    if(window.BibleAndroid){if(a==='copy')BibleAndroid.copy(clip);else BibleAndroid.share(clip);if(a==='copy')showToast('Уривок скопійовано');}
    else if(a==='copy'&&navigator.clipboard)navigator.clipboard.writeText(clip).then(()=>showToast('Уривок скопійовано')).catch(()=>{});
    else if(a==='share'&&navigator.share)navigator.share({text:clip}).catch(()=>{});
  }
  closeSheet();
}
function settings(scroll=0){
  sheetOpen('Вигляд читання','<p class="label">Тема</p>'+segments({system:'Системна',light:'Світла',dark:'Темна',amoled:'AMOLED'},pref.theme,'theme')+
    '<p class="label">Шрифт</p>'+segments({serif:'Із зарубками',sans:'Без зарубок'},pref.face,'face')+
    '<div class="step"><span>Розмір тексту</span><span class="counter"><button data-size="-1" aria-label="Зменшити шрифт" '+(pref.size<=16?'disabled':'')+'>−</button><output>'+pref.size+'</output><button data-size="1" aria-label="Збільшити шрифт" '+(pref.size>=34?'disabled':'')+'>+</button></span></div>'+
    '<p class="label">Міжрядковий інтервал</p>'+segments({compact:'Щільний',normal:'Звичайний',wide:'Широкий'},pref.spacing,'spacing')+
    '<p class="sample">На початку створив Бог небо і землю.</p>',{scroll});
}
function tr(uk,en){return language==='en'?en:uk;}
let aboutScroll=0;
function infoSection(uk,en,body){
  return '<section class="info-section"><h3 class="label">'+esc(tr(uk,en))+'</h3>'+body+'</section>';
}
function infoParagraph(uk,en){return '<p>'+esc(tr(uk,en))+'</p>';}
function about(scroll=0){
  const bridge=window.BibleAndroid,version=bridge?.appVersion?.()||'';
  const automatic=bridge?.automaticUpdates?.()??false;
  const updateInfo=bridge?infoSection('Оновлення','Updates',bridge.playDistribution?.()?infoParagraph('Оновлення через Google Play.','Updates via Google Play.'):
    '<p class="sub" id="update-status" aria-live="polite">'+esc(localUpdateStatus(bridge.updateStatus?.()))+'</p>'+
    actButton('check-updates',tr('Перевірити оновлення','Check for updates'),'action','refresh')+
    '<div class="step update-step"><span>'+tr('Автоматична перевірка','Automatic checks')+'<small class="sub">'+tr('Раз на добу','Once a day')+'</small></span><button class="update-toggle" data-action="toggle-updates" role="switch" aria-label="'+tr('Автоматична перевірка оновлень','Automatic update checks')+'" aria-checked="'+automatic+'"><span class="switch-track"></span><span class="switch-label">'+(automatic?tr('Увімкнено','On'):tr('Вимкнено','Off'))+'</span></button></div>'+
    actButton('update-notifications',tr('Сповіщення про оновлення','Update notifications'),'action','bell')):'';
  sheetOpen(tr('Про застосунок','About'),'<div class="info-menu"><div class="about-brand"><span class="brand-tile" aria-hidden="true">'+icon('logo')+'</span><span><strong>'+tr('Біблія','Bible')+'</strong>'+(version?'<span class="sub">'+esc(version)+'</span>':'')+'</span></div>'+
    infoSection('Українська редакція','Ukrainian edition',infoParagraph('Переклад Патріарха Філарета. Видання УПЦ Київського Патріархату. 50 книг Старого Завіту, 27 книг Нового Завіту.','Translated by Patriarch Filaret. Published by the Ukrainian Orthodox Church of the Kyiv Patriarchate. 50 Old Testament and 27 New Testament books.'))+
    infoSection('Англійська редакція','English edition',infoParagraph('Старий Завіт — оновлений англійський переклад Септуагінти Брентона; Новий Завіт — American Standard Version Byzantine Text. 3 Ездри (2 Esdras) — з архіву ASV. Збережено нумерацію першоджерел. Додано оригінальні примітки та паралельні місця видання Філарета за узгодженою нумерацією.','Old Testament — Updated Brenton English Septuagint; New Testament — American Standard Version Byzantine Text. 2 Esdras is from the ASV archive. Source versification is retained. Native notes and cross-references adapted from Patriarch Filaret’s edition are included where the numbering matches.'))+
    infoSection('Тлумачення','Commentaries',infoParagraph('Українська редакція: Тертуліан, священномученик Іполит Римський (Даниїла, 4 книги) та святитель Іоан Золотоустий. Англійська редакція: Іоан Золотоустий та Єронім Стридонський. Тлумачення доступні у вкладці «Отці» та за відповідними біблійними посиланнями.','English edition: St John Chrysostom and St Jerome of Stridon. Read the works in the Fathers tab or from indexed chapters and verses. Biblical links return to the original reading position.'))+
    infoSection('Символіка іконки','Icon symbolism','<p>'+esc(tr('Восьмикінцевий православний хрест — знак спасіння і перемоги Христа над смертю','The eight-pointed Orthodox cross is a sign of salvation and Christ’s victory over death'))+' ('+referenceButton(79,2,14,15,tr('Кол. 2:14–15','Col. 2:14–15'))+'). '+esc(tr('Верхня перекладина — табличка з написом','The upper bar represents the inscription'))+' ('+referenceButton(60,19,19,19,tr('Ін. 19:19','John 19:19'))+'), '+esc(tr('середня — для рук Христа, нижня — підніжжя, нахил якого традиційно символізує спасіння розбійника, який покаявся, та загибель того, хто відкинув Христа','the middle bar is for Christ’s hands, and the lower bar is the footrest, whose slope traditionally symbolizes the salvation of the repentant thief and the condemnation of the one who rejected Christ'))+' ('+referenceButton(59,23,39,43,tr('Лк. 23:39–43','Luke 23:39–43'))+').</p>')+
    infoSection('Розробник','Developer',infoParagraph('Василь Шлемко','Vasyl Shlemko'))+
    '<div class="info-actions">'+actButton('sources',tr('Джерела','Sources'),'action','books')+actButton('privacy',tr('Політика конфіденційності','Privacy policy'),'action','info')+'</div>'+updateInfo+'</div>',{scroll});
}
function localUpdateStatus(value){
  if(language==='uk')return value||'Перевірка доступна в Android-застосунку';
  if(!value)return 'Update checks are available in the Android app.';
  return translateUpdateStatus(value);
}
window.refreshUpdateStatus=()=>{const node=$('update-status');if(node&&window.BibleAndroid)node.textContent=localUpdateStatus(BibleAndroid.updateStatus());};
function showPrivacy(){
  const paragraphs=[
    ['Біблія (ua.shlemko.bibliia). Розробник — Василь Шлемко. Діє з 1 грудня 2026 року.','Bible (ua.shlemko.bibliia). Developer: Vasyl Shlemko. Effective 1 December 2026.'],
    ['Реєстрація, реклама та вбудована аналітика відсутні. Закладки, пошук, місце читання, налаштування та імпортовані файли обробляються локально. Розробник не отримує і не продає дані читання.','No registration, advertising or built-in analytics. Bookmarks, searches, reading position, settings and imported files are processed locally. The developer does not receive or sell reading data.'],
    ['Версія Google Play не перевіряє оновлення через GitHub. Версія GitHub може звертатися до GitHub API; цей сервіс може обробляти IP-адресу та технічні дані запиту. При відкритті зовнішніх джерел або поширенні тексту діють правила вибраного стороннього сервісу.','The Google Play version does not check GitHub for updates. The GitHub version may contact the GitHub API, which may process IP addresses and technical request data. External sources and sharing are subject to the chosen third-party service’s policies.'],
    ['Локальні дані можна видалити через очищення сховища або видалення застосунку. Системні резервні копії керуються налаштуваннями Android.','Local data can be deleted by clearing app storage or uninstalling the app. System backups are controlled by Android settings.'],
    ['Повна політика та канал звернень до розробника доступні на вебсторінці.','The full policy and developer contact channel are available on the website.']];
  sheetOpen(tr('Політика конфіденційності','Privacy policy'),'<div class="info-menu info-detail">'+paragraphs.map(([uk,en])=>infoParagraph(uk,en)).join('')+actButton('privacy-web',tr('Повна політика та контакти','Full policy and contact'),'action','next')+'</div>',{backAction:'about-back'});
}
function showSources(){
  const names=[
    ['Біблія — переклад Патріарха Філарета, видання УПЦ Київського Патріархату','Bible — Patriarch Filaret translation, Ukrainian Orthodox Church of the Kyiv Patriarchate'],
    ['Оновлений англійський переклад Септуагінти Брентона — eBible.org (суспільне надбання)','Updated Brenton English Septuagint — eBible.org (public domain)'],
    ['American Standard Version Byzantine Text — eBible.org (суспільне надбання)','American Standard Version Byzantine Text — eBible.org (public domain)'],
    ['Бібліотека Української Православної Церкви Київського Патріархату','Library of the Ukrainian Orthodox Church of the Kyiv Patriarchate'],
    ['Наша Парафія — творіння святителя Іоана Золотоустого','Nasha Parafiia — works of St John Chrysostom'],
    ['Благовіст — творіння Іоана Золотоустого','Blagovist — works of John Chrysostom'],
    ['Англійські тлумачення — Nicene and Post-Nicene Fathers I, томи 10–14; видання Єроніма у Historical Christian Faith; вибраний уривок Золотоустого з PG 53.','English commentaries — Nicene and Post-Nicene Fathers I, vols. 10–14; Jerome editions at Historical Christian Faith; selected Genesis passage from PG 53 (new English rendering).'],
    ['Тертуліан — український переклад з латини, Василь Шлемко, 2026. Вибрані уривки.','Tertullian — Ukrainian translation from Latin, Vasyl Shlemko, 2026. Selected excerpts.'],
    ['Іполит Римський. Тлумачення на книгу пророка Даниїла (CPG 1873). GCS N.F. 7, 2000; Patristic Text Archive (BBAW), 2020. Український переклад і біблійний покажчик — адаптація.','Hippolytus of Rome. Commentary on Daniel (CPG 1873). GCS N.F. 7, 2000; Patristic Text Archive (BBAW), 2020. Adapted Ukrainian translation and biblical index.']];
  sheetOpen(tr('Джерела','Sources'),'<div class="info-menu info-detail">'+(language==='en'?names.slice(0,-2):names).map(([uk,en])=>'<p class="source-name">'+esc(tr(uk,en))+'</p>').join('')+(language==='uk'?'<div class="info-actions">'+actButton('tertullian-source',tr('Тертуліан · Українське видання','Tertullian · Ukrainian edition'),'action','next')+actButton('hippolytus-source',tr('Іполит Римський · Грецький текст','Hippolytus of Rome · Greek text'),'action','next')+actButton('hippolytus-slavonic',tr('Слов’янська традиція · Німецький переклад','Slavonic tradition · German translation'),'action','next')+actButton('hippolytus-license','CC BY 4.0','action','next')+'</div>':'')+'</div>',{backAction:'about-back'});
}
function openSourceUrl(url){
  if(window.BibleAndroid&&typeof BibleAndroid.openCommentarySource==='function')BibleAndroid.openCommentarySource(url);
  else window.open(url,'_blank','noopener,noreferrer');
}
function showBooks(){page.innerHTML=heading('Книги')+segments(sections,section,'section')+field('filter','Знайти книгу',filter)+'<div id="list"></div>';listBooks();}
function appendixRow(attr,id,title){
  return '<button class="row appendix-row" data-'+attr+'="'+esc(id)+'"><span class="row-main"><span class="row-title">'+esc(title)+'</span></span>'+icon('next','end')+'</button>';
}
function listBooks(){
  const f=fold(filter);
  const list=catalog.filter(b=>(!f?b.section===section:[b.title,b.original].concat(b.aliases).some(x=>fold(x).includes(f))));
  const priority=b=>b.section==='app'?(b.id===CANON_ARTICLE_ID?-1:b.id===92?0:b.id===93?1:2):0;
  list.sort((a,b)=>a.section===b.section?priority(a)-priority(b):0);
  let last='',str='';
  list.forEach(b=>{
    const group=b.section==='app'?sections.app:b.group||sections[b.section],name=f&&sections[b.section]!==group?sections[b.section]+' · '+group:group;
    if(last!==name){str+='<p class="label">'+esc(name)+'</p>';last=name;}
    const number=b.id===27?plural(b.count,'псалом','псалми','псалмів'):plural(b.count,'глава','глави','глав');
    str+=b.section==='app'?appendixRow('book',b.id,b.title):'<button class="row" data-book="'+b.id+'"><span class="row-main"><span class="row-title">'+esc(b.title)+'</span></span><span class="count">'+number+'</span>'+icon('next','end')+'</button>';
  });
  for(const [id,title,desc] of appendixList()){
    if((section==='app'&&!f)||(f&&fold(title+' '+desc).includes(f))){
      if(last!==sections.app){str+='<p class="label">'+sections.app+'</p>';last=sections.app;}
      str+=appendixRow('appendix',id,title);
    }
  }
  $('list').innerHTML=str||empty('books','Книги не знайдено','Спробуйте біблійне скорочення або частину назви.');
}
function resultRow(h){
  const b=byId.get(h.b);if(!b)return '';
  return '<button class="row" data-open="'+h.b+'" data-c="'+h.c+'" data-r="'+h.r+'"><span class="row-main"><span class="ref">'+esc(ref(b,h.c,h.v))+(h.v===-1?' · Примітка':'')+'</span><span class="row-text">'+esc(h.text)+'</span></span>'+icon('next','end')+'</button>';
}
function showMarks(){page.innerHTML=heading('Закладки')+(marks.length?marks.map(resultRow).join(''):empty('saved','Поки що немає закладок','Торкніться вірша під час читання й виберіть «Додати до закладок».'));}
function psalmComparisonRefs(text,spans){
  const refs=[];let active=false,offset=0;
  for(const line of text.split('\n')){
    const start=offset;offset+=line.length+1;
    if(/L[XХ]{2}\s+[MМ]/i.test(line)){active=true;continue;}
    if(/Книги Царств|Books of Kingdoms/i.test(line)){active=false;continue;}
    if(!active)continue;
    const first=line.search(/\S/);
    if(first<0||!/^\d/.test(line.slice(first)))continue;
    const absolute=start+first,sub=spans.find(s=>s.v==='sub'&&s.start>absolute&&s.start<start+line.length);
    const head=text.slice(absolute,sub?sub.start:start+line.length).match(/^\d{1,3}/);
    if(!head)continue;
    const chapter=Number(head[0]);let end=absolute+head[0].length,firstVerse=0,lastVerse=0;
    if(sub&&sub.start===end){const verses=text.slice(sub.start,sub.end).match(/^(\d+)(?:[–—-](\d+))?$/);if(verses){firstVerse=+verses[1];lastVerse=+(verses[2]||verses[1]);end=sub.end;}}
    const r={book:27,chapter,first:firstVerse,last:lastVerse,start:absolute,end};
    if(appendixRefValid(r))refs.push(r);
  }
  return refs;
}
function appendixRuns(runs,bookHint=null,link=true){
  const text=runs.map(r=>r[0]).join(''),spans=[];let pos=0;
  for(const [t,b,i,v] of runs){spans.push({start:pos,end:pos+t.length,b,i,v});pos+=t.length;}
  function render(start,end){
    return spans.filter(r=>r.end>start&&r.start<end).map(r=>{
      let s=esc(text.slice(Math.max(start,r.start),Math.min(end,r.end))).replace(/\n/g,'<br>');
      if(r.v==='sub'||r.v==='sup')s='<'+r.v+'>'+s+'</'+r.v+'>';
      if(r.b)s='<strong>'+s+'</strong>';if(r.i)s='<em>'+s+'</em>';return s;
    }).join('');
  }
  let html='',at=0;
  const refs=link?appendixRefs(text,bookHint).filter(r=>{
    if(language!=='en')return true;
    const aligned=appendixCache.get('en')?.alignedChapters?.[r.book]||[];
    for(let c=r.chapter;c<=(r.endChapter||r.chapter);c++)if(!aligned.includes(c))return false;
    return true;
  }):psalmComparisonRefs(text,spans);
  for(const r of refs){html+=render(at,r.start)+appendixRefButton(r,text.slice(r.start,r.end),render(r.start,r.end));at=r.end;}
  return html+render(at,text.length);
}
function appendixBlock(b){
  if(b.kind==='table')return '<div class="appendix-table" tabindex="0" aria-label="Таблиця; прокручується горизонтально"><table>'+b.rows.map(row=>{
    // The four final columns are Matthew, Mark, Luke and John, on numbered event rows.
    const gospelRow=appendixId==='harmony'&&row.length>=6&&/^\s*\d+\s*$/.test(row[0].runs.map(r=>r[0]).join(''));
    return '<tr>'+row.map((c,i)=>{
      const tag=c.header?'th':'td',hint=gospelRow&&i>=row.length-4?[61,62,59,60][i-row.length+4]:null;
      return '<'+tag+' colspan="'+Math.min(20,Math.max(1,Number(c.colspan)||1))+'" rowspan="'+Math.min(200,Math.max(1,Number(c.rowspan)||1))+'">'+appendixRuns(c.runs,hint,appendixId!=='psalms')+'</'+tag+'>';
    }).join('')+'</tr>';
  }).join('')+'</table></div>';
  if(b.kind==='heading')return '<h2>'+appendixRuns(b.runs,null,appendixId!=='psalms')+'</h2>';
  return '<p>'+appendixRuns(b.runs,null,appendixId!=='psalms')+'</p>';
}
async function showScans(){
  const token=version,id=appendixId;
  const lang=language,title=appendixList().find(a=>a[0]===id)?.[1]||sections.app;
  page.innerHTML=heading(title)+'<p class="sub">Завантаження…</p>';
  try{
    if(!appendixCache.has(lang))appendixCache.set(lang,await jsonFile((lang==='en'?'data/en/':'data/')+'church-appendices.json'));
    const data=appendixCache.get(lang);
    if(view!=='scans'||version!==token||id!==appendixId||lang!==language)return;
    const doc=data.documents.find(d=>d.id===id);
    if(!doc||!doc.sections.length)throw Error('missing appendix');
    scan=Math.max(0,Math.min(doc.sections.length-1,scan));
    const part=doc.sections[scan];
    const options=doc.sections.map((s,i)=>'<option value="'+i+'" '+(i===scan?'selected':'')+'>'+esc(s.title)+'</option>').join('');
    page.innerHTML=actButton('contents','До додатків','btn father-back','prev')+heading(title)+
      (doc.sections.length>1?'<div class="lectionary-switch"><button class="icon-button" data-lectionary="-1" aria-label="Попередній розділ" '+(scan===0?'disabled':'')+'>'+icon('prev')+'</button><select id="scan-page" aria-label="Розділ">'+options+'</select><button class="icon-button" data-lectionary="1" aria-label="Наступний розділ" '+(scan===doc.sections.length-1?'disabled':'')+'>'+icon('next')+'</button></div>':'')+
      '<article class="lectionary appendix-document">'+doc.sections.map((s,i)=>'<section class="appendix-part" id="appendix-part-'+i+'">'+s.blocks.filter((b,k)=>!(i===0&&k===0&&b.kind==='heading'&&fold(b.runs.map(r=>r[0]).join(''))===fold(title))).map(appendixBlock).join('')+'</section>').join('')+'</article><div class="buttons appendix-footer">'+actButton('contents','До додатків','btn','prev')+'</div>';
    if(scan>0)jumpAppendix(scan);
  }catch(_){if(view==='scans'&&version===token)page.innerHTML=empty('scan','Не вдалося відкрити додаток','Поверніться до додатків і повторіть спробу.')+actButton('contents','До додатків','btn','prev');}
}
function updateAppendixControls(i){
  scan=i;const select=$('scan-page');if(select)select.value=String(i);
  page.querySelectorAll('[data-lectionary]').forEach(b=>b.disabled=Number(b.dataset.lectionary)<0?i===0:!$('appendix-part-'+(i+1)));
}
function jumpAppendix(i){
  if(view!=='scans')return;
  const target=$('appendix-part-'+i);if(!target)return;
  updateAppendixControls(i);
  main.scrollTop+=target.getBoundingClientRect().top-readingTop()-12;
}
function syncAppendixScroll(){
  if(view!=='scans')return;
  const parts=Array.from(page.querySelectorAll('.appendix-part'));
  if(!parts.length)return;
  const edge=readingTop()+16;
  if(main.scrollTop>0&&main.scrollHeight-main.clientHeight-main.scrollTop<3){if(scan!==parts.length-1)updateAppendixControls(parts.length-1);return;}
  let i=0;
  for(let n=1;n<parts.length;n++){if(parts[n].getBoundingClientRect().top<=edge)i=n;else break;}
  if(i!==scan)updateAppendixControls(i);
}
function parseRef(s){
  const m=s.trim().match(/^(.+?)\.?\s*(\d{1,3})(?:\s*[:,]\s*(\d{1,3}))?$/);
  if(!m)return null;
  const clean=x=>fold(x).replace(/[.\s]/g,'');
  const b=catalog.find(b=>b.section!=='app'&&[b.title].concat(b.aliases).some(x=>clean(x)===clean(m[1])));
  return b&&+m[2]>=1&&+m[2]<=b.count?{b,c:+m[2],v:+m[3]||0}:null;
}
function showSearch(){
  page.innerHTML=heading('Пошук')+field('query','Слово, фраза або місце',query)+'<div id="search-list" aria-live="polite"></div>';queueSearch();
}
function quickRefs(){return '<p class="label">Перейти до місця</p><div class="chips">'+(language==='en'?['John 3:16','Psalm 50','Matthew 5:9']:['Ін 3:16','Пс 50','Мф 5:9']).map(s=>'<button class="chip" data-example="'+s+'">'+s+'</button>').join('')+'</div>';}
function renderHits(data){
  const out=$('search-list');if(!out)return;
  if(!data.total){out.innerHTML=empty('search','Збігів немає','Спробуйте коротшу фразу або іншу форму слова.');return;}
  out.innerHTML='<p class="label">'+plural(data.total,'збіг','збіги','збігів')+'</p>'+data.hits.map(resultRow).join('')+(data.total>data.hits.length?actButton('more','Показати ще','btn more'):'');
}
async function findText(id,q){
  const term=fold(q),hits=[];let total=0;
  for(let i=0;i<catalog.length;i++){
    if(searchRun!==id)return;
    const b=catalog[i];
    if(!indexed.has(b.id)){
      const chapters=await getBook(b.id);
      if(searchRun!==id)return;
      const entries=[];
      chapters.forEach(ch=>ch.rows.forEach(([v,t],r)=>entries.push({c:ch.n,r,v,t,f:fold(t)})));
      indexed.set(b.id,entries);
    }
    for(const e of indexed.get(b.id)){
      const pos=e.f.indexOf(term);if(pos<0)continue;total++;
      if(hits.length<limit){
        const start=Math.max(0,pos-42),end=Math.min(e.t.length,Math.max(start+142,pos+term.length+40));
        hits.push({b:b.id,c:e.c,r:e.r,v:e.v,text:(start?'…':'')+e.t.slice(start,end)+(end<e.t.length?'…':'')});
      }
    }
    if(i%4===3)await new Promise(resolve=>setTimeout(resolve,0));
  }
  if(searchRun===id){lastSearch={q,limit,data:{hits,total}};renderHits(lastSearch.data);}
}
function queueSearch(){
  clearTimeout(searchTimer);const id=++searchRun,out=$('search-list'),q=query.trim();
  if(!out)return;
  if(!q){out.innerHTML=quickRefs();return;}
  const dest=parseRef(q);
  function failed(){if(searchRun===id)out.innerHTML='<p class="msg">Не вдалося виконати пошук.</p>'+actButton('again','Повторити');}
  if(dest){
    getBook(dest.b.id).then(all=>{
      if(searchRun!==id)return;
      const ch=all[dest.c-1],i=dest.v?ch.rows.findIndex(([v])=>verseIncludes(v,dest.v)):ch.rows.findIndex(([v])=>v>0);
      out.innerHTML=i<0?empty('search','Такого вірша немає','Виберіть інший номер вірша.'):'<p class="label">Біблійне посилання</p>'+resultRow({b:dest.b.id,c:dest.c,r:dest.v?i:-1,v:dest.v,text:ch.rows[i][1]});
    }).catch(failed);return;
  }
  if(q.length<2){out.innerHTML='<p class="msg">Введіть щонайменше дві літери.</p>';return;}
  if(lastSearch&&lastSearch.q===q&&lastSearch.limit===limit){renderHits(lastSearch.data);return;}
  out.innerHTML='<p class="msg">Шукаємо у виданні…</p>';
  searchTimer=setTimeout(()=>findText(id,q).catch(failed),160);
}
function act(a){
  if(a.startsWith('commentary-author:')){showCommentaries(commentaryFromVerse,decodeURIComponent(a.slice('commentary-author:'.length)),true);return;}
  if(a.startsWith('commentary-text:')){showCommentaryText(Number(a.split(':')[1]));return;}
  if(a.startsWith('father-turn:')){
    const e=commentaryEntries[Number(a.slice('father-turn:'.length))];
    if(e&&view==='fathers'&&isOffline(e)){fatherPath=libraryPath(e);showFathers();main.scrollTop=0;animateReading(page);}return;
  }
  if(a.startsWith('father-select:')){fatherGo(decodeURIComponent(a.slice('father-select:'.length)));return;}
  if(a.startsWith('father-volume:')||a.startsWith('father-cycle:')){fatherGo(decodeURIComponent(a.slice(a.indexOf(':')+1)));return;}
  switch(a){
    case 'hippolytus-source':openSourceUrl('https://github.com/PatristicTextArchive/pta_data/blob/ef861ab391ea35c5d85b41dd8d7ba2bf65530b21/data/pta0037/pta001/pta0037.pta001.pta-grc1.xml');break;
    case 'hippolytus-slavonic':openSourceUrl('https://github.com/PatristicTextArchive/pta_data/blob/ef861ab391ea35c5d85b41dd8d7ba2bf65530b21/data/pta0037/pta001/pta0037.pta001.pta-deu1.xml');break;
    case 'hippolytus-license':openSourceUrl('https://creativecommons.org/licenses/by/4.0/');break;
    case 'father-author':fatherGo('chrysostom');break;
    case 'reference-return':window.readerBack();break;
    case 'reference-dismiss':dismissReferenceBar();break;
    case 'sheet-back':window.readerBack();break;
    case 'father-back':fatherBack();break;
    case 'commentary-list-back':showCommentaries(commentaryFromVerse,commentaryAuthorSelected);break;
    case 'commentary-authors':showCommentaries(commentaryFromVerse);break;
    case 'check-updates':window.BibleAndroid?.checkUpdates?.();break;
    case 'toggle-updates':if(window.BibleAndroid){const button=sheet.querySelector('[data-action="toggle-updates"]');if(button){const enabled=button.getAttribute('aria-checked')!=='true';BibleAndroid.setAutomaticUpdates(enabled);button.setAttribute('aria-checked',String(enabled));button.querySelector('.switch-label').textContent=enabled?tr('Увімкнено','On'):tr('Вимкнено','Off');}}break;
    case 'update-notifications':window.BibleAndroid?.updateNotifications?.();break;
    case 'sources':aboutScroll=sheet.querySelector('.sheet-body').scrollTop;showSources();break;
    case 'privacy':aboutScroll=sheet.querySelector('.sheet-body').scrollTop;showPrivacy();break;
    case 'tertullian-source':openSourceUrl('https://github.com/famous37/tertullian-ua');break;
    case 'privacy-web':if(window.BibleAndroid?.openPrivacyPolicy)BibleAndroid.openPrivacyPolicy();else window.open('https://famous37.github.io/kalendar-upckp-android/privacy-bibliia.html','_blank','noopener,noreferrer');break;
    case 'about-back':about(aboutScroll);break;
    case 'source-parafia':openSourceUrl('https://parafia.org.ua/biblioteka/svyatoottsivski-tvory/ioan-zolotoustyj-povne-zibrannya-tvorin-u-12-tomah/');break;
    case 'source-toc':openSourceUrl('https://azbyka.org/otechnik/Ioann_Zlatoust/sobranie-sochinenij/');break;
    case 'source-azbyka':openSourceUrl('https://azbyka.ru/otechnik/Ioann_Zlatoust/');break;
    case 'source-blagovist':openSourceUrl('https://blagovist.info/');break;
    case 'import-commentaries':if(window.BibleAndroid)BibleAndroid.importCommentaries();break;
    case 'father-more':fatherLimit+=60;listFathers();break;
    case 'chapter-from-verse':chapterCommentaryFromVerse=true;showCommentaries(false);break;
    case 'chapter-commentary':chapterCommentaryFromVerse=false;showCommentaries();break;
    case 'verse-commentary':chapterCommentaryFromVerse=false;showCommentaries(true);break;
    case 'commentary-back':selectVerse(selectedRow);break;
    case 'close':closeSheet();break;
    case 'picker':picker(current.b);break;
    case 'contents':if(view==='scans'||view==='article'){returnToAppendices();break;}closeSheet(false);pushHistory();section=current?current.b.section:section;filter='';enter('books');showBooks();break;
    case 'scans':pushHistory();appendixId='paremii';scan=0;enter('scans');showScans();break;
    case 'more':limit+=60;queueSearch();break;
    case 'again':lastSearch=null;queueSearch();break;
    case 'retry':openChapter(pendingChapter?.id??place.b,pendingChapter?.n??place.c,pendingChapter?.r??null,pendingChapter?.opts??{y:place.y});break;
    case 'mark':case 'copy':case 'share':markOrSend(a);break;
  }
}
document.addEventListener('click',e=>{
  const el=e.target.closest('button');
  if(!el){const para=e.target.closest('.appendix-paragraph[data-row]');if(para&&overlay.hidden&&!switchingLanguage&&!window.getSelection()?.toString().trim()&&performance.now()-lastSelectionChange>350)selectVerse(+para.dataset.row);return;}
  if(el.disabled||!el.isConnected||switchingLanguage)return;
  if(el.id==='fullscreen'||el.id==='exit-fullscreen'){if(focusReading||!$('fullscreen').hidden)setFocusReading(!focusReading);return;}
  if(el.id==='brand'){goTab('reader');return;}if(el.id==='appearance'){settings();return;}if(el.id==='about'){about();return;}
  const d=el.dataset;
  if(d.bibleRef!==undefined){followBibleRef(d.bibleRef);return;}
  if(d.canonSource!==undefined){const url=current?.b.id===CANON_ARTICLE_ID?current.ch.sources?.[d.canonSource]:null;if(url)openSourceUrl(url);return;}
  if(d.appendix!==undefined){pushHistory();appendixId=d.appendix;scan=0;enter('scans');showScans();animateReading(page);return;}
  if(d.lectionary!==undefined){jumpAppendix(scan+Number(d.lectionary));return;}
  if(d.commentarySource!==undefined){openCommentarySource(Number(d.commentarySource));return;}
  if(d.action){act(d.action);return;}if(d.tab){goTab(d.tab);return;}
  if(d.open!==undefined){openChapter(+d.open,+d.c,+d.r<0?null:+d.r,{push:true,flash:+d.r>=0});return;}
  if(d.select!==undefined){if(!window.getSelection()?.toString().trim()&&performance.now()-lastSelectionChange>350)selectVerse(+d.select);return;}
  if(d.section){section=d.section;filter='';showBooks();animateReading(page);return;}
  if(d.book!==undefined){const b=byId.get(+d.book);if(b.count===1)openChapter(b.id,1,null,{push:true});else picker(b);return;}
  if(d.turn){if(freezing)return;const p=pageNeighbor(+d.turn);if(p)openChapter(p[0],p[1]);return;}
  if(d.pick){picker(byId.get(pickerBook),d.pick);return;}
  if(d.chapter){openChapter(pickerBook,+d.chapter,null,{push:view!=='reader'});return;}
  if(d.jump!==undefined){openChapter(current.b.id,current.ch.n,+d.jump,{flash:true});return;}
  if(d.clear){const f=$(d.clear);f.value='';f.dispatchEvent(new Event('input',{bubbles:true}));f.focus();return;}
  if(d.example){const f=$('query');f.value=d.example;f.dispatchEvent(new Event('input',{bubbles:true}));return;}
  const attr=['theme','face','spacing','size'].find(k=>d[k]!==undefined);
  if(attr){pref[attr]=attr==='size'?pref.size+Number(d.size):d[attr];const scroll=sheet.querySelector('.sheet-body').scrollTop;apply();put('settings',pref);settings(scroll);const x=sheet.querySelector('[data-'+attr+'="'+d[attr]+'"]');if(x&&!x.disabled)x.focus({preventScroll:true});}
});
document.addEventListener('input',e=>{
  if(e.target.id==='father-query'){fatherQuery=e.target.value;fatherLimit=60;listFathers();}
  else if(e.target.id==='filter'){filter=e.target.value;listBooks();}
  else if(e.target.id==='query'){query=e.target.value;limit=45;queueSearch();}
  else return;
  e.target.parentElement.querySelector('[data-clear]').hidden=!e.target.value;
});
document.addEventListener('change',e=>{if(e.target.id==='scan-page'){jumpAppendix(Number(e.target.value));}});
$('shade').addEventListener('click',()=>closeSheet());
window.readerBack=()=>{
  if(!overlay.hidden){if(sheet.querySelector('[data-action="about-back"]')){about(aboutScroll);return true;}if(sheet.classList.contains('reading-sheet')&&current){showCommentaries(commentaryFromVerse,commentaryAuthorSelected);return true;}if(current&&commentaryAuthorSelected&&sheet.querySelector('[data-action="commentary-authors"]')){showCommentaries(commentaryFromVerse);return true;}if(current&&sheet.querySelector('[data-action="commentary-back"]')){selectVerse(selectedRow);return true;}closeSheet();return true;}
  if(focusReading&&!historyStack.at(-1)?.linkOrigin){setFocusReading(false);return true;}
  if(view==='fathers'&&!historyStack.at(-1)?.linkOrigin&&fatherBack())return true;
  const prev=historyStack.pop();
  if(prev){
    savePlace();section=prev.section;filter=prev.filter;query=prev.query;scan=prev.scan;appendixId=prev.appendixId||'paremii';
    if(prev.view==='reader'){openChapter(prev.place.b,prev.place.c,prev.place.r,{y:prev.place.y}).then(()=>{if(prev.linkOrigin)restoreReferenceOrigin(prev.linkOrigin);});}
    else if(prev.view==='article'&&prev.article){openChapter(prev.article.b,prev.article.c,prev.article.r,{y:prev.article.y}).then(()=>{if(prev.linkOrigin)restoreReferenceOrigin(prev.linkOrigin);});}
    else{enter(prev.view);if(view==='books')showBooks();if(view==='search')showSearch();if(view==='saved')showMarks();if(view==='scans'){showScans().then(()=>{if(view==='scans'){main.scrollTop=prev.scroll;if(prev.linkOrigin)restoreReferenceOrigin(prev.linkOrigin);}});}if(view==='fathers'){fatherPath=prev.fatherPath||[];fatherScroll=prev.fatherScroll||[];fatherQuery=prev.fatherQuery||'';fatherLimit=prev.fatherLimit||60;showFathers();}main.scrollTop=prev.scroll;}
    if(prev.linkOrigin&&prev.view!=='reader'&&prev.view!=='article'&&prev.view!=='scans')restoreReferenceOrigin(prev.linkOrigin);
    syncReferenceReturn();return true;
  }
  if(view==='article'||view==='scans'){returnToAppendices();return true;}
  if(view!=='reader'){goTab('reader');return true;}savePlace();return false;
};
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&window.readerBack())e.preventDefault();
  if(e.key==='Enter'&&e.target.id==='query')e.target.blur();
  if(e.key==='Tab'&&!overlay.hidden){
    const f=Array.from(sheet.querySelectorAll('button:not([disabled]),select,input'));const first=f[0],last=f[f.length-1];
    if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}
    if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}
  }
});
async function start(){
  $('logo').innerHTML=icon('logo');$('about').innerHTML=icon('info');$('appearance').innerHTML='<span class="toolbar-letter" aria-hidden="true">Aa</span>';$('fullscreen').innerHTML=icon('fullscreen');$('exit-fullscreen').innerHTML=icon('exit');
  const bridge=window.BibleAndroid;if(bridge&&typeof bridge.safeInsets==='function'){try{window.readerInsets(...JSON.parse(bridge.safeInsets()));}catch(_){}}
  apply();markNav();
  try{configureLanguage(get('language','uk'));catalog=await loadCatalogFor(language);byId=new Map(catalog.map(b=>[b.id,b]));if(!byId.has(place.b)||byId.get(place.b).section==='app'){place={b:0,c:1,r:null,y:0};put('position',place);}try{const data=await jsonFile('data/commentaries.json');if(data.schema===1&&Array.isArray(data.entries)){commentaryIndex=data.entries;commentaryEntries=data.entries;commentaryAuthor=data.author;}}catch(_){}await loadLanguageCorpus();await openChapter(place.b,place.c,place.r,{y:place.y});}
  catch(_){page.innerHTML=empty('reader','Не вдалося відкрити видання','Закрийте застосунок і відкрийте його ще раз.');}
}

// Internal bilingual edition: independent versification, bookmarks and search cache.
const ukrainianTabs={...tabs},ukrainianSections={...sections};
function editionName(b){return language==='en'?b.edition:'Переклад Патріарха Філарета';}
function configureLanguage(value){
  language=value==='en'?'en':'uk';
  document.documentElement.lang=language;
  document.title=language==='en'?'Bible':'Біблія';
  Object.keys(tabs).forEach(k=>delete tabs[k]);Object.assign(tabs,language==='en'?{reader:'Reading',books:'Books',search:'Search',saved:'Bookmarks',fathers:'Fathers'}:ukrainianTabs);
  Object.keys(sections).forEach(k=>delete sections[k]);Object.assign(sections,language==='en'?{old:'Old Testament',new:'New Testament',app:'Appendices'}:ukrainianSections);
  $('language-switch').innerHTML='<span class="toolbar-letter language-glyph" aria-hidden="true">'+(language==='en'?'EN':'UA')+'</span>';
  $('language-switch').setAttribute('aria-label',language==='en'?'Switch to Ukrainian':'Switch to English');
  const brand=$('brand');for(const n of brand.childNodes)if(n.nodeType===3)n.textContent=language==='en'?'Bible':'Біблія';
  brand.setAttribute('aria-label',language==='en'?'Bible, reading':'Біблія, до читання');
  // Reset persistent toolbar accessibility labels in both directions.
  for(const [id,uk,en] of [
    ['appearance','Вигляд читання','Reading appearance'],
    ['fullscreen','Повноекранне читання','Fullscreen reading'],
    ['exit-fullscreen','Вийти з повноекранного режиму','Exit fullscreen'],
    ['about','Про застосунок','About'],
    ['nav','Основна навігація','Main navigation']
  ]) $(id).setAttribute('aria-label',language==='en'?en:uk);
  nav.innerHTML='';markNav();
  marks=get('marks',[]);if(!Array.isArray(marks))marks=[];
  place=get('position',{b:0,c:1,r:null,y:0});
}
let switchingLanguage=false,ukrainianCorpusReady=false;
function verseIncludes(label,number){
  if(!number)return false;
  const match=String(label).match(/^(\d+)[a-z]?(?:[-–](\d+)[a-z]?)?$/i);
  return !!match&&Number(match[1])<=number&&number<=Number(match[2]||match[1]);
}
function correspondingChapter(anchor,next,nextCatalog){
  let {b,c}=anchor;
  const target=new Map(nextCatalog.map(x=>[x.id,x]));
  // Greek Ezra may combine Ezra and Nehemiah. Greek Daniel supplements
  // may instead have independent source books. Never use row indices across editions.
  if(next==='en'&&b===18&&target.get(15)?.count>=23){b=15;c+=10;}
  else if(next==='uk'&&b===15&&c>10&&target.has(18)){b=18;c-=10;}
  else if(next==='en'&&b===40&&c===13&&target.get(40)?.count<13&&target.has(100)){b=100;c=1;}
  else if(next==='en'&&b===40&&c===14&&target.get(40)?.count<14&&target.has(101)){b=101;c=1;}
  else if(next==='uk'&&(b===100||b===101)){c=b===100?13:14;b=40;}
  if(!target.has(b)||target.get(b).section==='app')return null;
  const count=target.get(b).count;
  return {b,c:Math.min(count,Math.max(1,c)),exactChapter:c<=count};
}
function correspondingRow(ch,verse){
  if(!verse||!ch?.rows)return null;
  const exact=ch.rows.findIndex(([v])=>String(v)===String(verse));
  if(exact>=0)return exact;
  const n=parseInt(verse,10);if(!n)return null;
  const covering=ch.rows.findIndex(([v])=>verseIncludes(v,n));
  if(covering>=0)return covering;
  const near=ch.rows.findIndex(([v])=>parseInt(v,10)>=n);
  return near>=0?near:Math.max(0,ch.rows.length-1);
}
let englishCorpusCache=null,ukrainianCorpusCache=null;
async function loadLanguageCorpus(){
  if(language==='en'){
    if(englishCorpusCache)commentaryEntries=englishCorpusCache;
    else{await loadOffline();englishCorpusCache=commentaryEntries;}
  }else await ensureUkrainianCorpus();
}
async function ensureUkrainianCorpus(){
  if(ukrainianCorpusReady&&ukrainianCorpusCache){commentaryEntries=ukrainianCorpusCache;return;}
  try{const data=await jsonFile('data/commentaries.json');if(data.schema===1){commentaryEntries=data.entries;commentaryIndex=data.entries;commentaryAuthor=data.author;}}catch(_){}
  await loadOffline();ukrainianCorpusCache=commentaryEntries;ukrainianCorpusReady=true;
}
async function switchLanguage(){
  if(switchingLanguage||!catalog.length||freezing)return;
  switchingLanguage=true;const toggle=$('language-switch');toggle.disabled=true;
  const next=language==='en'?'uk':'en',oldView=view,oldSection=section,oldQuery=query,oldFilter=filter;
  for(const animation of page.getAnimations())animation.cancel();
  const articleSwitch=oldView==='article'&&current?.b.section==='app';
  const articleBook=articleSwitch?current.b.id:null;
  const articleAnchor=articleSwitch?currentPosition():null;
  const anchor=current&&view==='reader'?currentPosition():place;
  const verse=anchor?.r!=null&&current?.b.id===anchor.b?current.ch.rows[anchor.r]?.[0]:null;
  try{
    const nextCatalog=await loadCatalogFor(next);
    if(!Array.isArray(nextCatalog)||!nextCatalog.length)throw Error('Invalid catalog');
    let mapped=anchor?correspondingChapter(anchor,next,nextCatalog):null;
    let data=null,row=null;
    if(mapped){data=await jsonFile((next==='en'?'data/en/':'data/')+mapped.b+'.json');row=mapped.exactChapter?correspondingRow(data[mapped.c-1],verse):null;}
    if(oldView==='reader'&&!mapped){showToast(language==='en'?'This book has no direct Ukrainian equivalent.':'Ця книга не має прямого англійського відповідника.');return;}
    savePlace();window.getSelection()?.removeAllRanges();closeSheet(false);
    clearTimeout(placeTimer);clearTimeout(searchTimer);searchRun++;version++;
    current=null;historyStack.length=0;syncReferenceReturn();books.clear();indexed.clear();lastSearch=null;
    configureLanguage(next);put('language',language);catalog=nextCatalog;byId=new Map(catalog.map(b=>[b.id,b]));
    await loadLanguageCorpus();
    if(mapped){books.set(mapped.b,Promise.resolve(data));place={b:mapped.b,c:mapped.c,r:row,y:row===null?0:anchor.y};put('position',place);}
    if(articleSwitch&&byId.has(articleBook)){
      section='app';await openChapter(articleBook,1,articleAnchor?.r??null,{y:articleAnchor?.y??0,seamless:true});
    }else if(oldView==='scans'){
      enter('scans');section='app';await showScans();
    }else if(oldView==='fathers'){
      enter('fathers');fatherPath=[];fatherScroll=[];fatherQuery='';fatherLimit=60;showFathers();
    }else if(oldView==='books'||oldView==='search'||oldView==='saved'){
      enter(oldView);section=oldSection;filter=oldFilter;query=oldQuery;
      if(oldView==='books')showBooks();else if(oldView==='search')showSearch();else showMarks();
    }else{
      await openChapter(byId.has(place.b)?place.b:0,place.c,place.r,{y:place.y,seamless:true});
      if(oldView==='article')showToast(tr('Повернення до читання','Back to reading'));
    }
  }catch(_){showToast(language==='en'?'Unable to load edition':'Не вдалося завантажити видання');}
  finally{switchingLanguage=false;toggle.disabled=false;}
}
$('language-switch').addEventListener('click',switchLanguage);
const englishLabels=new Map(Object.entries({
 'Додатки':'Appendices','Усі додатки':'All appendices','До додатків':'Back to appendices',
 'Відкриваємо текст…':'Opening text…','Книги':'Books','Пошук':'Search','Закладки':'Bookmarks','Назад':'Previous','Далі':'Next',
 'Знайти книгу':'Find a book','Слово, фраза або місце':'Word, phrase or reference','Очистити поле':'Clear','Закрити':'Close',
 'Додати до закладок':'Add bookmark','Прибрати із закладок':'Remove bookmark','Скопіювати уривок':'Copy passage','Поділитися':'Share',
 'Уривок скопійовано':'Passage copied','Додано до закладок':'Bookmark added','Закладку прибрано':'Bookmark removed',
 'Примітки й паралельні місця':'Notes and cross-references','Примітка':'Note','Увімкнено':'On','Вимкнено':'Off','Оновлення':'Updates','Джерела':'Sources','Політика конфіденційності':'Privacy policy','До переліку книг':'All books','Глави':'Chapters','Псалми':'Psalms','Вірші':'Verses','Перейти до місця':'Go to passage',
 'До отців':'Back to Fathers','До тлумачень':'Back to commentaries','До вірша':'Back to verse','Отці':'Fathers','Тлумачення вірша':'Verse commentary','Тлумачення глави':'Chapter commentary','Біблійні паралелі':'Biblical parallels',
 'Завантаження…':'Loading…','Попередній розділ':'Previous section','Наступний розділ':'Next section','Розділ':'Section','Таблиця; прокручується горизонтально':'Table; scroll horizontally','Не вдалося відкрити додаток':'Unable to open appendix','Поверніться до додатків і повторіть спробу.':'Return to appendices and try again.','Біблійне посилання':'Bible reference','Показати ще':'Show more','Шукаємо у виданні…':'Searching…','Повторити':'Retry',
 'Введіть щонайменше дві літери.':'Enter at least two letters.','Збігів немає':'No matches','Книги не знайдено':'No books found',
 'Спробуйте коротшу фразу або іншу форму слова.':'Try a shorter phrase or another word.','Спробуйте біблійне скорочення або частину назви.':'Try a book abbreviation or part of its title.',
 'Поки що немає закладок':'No bookmarks yet','Торкніться вірша під час читання й виберіть «Додати до закладок».':'Tap a verse and choose Add bookmark.',
 'Такого вірша немає':'Verse not found','Виберіть інший номер вірша.':'Choose another verse.','Не вдалося виконати пошук.':'Search failed.',
 'Вигляд читання':'Reading appearance','Тема':'Theme','Системна':'System','Світла':'Light','Темна':'Dark','Шрифт':'Typeface',
 'Із зарубками':'Serif','Без зарубок':'Sans serif','Розмір тексту':'Text size','Міжрядковий інтервал':'Line spacing','Щільний':'Compact','Звичайний':'Normal','Широкий':'Wide',
 'На початку створив Бог небо і землю.':'In the beginning God made the heaven and the earth.',
 'Зменшити шрифт':'Decrease font size','Збільшити шрифт':'Increase font size','Повноекранне читання':'Fullscreen reading','Вийти з повноекранного режиму':'Exit fullscreen',
 'Про застосунок':'About','Про видання':'About','Основна навігація':'Main navigation','Не вдалося відкрити книгу':'Unable to open book','Спробуйте відкрити її ще раз.':'Try opening it again.',
 'Не вдалося відкрити видання':'Unable to load edition','Закрийте застосунок і відкрийте його ще раз.':'Close and reopen the app.'
}));
function translateUpdateStatus(value){
  const s=String(value||'');
  const pairs=[[/Перевіряємо.*|Перевірка триває.*/i,'Checking for updates…'],[/Доступне оновлення.*/i,'Update available'],[/Оновлень немає.*|Встановлено останню версію.*/i,'You have the latest version'],[/Не вдалося.*|Помилка.*/i,'Unable to check for updates'],[/Оновлення через Google Play.*/i,'Updates via Google Play'],[/Ще не перевірено.*|Перевірку ще не виконано.*/i,'Not checked yet']];
  for(const [re,label] of pairs)if(re.test(s)){const version=s.match(/\d+\.\d+(?:\.\d+)?(?:-[\w.]+)?/);return label+(version?' · '+version[0]:'');}
  return /[А-Яа-яІіЇїЄє]/.test(s)?'Use Check for updates to see the current status.':s;
}
function translateUI(){
  if(language!=='en')return;
  for(const el of document.querySelectorAll('button,h1,h2,.label,.sub,.msg,summary,#toast,input,nav,.turn-copy span,.step span,.sample,.ref,.switch-label')){
    if(el.closest('.passage,.commentary-text,blockquote,.row-text,.source-name')&&!el.matches('summary'))continue;
    for(const node of el.childNodes)if(node.nodeType===3){const key=node.textContent.trim();if(englishLabels.has(key))node.textContent=node.textContent.replace(key,englishLabels.get(key));}
    for(const a of ['aria-label','title','placeholder']){const k=el.getAttribute(a);if(englishLabels.has(k))el.setAttribute(a,englishLabels.get(k));else if(k?.startsWith('Вірш '))el.setAttribute(a,k.replace('Вірш ','Verse '));}
  }
}
new MutationObserver(translateUI).observe(document.body,{childList:true,subtree:true,characterData:true});
function selectionQuote(){
  const selection=window.getSelection();if(!selection||selection.isCollapsed||!selection.rangeCount)return null;
  const range=selection.getRangeAt(0),text=selection.toString().trim();if(!text)return null;
  const asElement=n=>n.nodeType===1?n:n.parentElement;
  const a=asElement(range.startContainer),z=asElement(range.endContainer);
  if(!a||!z)return null;
  const comment=a.closest('.commentary-text[data-citation]');
  if(comment&&comment===z.closest('.commentary-text[data-citation]')&&(overlay.hidden? page.contains(comment):sheet.contains(comment)))return text+'\n\n'+comment.dataset.citation;
  const article=a.closest('.passage');
  if(overlay.hidden&&current&&article&&article===z.closest('.passage')){
    const rows=Array.from(article.querySelectorAll('[data-row]')).filter(el=>{
      const words=el.querySelector('.words')||el;
      if(!range.intersectsNode(words))return false;
      const part=range.cloneRange(),bounds=document.createRange();bounds.selectNodeContents(words);
      if(part.compareBoundaryPoints(Range.START_TO_START,bounds)<0)part.setStart(bounds.startContainer,bounds.startOffset);
      if(part.compareBoundaryPoints(Range.END_TO_END,bounds)>0)part.setEnd(bounds.endContainer,bounds.endOffset);
      return !!part.toString().trim();
    });
    const verses=rows.map(el=>current.ch.rows[Number(el.dataset.row)]?.[0]).filter(v=>parseInt(v,10)>0);
    const {b,ch}=current,first=verses[0],last=verses[verses.length-1];
    const citation=ref(b,ch.n,first)+(first&&last!==first?'–'+last:'');
    return text+'\n\n'+citation+(b.id===CANON_ARTICLE_ID?' · '+ch.author:b.section==='app'?'':' · '+editionName(b));
  }
  const block=a.closest('blockquote');
  if(!overlay.hidden&&current&&block&&sheet.contains(block)&&block===z.closest('blockquote')&&current.ch.rows[selectedRow]){
    return text+'\n\n'+ref(current.b,current.ch.n,current.ch.rows[selectedRow][0])+(current.b.id===CANON_ARTICLE_ID?' · '+current.ch.author:current.b.section==='app'?'':' · '+editionName(current.b));
  }
  return null;
}
let lastSelectionChange=-1000;
document.addEventListener('selectionchange',()=>{lastSelectionChange=performance.now();});
document.addEventListener('copy',e=>{const q=selectionQuote();if(q&&e.clipboardData){e.preventDefault();e.clipboardData.setData('text/plain',q);}});
window.copySelectionWithSource=()=>selectionQuote()||window.getSelection()?.toString()||'';
start();
