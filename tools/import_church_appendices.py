"""Import the five additional documents from the church Bible edition.
Retain text, heading order, table cells and original emphasis; never infer references.
"""
import argparse,hashlib,json,re,time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.parse import urlsplit
from bs4 import BeautifulSoup,NavigableString,Tag

BASE="https://biblio.cerkva.info/"
DOCS=[
 ("paremii","pokazhchyk-starozavitnykh-chytan-tserkovnykh-paremij/",["ВЕРЕСЕНЬ","ЛИПЕНЬ","СЕРПЕНЬ","ПАРЕМІЇ ЗАГАЛЬНІ","ПАРЕМІЇ НА РІЗНІ ВИПАДКИ","На благословення дзвона"],250),
 ("apostol","pokazhchyk-ievanhelskykh-i-apostolskykh-chytan-tserkovnykh/",["АПОСТОЛИ ТА ЄВАНГЕЛІЯ НА РІЗНІ ВИПАДКИ","На погребіння немовлят","Подорожування в світ"],200),
 ("harmony","poslidovnist-ievanhelskykh-podij-za-chotyrma-ievanhelistamy/",["Пролог","Вознесіння Господа"],100),
 ("psalms","pro-numeratsiiu-psalmiv-i-nazvy-knyh/",["Нумерація деяких псалмів","Книги Царств","Ездри","151","4 Царств","Четвертою книгою Ездри"],5),
 ("calendar","biblijnyj-kalendar/",["НИСАН","АДАР","Йосифа Флавія"],12),
]
MONTHS="ВЕРЕСЕНЬ ЖОВТЕНЬ ЛИСТОПАД ГРУДЕНЬ СІЧЕНЬ ЛЮТИЙ БЕРЕЗЕНЬ КВІТЕНЬ ТРАВЕНЬ ЧЕРВЕНЬ ЛИПЕНЬ СЕРПЕНЬ".split()
SKIP="script,style,nav,footer,aside,form,button,iframe,svg,.comments-area,.comment-respond,.entry-meta,.breadcrumb,.breadcrumbs,.sharedaddy,.social-share,.post-navigation,.wp-block-separator"
def fetch(slug):
    for n in range(3):
        try:
            with urlopen(Request(BASE+slug,headers={"User-Agent":"Mozilla/5.0 Bibliia Ukrainian edition reader"}),timeout=35) as f:
                assert urlsplit(f.geturl()).hostname=="biblio.cerkva.info"
                raw=f.read(12*1024*1024+1)
            assert len(raw)<=12*1024*1024
            return raw
        except Exception:
            if n==2:raise
            time.sleep(n+1)
def norm(s):return " ".join(s.split())
def key(s):return re.sub(r"[\s\u200b\ufeff\u00ad]+","",s).casefold()
def runs(node):
    result=[]
    def visit(n,b=False,i=False,v=""):
        if isinstance(n,NavigableString):
            s=re.sub(r"[\t\r\n ]+"," ",str(n))
            if s:result.append([s,b,i,v])
        elif isinstance(n,Tag):
            if n.name=="br":result.append(["\n",b,i,v]);return
            for ch in n.children:visit(ch,b or n.name in ("b","strong"),i or n.name in ("i","em"),n.name if n.name in ("sub","sup") else v)
    visit(node)
    return result
def plain(rs):return "".join(r[0] for r in rs)
def content(raw,markers):
    soup=BeautifulSoup(raw,"html.parser")
    for n in soup.select(SKIP):
        if n.parent:n.decompose()
    # Some articles use generic div wrappers rather than WordPress content classes.
    candidates=soup.find_all(["article","main","section","div","td","body"])
    markers=[key(m) for m in markers]
    good=[]
    for n in candidates:
        t=key(n.get_text(" ",strip=True))
        if all(m in t for m in markers):good.append((len(t),n))
    if not good:
        whole=key(soup.get_text(" ",strip=True))
        raise ValueError("Cannot locate complete source article: "+str({"title":soup.title.get_text(" ",strip=True) if soup.title else "", "missing":[m for m in markers if m not in whole],"length":len(whole)}))
    return min(good,key=lambda item:item[0])[1]
def positive(n,k):
    try:return max(1,int(n.get(k,1)))
    except (ValueError,TypeError):return 1
def extract(root):
    blocks=[]
    def visit(n):
        if not isinstance(n,Tag):return
        if n.name=="table":
            rows=[]
            for tr in n.find_all("tr"):
                if tr.find_parent("table") is not n:continue
                row=[{"header":c.name=="th","colspan":positive(c,"colspan"),"rowspan":positive(c,"rowspan"),"runs":runs(c)} for c in tr.find_all(["td","th"],recursive=False)]
                if row:rows.append(row)
            if rows:blocks.append({"kind":"table","rows":rows})
            return
        if n.name in ("p","h1","h2","h3","h4","h5","h6","li","blockquote","pre") and not n.find(["table","p","li","blockquote"]):
            rs=runs(n);t=norm(plain(rs))
            if t:
                head=n.name.startswith("h") or t.upper()==t and any(c.isalpha() for c in t) and len(t)<125
                blocks.append({"kind":"heading" if head else "paragraph","runs":rs})
            return
        for ch in n.children:visit(ch)
    visit(root)
    return blocks
def flatten(blocks):
    return "\n".join(plain(b["runs"]) if b["kind"]!="table" else "\n".join(" ".join(plain(c["runs"]) for c in row) for row in b["rows"]) for b in blocks)
def sections(blocks,id):
    out=[];cur=[]
    def flush():
        if not cur:return
        label=next((norm(plain(b["runs"]))[:84] for b in cur if b["kind"]=="heading"),None) or ("Вступ" if not out else f"Частина {len(out)+1}")
        out.append({"title":label,"blocks":cur[:]});cur.clear()
    for b in blocks:
        if id in ("paremii","apostol") and b["kind"]=="heading" and cur:flush()
        if id in ("paremii","apostol") and len(cur)>=65:flush()
        cur.append(b)
    flush()
    return out
def parse(raw,id,markers,minimum):
    root=content(raw,markers);bs=extract(root)
    text=norm(flatten(bs))
    assert all(key(m) in key(text) for m in markers),(id,[m for m in markers if key(m) not in key(text)])
    tables=[b for b in bs if b["kind"]=="table"]
    rows=sum(len(b["rows"]) for b in tables)
    assert len(bs)+rows>=minimum,(id,len(bs),rows)
    if id=="paremii":assert all(key(m) in key(text) for m in MONTHS)
    if id=="psalms":
        assert len(text)>=1000 and sum(plain(b["runs"]).count("\n") for b in bs if b["kind"]!="table")>=20,(id,"missing comparison lines")
    if id=="calendar":assert rows>=12
    if id=="harmony":
        numbers={norm(plain(row[0]["runs"])) for b in tables for row in b["rows"] if row}
        assert set(map(str,range(1,176)))<=numbers,sorted(set(map(str,range(1,176)))-numbers)
    parts=sections(bs,id)
    assert flatten([b for s in parts for b in s["blocks"]])==flatten(bs)
    return parts,{"blocks":len(bs),"table_rows":rows,"characters":len(text),"sections":len(parts),"sha256":hashlib.sha256(raw).hexdigest()}
def main():
    p=argparse.ArgumentParser();p.add_argument("--data",type=Path,required=True);p.add_argument("--report",type=Path,required=True);a=p.parse_args()
    docs=[];audit={}
    supplied=json.loads(Path(__file__).with_name("church_appendices_pdf_text.json").read_text(encoding="utf-8"))
    pdf_docs={d["id"]:d for d in supplied["documents"]}
    for id,slug,markers,minimum in DOCS:
        if id in pdf_docs:
            doc=pdf_docs[id];parts=doc["sections"];blocks=[b for s in parts for b in s["blocks"]];text=flatten(blocks)
            assert len(blocks)>=minimum and all(key(m) in key(text) for m in markers),id
            assert "ПОШУК …" not in text
            docs.append(doc);audit[id]={"source":"supplied PDF text","source_pages":doc["sourcePages"],"blocks":len(blocks),"characters":len(text),"sections":len(parts),"sha256":hashlib.sha256(text.encode()).hexdigest()}
            print("Imported supplied PDF",id,audit[id],flush=True)
            continue
        print("Fetching appendix",id,slug,flush=True)
        parts,stats=parse(fetch(slug),id,markers,minimum)
        docs.append({"id":id,"sections":parts});audit[id]=stats
        print("Imported appendix",id,stats,flush=True)
    assert len(docs)==5
    (a.data/"church-appendices.json").write_text(json.dumps({"schema":1,"documents":docs},ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding="utf-8")
if __name__=="__main__":main()
