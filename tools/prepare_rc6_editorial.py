"""RC6 incremental editorial audit, using the exact RC5 test APK.
Never mark machine or published-source text as fully collated without evidence.
"""
import argparse, hashlib, json, re, zipfile
from pathlib import Path
from audit_clean_corpus import audit, digest
from strict_commentary_refs import chapter_tables, expanded_ranges, PATTERNS

# Opening lemma independently confirmed in NPNF, and matched to the exact
# RC5 paragraph. These are direct exegesis references, not incidental citations.
DIRECT = {
    "historical-romans-1": ("d6267fcbbf2960a2a2b9c50b3ff86b43fad23a91cea77ec466d879efd8d53ce0",73,1,1,2,"https://www.newadvent.org/fathers/210201.htm"),
    "historical-phil-1": ("2379f20f54df67360110afaeae7f7e6439bbbb914a0772066f647a79d668ef1d",78,1,1,2,"https://www.newadvent.org/fathers/230201.htm"),
    "historical-tim2-1": ("949a7dac31257f16e79365d43f7ab0746a3e75273135a7d6f26278bb92a416b5",83,1,1,2,"https://www.newadvent.org/fathers/230701.htm"),
}
# Restore opening Scripture lemmas in the app's existing Filaret edition.
# Do not replace Scripture inside the author's prose or alter Bible assets.
FIX = {
    "historical-romans-1": "Рим. 1:1–2.",
    "historical-phil-1": "Флп. 1:1–2.",
    "historical-tim2-1": "2 Тим. 1:1–2.",
}
FLAG = re.compile(r"\b(?:Павел|Сосне|Сьвітих|сьвітих|анї|Введання|ТОЛКУВАННЯ|Ратоборство|ратоборство|Персонал)\b|[ЁёЫыЭэЪъ�✔]", re.I)
def sha(p): return hashlib.sha256(p.encode()).hexdigest()
def bible_quote(b,c,f,l,data):
    rows=json.loads((data/f"{b}.json").read_text(encoding="utf-8"))[c-1]["rows"]
    # Original Bible uses mixed Latin/Cyrillic i; normalize only the copied quote.
    return " ".join(row[1] for row in rows if isinstance(row[0],int) and f<=row[0]<=l).replace("i","і").replace("I","І")
def revise(e,tables,data):
    assert digest(e["paragraphs"])==e["sha256"]
    edits=[]
    if e["id"] in DIRECT:
        h,b,c,f,l,url=DIRECT[e["id"]]
        assert sha(e["paragraphs"][0])==h and e["seriesBook"]==b and e["number"]==1
        assert not e["verseRanges"]
        e["verseRanges"]=expanded_ranges((b,c,f,c,l,FIX[e["id"]]),tables)
        assert e["verseRanges"]
        e["referenceSource"]=url
        edits.append({"paragraph":1,"beforeSha256":h,"basis":"Filaret Bible; independent NPNF opening lemma","source":url})
        e["paragraphs"][0]=FIX[e["id"]]+" "+bible_quote(b,c,f,l,data)
    if e["id"]=="historical-titus-2":
        p=e["paragraphs"][0]
        old="як я тобі наказував: як я тобі наказував:"
        assert p.count(old)==1
        e["paragraphs"][0]=p.replace(old,"як я тобі наказував:")
        edits.append({"paragraph":1,"beforeSha256":sha(p),"basis":"Duplicate absent from Filaret Bible and NPNF","source":"https://www.newadvent.org/fathers/23082.htm"})
    if e["id"]=="historical-titus-5":
        p=e["paragraphs"][0]
        assert p.endswith("(Тит. 2:11–14).") and "Це говори" in p
        assert e["verseRanges"]==[{"book":84,"chapter":2,"first":11,"last":14,"evidence":"editorial-lemma","anchor":"Тит.2:11-14"}] or (len(e["verseRanges"])==1 and e["verseRanges"][0]["last"]==14)
        e["paragraphs"][0]=p.replace("(Тит. 2:11–14).","(Тит. 2:11–15).")
        e["verseRanges"]=expanded_ranges((84,2,11,2,15,"Тит. 2:11–15"),tables)
        e["referenceSource"]="https://www.newadvent.org/fathers/23085.htm"
        edits.append({"paragraph":1,"beforeSha256":sha(p),"basis":"NPNF directly expounds verse 15; Filaret verse numbering","source":e["referenceSource"]})
    if edits:
        e["preRC6Sha256"]=e["sha256"]
        e["sha256"]=digest(e["paragraphs"])
        e["rc6EditorialChanges"]=edits
    e["editorialStatus"]="pending-source-review"
    return edits
def review_entry(e):
    candidates=[];flags=[]
    # These are possible citations, not a direct-exegesis index. They are
    # deliberately excluded from the reader's verseRanges until reviewed.
    for n,p in enumerate(e["paragraphs"],1):
        hits=sorted(set(FLAG.findall(p)))
        if hits:flags.append({"paragraph":n,"flags":hits,"sha256":sha(p)})
        for b,pat in PATTERNS.items():
            for m in pat.finditer(p):
                candidates.append({"paragraph":n,"book":b,"citation":m.group(0),"classification":"unreviewed"})
    return {"id":e["id"],"title":e["title"],"url":e["url"],"source":e["source"],"edition":e.get("edition"),"sha256":e["sha256"],"sourceSha256":e.get("sourceSha256"),"status":"pending-source-review","translation":e.get("translation","published-source"),"paragraphs":len(e["paragraphs"]),"word_count":sum(len(p.split()) for p in e["paragraphs"]),"paragraphHashes":[sha(p) for p in e["paragraphs"]],"flagged_paragraphs":flags,"citation_candidates":candidates,"changes":e.get("rc6EditorialChanges",[])}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--previous",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--queue",type=Path,required=True)
    a=p.parse_args()
    with zipfile.ZipFile(a.previous) as z:
        pack=json.loads(z.read("assets/reader/data/offline-commentaries.json"))
    assert pack["authorId"]=="chrysostom" and len(pack["entries"])==867
    tables=chapter_tables(); data=a.out.parent
    entries=pack["entries"]
    edits=sum(len(revise(e,tables,data)) for e in entries)
    assert edits==5
    report=audit(entries,tables)
    queue=[review_entry(e) for e in entries]
    assert len(queue)==867 and report["unindexed"]==468
    report.update(test_only=True,fully_editorially_verified=False,semantic_review_required=True,review_queue_size=len(queue),rc6_edited_opening_paragraphs=edits,machine_review_pending=sum(e.get("translation")=="machine" for e in entries),published_source_review_pending=sum(e.get("translation")!="machine" for e in entries))
    a.out.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    a.queue.write_text(json.dumps(queue,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    print("RC6 incremental test:",report["works"],"works;",report["verse_indexed"],"verse indexed;",report["unindexed"],"unindexed;",edits,"opening corrections. Full review pending.")
if __name__=="__main__":main()
