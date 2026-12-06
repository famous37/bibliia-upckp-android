import json
from pathlib import Path
root=Path('app/src/main/assets/reader/data')
p=json.loads((root/'early-patristic-quotes.json').read_text())
entries=[e for a in p['authors'] for e in a['entries']]
assert len(entries)==30
assert len({e['id'] for e in entries})==len(entries)
cache={}
for e in entries:
    assert e['sourceCommit'] and e['sourceSection'] and e['paragraphs'][0].strip() and e['excerpt']
    for r in e['biblicalParallels']:
        b=r['book']
        if b not in cache: cache[b]={ch['n']:{v for v,_ in ch['rows'] if isinstance(v,int) and v>0} for ch in json.loads((root/f'{b}.json').read_text())}
        assert set(range(r['first'],r['last']+1))<=cache[b][r['chapter']],(e['id'],r)
print('Verified',len(entries),'curated excerpts;',sum(len(e['biblicalParallels']) for e in entries),'references')
