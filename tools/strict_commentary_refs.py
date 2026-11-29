"""Conservative scripture index for Chrysostom.
Only an explicit editorial lemma/title is a verse anchor. Never infer a
verse from chapter coverage, incidental quotations, or adjacent homilies.
References absent from the source stay unindexed, but the work stays readable.
"""
import argparse
import hashlib
import json
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"app/src/main/assets/reader/data"
ALIASES={
0:r"Бут(?:тя)?|Быт(?:ие)?",27:r"Пс(?:алом|алма)?",
34:r"Іс(?:ая|аї)?|Ис(?:айя|аия)?",40:r"Дан(?:иїл|иил)?",
61:r"Мф|Мт|Матф(?:ея)?|Матв(?:ія)?",62:r"Мк|Мар(?:ка)?",
59:r"Лк|Лук(?:и)?",60:r"Ін|Ин|Іоан(?:на)?|Иоан(?:на)?|Йо(?:ана)?",
87:r"Діян(?:ня)?|Деян(?:ия)?",73:r"Рим(?:л|лян)?",
74:r"1\s*Кор",75:r"2\s*Кор",76:r"Гал",77:r"Еф|Єф",
78:r"Фил|Флп|Филіп|Филип",79:r"Кол",80:r"1\s*(?:Фес|Сол)",
81:r"2\s*(?:Фес|Сол)",82:r"1\s*Тим",83:r"2\s*Тим",84:r"Тит",
85:r"Флм|Филим",86:r"Євр(?:еїв)?|Евр(?:еям)?",
}
PATTERNS={b:re.compile(r"(?<![\w])(?:"+alias+r")\.?\s*(\d{1,3})\s*[:,.]\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3})(?:\s*[:,.]\s*(\d{1,3}))?)?(?!\d)",re.I) for b,alias in ALIASES.items()}
ORDINALS={"перша":1,"друга":2,"третя":3,"четверта":4,"пята":5,"шоста":6,"сьома":7,"восьма":8,"девята":9,"десята":10,"одинадцята":11,"дванадцята":12,"тринадцята":13,"чотирнадцята":14,"пятнадцята":15,"шістнадцята":16,"сімнадцята":17,"вісімнадцята":18,"девятнадцята":19,"двадцята":20,"тридцята":30,"сорокова":40}
CYCLE_NAMES={0:"Бесіди на книгу Буття",27:"Тлумачення псалмів",34:"Тлумачення на книгу пророка Ісаї",40:"Тлумачення на книгу пророка Даниїла",61:"Бесіди на Євангеліє від Матфея",60:"Бесіди на Євангеліє від Іоана",87:"Бесіди на Діяння апостолів",73:"Бесіди на Послання до римлян",74:"Бесіди на Перше послання до коринф’ян",75:"Бесіди на Друге послання до коринф’ян",76:"Тлумачення на Послання до галатів",77:"Бесіди на Послання до ефесян",78:"Бесіди на Послання до филип’ян",79:"Тлумачення на Послання до колосян",80:"Тлумачення на Перше послання до солунян",81:"Тлумачення на Друге послання до солунян",82:"Тлумачення на Перше послання до Тимофія",83:"Тлумачення на Друге послання до Тимофія",84:"Тлумачення на Послання до Тита",85:"Тлумачення на Послання до Филимона",86:"Бесіди на Послання до євреїв"}
def number(title):
    match=re.search(r"(?:^|[.]\s*)(?:Бесіда|Беседа|Слово|Глава)\s+(\d+)\b",title,re.I)
    if match:return int(match[1])
    m=re.match(r"Бесіда\s+([а-яіїєґ’' ]+)",title.lower())
    if not m:return None
    t=m[1].replace("’","").replace("'","").strip()
    if t in ORDINALS:return ORDINALS[t]
    for prefix,n in (("двадцять ",20),("тридцять ",30),("сорок ",40)):
        if t.startswith(prefix) and t[len(prefix):] in ORDINALS:return n+ORDINALS[t[len(prefix):]]
    return None
def identify(e):
    title=e.get("title","")
    volume=e.get("volume","")
    leaf=urlsplit(e.get("url","")).path.rstrip("/").rsplit("/",1)[-1]
    num=e.get("number") or number(title)
    series=None
    cycle=None
    if e.get("translation")=="machine":
        # Only a known importer cycle with a matching record ID is accepted.
        from translate_chrysostom_cycles import CYCLES
        m=re.fullmatch(r"historical-([a-z0-9]+)-(\d+)",e["id"])
        if m and m[1] in CYCLES:
            spec=CYCLES[m[1]]
            if int(m[2])==num and e.get("seriesBook")==spec[0] and 1<=num<=spec[3]:
                series=spec[0]
                cycle=CYCLE_NAMES[series]
    elif e.get("source")=="Наша Парафія":
        if volume=="Том IV, книга 1" and re.match(r"^Бесіда",title,re.I) and num and 1<=num<=41:
            series=0
        elif volume=="Том IV, книга 2":
            if re.match(r"^Бесіда",title,re.I) and num and 42<=num<=67:series=0
            elif re.fullmatch(r"slovo-[1-8]",leaf):
                series=0;cycle="Вісім слів на книгу Буття"
            elif re.fullmatch(r"slovo-[1-5]-2",leaf):cycle="П’ять слів про Анну"
            elif re.fullmatch(r"besida-[1-3]",leaf):cycle="Бесіди про Давида і Саула"
        elif volume.startswith("Том V") and (re.match(r"Бесіда на псалом\s+\d+",title,re.I) or leaf.startswith("besida-na-psalom-")):
            series=27
            pm=re.search(r"псалом\s+(\d+)",title,re.I)
            if pm:num=int(pm[1])
        elif volume=="Том XII, книга 1":
            if re.fullmatch(r"besida-(?:[1-9]|[12][0-9]|3[0-4])",leaf) and num==int(leaf.split("-")[-1]):series=86
            else:cycle="Додатки до видання"
    elif e.get("source")=="Благовіст":
        if re.search(r"besidy-na-yevanheliie-vid-matfeia/",e.get("url","")):series=61
        elif re.search(r"besidy-na-yevanheliie-vid-ioanna",e.get("url","")):series=60
    e["seriesVerified"]=series is not None
    if series is not None:e["seriesBook"]=series
    else:e.pop("seriesBook",None)
    if num:e["number"]=num
    e["cycleTitle"]=cycle or CYCLE_NAMES.get(series,"Інші твори")
    return series
def explicit_lemma(text,expected=None):
    if not isinstance(text,str):return None
    t=text.strip()
    if not t or len(t)>2400 or re.match(r"^(?:Зміст|Содержание|Передмова|Предисловие|\d+\.\s)",t,re.I):return None
    all_refs=[(b,m) for b,p in PATTERNS.items() for m in p.finditer(t)]
    # More than one reference in a heading is ambiguous: no verse button.
    if len(all_refs)!=1:return None
    b,m=all_refs[0]
    if expected is not None and b!=expected:return None
    # The verse citation is an editorial prefix or a terminal parenthesis.
    # A bare reference buried in ordinary prose is never accepted.
    leading=not t[:m.start()].strip(" \t([«“\"")
    terminal=bool(re.fullmatch(r"\s*[)\]]\s*[.!?;]?\s*",t[m.end():])) and t[:m.start()].rstrip().endswith(("(","["))
    if not (leading or terminal):return None
    c,v=int(m[1]),int(m[2])
    if m[4]:ec,ev=int(m[3]),int(m[4])
    else:ec,ev=c,int(m[3] or v)
    return b,c,v,ec,ev,m.group(0)
def expanded_ranges(anchor,chapters):
    if not anchor:return []
    b,c,v,ec,ev,proof=anchor
    if not 1<=c<=ec<=len(chapters.get(b,[])) or ec-c>3:return []
    if c==ec and ev<v:return []
    result=[]
    for ch in range(c,ec+1):
        valid=chapters[b][ch-1]
        if not valid:return []
        lo=v if ch==c else min(valid)
        hi=ev if ch==ec else max(valid)
        if not 1<=lo<=hi or not set(range(lo,hi+1))<=valid:return []
        result.append({"book":b,"chapter":ch,"first":lo,"last":hi,"evidence":"editorial-lemma","anchor":proof})
    return result
def first_lemma(title,paragraphs,series):
    # Allow only the first substantial item after the work's heading.
    # Never scan the subsequent homily body for mentions.
    candidates=[]
    title_is_explicit=bool(re.search(r"(?:на слова|на вислів|на выражение|на слова|на псалом)\b",title,re.I))
    if title_is_explicit:candidates.append(title)
    for p in paragraphs[:4]:
        t=p.strip()
        if t.rstrip(".").casefold()==title.strip().rstrip(".").casefold() or re.fullmatch(r"(?:Бесіда|Беседа|Глава|Слово)\s+[\dIVXivx]+[.]?",t,re.I):continue
        if re.match(r"^(?:Зміст|Содержание|Передмова|Предисловие|\d+\.\s)",t,re.I):break
        if series is not None:candidates.append(t)
        break
    for text in candidates:
        a=explicit_lemma(text,series)
        if a:return a
    return None
TOC_URL="https://azbyka.org/otechnik/Ioann_Zlatoust/sobranie-sochinenij/"
RU_ORDINALS={"первая":1,"вторая":2,"третья":3,"четвертая":4,"пятая":5,"шестая":6,"седьмая":7,"восьмая":8,"девятая":9,"десятая":10,"одиннадцатая":11,"двенадцатая":12,"тринадцатая":13,"четырнадцатая":14,"пятнадцатая":15,"шестнадцатая":16,"семнадцатая":17,"восемнадцатая":18,"девятнадцатая":19,"двадцатая":20,"тридцатая":30,"сороковая":40}
def roman_int(word):
    if not re.fullmatch(r"[IVXLCDM]+",word,re.I):return None
    val={"I":1,"V":5,"X":10,"L":50,"C":100,"D":500,"M":1000}
    total=0;last=0
    for ch in reversed(word.upper()):
        n=val[ch];total+=-n if n<last else n;last=max(last,n)
    return total if 1<=total<=150 else None
def toc_number(word):
    word=" ".join(word.strip().lower().split())
    if word.isdigit():return int(word)
    if word in RU_ORDINALS:return RU_ORDINALS[word]
    for prefix,n in (("двадцать ",20),("тридцать ",30),("сорок ",40)):
        if word.startswith(prefix) and word[len(prefix):] in RU_ORDINALS:return n+RU_ORDINALS[word[len(prefix):]]
    return roman_int(word)
def parse_toc_line(line):
    t=" ".join(line.split())
    m=re.match(r"^(?:(\d+)\.\s*)?БЕСЕДА\s+(.+?)\s*\.?\s*\(?\s*(?:на|к)\s+(.+)$",t,re.I)
    if not m:return None
    n=toc_number(m[2])
    if not n or m[1] and int(m[1])!=n:return None
    rest=m[3]
    # Only the citation immediately after 'на/к', never a later reference in a synopsis.
    for book,pattern in PATTERNS.items():
        hit=pattern.match(rest)
        if not hit:continue
        raw=hit.group(0)
        if hit.end()<len(rest) and rest[hit.end()] in ":–—-":return None
        a=explicit_lemma(raw,book)
        if a:return (book,n),a
    return None
def read_toc():
    from urllib.request import Request,urlopen
    from bs4 import BeautifulSoup
    with urlopen(Request(TOC_URL,headers={"User-Agent":"Bibliia-UPCKP/3.0 (editorial reference index)"}),timeout=35) as response:
        if urlsplit(response.geturl()).hostname not in ("azbyka.org","www.azbyka.org"):raise ValueError("Unexpected index redirect")
        raw=response.read(8*1024*1024+1)
    if len(raw)>8*1024*1024:raise ValueError("Index too large")
    soup=BeautifulSoup(raw,"html.parser")
    result={};conflicts=set()
    for tag in soup.find_all(["p","li","h2","h3","h4"]):
        if tag.find(["p","li","h2","h3","h4"]):continue
        item=parse_toc_line(tag.get_text(" ",strip=True))
        if not item:continue
        key,anchor=item
        if key in result and result[key][:5]!=anchor[:5]:conflicts.add(key)
        else:result[key]=anchor
    return {k:v for k,v in result.items() if k not in conflicts}
def corroborated_anchor(toc,legacy,series,num):
    # Earlier importer retained direct explicit source citations, but also
    # produced loose associations. Only exact agreement with the independent
    # scholarly contents permits reuse; no interval is ever extrapolated.
    if not toc or not legacy.get("direct") or legacy.get("book")!=series or not isinstance(num,int):return None
    a=toc.get((series,num));v=legacy.get("verses")
    if not a or not isinstance(v,list) or len(v)!=2:return None
    if a[:5]!=(series,legacy.get("from"),v[0],legacy.get("to"),v[1]):return None
    return a
def reindex(e,chapters,fetch_original=None,toc=None):
    legacy={k:e.get(k) for k in ("book","from","to","verses","direct")}
    series=identify(e)
    title=e.get("title","")
    pars=e.get("paragraphs",[])
    e["referenceSchema"]=1
    e["verseRanges"]=[]
    e.pop("chapterReference",None)
    e.pop("referenceSource",None)
    # Remove legacy guesses: chapter mentions, broad series ranges and old direct flags.
    for key in ("book","from","to","verses","chapters","direct"):e.pop(key,None)
    if e.get("translation")=="machine":
        # Trust only the original Russian heading/lemma, not a machine-translated citation.
        original=e.get("originalAnchor")
        if not original and fetch_original:
            original=fetch_original(e)
        if not original:
            a=corroborated_anchor(toc,legacy,series,e.get("number"))
            if a:
                e["verseRanges"]=expanded_ranges(a,chapters)
                if e["verseRanges"]:e["referenceSource"]=TOC_URL
            return
        title=original["heading"]
        pars=original["opening"]
    a=first_lemma(title,pars,series)
    if not a and series is not None:a=explicit_lemma(title,series)
    ranges=expanded_ranges(a,chapters)
    if ranges:
        e["verseRanges"]=ranges
        return
    # A whole-chapter work is navigable from the chapter only, never every verse.
    if series==27:
        m=re.match(r"Бесіда на псалом\s+(\d+)\b",title,re.I)
        if m and 1<=int(m[1])<=len(chapters[27]):
            e["chapterReference"]={"book":27,"chapter":int(m[1]),"evidence":"explicit-heading"}
    elif e.get("translation")=="machine" and series in (34,40,76):
        m=re.match(r"Глава\s+(\d+)\b",title,re.I)
        if m and 1<=int(m[1])<=len(chapters[series]):
            e["chapterReference"]={"book":series,"chapter":int(m[1]),"evidence":"explicit-heading"}
def chapter_tables():
    catalog=json.loads((DATA/"catalog.json").read_text(encoding="utf-8"))
    return {b["id"]:[{r[0] for r in c["rows"] if isinstance(r[0],int) and r[0]>0} for c in json.loads((DATA/f'{b["id"]}.json').read_text(encoding="utf-8"))] for b in catalog if b["id"] in ALIASES}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--pack",type=Path,default=DATA/"offline-commentaries.json")
    p.add_argument("--report",type=Path,default=ROOT/"reference-coverage.json")
    p.add_argument("--fetch-originals",action="store_true")
    p.add_argument("--scholarly-toc",action="store_true")
    args=p.parse_args()
    pack=json.loads(args.pack.read_text(encoding="utf-8"))
    assert pack["authorId"]=="chrysostom"
    tables=chapter_tables()
    failures=[]
    toc={}
    if args.scholarly_toc:
        try:toc=read_toc();print("Independent scholarly contents anchors:",len(toc),flush=True)
        except Exception as ex:failures.append({"id":"scholarly-toc","reason":str(ex)})
    def original(e):
        if not args.fetch_originals:return None
        try:
            from translate_chrysostom_cycles import fetch,extract,CHAPTER_CYCLES
            cycle=e["id"].split("-")[1]
            heading,source=extract(fetch(e["url"]),e["number"],cycle in CHAPTER_CYCLES)
            digest=hashlib.sha256("\n".join(source).encode()).hexdigest()
            if digest!=e.get("sourceSha256"):raise ValueError("Source has changed since translation")
            return {"heading":heading,"opening":source[:4]}
        except Exception as ex:
            failures.append({"id":e["id"],"reason":str(ex)})
            return None
    def process(e):
        assert e["paragraphs"] and hashlib.sha256("\n".join(e["paragraphs"]).encode()).hexdigest()==e["sha256"]
        reindex(e,tables,original,toc)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(process,pack["entries"]))
    counts=Counter(r["book"] for e in pack["entries"] for r in e["verseRanges"])
    report={"works":len(pack["entries"]),"works_with_explicit_verses":sum(bool(e["verseRanges"]) for e in pack["entries"]),"chapter_only":sum(bool(e.get("chapterReference")) for e in pack["entries"]),"ranges_per_book":dict(counts),"unindexed_works":sum(not e["verseRanges"] and not e.get("chapterReference") for e in pack["entries"]),"original_fetch_failures":failures}
    args.pack.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k!="original_fetch_failures"},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
