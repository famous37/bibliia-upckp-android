"""Annotate explicit lemmata and matching scripture quotations without rewriting text."""
import json,re,unicodedata
from pathlib import Path
from collections import Counter
ROOT=Path("app/src/main/assets/reader/data")
TOKEN=re.compile(r"[\w’ʼ'\u0301]+",re.UNICODE)
QUOTED=re.compile(r"«([^«»\n]+)»|“([^“”\n]+)”|„([^„“\n]+)“|\"([^\"\n]+)\"")
def norm(w):
    return "".join(c for c in unicodedata.normalize("NFD",w.casefold()) if unicodedata.category(c)!="Mn").replace("’","").replace("ʼ","").replace("'","")
def tokens(s):return [norm(m.group()) for m in TOKEN.finditer(s)]
def utf16(s):return len(s.encode("utf-16-le"))//2
def main():
    catalog=json.loads((ROOT/"catalog.json").read_text(encoding="utf-8"))
    grams=set()
    for b in catalog:
        if b["section"]=="app":continue
        for c in json.loads((ROOT/f'{b["id"]}.json').read_text(encoding="utf-8")):
            for v,t in c["rows"]:
                if v<=0:continue
                w=tokens(t)
                grams.update(tuple(w[i:i+5]) for i in range(len(w)-4))
    counts=Counter()
    for name in ("offline-commentaries.json","theophylact-commentaries.json"):
        path=ROOT/name;pack=json.loads(path.read_text(encoding="utf-8"))
        for e in pack["entries"]:
            spans={}
            for i,p in enumerate(e["paragraphs"]):
                intervals=[]
                if e.get("authorId")=="theophylact":
                    for sec in e.get("verseSections",[]):
                        if sec["start"]<=i<sec["end"] and any(p.startswith(r["anchor"]) for r in sec["ranges"]):
                            intervals.append((0,len(p)));break
                if not intervals:
                    for m in QUOTED.finditer(p):
                        w=tokens(next(g for g in m.groups() if g is not None))
                        if len(w)>=5 and sum(tuple(w[j:j+5]) in grams for j in range(len(w)-4))>=max(1,(len(w)-4)*0.8):
                            intervals.append(m.span())
                if intervals:
                    spans[str(i)]=[[utf16(p[:a]),utf16(p[:z])] for a,z in intervals]
                    counts[name]+=len(intervals)
            if spans:e["quoteSpans"]=spans
            else:e.pop("quoteSpans",None)
        path.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    print("Scripture quote spans:",dict(counts))
if __name__=="__main__":main()
