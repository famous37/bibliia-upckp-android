"""Build a reproducible offline Tertullian corpus; index explicit refs conservatively."""
import ast, json, re, sys, unicodedata
from pathlib import Path
src=Path(sys.argv[1])
data=Path('app/src/main/assets/reader/data')
sha='c5506dac17ab3a17406b61e0e33c6840e0994489'
manifest=json.loads((src/'CORPUS_MANIFEST.json').read_text())
# Reuse the exact chapter boundaries and Ukrainian title catalogue of the PDF edition.
tree=ast.parse((src/'tools/build_pdf_edition.py').read_text())
env={'ROOT':src,'re':re}
for n in tree.body:
    if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in {'TITLE','ROM','EXTRA','TAIL'} for t in n.targets):
        exec(compile(ast.Module(body=[n],type_ignores=[]),'<source>','exec'),env)
    elif isinstance(n,ast.FunctionDef) and n.name in {'base_name','roman','read_unit'}:
        exec(compile(ast.Module(body=[n],type_ignores=[]),'<source>','exec'),env)
catalog=json.loads((data/'catalog.json').read_text())
aliases={}
for b in catalog:
    if b['section']=='app': continue
    for alias in [b['title'],*b['aliases']]:
        aliases[alias.rstrip('.')]=b['id']
aliases.update({'Мт':61,'Матф':61,'Мф':61,'Іоан':60,'Йо':60,'Ів':60,'Марк':62,'Лук':59,'Римл':73,'1 Кор':74,'2 Кор':75,'Об':88,'Одкр':88,'Фил':78,'Флп':78,'Флм':85,'Флмн':85,'Євр':86})
# Psalms, Daniel, and other books with competing chapter/verse systems need manual alignment.
excluded={27,40,35,17,21}
pat=re.compile(r'(?<![\w])('+'|'.join(re.escape(a) for a in sorted(aliases,key=len,reverse=True))+r')\.?\s+(\d{1,3}):(\d{1,3})(?:\s*[–—-]\s*(\d{1,3}))?(?![\d:])')
verse_cache={}
def valid(b,c,first,last):
    if b not in verse_cache:
        verse_cache[b]={ch['n']:{v for v,_ in ch['rows'] if isinstance(v,int) and v>0} for ch in json.loads((data/f'{b}.json').read_text())}
    return 1<=first<=last and set(range(first,last+1))<=verse_cache[b].get(c,set())
entries=[]; skipped=[]; indexed=0; manual=0
for ui,u in enumerate(manifest['units'],1):
    base=env['base_name'](u['title'])
    title=env['TITLE'][base]
    if base!=u['title']: title+=' · Книга '+u['title'].split()[-1]
    chapters,_=env['read_unit'](u)
    for label,lines in chapters:
        paras=[unicodedata.normalize('NFC',p) for p in lines]
        refs=[]; seen=set()
        def add(b,c,f,l,i,relation='parallel'):
            global indexed,manual
            key=(b,c,f,l,i)
            if key in seen:return
            if not valid(b,c,f,l):return
            seen.add(key)
            refs.append(dict(book=b,chapter=c,first=f,last=l,paragraph=i,evidence='explicit-citation',relation=relation))
            indexed+=1
            manual+=relation=='commentary'
        curated = {
            ('De baptismo','III','2.'): ('Дух Божий носився над водами',[(0,1,1,2)]),
            ('De baptismo','XII','1.'): ('нікому без хрещення',[(60,3,5,5)]),
            ('De baptismo','XIII','3.'): ('встановлено закон хрестити',[(61,28,19,19),(60,3,5,5)]),
            ('De baptismo','XVIII','1.'): ('до милостині',[(59,6,30,30),(61,7,6,6),(82,5,22,22)]),
            ('Adversus Praxean','IV','[2]'): ('має бути повернена Сином Отцеві',[(74,15,24,28)]),
            ('Adversus Praxean','V','[3]'): ('споконвіку у Бога було Слово',[(60,1,1,1)]),
            ('Adversus Praxean','V','[5]'): ('із самого себе, як з образу',[(0,1,26,27)]),
        }
        for i,p in enumerate(paras):
            for (work,ch,prefix),(anchor,ranges) in curated.items():
                if u['title']==work and label==ch and p.startswith(prefix) and anchor in p:
                    for b,c,f,l in ranges:
                        add(b,c,f,l,i,'commentary')
            # Manually checked passage: Ad Scapulam I.3 explains love of enemies.
            if u['title']=='Ad Scapulam' and label=='I' and p.startswith('3.') and 'любити навіть ворогів' in p:
                add(61,5,44,44,i,'commentary')
            for m in pat.finditer(p):
                b=aliases[m[1]]; c,f,l=int(m[2]),int(m[3]),int(m[4] or m[3])
                if b in excluded or not valid(b,c,f,l):
                    skipped.append([u['title'],label,i+1,m[0]]);continue
                add(b,c,f,l,i)
        number=next((n for n in range(1,200) if env['roman'](n)==label),0)
        entries.append(dict(id=f'tertullian-{ui}-{label}' if number else f'tertullian-{ui}-extra',authorId='tertullian',author='Тертуліан',title='Розділ '+label if number else label,number=number,cycleTitle=title,edition='Український переклад з латини · Василь Шлемко, 2026',source='Українське видання Тертуліана',language='Українська',license='Авторське українське видання · використання за дозволом упорядника',url=f'https://github.com/famous37/tertullian-ua/tree/{sha}',paragraphs=paras,biblicalParallels=refs))
assert len({e['id'] for e in entries})==len(entries)
assert sum(e['number']>0 for e in entries)==manifest['expected_chapters']==874
assert indexed>0 and manual>=10
assert all(e['paragraphs'] and all(p.strip() for p in e['paragraphs']) for e in entries)
assert any(e['cycleTitle']=='Про хрещення' and any(r['book']==74 and r['chapter']==1 and r['first']==27 for r in e['biblicalParallels']) for e in entries)
pack=dict(schema=1,authorId='tertullian',sourceCommit=sha,editorialStatus='beta',entries=entries)
(data/'tertullian-commentaries.json').write_text(json.dumps(pack,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
report=dict(works=manifest['distinct_works'],chapters=874,entries=len(entries),paragraphs=sum(len(e['paragraphs']) for e in entries),indexed_ranges=indexed,reviewed_direct=manual,unmapped=skipped,sourceCommit=sha)
Path('tertullian-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print({k:v for k,v in report.items() if k!='unmapped'},'unmapped:',len(skipped))
