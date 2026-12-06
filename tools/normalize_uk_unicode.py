"""Conservative Unicode repair, only Latin OCR lookalikes inside Cyrillic words.
Keep original verses, punctuation, historical grammar, IDs and numbering.
"""
import argparse, collections, hashlib, json, re
from pathlib import Path
TOKEN=re.compile(r'[А-Яа-яІіЇїЄєҐґЁёЪъЫыЭэA-Za-z]+')
CYR=re.compile(r'[А-Яа-яІіЇїЄєҐґЁёЪъЫыЭэ]')
LAT=re.compile(r'[A-Za-z]')
MAP=str.maketrans({'i':'і','I':'І','H':'Н','c':'с','C':'С','p':'р','K':'К','X':'Х'})
# Individually reviewed OCR tokens from the packaged Bible audit.
OCR_WORDS={"с?м’я":"сім’я","в?йни":"війни","в?дання":"відання","спов?дають":"сповідають","н?кому":"нікому","поЛк.":"полки","сторо?жі":"сторожі","ко?рів":"корів","кровя?х":"кровях","во?ди":"води","зв’я?зки":"зв’язки","гла?ви":"глави","обра?зи":"образи","сі?м’я":"сім’я","сторо?жу":"сторожу","ми?лувати":"милувати","по?зову":"позову","зв’я?зками":"зв’язками","ба?тів":"батів","сло?ва":"слова","горо?ді":"городі","зе?млі":"землі","ми?лує":"милує","обра?зі":"образі","по?зові":"позові","дере?ва":"дерева","посвя?тить":"посвятить","попа?дали":"попадали","при?точники":"приточники","пе?рвісток":"первісток","во?ронам":"воронам","во?рони":"ворони","заклика?ли":"закликали","во?роже":"вороже","мо?році":"мороці","сторо?жами":"сторожами","су?дді":"судді","схо?див":"сходив","тве?рди":"тверди","жи?ли":"жили","пла?чу":"плачу","ви?знаєш":"визнаєш","Гла?ви":"Глави","ми?дяни":"мидяни","сторо?жа":"сторожа","приклика?ти":"прикликати","жни?ва":"жнива","поми?лувати":"помилувати","пізна?є":"пізнає","ви?знаю":"визнаю","го?ла":"гола","горо?дах":"городах","кру?жки":"кружки","заклика?в":"закликав","впізнаю?ть":"впізнають","воро?ни":"ворони","го?рі":"горі","ду?ше":"душе","ду?хи":"духи","ви?знають":"визнають","тве?рді":"тверді","Му?ки":"Муки","мара?н":"маран","Сі?м’я":"Сім’я"}
def repair(s):
    def word(m):
        w=m[0]
        if CYR.search(w) and LAT.search(w) and set(LAT.findall(w))<=set('iIHcCpKX'):
            return w.translate(MAP)
        return w
    return TOKEN.sub(word,s)
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=Path('app/src/main/assets/reader/data'));p.add_argument('--report',type=Path,default=Path('uk-unicode-repair.json'));a=p.parse_args()
    cat=json.loads((a.data/'catalog.json').read_text(encoding='utf-8'))
    report=[];remaining=collections.Counter();changes=0
    for b in cat:
        file=a.data/(str(b['id'])+'.json');raw=file.read_bytes();data=json.loads(raw)
        for ch in data:
            for row in ch['rows']:
                old=row[1];new=repair(old)
                if b['section']!='app':
                    for bad,good in OCR_WORDS.items():
                        new=re.sub(r'(?<![А-Яа-яІіЇїЄєҐґ])'+re.escape(bad)+r'(?![А-Яа-яІіЇїЄєҐґ])',good,new)
                    new=re.sub(r'(?<=[а-яіїєґ])(?=[А-ЯІЇЄҐ])',' ',new)
                    new=re.sub(r'(?<=[.;])(?=[А-Яа-яІіЇїЄєҐґ])',' ',new)
                    new=re.sub(r'(?<=\s)i(?=\s)','і',new)
                if old!=new:
                    changes+=sum(x!=y for x,y in zip(old,new))+abs(len(old)-len(new))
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
