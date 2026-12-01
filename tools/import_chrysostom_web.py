"""Import authorized Ukrainian Chrysostom texts for bundling inside the APK.
Permission to reproduce with attribution reported by project maintainer.
The import is fail-closed: missing pages are reported and do not count as works.
"""
import argparse
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "app/src/main/assets/reader/data"
BASE = "https://parafia.org.ua/biblioteka/svyatoottsivski-tvory/ioan-zolotoustyj-povne-zibrannya-tvorin-u-12-tomah/"
VOLUME = "tvorinnya-svyatoho-ioana-zolotoustoho-tom-"
GOSPEL = "https://blagovist.info/dukhovna-literatura/ioann-zlatoust/besidy-na-yevanheliie-vid-matfeia"
JOHN = "https://blagovist.info/sviate-pysmo-novoho-zavitu/besidy-na-yevanheliie-vid-ioanna-bohoslova"
PERMISSION = "Дозвіл на копіювання та поширення із зазначенням джерела (повідомлено розробником)"
SOURCES = [(BASE + VOLUME + v + "-knyha-" + str(k) + "/", f"Том {v.upper()}, книга {k}", 0 if v == "iv" else 27 if v == "v" else None)
           for v,k in [("i",1),("i",2),("ii",1),("ii",2),("iv",1),("iv",2),("v",1),("v",2),("xii",1)]]
SOURCES += [(GOSPEL,"Бесіди на Євангеліє від Матфея",61),(JOHN,"Бесіди на Євангеліє від Іоана",60)]

def canonical(url):
    u = urlsplit(url)
    host = (u.hostname or "").removeprefix("www.")
    if u.scheme not in ("http","https") or host not in ("parafia.org.ua","blagovist.info"):
        return None
    return urlunsplit(("https",host,u.path.rstrip("/"),"",""))

def fetch(url):
    for attempt in range(3):
        try:
            req = Request(url, headers={"User-Agent":"Bibliia-UPCKP/3.0 (authorized editorial corpus import)"})
            with urlopen(req, timeout=35) as response:
                if canonical(response.geturl()) is None: raise ValueError("Unexpected redirect")
                raw = response.read(8 * 1024 * 1024 + 1)
            if len(raw)>8*1024*1024: raise ValueError("Oversized HTML")
            return BeautifulSoup(raw,"html.parser")
        except Exception:
            if attempt == 2: raise
            time.sleep(2 ** attempt)

def clean(t):
    return re.sub(r"\s+", " ", t.replace("\u00ad","")).strip()

def children(soup, parent):
    result = {}
    base = canonical(parent)
    for a in soup.find_all("a",href=True):
        url = canonical(urljoin(parent.rstrip("/")+"/",a["href"]))
        if not url or not url.startswith(base+"/") or url[len(base)+1:].count("/") != 0: continue
        title = clean(a.get_text(" ",strip=True))
        if not title or len(title)<3 or title in ("Далі","Назад"): continue
        context = a.find_parent(["p","li","h2","h3","h4","h5","div"])
        detail = clean(context.get_text(" ",strip=True)) if context else title
        if len(detail)>1800: detail=title
        result.setdefault(url,(title,detail))
    return result

def extract(soup,title,host):
    # Prefer the actual content container. Exclude comments, menus, and site chrome.
    for bad in soup.select("script,style,nav,footer,aside,form,button,#comments,.comments,.comments-area,.comment-list,.comment-respond,.sharedaddy,.post-navigation,.entry-meta,.sidebar,.breadcrumb,.breadcrumbs"):
        if bad.parent: bad.decompose()
    candidates=[]
    for selector in (".entry-content",".post-content",".article-content",".book-content",".content-text",".chapter-content",".post-body",".entry",".text",".single-post .post","article","main","#content",".content"):
        candidates.extend(soup.select(selector))
    candidates.append(soup.body or soup)
    def blocks(root):
        nodes=root.find_all(["p","h1","h2","h3","h4","h5","h6","li","blockquote","dt","dd"])
        out=[]
        for n in nodes:
            if n.find(["p","li","blockquote","dt","dd"],recursive=True): continue
            t=clean(n.get_text(" ",strip=True))
            if not t: continue
            if re.match(r"^(Опубліковано:|Залишити відгук|Останні відгуки|Сторінки$|Допомога ЗСУ|Пошук$|Схожі записи|Читайте також|Поділитися|Увійти|Коментарі$)",t,re.I): break
            if t in ("←","→","← →") or "Книга также доступна" in t: continue
            out.append(t)
        return out
    for root in candidates:
        texts=blocks(root)
        # Reject summaries, menu-only and soft 404 pages.
        if len(texts)>=2 and sum(len(t) for t in texts)>=450 and any(len(t)>180 for t in texts):
            if root is soup.body or root is soup:
                keys={clean(title).rstrip(".").casefold()}
                keys.update(clean(h.get_text(" ",strip=True)).rstrip(".").casefold() for h in soup.find_all("h1") if len(clean(h.get_text(" ",strip=True)))>3)
                start=next((i for i,t in enumerate(texts) if t.rstrip(".").casefold() in keys),None)
                if start is None: continue
                texts=texts[start+1:]
            if sum(len(t) for t in texts)>=450: return texts
    # Some legacy pages use an h1 followed by plain paragraphs rather than an article.
    for h in soup.find_all("h1"):
        heading=clean(h.get_text(" ",strip=True))
        if not heading or len(heading)<4 or heading.casefold() in ("наша парафія","благовіст"): continue
        root=h.parent
        for _ in range(4):
            if root is None or root.name in ("body","html","[document]"): break
            texts=blocks(root)
            if heading in texts:
                texts=texts[texts.index(heading)+1:]
                if len(texts)>=2 and sum(map(len,texts))>=450 and any(len(t)>180 for t in texts):
                    return texts
            root=root.parent
    raise ValueError("No substantial article content found")

def primary(book,title,detail,catalog,paragraphs):
    if book is None: return {}
    maxch=catalog[book]["count"]
    if book==27:
        m=re.search(r"псал(?:ом|ма|мі|му|м[аи])\s+(\d{1,3})",title,re.I)
        if m and 1<=int(m[1])<=maxch: return {"book":book,"from":int(m[1]),"to":int(m[1]),"direct":True}
        return {}
    prefix={0:r"Бут(?:тя)?",61:r"Мф|Мт|Матф(?:ея)?",60:r"Ін|Іоан(?:на)?|Йо(?:анна)?",86:r"Євр(?:еїв)?"}[book]
    pat=r"(?<!\w)(?:"+prefix+r")\.?\s*(\d{1,3})\s*[:,]\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3})(?:\s*[:,]\s*(\d{1,3}))?)?"
    # An explicit reference in the contents/title is stronger than a quotation in the body.
    m=re.search(pat,detail,re.I)
    if not m:
        for first in paragraphs[:2]:
            # A lemma at the start of a homily is an editorial anchor; ordinary
            # citations in the body are related material, never direct commentary.
            if len(first)>900 or first.startswith(("Зміст:", "1. ", "2. ")): continue
            hit=re.search(pat,first,re.I)
            if hit and (hit.start()<12 or (first.startswith(("«","“",'"')) and hit.start()<850)):
                m=hit;break
    if m:
        c,v=int(m[1]),int(m[2])
        end=int(m[3] or v); end_ch=end if m[4] else c
        if 1<=c<=end_ch<=maxch:
            result={"book":book,"from":c,"to":end_ch,"direct":True}
            if end_ch==c and 1<=v<=end:
                chapters=json.loads((DATA/f"{book}.json").read_text(encoding="utf-8"))
                valid={r[0] for r in chapters[c-1]["rows"] if r[0]>0}
                if set(range(v,end+1))<=valid: result["verses"]=[v,end]
            return result
    # Citations in the text are related material, not necessarily a direct commentary.
    chapters=sorted({int(m[1]) for p in paragraphs for m in re.finditer(pat,p,re.I) if 1<=int(m[1])<=maxch})
    if chapters:return {"book":book,"from":chapters[0],"to":chapters[-1],"chapters":chapters}
    return {}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",type=Path,default=DATA/"offline-commentaries.json")
    p.add_argument("--report",type=Path,default=ROOT/"chrysostom-import-report.json")
    p.add_argument("--baseline",type=Path)
    p.add_argument("--retry-missing-only",action="store_true")
    args=p.parse_args()
    catalog={b["id"]:b for b in json.loads((DATA/"catalog.json").read_text(encoding="utf-8"))}
    entries=[]; report=[]; seen=set(); hashes=set()
    if args.baseline:
        baseline=json.loads(args.baseline.read_text(encoding="utf-8"))
        assert baseline["authorId"]=="chrysostom"
        for e in baseline["entries"]:
            assert hashlib.sha256("\n".join(e["paragraphs"]).encode()).hexdigest()==e["sha256"]
            e["url"]=canonical(e["url"]); assert e["url"]
            series=e.get("seriesBook")
            if e.get("volume")=="Том XII, книга 1" and re.fullmatch(r"besida-(?:[1-9]|[12][0-9]|3[0-4])",e["url"].rsplit("/",1)[-1]):
                series=86;e["seriesBook"]=86
            if series in (0,27,60,61,86):
                for key in ("book","from","to","verses","chapters","direct"):e.pop(key,None)
                e.update(primary(series,e["title"],e["title"],catalog,e["paragraphs"]))
            entries.append(e);seen.add(e["url"]);hashes.add(e["sha256"])
        print("Preserved baseline",len(entries),"works",flush=True)
    elif args.retry_missing_only: raise ValueError("A baseline is required")
    for index,volume,book in SOURCES:
        status={"index":index,"volume":volume,"discovered":0,"imported":0,"errors":[]}
        report.append(status)
        try:
            links=children(fetch(index),index)
            if not links: raise ValueError("No works discovered")
            status["discovered"]=len(links)
            status["retained"]=sum(u in seen for u in links)
            if args.retry_missing_only: links={u:t for u,t in links.items() if u not in seen}
        except Exception as e:
            status["errors"].append(str(e));continue
        def load(item):
            url,(title,detail)=item
            try:
                host=urlsplit(url).hostname
                texts=extract(fetch(url),title,host)
                return url,title,detail,texts,None
            except Exception as e:return url,title,detail,None,str(e)
        with ThreadPoolExecutor(max_workers=3) as pool:
            for url,title,detail,paragraphs,error in pool.map(load,links.items()):
                if error:status["errors"].append({"url":url,"error":error});continue
                digest=hashlib.sha256("\n".join(paragraphs).encode()).hexdigest()
                if url in seen or digest in hashes:continue
                seen.add(url);hashes.add(digest)
                para="parafia.org.ua" in url
                e={"id":"chrysostom-"+hashlib.sha256(url.encode()).hexdigest()[:24],"title":title,
                   "volume":volume,"source":"Наша Парафія" if para else "Благовіст","url":url,
                   "edition":"Повне зібрання творінь, видання УПЦ КП; переклад прот. Михайла Марусяка, редакція Патріарха Філарета" if para else "Українська електронна публікація; перекладач не встановлений",
                   "license":PERMISSION,"language":"Українська","paragraphs":paragraphs,"sha256":digest}
                series=book
                if volume=="Том XII, книга 1" and re.fullmatch(r"besida-(?:[1-9]|[12][0-9]|3[0-4])",url.rsplit("/",1)[-1]):
                    series=86
                e.update(primary(series,title,detail,catalog,paragraphs))
                if series is not None:e["seriesBook"]=series
                entries.append(e);status["imported"]+=1
        print(volume,status["imported"],"new;",status.get("retained",0),"retained /",status["discovered"],flush=True)
    args.report.write_text(json.dumps({"sources":report,"works":len(entries),"baseline":str(args.baseline.name) if args.baseline else None},ensure_ascii=False,indent=2),encoding="utf-8")
    if not entries: raise SystemExit("No texts imported; see report")
    pack={"schema":1,"authorId":"chrysostom","author":"Святитель Іоан Золотоустий","entries":entries}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    print("Imported",len(entries),"works;",args.output.stat().st_size,"bytes",flush=True)
    if any(s["errors"] for s in report): raise SystemExit("Some sources failed; corpus saved for inspection, not a complete build")

if __name__=="__main__":main()
