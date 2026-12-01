"""Fetch historical (1895–1906) Chrysostom Russian editions and translate missing cycles.
No source text is paraphrased or summarized. Each paragraph is translated in bounded
segments; all original metadata is retained. Generated translation requires review.
"""
import argparse, hashlib, json, re, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"app/src/main/assets/reader/data"
BASE="https://azbyka.ru/otechnik/Ioann_Zlatoust/"
EDITION="Творіння святителя Іоана Золотоустого. Санкт-Петербурзька духовна академія, 1895–1906"
MODEL="Helsinki-NLP/opus-mt-ru-uk"
# book ID, slug, volume, expected numbered units, Ukrainian cycle name, Russian abbreviation
CYCLES={
"john":(60,"besedy-na-evangelie-ot-ioanna","VIII",88,"Євангеліє від Іоана",r"Ин|Иоан"),
"acts":(87,"besedy-na-dejanija-apostolskie","IX",55,"Діяння апостолів",r"Деян"),
"romans":(73,"besedy-na-poslanie-k-rimljanam","IX",32,"Послання до римлян",r"Римл?"),
"cor1":(74,"besedy-na-1-e-poslanie-k-korinfjanam","X",44,"Перше послання до коринф’ян",r"1\s*Кор"),
"cor2":(75,"tolkovanie-na-2-e-poslanie-k-korinfjanam","X",30,"Друге послання до коринф’ян",r"2\s*Кор"),
"gal":(76,"tolkovanie-na-poslanie-k-galatam","X",6,"Послання до галатів",r"Гал"),
"eph":(77,"besedy-na-poslanie-k-efesjanam","XI",24,"Послання до ефесян",r"Еф"),
"phil":(78,"besedy-na-poslanie-k-filippijtsam","XI",15,"Послання до филип’ян",r"Фил"),
"col":(79,"tolkovanie-na-poslanie-k-kolossjanam","XI",12,"Послання до колосян",r"Кол"),
"thess1":(80,"tolkovanie-na-pervoe-poslanie-k-fessalonikijtsam","XI",11,"Перше послання до солунян",r"1\s*Фес"),
"thess2":(81,"tolkovanie-na-vtoroe-poslanie-k-fessalonikijtsam","XI",5,"Друге послання до солунян",r"2\s*Фес"),
"tim1":(82,"tolkovanie-na-pervoe-poslanie-k-timofeju","XI",18,"Перше послання до Тимофія",r"1\s*Тим"),
"tim2":(83,"tolkovanie-na-vtoroe-poslanie-k-timofeju","XI",10,"Друге послання до Тимофія",r"2\s*Тим"),
"titus":(84,"tolkovanie-na-poslanie-k-titu","XI",6,"Послання до Тита",r"Тит"),
"philemon":(85,"tolkovanie-na-poslanie-k-filimonu","XI",3,"Послання до Филимона",r"Флм"),
"isaiah":(34,"tolkovanie-na-proroka-isajju","VI",64,"Тлумачення на книгу пророка Ісаї",r"Ис"),
"daniel":(40,"tolkovanie-na-knigu-proroka-daniila","VI",12,"Тлумачення на книгу пророка Даниїла",r"Дан"),
}
CHAPTER_CYCLES={"gal","isaiah","daniel"}
def fetch(url):
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={"User-Agent":"Bibliia-UPCKP/3.0 historical edition importer"}),timeout=40) as response:
                if urlsplit(response.geturl()).hostname not in {"azbyka.ru","www.azbyka.ru"}:
                    raise ValueError("Unexpected redirect")
                raw=response.read(8*1024*1024+1)
            if len(raw)>8*1024*1024:raise ValueError("Oversized page")
            return BeautifulSoup(raw,"html.parser")
        except Exception as e:
            if getattr(e,"code",None) in (401,403,404) or attempt==2:raise
            time.sleep(2**attempt)
def clean(t):
    return re.sub(r"\s+"," ",t.replace("\u00ad","")).strip()
def extract(soup,num,chapter=False):
    # Require numbered work heading and actual continuous text, not TOC or annotation.
    for bad in soup.select("script,style,nav,footer,aside,form,button,.comments,.annotation,.book-annotation,.breadcrumb,.breadcrumbs,.share,.social,.pagination"):
        if bad.parent:bad.decompose()
    regex=re.compile(r"^(?:Беседа|Глава)\s*"+str(num)+r"(?:\b|[.])",re.I)
    heading=next((h for h in soup.find_all(["h1","h2","h3","h4"]) if regex.search(clean(h.get_text(" ",strip=True)))),None)
    if heading is None:raise ValueError("Numbered work heading not found")
    heading_text=clean(heading.get_text(" ",strip=True))
    for root in heading.parents:
        if root.name in ("body","html","[document]"):break
        out=[];started=False
        for node in root.find_all(["h1","h2","h3","h4","p","blockquote","li"]):
            if node is heading:started=True;continue
            if not started:continue
            if node.find(["p","blockquote","li"]):continue
            t=clean(node.get_text(" ",strip=True))
            if not t:continue
            if re.match(r"^(Следующая|Предыдущая|Содержание$|Читайте также|Комментарии$|Оставить отзыв|Источник:|Скачать)",t,re.I):break
            if node.name in ("h1","h2","h3","h4") and re.match(r"^(Беседа|Глава)\s+\d+\b",t,re.I):break
            out.append(t)
        if len(out)>=2 and sum(map(len,out))>=600 and any(len(p)>=150 for p in out):
            return heading_text,out
    raise ValueError("No substantial numbered work text")
# Marian's positional embeddings only cover positions 0..511.
# Leave room for BOS/EOS; never accept output that touches the generation cap.
INPUT_LIMIT=240
OUTPUT_LIMIT=480
def encode(text,tokenizer):
    return tokenizer.convert_ids_to_tokens(tokenizer(text,add_special_tokens=True,truncation=False)["input_ids"])
def divide(text):
    # Split at a nearby whitespace boundary, or at a character boundary
    # for unusually long individual tokens. No source characters are dropped.
    mid=len(text)//2
    space=[m.start() for m in re.finditer(r"\s+",text) if len(text)//4<=m.start()<=3*len(text)//4]
    cut=min(space,key=lambda i:abs(i-mid)) if space else mid
    return [p.strip() for p in (text[:cut],text[cut:]) if p.strip()]
def segments(paragraph,tokenizer):
    units=re.split(r"(?<=[.!?;])\s+",paragraph)
    result=[]
    def add(text):
        if not text.strip():return
        if len(encode(text,tokenizer))<=INPUT_LIMIT:
            result.append(text);return
        parts=divide(text)
        if len(parts)!=2:raise ValueError("Cannot split oversized input")
        for p in parts:add(p)
    for unit in units:add(unit)
    return result
def translate(paragraphs,tokenizer,translator):
    groups=[segments(p,tokenizer) for p in paragraphs]
    flat=[s for group in groups for s in group]
    def batch(items):
        if not items:return []
        try:
            tokens=[encode(t,tokenizer) for t in items]
            assert all(len(t)<=INPUT_LIMIT for t in tokens)
            results=translator.translate_batch(tokens,beam_size=2,max_input_length=0,max_decoding_length=OUTPUT_LIMIT)
            if len(results)!=len(items):raise ValueError("Translation result count mismatch")
        except Exception:
            if len(items)>1:
                m=len(items)//2
                return batch(items[:m])+batch(items[m:])
            parts=divide(items[0])
            if len(parts)!=2:raise
            return [" ".join(batch(parts))]
        out=[]
        for text,r in zip(items,results):
            hypothesis=r.hypotheses[0]
            decoded=tokenizer.decode(tokenizer.convert_tokens_to_ids(hypothesis),skip_special_tokens=True).strip()
            if not decoded or len(hypothesis)>=OUTPUT_LIMIT-2:
                parts=divide(text)
                if len(parts)!=2:raise ValueError("Unresolved truncated translation")
                decoded=" ".join(batch(parts))
            out.append(decoded)
        return out
    out=[]
    for i in range(0,len(flat),24):out.extend(batch(flat[i:i+24]))
    if len(out)!=len(flat):raise ValueError("Translation segment count mismatch")
    ans=[];offset=0
    for group in groups:
        ans.append(" ".join(out[offset:offset+len(group)]));offset+=len(group)
    assert len(ans)==len(paragraphs) and all(ans)
    return ans
def make_refs(key,num,heading,paragraphs,book,abbr,catalog):
    count=catalog[book]["count"]
    if key in CHAPTER_CYCLES:
        return {"book":book,"from":num,"to":num,"direct":True} if num<=count else {}
    regex=re.compile(r"(?<!\w)(?:"+abbr+r")\.?\s*(\d{1,3})\s*[:.]\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3}))?",re.I)
    m=regex.search(heading)
    if not m:
        for p in paragraphs[:3]:
            if len(p)>1000:continue
            hit=regex.search(p)
            if hit and (hit.start()<16 or p.startswith(("«","“",'"'))):m=hit;break
    if m and 1<=int(m[1])<=count:
        c,v=int(m[1]),int(m[2])
        result={"book":book,"from":c,"to":c,"direct":True}
        verses={r[0] for r in json.loads((DATA/f"{book}.json").read_text())[c-1]["rows"] if r[0]>0}
        end=int(m[3] or v)
        if end>=v and set(range(v,end+1))<=verses:result["verses"]=[v,end]
        return result
    chs=sorted({int(m[1]) for p in paragraphs for m in regex.finditer(p) if 1<=int(m[1])<=count})
    return {"book":book,"from":chs[0],"to":chs[-1],"chapters":chs} if chs else {}

# Independent historical-edition mirrors. A mirror must provide a complete
# numbered homily, never a search snippet or a reconstructed text.
MSTUD_INDEX="https://mstud.org/library/i/in-zlat/08/john/000.html"
PRAVMIR_XI="https://lib.pravmir.ru/library/readbook/1100"
XI_ORDER=[("thess1",11),("thess2",5),("tim1",18),("tim2",10),("titus",6),("philemon",3)]
_cache={}
def mirror_page(url,allowed):
    host=urlsplit(url).hostname
    if host not in allowed:raise ValueError("Unexpected mirror hostname")
    if url not in _cache:
        with urlopen(Request(url,headers={"User-Agent":"Bibliia-UPCKP/3.0 (historical text import)"}),timeout=45) as r:
            if urlsplit(r.geturl()).hostname not in allowed:raise ValueError("Unexpected mirror redirect")
            raw=r.read(16*1024*1024+1)
        if len(raw)>16*1024*1024:raise ValueError("Oversized mirror page")
        _cache[url]=BeautifulSoup(raw,"html.parser")
    return _cache[url]
def full_homily(heading,next_boundary=None,verified_ending=None):
    paras=[];ended=False;reached_boundary=False
    for node in heading.find_all_next(["h1","h2","h3","h4","p","blockquote"]):
        if node is next_boundary:
            reached_boundary=True;break
        if node.name in ("h1","h2"):break
        if node.find(["p","blockquote"]):continue
        t=clean(node.get_text(" ",strip=True))
        if not t:continue
        if re.search(r"\|\s*(?:содержание|предыд\. беседа|след\.)",t,re.I) or re.fullmatch(r"(?:Об авторе|Комментарии закрыты\.?)",t,re.I):break
        # Keep source text and substantive footnotes, not surrounding site chrome.
        if t.startswith(("Христианский портал","Информация о первоисточнике")):break
        paras.append(t)
        if re.search(r"\bАминь[.!?\s]*[)\]»”\u0022]*[.!?]*\s*$",t,re.I):ended=True
    if len(paras)<3 or sum(map(len,paras))<1200:raise ValueError("Insufficient homily text")
    if not ended:
        # Titus 4 in the published XI.2 edition ends with a prayer but no Amen.
        # Accept only the independently checked final words AND the next heading.
        if not (verified_ending and reached_boundary and paras[-1].endswith(verified_ending)):
            raise ValueError("Missing ending doxology; manual source review needed")
    return clean(heading.get_text(" ",strip=True)),paras
def john_mirror(num):
    soup=mirror_page(MSTUD_INDEX,{"mstud.org","www.mstud.org"})
    links=[a for a in soup.find_all("a",href=True) if re.fullmatch(r"БЕСЕДА\s+"+str(num),clean(a.get_text(" ",strip=True)),re.I)]
    if len(links)!=1:raise ValueError("Ambiguous homily link")
    url=urljoin(MSTUD_INDEX,links[0]["href"])
    if not urlsplit(url).path.startswith("/library/i/in-zlat/08/john/"):raise ValueError("Unexpected work link")
    page=mirror_page(url,{"mstud.org","www.mstud.org"})
    hs=[h for h in page.find_all("h2") if re.fullmatch(r"БЕСЕДА\s+"+str(num)+r"\.?",clean(h.get_text(" ",strip=True)),re.I)]
    if len(hs)!=1:raise ValueError("Unexpected work heading")
    h,p=full_homily(hs[0])
    return url,"My Studies",h,p
def xi_mirror(cycle,num):
    page=mirror_page(PRAVMIR_XI,{"lib.pravmir.ru"})
    hs=[]
    for h in page.find_all("h2"):
        m=re.fullmatch(r"БЕСЕДА\s+(\d+)\.?",clean(h.get_text(" ",strip=True)),re.I)
        if m:hs.append((h,int(m[1])))
    expected=[n for _,count in XI_ORDER for n in range(1,count+1)]
    if [n for _,n in hs]!=expected:raise ValueError("Volume XI numbered sequence mismatch")
    pos=0
    for key,count in XI_ORDER:
        if key==cycle:
            idx=pos+num-1
            boundary=hs[idx+1][0] if idx+1<len(hs) else None
            ending="во Христе Иисусе, Господе нашем." if cycle=="titus" and num==4 else None
            h,p=full_homily(hs[idx][0],next_boundary=boundary,verified_ending=ending)
            # Check explicit book identity in opening lemma rather than using
            # ordinal alone. Philemon is also printed as verse-only references.
            abbr=CYCLES[cycle][5]
            if cycle in ("thess1","thess2"):abbr=abbr+r"|"+("1" if cycle=="thess1" else "2")+r"\s*Сол"
            is_intro=cycle=="thess2" and num==1 and any(re.match(r"ВВЕДЕНИЕ\.?\s*БЕСЕДА\s+1\b",x,re.I) for x in p[:3])
            if not is_intro and not any(re.search(r"(?<!\w)(?:"+abbr+r")\.?\s*(?:\d|ст\.)",x,re.I) for x in p[:4]):
                raise ValueError("Missing expected epistle in opening source")
            ident=hs[idx][0].get("id") or ""
            url=PRAVMIR_XI+("#"+ident if re.fullmatch(r"[\w.-]+",ident) else "")
            return url,"Правмир",h,p
        pos+=count
    raise ValueError("Unsupported XI cycle")
def source_work(cycle,num,url):
    # Use the independent edition first where its contents are verified.
    if cycle=="john":return john_mirror(num)
    if any(key==cycle for key,_ in XI_ORDER):return xi_mirror(cycle,num)
    h,p=extract(fetch(url),num,cycle in CHAPTER_CYCLES)
    return url,"Азбука віри",h,p

def main():
    p=argparse.ArgumentParser()
    p.add_argument("cycle",choices=CYCLES)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--baseline",type=Path,required=True)
    p.add_argument("--model",type=Path,required=True)
    p.add_argument("--resume",type=Path)
    args=p.parse_args()
    book,slug,volume,total,title,abbr=CYCLES[args.cycle]
    cat={b["id"]:b for b in json.loads((DATA/"catalog.json").read_text())}
    baseline=json.loads(args.baseline.read_text())["entries"]
    existing=set()
    for e in baseline:
        if e.get("seriesBook",e.get("book"))==book:
            if e.get("seriesVerified") and isinstance(e.get("number"),int):existing.add(e["number"]);continue
            if e.get("id","").startswith("historical-"+args.cycle+"-") and isinstance(e.get("number"),int):existing.add(e["number"]);continue
            match=re.match(r"^(?:Бесіда|Глава)\s*(\d+)\b",e["title"],re.I)
            if match:existing.add(int(match[1]))
    tasks=[n for n in range(1,total+1) if n not in existing]
    args.output.parent.mkdir(parents=True,exist_ok=True)
    entries=[];errors=[]
    if args.resume and args.resume.exists():
        prior=json.loads(args.resume.read_text(encoding="utf-8"))
        if prior.get("authorId")!="chrysostom" or prior.get("cycle")!=args.cycle:
            raise ValueError("Wrong cycle checkpoint")
        done=set()
        for e in prior["entries"]:
            n=e["number"]
            if n in done or n in existing or not 1<=n<=total:continue
            if e["id"]!=f"historical-{args.cycle}-{n}" or not e["paragraphs"] or not all(e["paragraphs"]):
                raise ValueError("Invalid work checkpoint")
            if hashlib.sha256("\n".join(e["paragraphs"]).encode()).hexdigest()!=e["sha256"]:
                raise ValueError("Checkpoint checksum mismatch")
            entries.append(e);done.add(n)
        tasks=[n for n in tasks if n not in done]
        print("Retained translations",len(entries),"remaining",len(tasks),flush=True)
    def save():
        args.output.write_text(json.dumps({"schema":1,"authorId":"chrysostom","cycle":args.cycle,"expected":total,"retained":sorted(existing),"errors":errors,"entries":entries},ensure_ascii=False),encoding="utf-8")
    if not tasks:save();return
    from transformers import AutoTokenizer
    import ctranslate2
    tokenizer=AutoTokenizer.from_pretrained(MODEL)
    translator=ctranslate2.Translator(str(args.model),device="cpu",compute_type="int8",inter_threads=1,intra_threads=3)
    for num in tasks:
        url=f"{BASE}{slug}/{num}"
        try:
            url,source_name,heading,source=source_work(args.cycle,num,url)
            translated=translate(source,tokenizer,translator)
            prefix="Глава" if args.cycle in CHAPTER_CYCLES else "Бесіда"
            e={"id":f"historical-{args.cycle}-{num}","title":f"{title}. {prefix} {num}","volume":f"Том {volume}","source":source_name,"url":url,"edition":EDITION,"license":"Суспільне надбання (історичний переклад)","language":"Українська","translation":"machine","translationModel":MODEL,"seriesBook":book,"number":num,"paragraphs":translated,"sourceSha256":hashlib.sha256("\n".join(source).encode()).hexdigest(),"sha256":hashlib.sha256("\n".join(translated).encode()).hexdigest()}
            e["originalAnchor"]={"heading":heading,"opening":source[:4]}
            e.update(make_refs(args.cycle,num,heading,source,book,abbr,cat))
            entries.append(e)
            print(args.cycle,num,"OK",len(translated),flush=True)
        except Exception as e:
            errors.append({"number":num,"url":url,"error":str(e)})
            print(args.cycle,num,"ERROR",str(e),flush=True)
        save()
    if errors:raise SystemExit("Partial cycle; consult report")
if __name__=="__main__":main()
