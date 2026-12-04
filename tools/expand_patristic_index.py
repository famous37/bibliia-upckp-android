"""Index explicit internal scripture citations without promoting incidental mentions to exegesis."""
import json
import re
from collections import Counter
from strict_commentary_refs import PATTERNS, expanded_ranges

# Verified against Homily VII, Ukrainian edition, Nasha Parafiia.
# The homily's opening lemma covers 20–21; its exposition explicitly continues to 22–25.
GENESIS_SEVEN = "besida-soma"
def internal_refs(e,tables):
    # Only the actual exegetical cycle's book, and only explicit parenthetical citations.
    b=e.get("seriesBook")
    if not e.get("seriesVerified") or b not in PATTERNS:
        return []
    out=[]
    for i,p in enumerate(e["paragraphs"]):
        for m in PATTERNS[b].finditer(p):
            # No bare numbers, incomplete citations, or mixed-reference parentheses.
            if not re.search(r"\(\s*$",p[:m.start()]) or not re.match(r"\s*\)",p[m.end():]):
                continue
            c,v=int(m[1]),int(m[2])
            ec,ev=(int(m[3]),int(m[4])) if m[4] else (c,int(m[3] or v))
            for rr in expanded_ranges((b,c,v,ec,ev,m.group(0)),tables):
                rr["evidence"]="explicit-citation"
                rr["paragraph"]=i
                out.append(rr)
    return list({(r["book"],r["chapter"],r["first"],r["last"],r["paragraph"]):r for r in out}.values())

def expand(entries,tables):
    counts=Counter()
    for e in entries:
        refs=internal_refs(e,tables)
        e["biblicalParallels"]=refs
        counts["parallel_ranges"]+=len(refs)
        counts["works_with_parallels"]+=bool(refs)
        if (e.get("seriesBook")==0 and e.get("seriesVerified") and e.get("volume")=="Том IV, книга 1"
                and e.get("url","").rstrip("/").endswith("/"+GENESIS_SEVEN)):
            # Explicitly reviewed passages in Homily VII, never inferred from adjacent anchors.
            # Require the exact citation to occur in the packaged Ukrainian text.
            for verse in (22,23,24,25):
                candidates=[r for r in refs if r["chapter"]==1 and r["first"]<=verse<=r["last"]]
                if not candidates:
                    raise ValueError(f"Verified Homily VII reference missing in packaged text: Genesis 1:{verse}")
                r=min(candidates,key=lambda x:(x["last"]-x["first"],x["paragraph"]))
                rr={k:r[k] for k in ("book","chapter","anchor")}
                rr.update(first=verse,last=verse,evidence="editorial-lemma")
                if not any(x["book"]==0 and x["chapter"]==1 and x["first"]<=verse<=x["last"] for x in e["verseRanges"]):
                    e["verseRanges"].append(rr)
                    counts["reviewed_direct_verses"]+=1
            counts["reviewed_homily"]+=1
    assert counts["reviewed_homily"]==1,counts
    assert counts["parallel_ranges"]>0,counts
    return dict(counts)

def self_test():
    tables={0:[set(range(1,32))],61:[set(range(1,26))]}
    e={"seriesBook":0,"seriesVerified":True,"paragraphs":["Текст (Бут. 1, 22).","Порівняй Бут. 1, 24.","Текст (Мф. 1, 2).","Текст (Бут. 1, 21–22).","Текст (Бут. 1, 32).","Текст (Бут. 1, 22; Мф. 1, 2)."]}
    assert [(r["first"],r["last"],r["paragraph"]) for r in internal_refs(e,tables)]==[(22,22,0),(21,22,3)]
    assert not internal_refs(dict(e,seriesVerified=False),tables)
if __name__=="__main__":
    self_test()
