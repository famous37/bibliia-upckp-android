"""Keep published Ukrainian Chrysostom exegesis only. No new translations."""
import argparse,json,zipfile
from pathlib import Path
from collections import Counter
from audit_clean_corpus import audit,digest
from strict_commentary_refs import chapter_tables
from expand_patristic_index import expand

SOURCES={"Наша Парафія","Благовіст"}
CORE={"Бесіди на книгу Буття","Вісім слів на книгу Буття","Тлумачення псалмів","Бесіди на Євангеліє від Матфея","Бесіди на Послання до євреїв"}
NARRATIVE={"П’ять слів про Анну","Бесіди про Давида і Саула"}
# Individually selected Ukrainian works whose subject is a biblical passage.
# Keyed by stable ID, not merely incidental Scripture citations.
EXTRA={
"1ea92edd6ed0006341197d4f":"Тлумачення псалмів",
"1c62619379ac32d05e90df15":"Тлумачення псалмів",
"512612d78c9f54cefdc073a6":"Тлумачення псалмів",
"08f458efe105e5788f2cab0b":"Тлумачення псалмів",
"73859eb563cb74fef3436ed4":"Тлумачення псалмів",
"87ea5cfedd668ec28d98fdef":"Тлумачення псалмів",
"f2b173d8668e4e75ad72c7a2":"Тлумачення псалмів",
"6fe3fb980500d14d2f738094":"Тлумачення псалмів",
"2caf300f58d5d666fb217a4c":"Тлумачення псалмів",
"68d4881f52f740fb259259e5":"Тлумачення псалмів",
"ea9c8db4c0c597b59e7afb18":"Тлумачення псалмів",
"2902db0177322e4d7c55df15":"Тлумачення псалмів",
"6eb0b51b7ad82004ddf608d5":"Окремі тлумачення Євангелія",
"af074bfd6e36968e04af3b00":"Окремі тлумачення Євангелія",
"b2b09d2bd9bac030edc6dc0e":"Окремі тлумачення Євангелія",
"b5a7dca44a78a97a48ee9473":"Окремі тлумачення Євангелія",
"619cb9d8868c2954fc3c2a20":"Окремі тлумачення Євангелія",
"8c7fe1490e7ed5a2fee29575":"Окремі тлумачення Старого Завіту",
"cd5a6f0f86e96877ea6e2705":"Окремі тлумачення Євангелія",
"36141d6a2f5095792c447c88":"Окремі біблійні тлумачення",
}
def classify(e):
    if e.get("translation")=="machine" or e.get("id","").startswith("historical-") or e.get("translationModel"):return None,"machine"
    if e.get("language")!="Українська" or e.get("source") not in SOURCES:return None,"unverified-language-or-source"
    if e.get("editorialStatus")=="quarantined":return None,"quarantined"
    cycle=e.get("cycleTitle")
    if e.get("title","").startswith("Уривок із бесіди"):return None,"duplicate-excerpt"
    if e.get("seriesVerified") and cycle in CORE:return cycle,None
    if cycle in NARRATIVE:return cycle,None
    if e.get("url","").rstrip("/").rsplit("/",1)[-1].startswith("pro-lazarya-slovo-"):return "Сім слів про багача і Лазаря",None
    if e.get("id","").removeprefix("chrysostom-") in EXTRA:return EXTRA[e["id"].removeprefix("chrysostom-")],None
    return None,"non-exegesis-or-uncertain"
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--previous",type=Path,required=True)
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--report",type=Path,required=True)
    a=p.parse_args()
    with zipfile.ZipFile(a.previous) as z:pack=json.loads(z.read("assets/reader/data/offline-commentaries.json"))
    assert pack["authorId"]=="chrysostom" and len(pack["entries"])==867
    kept=[];removed=[]
    for e in pack["entries"]:
        assert digest(e["paragraphs"])==e["sha256"],e["id"]
        cycle,reason=classify(e)
        if reason:
            removed.append({"id":e["id"],"title":e["title"],"reason":reason})
            continue
        e["cycleTitle"]=cycle
        if cycle=="Сім слів про багача і Лазаря":
            ordinal=e["title"].rstrip(".").lower().replace("'", "’").split()[-1]
            assert ordinal in {"перше":1,"друге":2,"третє":3,"четверте":4,"п’яте":5,"шосте":6,"сьоме":7},(e["id"],e["title"])
            e["number"]={"перше":1,"друге":2,"третє":3,"четверте":4,"п’яте":5,"шосте":6,"сьоме":7}[ordinal]
        # Legacy Chrysostom records may omit authorId; the enclosing pack is authoritative.
        assert e.get('authorId') in (None,'chrysostom'),e['id']
        e['authorId']='chrysostom'
        kept.append(e)
    assert sum(e["reason"]=="machine" for e in removed)==406
    assert all(e.get("translation")!="machine" and e["language"]=="Українська" and e["source"] in SOURCES for e in kept)
    assert len(kept)+len(removed)==867
    assert len({e["sha256"] for e in kept})==len(kept)
    lazarus=[e["number"] for e in kept if e["cycleTitle"]=="Сім слів про багача і Лазаря"]
    assert sorted(lazarus)==list(range(1,8)),lazarus
    tables=chapter_tables()
    expanded=expand(kept,tables)
    assert all(e['authorId']=='chrysostom' for e in kept)
    assert any(e['seriesBook']==0 and any(r['book']==0 and r['chapter']==1 and r['first']<=22<=r['last'] for r in e['verseRanges']) for e in kept if e.get('seriesBook')==0), 'Genesis 1:22 missing from generated pack'
    report=audit(kept,tables)
    report['expanded_index']=expanded
    print('Expanded scripture index:',expanded)
    report.update(policy="published-ukrainian-exegesis-only",removed_counts=dict(Counter(e["reason"] for e in removed)),retained_cycles=dict(Counter(e["cycleTitle"] for e in kept)),removed=removed)
    pack["entries"]=kept
    pack["policy"]="published-ukrainian-exegesis-only"
    a.out.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print("Retained",len(kept),"published Ukrainian exegetical works; removed",len(removed),dict(Counter(e["reason"] for e in removed)))
if __name__=="__main__":main()
