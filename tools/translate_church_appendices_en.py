"""Build the English church appendices from the exact Ukrainian document structure.
Only prose is translated; digits, citation notation and table structure are preserved.
Translation is machine-assisted, pending liturgical and editorial review.
"""
import collections, copy, json, re, os, unicodedata
from normalize_uk_unicode import repair
from pathlib import Path
ROOT=Path('app/src/main/assets/reader/data')
MODEL='Helsinki-NLP/opus-mt-uk-en'
REV='1b9a2a0'
def read(path):return json.loads(path.read_text(encoding='utf-8'))
def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def main():
    import torch
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
    source=read(ROOT/'church-appendices.json')
    uk={b['id']:b for b in read(ROOT/'catalog.json') if b['section']!='app'}
    en={b['id']:b for b in read(ROOT/'en/catalog.json') if b['section']!='app'}
    aliases={}
    for bid,b in uk.items():
        for name in [b['title'],*b['aliases']]:
            aliases[name.casefold().rstrip('.')]=bid
    aliases.update({'діян':87,'ін':60,'мф':61,'мт':61,'мк':62,'лк':59,'числ':3,'второзак':4,'суддів':7,'єрем':35,'єзек':39,'іоїль':46,'захарія':55,'софонія':53,'малах':56,'варух':38,'1 сал':80,'премудр. соломона':31,'премудр соломона':31,'премудр':31,'ісая':34,'юд':71,'іуд':71,'флп':78,'іс нав':6,'прем. сол':31,'премудр. ісуса сина сирахового':32,'посл. єр':37})
    names={0:'Genesis',1:'Exodus',2:'Leviticus',3:'Numbers',4:'Deuteronomy',6:'Joshua',7:'Judges',8:'Ruth',9:'1 Samuel',10:'2 Samuel',11:'1 Kings',12:'2 Kings',13:'1 Chronicles',14:'2 Chronicles',15:'Ezra',16:'1 Esdras',17:'2 Esdras',18:'Nehemiah',19:'Tobit',20:'Judith',21:'Esther',22:'1 Maccabees',23:'2 Maccabees',24:'3 Maccabees',26:'Job',27:'Psalm',28:'Proverbs',29:'Ecclesiastes',30:'Song of Songs',31:'Wisdom',32:'Sirach',34:'Isaiah',35:'Jeremiah',36:'Lamentations',37:'Letter of Jeremiah',38:'Baruch',39:'Ezekiel',40:'Daniel',45:'Hosea',46:'Joel',47:'Amos',48:'Obadiah',49:'Jonah',50:'Micah',51:'Nahum',52:'Habakkuk',53:'Zephaniah',54:'Haggai',55:'Zechariah',56:'Malachi',59:'Luke',60:'John',61:'Matthew',62:'Mark',65:'James',66:'1 Peter',67:'2 Peter',68:'1 John',69:'2 John',70:'3 John',71:'Jude',73:'Romans',74:'1 Corinthians',75:'2 Corinthians',76:'Galatians',77:'Ephesians',78:'Philippians',79:'Colossians',80:'1 Thessalonians',81:'2 Thessalonians',82:'1 Timothy',83:'2 Timothy',84:'Titus',85:'Philemon',86:'Hebrews',87:'Acts',88:'Revelation'}
    pattern='|'.join(re.escape(k).replace(r'\ ',r'\s+') for k in sorted(aliases,key=len,reverse=True) if k)
    # A named citation is indivisible, including continuations and verse lists.
    named=re.compile(r'(?<![\w])('+pattern+r')\.?\s*(?=(?:гл\.\s*)?\d)',re.I)
    digits=re.compile(r'\d+(?:\s*[-–—:,.]\s*\d+)*')
    cyr=re.compile(r'[А-Яа-яІіЇїЄєҐґ]')
    glossary={'Вступ':'Introduction','Понеділок':'Monday','Вівторок':'Tuesday','Середа':'Wednesday','Четвер':'Thursday','П’ятниця':'Friday','Пятниця':'Friday','Субота':'Saturday','Неділя':'Sunday','Неділя Пасхи':'Pascha Sunday','На літургії':'At the Divine Liturgy','На вечірні':'At Vespers','На утрені':'At Matins','1-а паремія':'First reading','2-а паремія':'Second reading','3-я паремія':'Third reading','Паремії':'Old Testament readings','Книги Царств':'Books of Kingdoms','Матфей':'Matthew','Марк':'Mark','Лука':'Luke','Іоан':'John','ВЕРЕСЕНЬ':'SEPTEMBER','ЖОВТЕНЬ':'OCTOBER','ЛИСТОПАД':'NOVEMBER','ГРУДЕНЬ':'DECEMBER','СІЧЕНЬ':'JANUARY','ЛЮТИЙ':'FEBRUARY','БЕРЕЗЕНЬ':'MARCH','КВІТЕНЬ':'APRIL','ТРАВЕНЬ':'MAY','ЧЕРВЕНЬ':'JUNE','ЛИПЕНЬ':'JULY','СЕРПЕНЬ':'AUGUST','ПОКАЖЧИК ЄВАНГЕЛЬСЬКИХ І АПОСТОЛЬСЬКИХ ЧИТАНЬ ЦЕРКОВНИХ':'INDEX OF CHURCH GOSPEL AND EPISTLE READINGS','ПОКАЖЧИК СТАРОЗАВІТНИХ ЧИТАНЬ ЦЕРКОВНИХ (ПАРЕМІЙ)':'INDEX OF CHURCH OLD TESTAMENT READINGS (PAROEMIAE)'}
    glossary.update({"Неділя 2, про Фому. Антипасха":"Second Sunday of Pascha: Thomas Sunday (Antipascha)","Неділя 3, про мироносиць":"Third Sunday of Pascha: the Myrrh-bearing Women","Неділя 4, про розслабленого":"Fourth Sunday of Pascha: the Paralytic","Неділя 5, про самарянку":"Fifth Sunday of Pascha: the Samaritan Woman","Неділя 6, про сліпого":"Sixth Sunday of Pascha: the Man Born Blind","Неділя 7, святих отців І Вселенського Собору":"Seventh Sunday of Pascha: Fathers of the First Ecumenical Council","Неділя 8, День Святої Тройці":"Eighth Sunday of Pascha: Pentecost (Holy Trinity)","Неділя 1, Всіх Святих":"First Sunday after Pentecost: All Saints","Неділя 2, Всіх українських святих":"Second Sunday after Pentecost: All Ukrainian Saints","СТАРОЗАВІТНІ ЧИТАННЯ СИРНОЇ СЕДМИЦІ І СВЯТОГО ВЕЛИКОГО ПОСТУ":"OLD TESTAMENT READINGS FOR CHEESEFARE WEEK AND GREAT LENT","СТАРОЗАВІТНІ ЧИТАННЯ СВЯТОЇ П’ЯТДЕСЯТНИЦІ":"OLD TESTAMENT READINGS FOR HOLY PENTECOST","ПАРЕМІЇ ЗАГАЛЬНІ НА СВЯТА І СВЯТИМ":"COMMON OLD TESTAMENT READINGS FOR FEASTS AND SAINTS","ПАРЕМІЇ НА РІЗНІ ВИПАДКИ":"OLD TESTAMENT READINGS FOR VARIOUS OCCASIONS","АПОСТОЛИ ТА ЄВАНГЕЛІЯ СУБОТ І НЕДІЛЬНИХ ДНІВ СВЯТОГО ВЕЛИКОГО ПОСТУ":"EPISTLE AND GOSPEL READINGS FOR SATURDAYS AND SUNDAYS OF GREAT LENT","ЄВАНГЕЛІЯ УТРЕНІ НЕДІЛЬНІ":"SUNDAY MATINS GOSPEL READINGS","АПОСТОЛИ ТА ЄВАНГЕЛІЯ СВЯТ НЕПЕРЕХІДНИХ":"EPISTLE AND GOSPEL READINGS FOR FIXED FEASTS","АПОСТОЛИ І ЄВАНГЕЛІЯ ЗАГАЛЬНІ СВЯТИМ":"COMMON EPISTLE AND GOSPEL READINGS FOR SAINTS","АПОСТОЛИ ТА ЄВАНГЕЛІЯ ЗА УПОКІЙ":"EPISTLE AND GOSPEL READINGS FOR THE DEPARTED","АПОСТОЛИ ТА ЄВАНГЕЛІЯ НА РІЗНІ ВИПАДКИ":"EPISTLE AND GOSPEL READINGS FOR VARIOUS OCCASIONS","У Світле Христове Воскресіння на літургії":"On the Radiant Resurrection of Christ, at the Divine Liturgy","Неділя на утрені":"Sunday at Matins","Четвер (Вознесіння Господнє) на утрені":"Thursday (Ascension of the Lord), at Matins","Рік у церковному обчисленні часу, стосовно читання Євангелій і Апостолів, починається днем Світлого Христового Воскресіння і розділяється на три круги. Перший круг містить у собі вісім седмиць, або тижнів, починаючи від Пасхи до П’ятдесятниці або тижня Троїчного (включно); другий круг містить у собі тридцять шість седмиць, починається першою неділею після П’ятдесятниці і триває до Великого посту; третій круг містить у собі седмиці Великого посту.":"In the Church's reckoning of time, the annual cycle of Gospel and Epistle readings begins on the Radiant Resurrection of Christ and is divided into three periods. The first consists of eight weeks, from Pascha through Pentecost or Trinity Week inclusive. The second consists of thirty-six weeks, beginning on the first Sunday after Pentecost and continuing until Great Lent. The third consists of the weeks of Great Lent.","Календарні дати вказані за старим стилем, як і в богослужбових книгах. Цифри жирним шрифтом означають глави біблійних книг; цифри світлим шрифтом – стихи. “Паремії святителю”, “паремії Богородиці”, “паремії преподобному” тощо вказані нижче, у розділі “Паремії загальні на свята і святим”.":"Calendar dates follow the Old Style, as in the liturgical books. Bold numbers indicate chapters of biblical books, and regular-weight numbers indicate verses. The readings for a holy hierarch, the Theotokos, a venerable saint and other occasions are listed below under Common Old Testament Readings for Feasts and Saints.","На благословення дзвона":"For the blessing of a bell","На погребіння немовлят":"For the burial of infants","Подорожування в світ":"For travel","П’ятдесятниця":"Pentecost","Великий піст":"Great Lent","Сирна седмиця":"Cheesefare Week","Богородиці":"of the Theotokos","На освячення храму":"For the consecration of a church","На водосвяття":"For the blessing of water","Євангеліє":"Gospel","Апостол":"Epistle","Пролог":"Prologue","Вознесіння Господа":"Ascension of the Lord","Нумерація деяких псалмів":"Numbering of selected Psalms"})
    def clean_source(text):
        text=unicodedata.normalize('NFC',repair(text))
        return text.replace('\u00ad','').replace('\u200b','').replace('\ufeff','').replace('\u00a0',' ')
    glossary={clean_source(k):v for k,v in glossary.items()}
    def split(text):
        # Protect names in citations before splitting numbers. Keep all numbers,
        # punctuation and spaces verbatim; never let the model rewrite addresses.
        out=[];at=0
        for m in named.finditer(text):
            if m.start()<at:continue
            out.extend(prose(text[at:m.start()]))
            bid=aliases[' '.join(m[1].casefold().split())]
            tail=text[m.end():]
            q=re.match(r'(?:гл\.\s*)?\d+(?:\s*[-–—:;,\.]\s*\d+)*',tail)
            if q:
                label=names.get(bid,en.get(bid,{}).get('title',m[1]))
                out.append((False,label+' '+q[0].replace('гл.','ch.')))
                at=m.end()+len(q[0])
            else:
                out.append((False,m[0]));at=m.end()
        out.extend(prose(text[at:]))
        return out
    def prose(text):
        out=[];at=0
        for m in digits.finditer(text):
            out.extend(chunk(text[at:m.start()]));out.append((False,m[0]));at=m.end()
        out.extend(chunk(text[at:]))
        return out
    def chunk(text):
        # Preserve boundary punctuation and whitespace and split only long prose.
        if not cyr.search(text):return [(False,text)]
        m=re.fullmatch(r'([^А-Яа-яІіЇїЄєҐґ]*)(.*?)([^А-Яа-яІіЇїЄєҐґ]*)',text,re.S)
        if not m:return [(False,text)]
        left,body,right=m.groups()
        if not body:return [(False,text)]
        if body in glossary:return [(False,left+glossary[body]+right)]
        # Keep paragraphs within model context with no truncation.
        parts=re.split(r'(?<=[.!?])\s+',body) if len(body)>500 else [body]
        result=[(False,left)]
        for n,p in enumerate(parts):
            if n:result.append((False,' '))
            if len(p)>500:
                words=p.split();buf=''
                for w in words:
                    if len(buf)+len(w)>430 and buf:result.extend([(True,buf),(False,' ')]);buf=''
                    buf=(buf+' '+w).strip()
                if buf:result.append((True,buf))
            else:result.append((True,p))
        return result+[(False,right)]
    def translate_plan(text):
        text=clean_source(text)
        if text.strip() in glossary:
            return [(False,text.replace(text.strip(),glossary[text.strip()],1))]
        m=re.fullmatch(r'\s*Неділя\s+(\d+)\s*',text)
        if m:return [(False,'Sunday '+m[1])]
        m=re.match(r'^(\s*)([123])\s*[-–]\s*(?:а|я)\s+паремія\s*:',text,re.I)
        if m:return [(False,m[1]+{'1':'First','2':'Second','3':'Third'}[m[2]]+' reading:')]+split(text[m.end():])
        return split(text)
    result=copy.deepcopy(source); plans=[]
    def register(obj,key):
        plans.append((obj,key,translate_plan(obj[key])))
    for doc in result['documents']:
        # The lectionaries are already fully edited from the pinned source.
        if doc['id'] in ('apostol','paremii'):continue
        for sec in doc['sections']:
            register(sec,'title')
            for b in sec['blocks']:
                if b['kind']=='table':
                    for row in b['rows']:
                        for cell in row:
                            for run in cell['runs']:register(run,0)
                else:
                    for run in b['runs']:register(run,0)
    needed=sorted({p for _,_,plan in plans for flag,p in plan if flag and p not in glossary},key=len)
    print('Unique translation segments:',len(needed),flush=True)
    translations=dict(glossary)
    torch.set_num_threads(min(4,os.cpu_count() or 1))
    tok=AutoTokenizer.from_pretrained(MODEL,revision=REV)
    model=AutoModelForSeq2SeqLM.from_pretrained(MODEL,revision=REV).eval()
    with torch.inference_mode():
        for start in range(0,len(needed),24):
            batch=needed[start:start+24]
            inputs=tok(batch,return_tensors='pt',padding=True,truncation=False)
            assert inputs['input_ids'].shape[1]<=512,'oversized translation segment'
            outputs=model.generate(**inputs,max_new_tokens=384,num_beams=2)
            for original,translated in zip(batch,tok.batch_decode(outputs,skip_special_tokens=True)):
                assert translated.strip(),('empty translation',original)
                translated=unicodedata.normalize('NFC',translated).strip()
                # The fragment boundaries carry their own punctuation. Do not duplicate it.
                if original[-1:].isalnum():translated=translated.rstrip('.;:!?')
                translations[original]=translated
            if start%240==0:print('Translated',start+len(batch),'/',len(needed),flush=True)
    def polish(text):
        text=unicodedata.normalize('NFC',text)
        text=re.sub(r'[\u00ad\u200b\u200c\u200d\ufeff]','',text)
        text=re.sub(r'[ \t]{2,}',' ',text)
        text=re.sub(r' +([,;:.!?])',r'\1',text)
        text=re.sub(r'([,;:])\1+',r'\1',text)
        text=re.sub(r'\.(?=\.)','',text) if '...' not in text else text
        return text
    residual=[]
    for obj,key,plan in plans:
        value=polish(''.join(translations[p] if flag else p for flag,p in plan))
        if cyr.search(value):residual.append(value)
        assert '\ufffd' not in value,'replacement character in translation'
        obj[key]=value
    # The original source text remains untouched and every section/block/cell survives.
    stats={}
    for orig,d in zip(source['documents'],result['documents']):
        assert orig['id']==d['id'] and len(orig['sections'])==len(d['sections'])
        count=0
        for s,t in zip(orig['sections'],d['sections']):
            assert len(s['blocks'])==len(t['blocks'])
            for b,c in zip(s['blocks'],t['blocks']):
                assert b['kind']==c['kind']
                if b['kind']=='table':
                    assert len(b['rows'])==len(c['rows'])
                    for r,z in zip(b['rows'],c['rows']):
                        assert len(r)==len(z)
                        for x,y in zip(r,z):assert (x['rowspan'],x['colspan'],x['header'])==(y['rowspan'],y['colspan'],y['header'])
                count+=1
        stats[d['id']]={'sections':len(d['sections']),'blocks':count}
    # Only structurally aligned chapters can receive cross-edition links. The
    # books with known rearrangements remain readable but unlinked until mapped.
    u_targets=read(ROOT/'reference-targets.json')['books'];e_targets=read(ROOT/'en/reference-targets.json')['books']
    aligned={}
    excluded={15,16,17,18,21,32,35,40}
    for bid in uk.keys()&en.keys():
        if bid in excluded or uk[bid]['count']!=en[bid]['count']:continue
        u=u_targets.get(str(bid),{});e=e_targets.get(str(bid),{})
        aligned[str(bid)]=[int(c) for c in e if c in u and e[c] and (uk[bid]['section']=='new' or u[c]==e[c])]
    from english_appendix_editorial import apply_editorial
    apply_editorial(source,result)
    residual=[]
    for doc in result['documents']:
        for sec in doc['sections']:
            for block in sec['blocks']:
                groups=[c['runs'] for row in block['rows'] for c in row] if block['kind']=='table' else [block['runs']]
                for runs in groups:
                    t=''.join(r[0] for r in runs)
                    if cyr.search(t):residual.append(t)
    result['alignedChapters']=aligned
    result['translation']={'source':'Ukrainian church appendices','method':'source-aligned editorial English texts with machine-assisted legacy formatting','model':MODEL,'revision':REV}
    write(ROOT/'en/church-appendices.json',result)
    write(Path('english-appendices-audit.json'),{'documents':stats,'translatedSegments':len(needed),'editorialReview':'source-aligned lectionaries; other documents editorially corrected','residualCyrillicSegments':residual})
    print(stats,flush=True)
    print('Residual Cyrillic segments:',len(residual),flush=True)
    for t in residual[:20]:print('Review:',t[:180],flush=True)
if __name__=='__main__':main()
