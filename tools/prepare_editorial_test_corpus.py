"""Prepare a test-only corpus from verified RC4 and translation checkpoints.
Never certify machine translations as reviewed. Keep a review queue tied to
immutable paragraph hashes. Do not modify Bible text or infer missing verses.
"""
import argparse, hashlib, json, re, zipfile
from pathlib import Path
from collections import Counter
from strict_commentary_refs import chapter_tables, reindex, expanded_ranges, explicit_lemma
from audit_clean_corpus import audit, apply_cleanup, digest, EXPECTED, NAMES
from translate_chrysostom_cycles import CYCLES
ALLOWED_SOURCES={"Правмир","My Studies","Азбука віри","Наша Парафія","Благовіст"}
QUARANTINE_ID="chrysostom-c90d2afc9ed428974e686cea"
# Only unambiguous, standalone headings identified against actual source.
HEADINGS={"ТОЛКУВАННЯ НА СЛУХАННЯ ДО ТИТУ":"Тлумачення на Послання до Тита",
          "ВВЕДАННЯ. БІСЕДА 1":"Вступ. Бесіда 1"}
SUSPICIOUS=re.compile(r"\b(?:Павел|Сосне|Сьвітих|сьвітих|анї|Введання|ВВЕДАННЯ|ТОЛКУВАННЯ|Ратоборство|ратоборство|Персонал)\b|[\u0401\u0451\u042b\u044b\u042d\u044d\u042a\u044a]|\ufffd|[✔]",re.U)
def validate(e):
    assert e.get("source") in ALLOWED_SOURCES,e.get("source")
    assert isinstance(e.get("paragraphs"),list) and e["paragraphs"] and all(isinstance(p,str) and p.strip() for p in e["paragraphs"])
    assert digest(e["paragraphs"])==e["sha256"],e["id"]
def verified_heading_anchor(e,tables):
    # The original heading or first opening citation, never the translated prose.
    original=e.get("originalAnchor")
    if not isinstance(original,dict):return []
    heading=original.get("heading","")
    opening=original.get("opening",[])
    book=e.get("seriesBook")
    for p in [heading,*opening[:3]]:
        if not isinstance(p,str):break
        p=p.strip()
        if re.fullmatch(r"(?:Беседа|Глава)\s+\d+\.?",p,re.I):continue
        if re.fullmatch(r"(?:ТОЛКОВАНИЕ НА ПОСЛАНИЕ К ТИТУ|ВВЕДЕНИЕ\.?\s*БЕСЕДА\s+1)",p,re.I):continue
        if re.match(r"^\d+\.\s",p):break
        # Normalize unambiguous reference punctuation only, not the original text.
        normalized=p.replace("\u2009"," ").replace("\u00ad","")
        normalized=re.sub(r"(\d)\s*:\s*(\d+)\s*,\s*(\d+)(?=\s*\))",lambda m:m[0].replace(",", "-") if int(m[3])==int(m[2])+1 else m[0],normalized)
        a=explicit_lemma(normalized,book)
        if a:return expanded_ranges(a,tables)
        if p==heading:continue
        break
    return []
def polish(e):
    if e.get("translation")!="machine":return 0
    before=e["paragraphs"][:]
    after=[HEADINGS.get(p.strip(),p) for p in before]
    if before!=after:
        e["preEditorialSha256"]=e["sha256"]
        e["paragraphs"]=after;e["sha256"]=digest(after)
    e["editorialStatus"]="pending-source-review"
    return sum(a!=b for a,b in zip(before,after))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--previous",type=Path,required=True);p.add_argument("--checkpoints",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--queue",type=Path,required=True)
    a=p.parse_args()
    with zipfile.ZipFile(a.previous) as z:
        pack=json.loads(z.read("assets/reader/data/offline-commentaries.json"))
    assert pack["schema"]==1 and pack["authorId"]=="chrysostom"
    tables=chapter_tables()
    entries={}
    for e in pack["entries"]:
        validate(e);assert e["id"] not in entries;entries[e["id"]]=e
    assert len(entries)==806
    reports=[];new=0
    for path in sorted(a.checkpoints.rglob("*.json")):
        cp=json.loads(path.read_text(encoding="utf-8"));cycle=cp["cycle"];spec=CYCLES[cycle]
        assert cp["schema"]==1 and cp["authorId"]=="chrysostom" and cp["expected"]==spec[3]
        numbers=set()
        for e in cp["entries"]:
            validate(e);n=e["number"]
            assert 1<=n<=spec[3] and n not in numbers and e["seriesBook"]==spec[0] and e["id"]==f"historical-{cycle}-{n}"
            assert e.get("translation")=="machine" and e.get("sourceSha256")
            numbers.add(n)
            if e["id"] in entries:
                assert e["sha256"]==entries[e["id"]]["sha256"],"Conflicting translation checkpoint"
                continue
            assert not any(x.get("seriesVerified") and x.get("seriesBook")==spec[0] and x.get("number")==n for x in entries.values()),"Duplicate numbered work"
            reindex(e,tables)
            if not e["verseRanges"]:e["verseRanges"]=verified_heading_anchor(e,tables)
            apply_cleanup(e)
            entries[e["id"]]=e;new+=1
        reports.append({"cycle":cycle,"received":sorted(numbers),"errors":cp["errors"]})
    assert new>=62
    # Ukrainian site contains the text of the third homily under the second title.
    # Preserve the erroneous record, but exclude it from the public reading index.
    wrong=entries[QUARANTINE_ID];right=entries["chrysostom-2caf300f58d5d666fb217a4c"]
    assert wrong["sha256"]==right["sha256"]
    wrong["editorialStatus"]="quarantined"
    wrong["editorialReason"]="Duplicate of homily 3; source title and text disagree."
    wrong["verseRanges"]=[];wrong.pop("chapterReference",None)
    wrong["replacementSource"]="https://lib.pravmir.ru/library/readbook/1071"
    # Do not silently rewrite authorial material or source Bible quotations.
    edited=0;queue=[]
    for e in entries.values():
        edited+=polish(e)
        validate(e)
        if e.get("translation")=="machine" or e.get("editorialStatus")=="quarantined":
            issues=[]
            for i,p in enumerate(e["paragraphs"]):
                hits=sorted(set(SUSPICIOUS.findall(p)))
                if hits:issues.append({"paragraph":i+1,"flags":hits[:12]})
            queue.append({"id":e["id"],"title":e["title"],"source":e["source"],"url":e["url"],"sha256":e["sha256"],"sourceSha256":e.get("sourceSha256"),"status":e["editorialStatus"],"paragraphs":len(e["paragraphs"]),"word_count":sum(len(p.split()) for p in e["paragraphs"]),"flagged_paragraphs":issues})
    visible=[e for e in entries.values() if e.get("editorialStatus")!="quarantined"]
    report=audit(visible,tables)
    report.update({"test_only":True,"all_entries":len(entries),"new_translations":new,"quarantined":len(entries)-len(visible),"machine_review_pending":sum(e.get("translation")=="machine" for e in visible),"fully_editorially_verified":False,"heading_corrections":edited,"checkpoint_reports":reports,"semantic_review_required":True,"bible_unchanged":True})
    # Preserve rejected source record separately in the audit package, not reader data.
    pack["entries"]=visible
    a.out.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    a.queue.write_text(json.dumps(queue,ensure_ascii=False,indent=2),encoding="utf-8")
    a.report.with_name("quarantined-source-records.json").write_text(json.dumps([wrong],ensure_ascii=False,indent=2),encoding="utf-8")
    print("RC5 test corpus:",len(visible),"readable;",new,"new;",report["machine_review_pending"],"machine translations pending review",flush=True)
if __name__=="__main__":main()
