"""Read-only audit of both packaged Bible corpora. Findings are candidates, not automatic edits."""
import argparse, collections, json, re, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'app/src/main/assets/reader/data'
TOKEN=re.compile(r'[^\W\d_]+',re.UNICODE)
CYR=re.compile(r'[А-Яа-яІіЇїЄєҐґЁёЪъЫыЭэ]')
LAT=re.compile(r'[A-Za-z]')
PATTERNS={
 'joined_case_uk':re.compile(r'[а-яіїєґ][А-ЯІЇЄҐ]'),
 'joined_case_en':re.compile(r'[a-z][A-Z]'),
 'punctuation_no_space_uk':re.compile(r'[.!?;][А-ЯІЇЄҐа-яіїєґ]'),
 'punctuation_no_space_en':re.compile(r'[.!?;][A-Za-z]'),
 'double_space':re.compile(r' {2,}'),
 'invisible_or_replacement':re.compile(r'[\u200b\u200c\u200d\ufeff\ufffd\u00ad]'),
}
def inspect(root,lang):
    catalog=json.loads((root/'catalog.json').read_text(encoding='utf-8'))
    result={'language':lang,'books':0,'chapters':0,'verse_rows':0,'other_rows':0,'counts':{},'findings':[]}
    counts=collections.Counter()
    def add(kind,b,c,n,t,fragment):
        counts[kind]+=1
        result['findings'].append({'kind':kind,'book':b,'chapter':c,'verse':n,'fragment':fragment,'text':t})
    for b in catalog:
        if b['section']=='app':continue
        result['books']+=1
        for field in ('title','original'):
            t=b.get(field,'')
            if lang=='uk':
                for m in TOKEN.finditer(t):
                    if CYR.search(m[0]) and LAT.search(m[0]):add('mixed_script',b['id'],0,field,t,m[0])
        chapters=json.loads((root/(str(b['id'])+'.json')).read_text(encoding='utf-8'))
        assert len(chapters)==b['count'],b['id']
        for i,ch in enumerate(chapters,1):
            assert ch['n']==i,(b['id'],i)
            result['chapters']+=1
            verse_labels=[]
            for n,t in ch['rows']:
                assert isinstance(t,str) and t.strip(),(b['id'],i,n)
                verse=not isinstance(n,int) or n>0
                if verse:
                    result['verse_rows']+=1
                    verse_labels.append(n)
                else:result['other_rows']+=1
                for kind,pat in PATTERNS.items():
                    if kind.endswith('_uk') and lang!='uk' or kind.endswith('_en') and lang!='en':continue
                    for m in pat.finditer(t):add(kind,b['id'],i,n,t,m[0])
                if lang=='uk':
                    for m in TOKEN.finditer(t):
                        if CYR.search(m[0]) and LAT.search(m[0]):add('mixed_script',b['id'],i,n,t,m[0])
                if unicodedata.normalize('NFC',t)!=t:add('non_nfc',b['id'],i,n,t,'')
                if lang=='en' and '\\' in t:add('markup_residue',b['id'],i,n,t,'\\')
            assert verse_labels and len(verse_labels)==len(set(verse_labels)),(b['id'],i,verse_labels)
            if lang=='uk':assert verse_labels==list(range(1,max(verse_labels)+1)),(b['id'],i,verse_labels)
    result['counts']=dict(counts)
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,default=Path('bible-text-audit.json'));a=p.parse_args()
    results=[inspect(ROOT,'uk'),inspect(ROOT/'en','en')]
    uk=json.loads((ROOT/'14.json').read_text(encoding='utf-8'))[35]['rows']
    assert not any('МОЛИТВА МАНАССІЇ' in t for n,t in uk if n>0)
    assert any(n==0 and t.startswith('МОЛИТВА МАНАССІЇ') for n,t in uk)
    en=json.loads((ROOT/'en/102.json').read_text(encoding='utf-8'))
    assert all('LordAlmighty' not in t for ch in en for n,t in ch['rows'])
    a.report.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
    for r in results:print({k:v for k,v in r.items() if k!='findings'})
if __name__=='__main__':main()
