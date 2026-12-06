"""Generate exact verse destinations from each packaged Bible edition."""
import json
import re
from pathlib import Path
root=Path('app/src/main/assets/reader/data')
for data in (root,root/'en'):
    catalog=json.loads((data/'catalog.json').read_text())
    books={}
    for b in catalog:
        if b['section']=='app':continue
        chapters={}
        for ch in json.loads((data/f"{b['id']}.json").read_text()):
            ranges=[]
            for label,_ in ch['rows']:
                m=re.fullmatch(r'(\d+)[a-z]?(?:[-–](\d+)[a-z]?)?',str(label),re.I)
                if m and int(m[1])>0:ranges.append([int(m[1]),int(m[2] or m[1])])
            merged=[]
            for lo,hi in sorted(ranges):
                if merged and lo<=merged[-1][1]+1:merged[-1][1]=max(merged[-1][1],hi)
                else:merged.append([lo,hi])
            chapters[str(ch['n'])]=merged
        books[str(b['id'])]=chapters
    assert books['60']['3']
    (data/'reference-targets.json').write_text(json.dumps({'schema':1,'books':books},separators=(',',':')),encoding='utf-8')
    print(data,len(books),'books;',sum(len(c) for c in books.values()),'chapters')
