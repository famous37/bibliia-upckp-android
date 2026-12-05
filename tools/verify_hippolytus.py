"""Verify the provisional Hippolytus pack against the exact bundled Filaret verse IDs."""
import json,collections,re,unicodedata
from pathlib import Path
root=Path('app/src/main/assets/reader/data')
p=json.loads((root/'hippolytus-daniel.json').read_text())
assert p['editorialStatus']=='draft'
assert p['sourceCommit']=='5749a3a9b7da0f006abc5504cfa5adeea02acabc'
counts=collections.Counter();seen=set();refs=0;mapped=0;cache={}
assert p['license']=='CC BY 4.0' and p['licenseUrl']=='https://creativecommons.org/licenses/by/4.0/'
assert len({e['id'] for e in p['entries']})==len(p['entries'])
for e in p['entries']:
    assert e['authorId']=='hippolytus' and e['editorialStatus']=='draft'
    assert len(e['paragraphs'])==len(e['sections'])
    for t,s in zip(e['paragraphs'],e['sections']):
        ident=s['section'];b,c,n=map(int,ident.split('.'))
        assert ident not in seen and t.startswith(ident+' ') and t[len(ident)+1:].strip()
        assert unicodedata.normalize('NFC',t)==t,('non-NFC',ident)
        assert not re.search(r'[\ufffd\u200b\ufeff]',t),('invalid encoding',ident)
        assert not re.search(r'[а-яіїєґ][А-ЯІЇЄҐ]|[.!?;][А-ЯІЇЄҐа-яіїєґ]',t),('editorial spacing',ident)
        seen.add(ident);counts[b]+=1
        mapped+=bool(s['refs'])
        for r in s['refs']:
            assert r['numbering']=='filaret_app'
            assert r['relation'] in ('quotation','paraphrase','commentary','allusion')
            bid=r['book_id']
            if bid not in cache:cache[bid]={ch['n']:{v for v,_ in ch['rows'] if isinstance(v,int) and v>0} for ch in json.loads((root/f'{bid}.json').read_text())}
            assert 1<=r['verse_start']<=r['verse_end']
            assert set(range(r['verse_start'],r['verse_end']+1))<=cache[bid][r['chapter']],(ident,r)
            refs+=1
assert dict(counts)=={1:180,2:195,3:163,4:323}
assert refs==1185 and mapped==785,(refs,mapped)
print('Hippolytus provisional pack:',len(seen),'paragraphs;',refs,'ranges;',mapped,'mapped paragraphs; no exact commentary claims')
