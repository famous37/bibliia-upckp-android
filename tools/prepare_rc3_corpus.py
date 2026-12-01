"""Merge only validated offline texts from the prior APK and completed retry checkpoints."""
import argparse, hashlib, json, zipfile
from pathlib import Path
from urllib.parse import urlsplit
from collections import Counter

def validate(e):
    assert isinstance(e["id"],str) and e["id"]
    assert e["title"] and e["edition"] and e["license"]
    assert isinstance(e["paragraphs"],list) and e["paragraphs"] and all(isinstance(p,str) and p.strip() for p in e["paragraphs"])
    assert hashlib.sha256("\n".join(e["paragraphs"]).encode()).hexdigest()==e["sha256"]
    u=urlsplit(e["url"])
    assert u.scheme=="https" and u.hostname in {"parafia.org.ua","blagovist.info","azbyka.ru","azbyka.org"} and not u.username and not u.password
    if e.get("translation")=="machine":assert e["sourceSha256"] and e["language"]=="Українська"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--apk",type=Path,required=True)
    p.add_argument("--checkpoints",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    with zipfile.ZipFile(a.apk) as z:
        pack=json.loads(z.read("assets/reader/data/offline-commentaries.json"))
    assert pack["schema"]==1 and pack["authorId"]=="chrysostom"
    entries={}
    for e in pack["entries"]:
        validate(e)
        assert e["id"] not in entries
        entries[e["id"]]=e
    assert len(entries)>=740 and sum(e.get("translation")!="machine" for e in entries.values())>=462
    old_count=len(entries);conflicts=[];retry_reports=[]
    for path in sorted(a.checkpoints.rglob("*.json")):
        doc=json.loads(path.read_text(encoding="utf-8"))
        assert doc["schema"]==1 and doc["authorId"]=="chrysostom" and path.stem==doc["cycle"]
        for e in doc["entries"]:
            validate(e)
            assert e["translation"]=="machine" and e["id"]==f"historical-{doc['cycle']}-{e['number']}"
            old=entries.get(e["id"])
            if old and old.get("sourceSha256")!=e["sourceSha256"]:
                conflicts.append(e["id"]);continue
            entries[e["id"]]=e
        retry_reports.append({"cycle":doc["cycle"],"expected":doc["expected"],"retained":doc["retained"],"translated":[e["number"] for e in doc["entries"]],"errors":doc["errors"]})
    pack["entries"]=list(entries.values())
    assert len(entries)>=old_count
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    report={"prior_works":old_count,"total_works":len(entries),"native_works":sum(e.get("translation")!="machine" for e in entries.values()),"translation_conflicts":conflicts,"retry_cycles":retry_reports}
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Merged corpus:",len(entries),"works; preserved:",old_count,flush=True)
if __name__=="__main__":main()
