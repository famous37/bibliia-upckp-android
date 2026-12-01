"""Import the Ukrainian edition only, with permission reported by the project owner.
Never translate, infer verse intervals, or accept incomplete chapter sequences.
"""
import argparse, concurrent.futures, hashlib, json, re, unicodedata, time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlsplit
from bs4 import BeautifulSoup

URLS = dict([[61,"https://blagovist.info/arkhiiepyskop-okhrydskyy/tlumachennia-na-yevanheliie-vid-matfeia"],[62,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-yevanheliie-vid-marka"],[59,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-yevanheliie-vid-luky"],[60,"https://blagovist.info/arkhiiepyskop-okhrydskyy/tlumachennia-na-yevanheliie-vid-ioanna"],[87,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-diiannia-sviatykh-apostoliv"],[65,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-pershe-soborne-poslannia-apostola-yakova"],[66,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-1-e-poslannia-apostola-petra"],[67,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-2-he-poslannia-sviatoho-apostola-petra"],[68,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-1-e-poslannia-sviatoho-apostola-ioanna"],[69,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-2-he-poslannia-sviatoho-apostola-ioanna"],[70,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-3-tie-poslannia-sviatoho-apostola-ioanna"],[71,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-sviatoho-apostola-iudy"],[73,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-do-rymlian-sviatoho-apostola-pavla"],[74,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-1-e-poslannia-do-korynfian-sviatoho-apostola-pavla"],[75,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-2-he-poslannia-do-korynfian-sviatoho-apostola-pavla"],[76,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-do-halativ-sviatoho-apostola-pavla"],[77,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-do-efesian-sviatoho-apostola-pavla"],[78,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-do-filippiytsiv-sviatoho-apostola-pavla"],[79,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-do-kolosian-sviatoho-apostola-pavla"],[80,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-1-e-poslannia-do-fessalonikiytsiv-sviatoho-apostola-pavla"],[81,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-2-he-poslannia-do-fessalonikiytsiv-sviatoho-apostola-pavla"],[82,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-1-e-poslannia-do-tymofiia-sviatoho-apostola-pavla"],[83,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-2-he-poslannia-do-tymofiia-sviatoho-apostola-pavla"],[84,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-do-tyta"],[85,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-sviatoho-apostola-pavla-do-fylymona"],[86,"https://blagovist.info/vybrani-pratsi-sviatykh/tlumachennia-na-poslannia-do-yevreiv"]])
AUTHOR = "Блаженний Феофілакт Болгарський"
INDEX = "https://blagovist.info/dukhovna-literatura/feofilakt-bolharskyy"
ORD = "перша друга третя четверта п’ята шоста сьома восьма дев’ята десята одинадцята дванадцята тринадцята чотирнадцята п’ятнадцята шістнадцята сімнадцята вісімнадцята дев’ятнадцята двадцята".split()
NUM = {x:i for i,x in enumerate(ORD,1)}
NUM.update({"двадцять "+x:20+i for i,x in enumerate(ORD[:8],1)})
# Source headings contain inline markup splitting words and a few Russian ordinals.
NUM.update({"первая":1,"вторая":2,"третья":3,"одиннадцатая":11,"двадцатьтретя":23,"двадцая ть третя":23})
NUM={re.sub(r"[\s’\u0027]","",k):v for k,v in NUM.items()}
ALIASES={61:"Мф|Мт",62:"Мк",59:"Лк",60:"Ін|Ів|Ин|Іоан",87:"Діян|Дії|Деян",65:"Як|Іак|Иак",66:"1\\s*Пет",67:"2\\s*Пет",68:"1\\s*(?:Ін|Ів|Ин|Іоан)",69:"2\\s*(?:Ін|Ів|Ин|Іоан)",70:"3\\s*(?:Ін|Ів|Ин|Іоан)",71:"Іуд|Юд|Иуд",73:"Рим|Римл",74:"1\\s*Кор",75:"2\\s*Кор",76:"Гал",77:"Еф|Єф",78:"Флп|Фил|Філ",79:"Кол",80:"1\\s*(?:Сол|Фес)",81:"2\\s*(?:Сол|Фес)",82:"1\\s*Тим",83:"2\\s*Тим",84:"Тит",85:"Флм|Филим",86:"Євр|Евр|Єв"}
def norm(s):
    return " ".join(s.replace("\u00ad","").split())
def sha(ps):
    return hashlib.sha256("\n".join(ps).encode()).hexdigest()
def chapter(t):
    m=re.fullmatch(r"(?:Глава|Розділ)\s+(.+?)[.:]?",t,re.I)
    if not m:return None
    k=m[1].lower().replace("'","’").replace("ʼ","’")
    return int(k) if k.isdecimal() else NUM.get(re.sub(r"[\s’\u0027]","",k))
def russian_boundary(t):
    return bool(re.match(r"^(?:Предисловие|Введение|Содержание послания|Описание послания|Русский текст|Русская версия)(?:\s|$)",t,re.I))
def fetch_once(url):
    with urlopen(Request(url,headers={"User-Agent":"Bibliia-UPCKP/3.0 (authorized Ukrainian edition import)"}),timeout=60) as f:
        if urlsplit(f.geturl()).hostname not in ("blagovist.info","www.blagovist.info"):raise ValueError("Unexpected redirect")
        raw=f.read(16*1024*1024+1)
    if len(raw)>16*1024*1024:raise ValueError("Oversize")
    return raw
def fetch(url):
    for i in range(3):
        try:return fetch_once(url)
        except Exception:
            if i==2:raise
            time.sleep(2**i)
def blocks(raw,count,book,last_verse):
    soup=BeautifulSoup(raw,"html.parser")
    for n in soup.select("script,style,nav,footer,aside,form,button,.comments-area,.comment-respond,.entry-meta,.breadcrumb,.breadcrumbs,.sharedaddy,.social-share"):
        if n.parent:n.decompose()
    tags=["h1","h2","h3","h4","h5","h6","p","blockquote","li"]
    def leaves(root):
        return [n for n in root.find_all(tags) if not n.find(tags)]
    # Find the smallest ancestor containing the entire Ukrainian chapter sequence.
    # A separate language panel is preferred; if not available, stop explicitly
    # before the Russian heading, never append the second translation.
    heads=[n for n in soup.find_all(["h1","h2","h3","h4","h5","h6"]) if chapter(norm(n.get_text(" ",strip=True)))==1]
    # 3 John and Jude have no numbered heading in this edition. Their initial
    # explicit 1:1 lemma is the independently identifiable chapter boundary.
    if count==1 and not heads:
        heads=[n for n in leaves(soup) if (m:=lemma(norm(n.get_text(" ",strip=True)),book,1,set(range(1,100)))) and m[0]==1]
    for first in heads:
        for root in first.parents:
            if root.name in ("html","[document]"):break
            out=[];seq=[];started=False;valid=True
            for n in leaves(root):
                t=norm(n.get_text(" ",strip=True))
                if not t:continue
                heading=n.name.startswith("h")
                if heading and russian_boundary(t):
                    if started:break
                    out=[];continue
                c=chapter(t) if heading else (1 if n is first and count==1 else None)
                if c is not None:
                    if not started and n is not first:continue
                    if c==1 and started:break
                    if c!=len(seq)+1:valid=False;break
                    seq.append(c);started=True
                if re.fullmatch(r"(?:Зміст|Українська|Російська|Українська Російська|Коментарі закриті\.?)",t,re.I):continue
                if re.match(r"^(?:соцмережі:|Пошук на сайті|Читайте також|Залишити коментар)",t,re.I):
                    if started:break
                    continue
                # Before chapter 1, retain only material after an explicit introduction.
                if not started:
                    if heading and re.match(r"^(?:Передмова|Вступ|Введення|Вступні відомості|Загальні відомості|Зміст послання|Опис послання)",t,re.I):
                        out.append((0,t));continue
                    if not out:continue
                out.append((c,t))
            # Require the final chapter's final printed lemma (or the immediately
            # preceding verse for editions with a one-verse versification variant).
            current=0;last_seen=0
            for n,t in out:
                if n and n>0:current=n
                if current==count:
                    a=lemma(t,book,count,set(range(1,last_verse+2)))
                    if a:last_seen=max(last_seen,a[1])
            if valid and seq==list(range(1,count+1)) and last_seen>=last_verse-1 and sum(len(t) for _,t in out)>300:
                return out
    observed=[norm(n.get_text(" ",strip=True)) for n in soup.find_all(["h1","h2","h3","h4","h5","h6"]) if re.match(r"^(?:Глава|Розділ|Передмова|Вступ|Предисловие|Введение)",norm(n.get_text(" ",strip=True)),re.I)]
    raise ValueError(f"Book {book}: complete Ukrainian chapter sequence not found; headings={observed[:65]}")
def lemma(t,book,c,valid):
    # A bare initial citation, not a quotation embedded in prose.
    p=r"^(?:"+ALIASES[book]+r")\.?\s*(\d{1,3})\s*:\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3}))?(?:\s*\.\s*|\s+(?=[А-ЯІЇЄҐа-яіїєґ«“]))"
    m=re.match(p,t,re.I)
    if not m:return None
    ch,f,l=int(m[1]),int(m[2]),int(m[3] or m[2])
    if ch!=c or f>l or not set(range(f,l+1))<=valid:return None
    return f,l,m.group(0).strip()
def sections(ps,book,c,valid):
    # Consecutive explicit scripture lemmata form one group; commentary prose
    # belongs to that group until the next lemma. No invented missing verses.
    result=[];start=None;anchors=[];prose=False
    def flush(end):
        if start is not None and anchors and prose:
            result.append({"start":start,"end":end,"ranges":[{"book":book,"chapter":c,"first":f,"last":l,"evidence":"editorial-lemma","anchor":a} for f,l,a in anchors]})
    for i,t in enumerate(ps):
        a=lemma(t,book,c,valid)
        if a:
            if start is not None and prose:flush(i);start=None;anchors=[];prose=False
            if start is None:start=i
            anchors.append(a)
        elif start is not None:prose=True
    flush(len(ps))
    return result
def import_book(b,info,data):
    url=URLS[b]; raw=fetch(url)
    rows=json.loads((data/f"{b}.json").read_text(encoding="utf-8"))
    last_verse=max(v for v,_ in rows[-1]["rows"] if isinstance(v,int) and v>0)
    chunks={0:[]};c=0
    for n,t in blocks(raw,info["count"],b,last_verse):
        if n is not None and n>0:c=n;chunks[c]=[]
        chunks[c].append(t)
    assert sorted(k for k in chunks if k)==list(range(1,info["count"]+1))
    translator=next((p for ps in chunks.values() for p in ps if re.match(r"^Переклад\s*:",p,re.I)),None)
    entries=[];missing={};language_notes=[]
    for c,ps in chunks.items():
        if not ps:continue
        if c and (len(ps)<3 or len(" ".join(ps))<300):raise ValueError(f"Short chapter {c}")
        # The Ukrainian source preserves Church Slavonic citations, Greek, and
        # occasional untranslated phrases. Keep them verbatim, identify them
        # for editorial review; never auto-translate or discard source notes.
        flagged=[i+1 for i,p in enumerate(ps) if len(re.findall(r"[ыэъёЫЭЪЁ]",p))>=4]
        if flagged:language_notes.append({"chapter":c,"paragraphs":flagged})
        if c and len(flagged)>len(ps)*0.65:raise ValueError(f"Probable wrong language panel in chapter {c}")
        valid={v for v,_ in rows[c-1]["rows"] if isinstance(v,int) and v>0} if c else set()
        ss=sections(ps,b,c,valid) if c else []
        ranges=[r for sec in ss for r in sec["ranges"]]
        if c:missing[str(c)]=sorted(valid-{v for r in ranges for v in range(r["first"],r["last"]+1)})
        e={"id":f"theophylact-{b}-{c}","authorId":"theophylact","author":AUTHOR,"title":f"Глава {c}" if c else "Передмова","cycleTitle":info["title"],"number":c,"seriesBook":b,"seriesVerified":True,"source":"Благовіст","url":url,"edition":"Українське видання «Благовіст»","license":"Дозвіл на використання підтверджено власником проєкту","language":"Українська","referenceSchema":1,"paragraphs":ps,"sha256":sha(ps),"verseRanges":ranges,"verseSections":ss}
        if translator:e["translator"]=translator
        if c:e["chapterReference"]={"book":b,"chapter":c,"evidence":"explicit-heading"}
        entries.append(e)
    return entries,{"book":b,"source":url,"sourceHtmlSha256":hashlib.sha256(raw).hexdigest(),"chapters":info["count"],"unindexed_verses":missing,"translator":translator,"source_language_review":language_notes}
def main():
    p=argparse.ArgumentParser();p.add_argument("--data",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    cat={b["id"]:b for b in json.loads((a.data/"catalog.json").read_text(encoding="utf-8"))}
    assert set(URLS)=={b for b,i in cat.items() if i["section"]=="new" and b!=88}
    entries=[];reports=[];errors=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        jobs={pool.submit(import_book,b,cat[b],a.data):b for b in URLS}
        for f in concurrent.futures.as_completed(jobs):
            b=jobs[f]
            try:
                es,r=f.result();entries+=es;reports.append(r);print("Imported",b,r["chapters"],flush=True)
            except Exception as ex:
                errors.append({"book":b,"error":str(ex)});print("IMPORT ERROR",b,str(ex),flush=True)
    if errors:
        a.report.write_text(json.dumps({"completed_books":len(reports),"errors":errors,"details":reports},ensure_ascii=False,indent=2),encoding="utf-8")
        (a.report.parent/"theophylact-partial.json").write_text(json.dumps({"schema":1,"authorId":"theophylact","entries":entries},ensure_ascii=False),encoding="utf-8")
        raise SystemExit("Incomplete corpus: refusing to build APK")
    entries.sort(key=lambda e:(list(URLS).index(e["seriesBook"]),e["number"]))
    # Verify the exact bundled corpus, including paragraph slices used by the reader.
    from verify_exegesis import verify
    integrity=verify(a.data, entries)
    print("Exegesis integrity:",json.dumps(integrity,ensure_ascii=False),flush=True)
    assert len({e["id"] for e in entries})==len(entries)
    assert sum(bool(e.get("chapterReference")) for e in entries)==sum(cat[b]["count"] for b in URLS)
    (a.data/"theophylact-commentaries.json").write_text(json.dumps({"schema":1,"authorId":"theophylact","entries":entries},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps({"books":26,"chapters":sum(r["chapters"] for r in reports),"entries":len(entries),"verse_ranges":sum(len(e["verseRanges"]) for e in entries),"details":reports,"integrity":integrity},ensure_ascii=False,indent=2),encoding="utf-8")
if __name__=="__main__":main()
