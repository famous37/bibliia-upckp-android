"""Conservative Unicode repair, only Latin OCR lookalikes inside Cyrillic words.
Keep original verses, punctuation, historical grammar, IDs and numbering.
"""
import argparse, collections, hashlib, json, re
from pathlib import Path
TOKEN=re.compile(r'[А-Яа-яІіЇїЄєҐґЁёЪъЫыЭэA-Za-z]+')
CYR=re.compile(r'[А-Яа-яІіЇїЄєҐґЁёЪъЫыЭэ]')
LAT=re.compile(r'[A-Za-z]')
MAP=str.maketrans({'i':'і','I':'І','H':'Н'})
def repair(s):
    def word(m):
        w=m[0]
        if CYR.search(w) and LAT.search(w) and set(LAT.findall(w))<=set('iIH'):
            return w.translate(MAP)
        return w
    return TOKEN.sub(word,s)
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('app/src/main/assets/reader/data'));p.add_argument('--report',type=Path,default=Path('uk-unicode-repair.json'));a=p.parse_args()
    cat=json.loads((a.data/'catalog.json').read_text(encoding='utf-8'))
    report=[];remaining=collections.Counter();changes=0
    for b in cat:
        if b['section']=='app':continue
        file=a.data/(str(b['id'])+'.json');raw=file.read_bytes();data=json.loads(raw)
        for ch in data:
            for row in ch['rows']:
                old=row[1];new=repair(old)
                if old!=new:
                    changes+=sum(x!=y for x,y in zip(old,new))
                    report.append({'book':b['id'],'chapter':ch['n'],'verse':row[0],'before':old,'after':new})
                    row[1]=new
                for m in TOKEN.finditer(new):
                    if CYR.search(m[0]) and LAT.search(m[0]):remaining.update(LAT.findall(m[0]))
        if any(x['book']==b['id'] for x in report):
            file.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
    a.report.write_text(json.dumps({'changed_characters':changes,'changed_rows':len(report),'remaining_latin_characters_in_mixed_words':dict(remaining),'changes':report},ensure_ascii=False,indent=2),encoding='utf-8')
    print('UK Unicode repair:',changes,'characters in',len(report),'rows; remaining mixed letters:',dict(remaining))
if __name__=='__main__':
    assert repair('Iсуса благовiстя ПОСЛАHHЯ II ABC')=='Ісуса благовістя ПОСЛАННЯ II ABC'
    assert repair('Бог, Ісус, милости, многомилостивий')=='Бог, Ісус, милости, многомилостивий'
    main()
