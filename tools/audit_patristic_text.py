"""Read-only editorial candidate report for packaged patristic texts.
Do not correct quotations, liturgical language, Greek or editorial notes automatically.
"""
import collections,json,re
from pathlib import Path
from audit_clean_corpus import digest
from normalize_uk_unicode import repair
from verify_exegesis import verify
ROOT=Path('app/src/main/assets/reader/data')
def main():
    packs=[json.loads((ROOT/f).read_text(encoding='utf-8')) for f in ('offline-commentaries.json','theophylact-commentaries.json')]
    integrity=verify(ROOT,packs[1]['entries'])
    issues=[];summary={};hashes={}
    for pack in packs:
        author=pack['authorId'];counts=collections.Counter()
        for e in pack['entries']:
            assert e.get('authorId',author)==author,e['id']
            assert e.get('source') in ('Наша Парафія','Благовіст') and e.get('url'),e['id']
            ps=e['paragraphs'];h=digest(ps)
            if h in hashes:issues.append({'kind':'duplicate_text','id':e['id'],'other':hashes[h]});counts['duplicate_text']+=1
            hashes[h]=e['id']
            for i,t in enumerate(ps,1):
                kinds=[]
                if repair(t)!=t:kinds.append('mixed_latin_cyrillic_lookalikes')
                if re.search(r'[а-яіїєґ][А-ЯІЇЄҐ]',t):kinds.append('joined_case_candidate')
                if re.search(r'[\ufffd\u200b\ufeff]',t):kinds.append('encoding')
                if re.search(r'[.!?;][а-яіїєґА-ЯІЇЄҐ]',t):kinds.append('punctuation_candidate')
                if re.search(r'(?i)^(?:Читайте також|Пошук на сайті|Залишити коментар|Коментарі закриті)(?:\s|$|[.:])',t):kinds.append('web_chrome')
                if kinds:
                    counts.update(kinds)
                    issues.append({'id':e['id'],'paragraph':i,'kinds':kinds,'source':e['url'],'text':t})
        summary[author]={'works':len(pack['entries']),'candidates':dict(counts)}
    Path('patristic-editorial-audit.json').write_text(json.dumps({'summary':summary,'integrity':integrity,'findings':issues},ensure_ascii=False,indent=2),encoding='utf-8')
    print('Patristic editorial audit:',json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':main()
