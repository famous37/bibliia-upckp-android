"""Transfer explicit Filaret cross-references to aligned English chapters.

Never translate or transplant edition-specific textual footnotes. Preserve English
source notes independently. Identical labels are a conservative structural guard,
not a claim that the underlying textual traditions are identical.
"""
import collections,json,re
from pathlib import Path
ROOT=Path('app/src/main/assets/reader/data')

def load(p):return json.loads(p.read_text(encoding='utf-8'))
def write(p,x):p.write_text(json.dumps(x,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def verses(ch):
    return {int(v) for v,_ in ch['rows'] if str(v).isdigit() and int(v)>0}
def main():
    uk={b['id']:b for b in load(ROOT/'catalog.json') if b['section']!='app'}
    en={b['id']:b for b in load(ROOT/'en/catalog.json') if b['section']!='app'}
    ub={i:{c['n']:c for c in load(ROOT/f'{i}.json')} for i in uk}
    eb={i:load(ROOT/f'en/{i}.json') for i in en}
    # Different arrangements/versifications require a separate correspondence table.
    excluded={15,16,17,18,21,27,32,35,40}
    # For LXX and Filaret, only transfer chapters with identical verse coverage
    # and the same book-level chapter count. NT uses the common verse numbering.
    aligned=set()
    for i in uk.keys()&en.keys():
        if i in excluded or len(ub[i])!=len(eb[i]):continue
        for c in eb[i]:
            n=c['n'];u=ub[i].get(n)
            if not u:continue
            uv,ev=verses(u),verses(c)
            if uv and ev and (uk[i]['section']=='new' or uv==ev):aligned.add((i,n))
    # Psalms follow LXX numbering in both editions. Transfer only chapters
    # with identical verse sets; omit divergent superscription/verse schemes.
    if 27 in eb and 27 in ub:
        for c in eb[27]:
            u=ub[27].get(c['n'])
            if u and verses(u) and verses(u)==verses(c):aligned.add((27,c['n']))
    ev={i:{c['n']:verses(c) for c in cc} for i,cc in eb.items()}
    uv={i:{n:verses(c) for n,c in cc.items()} for i,cc in ub.items()}
    aliases={}
    for i,b in uk.items():
        for name in [b['title'],*b['aliases']]:
            aliases[name.casefold().rstrip('.')]=i
    aliases.update({'юдиф':20,'юд':71,'іуд':71,'матф':61,'марк':62,'лук':59,'іоан':60,'йо':60,'єрем':35,'єзек':39,'премудр':31,'второзак':4,'числ':3,'флмн':85,'римл':73,'об':88})
    names='|'.join(re.escape(k).replace(r'\ ',r'\s+') for k in sorted(aliases,key=len,reverse=True))
    named=re.compile(r'(?<![\w])('+names+r')\.?\s*(\d{1,3})\s*[:,]\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3}))?',re.I)
    continuation=re.compile(r'\s*;\s*(\d{1,3})\s*[:,]\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3}))?')
    additional=re.compile(r'\s*,\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3}))?')
    stats=collections.Counter()
    def targets(text):
        out=[]
        def add(i,c,f,l):
            if (i,c) not in aligned or l<f:return
            required=set(range(f,l+1))
            if required<=ev[i][c] and required<=uv[i][c]:
                value=[i,c,f,l]
                if value not in out:out.append(value)
        pos=0
        while m:=named.search(text,pos):
            i=aliases[' '.join(m[1].casefold().split())];c=int(m[2]);f=int(m[3]);l=int(m[4] or f)
            add(i,c,f,l);pos=m.end()
            while True:
                z=continuation.match(text,pos)
                if z:
                    c=int(z[1]);f=int(z[2]);l=int(z[3] or f)
                else:
                    z=additional.match(text,pos)
                    if not z:break
                    f=int(z[1]);l=int(z[2] or f)
                add(i,c,f,l);pos=z.end()
        return out
    for i,chapters in eb.items():
        for c in chapters:
            n=c['n'];c.pop('filaretRefs',None)
            if (i,n) not in aligned:continue
            groups={}
            for v,t in ub[i][n]['rows']:
                if not isinstance(v,int) or v>=0:continue
                marks=list(re.finditer(r'\[(\d+)\]',t))
                for idx,m in enumerate(marks):
                    source=int(m[1])
                    if source not in ev[i][n] or source not in uv[i][n]:continue
                    body=t[m.end():marks[idx+1].start() if idx+1<len(marks) else len(t)]
                    refs=targets(body)
                    if refs:
                        group=groups.setdefault(str(source),[])
                        for r in refs:
                            if r not in group:group.append(r)
            if groups:
                c['filaretRefs']=groups
                stats['chapters']+=1;stats['verses']+=len(groups);stats['references']+=sum(map(len,groups.values()))
        write(ROOT/f'en/{i}.json',chapters)
    assert stats['references']>1000 and stats['chapters']>100,stats
    john=eb[60][2]['filaretRefs']['16']
    assert [60,6,40,40] in john,john
    provenance=load(ROOT/'en/provenance.json')
    provenance['annotations']={'native':'USFM source notes','crossReferences':'Patriarch Filaret edition; explicit references in structurally aligned chapters','coverage':dict(stats),'excludedBookIds':sorted(excluded-{27})}
    write(ROOT/'en/provenance.json',provenance)
    print('English annotation transfer:',dict(stats))
if __name__=='__main__':main()
