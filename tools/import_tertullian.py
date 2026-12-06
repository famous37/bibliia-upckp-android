"""Index the full source corpus, preserving numbered exegetical context and distinguishing evidence."""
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
# Only known source-note files, and only their explicit numbered biblical-reference sections.
NOTE_FILES={
 'Ad Scapulam':['02_Ad_Scapulam_notes.txt'],
 'De idololatria':['04_De_idololatria_notes.txt'],
 'Adversus Iudaeos':['05_Adversus_Iudaeos_notes.txt'],
 'Scorpiace':['06_Scorpiace_notes.txt'],
 'De resurrectione carnis':['07_De_resurrectione_carnis_notes.txt'],
 'De baptismo':['08_De_baptismo_notes.txt'],
 'De carne Christi':['09_De_carne_Christi_notes.txt'],
 'De oratione':['notes/20_De_oratione_notes.md'],
 'De paenitentia':['notes/22_De_paenitentia_notes.md'],
 'De patientia':['notes/23_De_patientia_notes.md'],
 'De pudicitia':['notes/24_De_pudicitia_I-XII_notes.md','notes/24_De_pudicitia_XIII-XXII_notes.md'],
 'Ad uxorem I':['notes/26_Ad_uxorem_notes.md'],
 'Ad uxorem II':['notes/26_Ad_uxorem_notes.md'],
 'Ad martyras':['notes/27_Ad_martyras_notes.md'],
 'De virginibus velandis':['notes/De_virginibus_velandis_I-XVII_2026-12-06.md'],
 'De exhortatione castitatis':['notes/De_exhortatione_castitatis_I-XIII_2026-12-06.md'],
 'De fuga in persecutione':['notes/De_fuga_in_persecutione_I-XIV_2026-12-06.md'],
 'De ieiunio adversus psychicos':['notes/De_ieiunio_adversus_psychicos_I-XVII_2026-12-06.md'],
}
# A named book and explicit chapter:verse are mandatory for each independent citation.
# Never silently map dual versifications or chapter-only notes to every verse.
aliases.update({'Мф':61,'Мт':61,'Ін':60,'Рим':73,'Мк':62,'Лк':59,'Як':65,'Одкр':88,'Діян':87})
pat=re.compile(r'(?<![\w])('+'|'.join(re.escape(a) for a in sorted(aliases,key=len,reverse=True))+r')\.?\s+(\d{1,3}):\s*(\d{1,3})(?:\s*[–—-]\s*(\d{1,3}))?(?![\d:])',re.IGNORECASE)
alias_fold={k.casefold():v for k,v in aliases.items()}
def explicit_refs(text):
    for m in pat.finditer(text):
        b=alias_fold[m[1].casefold()]
        c,f,l=int(m[2]),int(m[3]),int(m[4] or m[3])
        yield b,c,f,l,m[0]
        # Continuations in the same citation: comma-separated verses; semicolon + chapter:verse.
        tail=text[m.end():]
        for _ in range(12):
            more=re.match(r'\s*(?:,\s*(?:(\d{1,3}):\s*)?(\d{1,3})|;\s*(\d{1,3}):\s*(\d{1,3}))(?:\s*[–—-]\s*(\d{1,3}))?(?![\d:])',tail)
            if not more:break
            c=int(more[1] or more[3] or c)
            f=int(more[2] or more[4]);l=int(more[5] or f)
            yield b,c,f,l,m[0]+more[0]
            tail=tail[more.end():]
def note_map(unit):
    found=[]
    for name in NOTE_FILES.get(unit,[]):
        raw=(src/name).read_text(encoding='utf-8-sig')
        if name.endswith('.md'):
            match=re.search(r'^## Біблійні відповідники[^\n]*\n(.*?)(?=^## |\Z)',raw,re.M|re.S)
            if not match:continue
            raw=match[1]
            if unit.startswith('Ad uxorem '):
                bk=unit.split()[-1]
                match=re.search(r'^### Книга '+bk+r'\s*\n(.*?)(?=^### |\Z)',raw,re.M|re.S)
                if not match:continue
                raw=match[1]
            # Numbered source paragraph ranges, not editorial prose or whole-work summaries.
            for line in raw.splitlines():
                marks=list(re.finditer(r'(?<![\w.])([IVXLCDM]+)\.(\d+)(?:[–—-](\d+))?\s*(?:—|:)\s*',line))
                for k,m in enumerate(marks):
                    section=line[m.end():marks[k+1].start() if k+1<len(marks) else len(line)]
                    found.append((m[1],int(m[2]),int(m[3] or m[2]),section,name))
        else:
            for line in raw.splitlines():
                m=re.match(r'^\d+\.\s+([IVXLCDM]+),\s*(\d+)(?:[–—-](\d+))?\.\s*(.*)',line)
                if m:found.append((m[1],int(m[2]),int(m[3] or m[2]),m[4],name))
    return found
def paragraph_number(p):
    m=re.match(r'^\s*(?:\[(\d+)\]|(\d+)\.)\s*',p)
    return int(m[1] or m[2]) if m else None

entries=[]; skipped=[]; indexed=0; manual=0; note_links=0; source_count=0
for ui,u in enumerate(manifest['units'],1):
    base=env['base_name'](u['title'])
    title=env['TITLE'][base]
    if base!=u['title']: title+=' · Книга '+u['title'].split()[-1]
    chapters,_=env['read_unit'](u)
    source_notes=note_map(u['title'])
    for label,lines in chapters:
        paras=[unicodedata.normalize('NFC',p) for p in lines]
        refs=[]; seen=set()
        source_count+=1
        def add(b,c,f,l,i,relation='parallel',evidence='explicit-citation',lo=None,hi=None,source_note=None):
            global indexed,manual,note_links
            key=(b,c,f,l,i)
            if key in seen:return
            if not valid(b,c,f,l):return
            seen.add(key)
            refs.append(dict(book=b,chapter=c,first=f,last=l,paragraph=i,evidence=evidence,relation=relation,contextStart=i if lo is None else lo,contextEnd=i+1 if hi is None else hi,**({'sourceNote':source_note} if source_note else {})))
            note_links+=evidence=='source-note'
            indexed+=1
            manual+=relation=='commentary'
        curated = {
            ('Adversus Marcionem IV','IX','[4]'): ('доторкнувся до прокаженого',[(59,5,13,13)]),
            ('Adversus Marcionem IV','XI','[6]'): ('сини шлюбного чертога не можуть постити',[(59,5,34,35)]),
            ('Adversus Marcionem IV','XII','[10]'): ('через відновлення всохлої руки',[(59,6,9,9)]),
            ('Adversus Marcionem IV','XV','[3]'): ('значення цього слова',[(59,6,24,24)]),
            ('Adversus Marcionem IV','XVI','[1]'): ('любіть ворогів ваших',[(59,6,27,28)]),
            ('Adversus Marcionem IV','XVI','[2]'): ('навчає нового терпіння',[(59,6,29,29)]),
            ('Adversus Marcionem IV','XVII','[4]'): ('щоб ми позичали тому, хто не поверне',[(59,6,35,35)]),
            ('Adversus Marcionem IV','XVII','[11]'): ('добре дерево не приносить поганого плоду',[(59,6,39,45)]),
            ('Adversus Marcionem IV','XX','[4]'): ('переможця духовних ворогів',[(59,8,30,30)]),
            ('Adversus Marcionem IV','XX','[8]'): ('щоб спонукати до сповідання',[(59,8,45,46)]),
            ('Adversus Marcionem IV','XXV','[7]'): ('все передано Йому Отцем',[(59,10,22,22)]),
            ('Adversus Marcionem IV','XXVI','[10]'): ('силою Творця',[(59,11,14,19)]),
            ('De oratione','I','[4]'): ('молитися потай',[(61,6,6,6)]),
            ('De oratione','I','[5]'): ('нагромадженням слів',[(61,6,7,8)]),
            ('De oratione','I','[6]'): ('стислий виклад усього Євангелія',[(61,6,9,13),(59,11,2,4)]),
            ('De oratione','II','[1]'): ('Отче, що єси на небесах',[(61,6,9,9),(60,1,12,12)]),
            ('De oratione','III','[4]'): ("Нехай святиться ім'я Твоє",[(61,6,9,9)]),
            ('De oratione','IV','[1]'): ('Нехай буде воля Твоя',[(61,6,10,10)]),
            ('De oratione','IV','[5]'): ('не Моя, а Твоя воля',[(59,22,42,42)]),
            ('De oratione','V','[1]'): ('Нехай прийде Царство Твоє',[(61,6,10,10)]),
            ('De oratione','VI','[2]'): ('Хліб наш насущний',[(61,6,11,11),(59,11,3,3),(60,6,35,35),(74,11,24,24)]),
            ('De oratione','VI','[3]'): ('подає камінь синові',[(61,7,9,11)]),
            ('De oratione','VI','[4]'): ('Не турбуйтеся про завтрашній день',[(61,6,34,34),(59,12,16,21)]),
            ('De oratione','VII','[1]'): ('Прости нам провини наші',[(61,6,12,12)]),
            ('De oratione','VII','[2]'): ('простив борг тому рабові',[(61,18,23,35)]),
            ('De oratione','VII','[3]'): ('сімдесят разів по сім',[(61,18,21,22),(59,6,37,37),(0,4,24,24)]),
            ('De oratione','VIII','[1]'): ('Не введи нас у спокусу',[(61,6,13,13),(59,11,4,4)]),
            ('De oratione','VIII','[2]'): ('ніби Господь спокушає',[(65,1,13,13)]),
            ('De oratione','VIII','[5]'): ('Моліться, щоб не зазнати спокуси',[(61,26,41,41),(62,14,38,38)]),
            ('De oratione','VIII','[6]'): ('Але визволи нас від лукавого',[(61,6,13,13)]),
            ('De oratione','X','[1]'): ('Просіть, і одержите',[(60,16,24,24)]),
            ('De oratione','XI','[1]'): ('не сходити до Божого жертовника',[(61,5,23,24)]),
            ('De oratione','XI','[3]'): ('не довше заходу сонця',[(61,5,21,22),(77,4,26,26)]),
            ('De oratione','XIII','[1]'): ('самим рукам необхідна духовна чистота',[(82,2,8,8)]),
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
            for b,c,f,l,raw in explicit_refs(p):
                if b in excluded or not valid(b,c,f,l):
                    skipped.append([u['title'],label,i+1,raw]);continue
                add(b,c,f,l,i)
        # The edition already contains numbered, source-specific biblical indexes.
        # These give the full range of paragraphs for an argument, not fabricated verse matches.
        numbers={paragraph_number(p):i for i,p in enumerate(paras) if paragraph_number(p) is not None}
        for ch,first,last,body,note in source_notes:
            if ch!=label or not set(range(first,last+1))<=numbers.keys():continue
            lo,hi=numbers[first],numbers[last]+1
            if not 0<=lo<hi<=len(paras):continue
            for b,c,f,l,raw in explicit_refs(body):
                if b in excluded or not valid(b,c,f,l):
                    skipped.append([u['title'],label,first,raw]);continue
                # For duplicate references, retain the stronger relation and extend its context.
                existing=[r for r in refs if r['book']==b and r['chapter']==c and r['first']==f and r['last']==l and lo<=r['paragraph']<hi]
                if existing:
                    for r in existing:
                        r['contextStart']=min(r['contextStart'],lo)
                        r['contextEnd']=max(r['contextEnd'],hi)
                else:
                    add(b,c,f,l,lo,'parallel','source-note',lo,hi,note)
        if not refs:continue
        # Keep connected arguments, but not the unrelated portions of entire treatises.
        anchored={r['paragraph'] for r in refs}
        for r in refs:
            i=r['paragraph']
            if i>0 and i-1 not in anchored:
                r['contextStart']=min(r['contextStart'],i-1)
            if i+1<len(paras) and i+1 not in anchored:
                r['contextEnd']=max(r['contextEnd'],i+2)
        keep=sorted({i for r in refs for i in range(r['contextStart'],r['contextEnd'])})
        remap={old:new for new,old in enumerate(keep)}
        paras=[paras[i] for i in keep]
        for r in refs:
            r['paragraph']=remap[r['paragraph']]
            r['contextStart']=remap[r['contextStart']]
            r['contextEnd']=remap[r['contextEnd']-1]+1
        number=next((n for n in range(1,200) if env['roman'](n)==label),0)
        entries.append(dict(id=f'tertullian-{ui}-{label}' if number else f'tertullian-{ui}-extra',authorId='tertullian',author='Тертуліан',title='Розділ '+label if number else label,number=number,cycleTitle=title,edition='Український переклад з латини · Василь Шлемко, 2026',source='Українське видання Тертуліана',language='Українська',license='Авторське українське видання · використання за дозволом упорядника',url=f'https://github.com/famous37/tertullian-ua/tree/{sha}',paragraphs=paras,biblicalParallels=refs))
assert len({e['id'] for e in entries})==len(entries)
assert source_count>=manifest['expected_chapters']==874
assert len(entries)>100
assert all({i for r in e['biblicalParallels'] for i in range(r['contextStart'],r['contextEnd'])}==set(range(len(e['paragraphs']))) for e in entries)
assert all(0<=r['contextStart']<=r['paragraph']<r['contextEnd']<=len(e['paragraphs']) for e in entries for r in e['biblicalParallels'])
assert note_links>0
assert indexed>0 and manual>=30
assert all(e['paragraphs'] and all(p.strip() for p in e['paragraphs']) for e in entries)
assert any(e['cycleTitle']=='Про хрещення' and any(r['book']==60 and r['chapter']==3 and r['first']==5 for r in e['biblicalParallels']) for e in entries)
pack=dict(schema=1,authorId='tertullian',sourceCommit=sha,editorialStatus='beta',entries=entries)
(data/'tertullian-commentaries.json').write_text(json.dumps(pack,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
report=dict(works=len({e['cycleTitle'] for e in entries}),source_chapters=874,entries=len(entries),paragraphs=sum(len(e['paragraphs']) for e in entries),indexed_ranges=indexed,reviewed_direct=manual,note_links=note_links,unmapped=skipped,sourceCommit=sha)
Path('tertullian-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print({k:v for k,v in report.items() if k!='unmapped'},'unmapped:',len(skipped))
