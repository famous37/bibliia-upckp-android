"""Audit all displayed patristic packs and both canonical destination tables."""
import json,collections
from pathlib import Path
ROOT=Path('app/src/main/assets/reader/data')
def load(p):return json.loads(p.read_text(encoding='utf-8'))
report={}
for lang,dir,packs in [('uk',ROOT,['offline-commentaries.json','hippolytus-daniel.json','tertullian-commentaries.json']),('en',ROOT/'en',['fathers-chrysostom.json','fathers-jerome.json'])]:
    targets=load(dir/'reference-targets.json')['books'];seen=set();stats={};invalid=[]
    def valid(b,c,f,l):
        return type(f) is int and type(l) is int and any(lo<=f<=l<=hi for lo,hi in targets.get(str(b),{}).get(str(c),[]))
    for file in packs:
        pack=load(dir/file); author=pack['authorId']; counts=collections.Counter();covered=set()
        for e in pack['entries']:
            assert e['id'] not in seen,(lang,e['id'])
            seen.add(e['id']);assert e['paragraphs'] and all(isinstance(p,str) and p.strip() for p in e['paragraphs'])
            counts['entries']+=1
            refs=list(e.get('verseRanges',[]))+list(e.get('biblicalParallels',[]))
            for sec in e.get('sections',[]):
                for r in sec.get('refs',[]):
                    if r.get('numbering')=='filaret_app':
                        refs.append({'book':r.get('book_id'),'chapter':r.get('chapter'),'first':r.get('verse_start'),'last':r.get('verse_end')})
            for r in refs:
                b,c,f,l=(r.get(k) for k in ('book','chapter','first','last'))
                if valid(b,c,f,l):
                    counts['validRanges']+=1;covered.update((b,c,v) for v in range(f,l+1))
                else:invalid.append({'entry':e['id'],'book':b,'chapter':c,'first':f,'last':l})
                if 'paragraph' in r:assert 0<=r['paragraph']<len(e['paragraphs']),e['id']
            cr=e.get('chapterReference')
            if cr and str(cr.get('chapter')) not in targets.get(str(cr.get('book')),{}):invalid.append({'entry':e['id'],'chapterReference':cr})
        counts['coveredVerses']=len(covered);stats[author]=dict(counts)
    report[lang]={'authors':stats,'invalidSourceTargets':invalid,'note':'Unresolvable destinations remain unlinked; source coverage is not universal.'}
Path('bilingual-index-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:{'authors':v['authors'],'invalidSourceTargets':len(v['invalidSourceTargets'])} for k,v in report.items()},indent=2))
