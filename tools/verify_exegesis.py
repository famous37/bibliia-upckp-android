"""Validate both bundled author corpora against the actual Filaret verse IDs.
Do not manufacture references or alter published doctrinal prose.
"""
import json,re
from collections import Counter
from audit_clean_corpus import digest,NAV_ANY,CLOSED,NUM_NAV

def verify(data,theophylact):
    catalog={b["id"]:b for b in json.loads((data/"catalog.json").read_text(encoding="utf-8"))}
    tables={}
    def verses(book,chapter):
        assert book in catalog and 1<=chapter<=catalog[book]["count"],(book,chapter)
        if book not in tables:
            rows=json.loads((data/f"{book}.json").read_text(encoding="utf-8"))
            tables[book]={c["n"]:{v for v,_ in c["rows"] if type(v) is int and v>0} for c in rows}
        return tables[book][chapter]
    chrys=json.loads((data/"offline-commentaries.json").read_text(encoding="utf-8"))["entries"]
    seen=set(); stats=Counter(); coverage={}; review=[]
    for e in chrys+theophylact:
        eid=e["id"]; author=e.get("authorId","chrysostom"); ps=e["paragraphs"]
        assert eid not in seen,eid
        seen.add(eid)
        assert ps and all(isinstance(p,str) and p.strip() for p in ps),eid
        assert digest(ps)==e["sha256"],eid
        assert e["language"]=="Українська" and e.get("translation")!="machine" and not e.get("translationModel"),eid
        assert e.get("referenceSchema")==1,eid
        for i,p in enumerate(ps):
            assert not (NAV_ANY.search(p) or CLOSED.fullmatch(p) or NUM_NAV.fullmatch(p)),(eid,i)
            if "\ufffd" in p or re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]",p):
                review.append({"id":eid,"paragraph":i+1,"reason":"encoding-control"})
        ranges=e.get("verseRanges",[])
        for r in ranges:
            b,c,f,l=(r[k] for k in ("book","chapter","first","last"))
            assert all(type(x) is int for x in (b,c,f,l)) and 1<=f<=l,(eid,r)
            assert r["evidence"]=="editorial-lemma" and r["anchor"].strip(),(eid,r)
            assert set(range(f,l+1))<=verses(b,c),(eid,r)
            coverage.setdefault((author,b,c),set()).update(range(f,l+1))
        cr=e.get("chapterReference")
        if cr:
            assert cr["evidence"]=="explicit-heading" and verses(cr["book"],cr["chapter"]),(eid,cr)
        if author=="theophylact":
            previous=0; flattened=[]
            for s in e["verseSections"]:
                a,z=s["start"],s["end"]
                assert type(a) is int and type(z) is int and previous<=a<z<=len(ps),(eid,s)
                assert s["ranges"],eid
                for r in s["ranges"]:
                    assert cr and (r["book"],r["chapter"])==(cr["book"],cr["chapter"]),(eid,r)
                    assert any(p.startswith(r["anchor"]) for p in ps[a:z]),(eid,r)
                flattened.extend(s["ranges"]);previous=z
            assert flattened==ranges,eid
        stats[author+"_works"]+=1
        stats[author+"_ranges"]+=len(ranges)
        stats[author+"_unindexed_works"]+=int(not ranges and not cr)
    for (author,b,c),v in coverage.items():stats[author+"_unique_indexed_verses"]+=len(v)
    return {"counts":dict(stats),"encoding_review":review,"note":"Structural verification is not a line-by-line comparison with printed editions."}
