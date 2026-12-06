"""Build an offline English patristic corpus from pinned public-domain sources.
The companion index is used only if its quotation is present in the source work.
"""
import argparse, collections, hashlib, html, json, re, tomllib, unicodedata
from pathlib import Path
from urllib.parse import quote, unquote, urlparse, parse_qs
from bs4 import BeautifulSoup, NavigableString, Tag
ROOT=Path('app/src/main/assets/reader/data/en')
WRITINGS='5f4e75335fa5068c76a62834afbf91bd329166a4'
INDEX='e6ec8f9d1b4ff88b8b48580e1682d8c8bd6abb22'
AUTHORS={'chrysostom':'St John Chrysostom','hippolytus':'St Hippolytus of Rome','jerome':'St Jerome of Stridon'}
CYCLES={'Matthew':61,'John':60,'the Acts of the Apostles':87,'Romans':73,'1 Corinthians':74,'2 Corinthians':75,'Galatians':76,'Ephesians':77,'Philippians':78,'Colossians':79,'1 Thessalonians':80,'2 Thessalonians':81,'1 Timothy':82,'2 Timothy':83,'Titus':84,'Philemon':85,'Hebrews':86}
JEROME={'Matthew':61,'Daniel':40,'Ecclesiastes':29,'Isaiah':34,'Jeremiah':35,'Ezekiel':39,'Hosea':45,'Joel':46,'Amos':47,'Obadiah':48,'Jonah':49,'Micah':50,'Nahum':51,'Habakkuk':52,'Zephaniah':53,'Haggai':54,'Zechariah':55,'Malachi':56,'Galatians':76,'Ephesians':77,'Titus':84,'Philemon':85}
NT=set(CYCLES.values())
def norm(s):return ' '.join(re.sub(r'[\W_]+',' ',unicodedata.normalize('NFKC',html.unescape(s)).casefold()).split())
def clean(s):return ' '.join(s.split())
def roman(s):
    if s.isdigit():return int(s)
    v={'I':1,'V':5,'X':10,'L':50,'C':100}
    if not s or any(x not in v for x in s.upper()):return 0
    a=[v[x] for x in s.upper()]
    return sum(-x if i+1<len(a) and x<a[i+1] else x for i,x in enumerate(a))
def article(path):
    a=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser').select_one('article.writing')
    if a is None:raise ValueError(path)
    for el in a.select('section,script,style,sup:has(a[href^="#fn"])'):
        if el.parent:el.decompose()
    return a
def blocks(a):
    out=[];buf=[]
    def flush():
        t=clean(''.join(buf));buf.clear()
        if t:out.append(('p',t))
    for n in a.children:
        if isinstance(n,Tag) and n.name in ('h1','h2','h3','h4'):
            flush();out.append((n.name,clean(n.get_text(' ',strip=True))))
        elif isinstance(n,Tag) and n.name=='br':flush()
        elif isinstance(n,Tag) and n.name in ('p','blockquote','div'):
            flush();t=clean(n.get_text(' ',strip=True))
            if t:out.append(('p',t))
        else:buf.append(str(n) if isinstance(n,NavigableString) else n.get_text())
    flush();return out
def partition(bs):
    title='Introduction';ps=[]
    for typ,t in bs:
        if typ=='h1':continue
        if typ in ('h2','h3','h4'):
            if ps:yield title,ps
            title=t;ps=[]
        elif t:ps.append(t)
    if ps:yield title,ps
def main():
    p=argparse.ArgumentParser();p.add_argument('writings',type=Path);p.add_argument('index',type=Path);args=p.parse_args()
    cats={b['id']:b for b in json.loads((ROOT/'catalog.json').read_text())}
    targets=json.loads((ROOT/'reference-targets.json').read_text())['books']
    packs=collections.defaultdict(list);by_source=collections.defaultdict(list)
    def valid(b,c,f,l):
        return any(lo<=f<=l<=hi for lo,hi in targets.get(str(b),{}).get(str(c),[]))
    def add(author,path,cycle,title,book,paragraphs,chapter=None,first=None,last=None,edition='',number=0):
        if not paragraphs:return
        rel=path.relative_to(args.writings).as_posix()
        ident=hashlib.sha256((author+rel+str(number)+title).encode()).hexdigest()[:24]
        e=dict(id='en-'+author+'-'+ident,author=AUTHORS[author],authorId=author,title=title,cycleTitle=cycle,number=number,edition=edition,license='Public domain',language='English',source='Historical Christian Faith',url='https://github.com/HistoricalChristianFaith/Writings-Database/blob/'+WRITINGS+'/'+quote(rel),paragraphs=paragraphs,referenceSchema=1,verseRanges=[],englishSource=rel,seriesBook=book)
        if book in cats and chapter and 1<=chapter<=cats[book]['count']:
            e.update(book=book,**{'from':chapter,'to':chapter},chapterReference=dict(book=book,chapter=chapter,evidence='explicit-heading'))
            if first and book in NT and valid(book,chapter,first,last or first):
                e['verseRanges'].append(dict(book=book,chapter=chapter,first=first,last=last or first,evidence='editorial-lemma',anchor=title))
        packs[author].append(e);by_source[rel].append(e)
    def headref(t):
        m=re.search(r'(?i)(?:chapter|chater)\s+([ivxlc]+|\d+)[.,\s]+verses?\s+(\d+)(?:\s*[-–,]\s*(\d+))?',t)
        if not m:m=re.match(r'(?i)^(?:[123IV]+\s+)?[A-Za-z.]+\s+([ivxlc]+|\d+)[.,:\s]+(\d+)(?:\s*[-–,]\s*(\d+))?',t)
        return (roman(m[1]),int(m[2]),int(m[3] or m[2])) if m else (None,None,None)
    chroot=args.writings/'John Chrysostom'/'Homilies'
    for name,b in CYCLES.items():
        cycle=('Commentary on Galatians' if b==76 else 'Homilies on '+name.replace('the Acts','Acts'))
        if b==76:
            path=chroot/'On Galatians.html'
            for num,(h,ps) in enumerate(partition(blocks(article(path))),1):
                m=re.match(r'Chapter\s+([IVX]+|\d+)',h,re.I)
                add('chrysostom',path,cycle,h,b,ps,roman(m[1]) if m else None,edition='NPNF, First Series, vol. 13',number=num)
            continue
        files=sorted((chroot/('On '+name)).glob('Homily *.html'))
        assert files,(name,'missing homilies')
        for path in files:
            bs=blocks(article(path));number=int(re.search(r'\d+',path.stem)[0])
            lemma=next((t for k,t in bs if k=='h2'),None) or next((t for k,t in bs if k=='p'),'')
            c,f,l=headref(lemma)
            volume=10 if b==61 else 11 if b in (87,73) else 12 if b in (74,75) else 14 if b in (60,86) else 13
            add('chrysostom',path,cycle,'Homily '+str(number),b,[t for k,t in bs if k!='h1'],c,f,l,'NPNF, First Series, vol. '+str(volume),number)
    words='ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN'.split()
    for name,b in JEROME.items():
        path=args.writings/'Jerome'/('Commentary on '+name+'.html')
        if not path.exists():continue
        a=article(path);header=a.find('i');meta=clean(header.get_text(' ',strip=True)) if header else ''
        if name!='Daniel' and 'english translation is released into the public domain' not in meta.lower():continue
        if name=='Daniel' and not ('Gleason L. Archer' in meta and 'Public domain' in meta):raise ValueError('Daniel rights')
        if header:header.decompose()
        for num,(h,ps) in enumerate(partition(blocks(a)),1):
            m=re.fullmatch(r'(?:'+re.escape(name)+r'\s+)?(\d+)(?::(\d+)[ab]?(?:[-–](\d+)[ab]?)?)?',h,re.I)
            c=f=l=None
            if m:c=int(m[1]);f=int(m[2]) if m[2] else None;l=int(m[3] or m[2]) if m[2] else None
            elif name=='Daniel' and h.upper().startswith('CHAPTER ') and h.upper().split()[-1] in words:c=words.index(h.upper().split()[-1])
            if name=='Daniel' and c and c>12:c=None
            edition='Gleason L. Archer (1958)' if name=='Daniel' else 'English translation, Historical Christian Faith'
            add('jerome',path,'Commentary on '+name,h,b,ps,c,f,l,edition,num)
            packs['jerome'][-1]['sourceEdition']=meta.split('Other English translations:')[0].strip()
    hip=args.writings/'Hippolytus of Rome'/'Fragments - Exegetical. Fragments from Commentaries on Various Books of Scripture.html'
    cycle='Exegetical fragments';book=None
    for num,(h,ps) in enumerate(partition(blocks(article(hip))),1):
        if re.search(r'On Daniel|Scholia on Daniel|Other Fragments on Daniel|Song of the Three Children',h,re.I):cycle='Fragments on Daniel';book=40
        elif re.search(r'On Genesis|Upon Genesis|Hexa',h,re.I):cycle='Fragments on Genesis';book=0
        elif not re.fullmatch(r'[IVX]+\.',h):cycle='Exegetical fragments';book=None
        if h.lower().startswith('scholia on daniel'):
            # The printed text has explicit chapter-and-verse lemmata, with
            # continuing verses introduced by a number. Retain the whole chapter.
            c=None;group=[];anchors=[]
            def flush_scholia():
                if not group:return
                add('hippolytus',hip,cycle,h.rstrip('.')+(f' — Chapter {c}' if c else ''),40,group[:],c,edition='Ante-Nicene Fathers, vol. 5 — Scholia on Daniel',number=num*100+(c or 0))
                e=packs['hippolytus'][-1]
                # Chapters 1–2 have compatible verse division; later chapters
                # remain chapter-level until the Greek numbering is reconciled.
                if c in (1,2):
                    for f,anchor in anchors:
                        if valid(40,c,f,f):e['verseRanges'].append(dict(book=40,chapter=c,first=f,last=f,evidence='editorial-lemma',anchor=anchor[:200]))
            for t in ps:
                m=re.match(r'(?i)^Chap(?:ter)?\.?\s+([IVXL]+|\d+)\.\s*(\d+)\.',t)
                if m:
                    flush_scholia();group=[];anchors=[];c=roman(m[1])
                    anchors.append((int(m[2]),t))
                elif c and (m:=re.match(r'^(\d+)\.\s*["“]',t)):
                    anchors.append((int(m[1]),t))
                group.append(t)
            flush_scholia()
        else:
            add('hippolytus',hip,cycle,h,book,ps,edition='Ante-Nicene Fathers, vol. 5 — exegetical fragments',number=num*100)
    # Only matching source excerpts are used for indexing, not redistributed.
    names={b['title'].split(' (')[0]:i for i,b in cats.items() if i in NT}
    names['Acts']=87
    cache={}
    for author,dirname in [('chrysostom','John Chrysostom'),('jerome','Jerome'),('hippolytus','Hippolytus of Rome')]:
        for path in (args.index/dirname).glob('*.toml'):
            m=re.fullmatch(r'(.+) (\d+)_(\d+)(?:-(\d+))?',path.stem)
            if not m or m[1] not in names:continue
            b,c,f,l=names[m[1]],int(m[2]),int(m[3]),int(m[4] or m[3])
            if not valid(b,c,f,l):continue
            try:data=tomllib.loads(path.read_text(encoding='utf-8'))
            except (ValueError,UnicodeError):continue
            for item in data.get('commentary',[]):
                if item.get('append_to_author_name'):continue
                rel=unquote(parse_qs(urlparse(item.get('source_url','')).query).get('file',[''])[0])
                q=norm(item.get('quote',''))
                if len(q)<80 or rel not in by_source:continue
                for e in by_source[rel]:
                    if e['authorId']!=author or e['seriesBook']!=b:continue
                    if e['id'] not in cache:cache[e['id']]=norm(' '.join(e['paragraphs']))
                    if q not in cache[e['id']]:continue
                    r=dict(book=b,chapter=c,first=f,last=l,evidence='editorial-lemma',anchor='Matched source excerpt: '+item.get('source_title',''))
                    if not any((x['book'],x['chapter'],x['first'],x['last'])==(b,c,f,l) for x in e['verseRanges']):e['verseRanges'].append(r)
    for e in packs['hippolytus']:
        if e['seriesBook']!=40:continue
        cs=set()
        for t in e['paragraphs']:
            for m in re.finditer(r'(?im)^Daniel\s+([IVXL]+|\d+)[.:]\s*\d+',t):
                c=roman(m[1])
                if 1<=c<=12:cs.add(c)
        e['englishChapters']=[[40,c] for c in sorted(cs)]
    for author,entries in packs.items():
        assert entries and all(e['paragraphs'] for e in entries),author
        (ROOT/('fathers-'+author+'.json')).write_text(json.dumps(dict(schema=1,authorId=author,author=AUTHORS[author],entries=entries,sourceCommit=WRITINGS,indexCommit=INDEX),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
        print(author,len(entries),'texts;',sum(len(e['verseRanges']) for e in entries),'verse ranges')
    assert len(packs['chrysostom'])>400 and len(packs['jerome'])>30 and len(packs['hippolytus'])>10
    assert any(r['book']==60 and r['chapter']==3 and r['first']<=16<=r['last'] for e in packs['chrysostom'] for r in e['verseRanges']), 'John 3:16 index'
    assert any(r['book']==40 and r['chapter']==1 and r['first']==1 for e in packs['hippolytus'] for r in e['verseRanges']), 'Daniel 1:1 scholion index'
if __name__=='__main__':main()
