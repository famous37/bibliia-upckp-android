"""Clean only identifiable web chrome; audit the actual offline corpus.
Preserve every work, textual footnotes, headings and doctrinal prose.
"""
import argparse, hashlib, json, re
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit
from strict_commentary_refs import chapter_tables, expanded_ranges, PATTERNS, first_lemma

NAV_HEAD=r"(?:Том\s+[ІIVXХ]+[.]?\s*(?:Книга\s+\d+[.]?\s*)?|(?:П’ять|Вісім)\s+слів\s+[^|]{1,55}[.]?\s*)?(?:Бесіда|Беседа|Слово|Глава|Післямова|Передмова|Том|Зміст|Содержание)"
NAV=re.compile(r"(?:^|(?<=[.!?])\s+)(?:"+NAV_HEAD+r"[^|]{0,140})?\s*\|\s*(?:Зміст|Содержание)\s*\|[^|]{0,180}$",re.I)
NAV_ANY=re.compile(r"\|\s*(?:Зміст|Содержание)\s*\|",re.I)
CLOSED=re.compile(r"(?:Коментарі закриті|Комментарии закрыты)[.!]?",re.I)
EDITOR=re.compile(r"\s*(?:Абзац[ыи]?\s+в\s+текст[еі]\s+[^.!?—–]{0,60}[.!]?\s*[-—–]\s*Редакц[іяи]+\s*[«\"“]?\s*Азбук[аи]\s+[Вв][еі]р[ыиі][»\"”]?)\s*[.]?$",re.I)
NUM_NAV=re.compile(r"^(?:Бесіда|Беседа|Глава|Слово)(?:\s+\d+){3,}\s*$",re.I)
ARROWS=re.compile(r"\[\s*↩\s*\]|^\s*[←→↑↓]+\s*|\s+[←→↑↓]+\s*$")
# Bibliographic series counts, not a claim of every surviving work.
EXPECTED={0:67,60:88,61:90,87:55,73:32,74:44,75:30,76:6,77:24,78:15,79:12,80:11,81:5,82:18,83:10,84:6,85:3,86:34,34:64}
NAMES={0:"Буття",60:"Іоана",61:"Матфея",87:"Діяння",73:"Римлян",74:"1 Коринф’ян",75:"2 Коринф’ян",76:"Галатів",77:"Ефесян",78:"Филип’ян",79:"Колосян",80:"1 Солунян",81:"2 Солунян",82:"1 Тимофія",83:"2 Тимофія",84:"Тита",85:"Филимона",86:"Євреїв",34:"Ісаї"}
def digest(ps):return hashlib.sha256("\n".join(ps).encode()).hexdigest()
def clean_paragraph(p):
    if NAV_ANY.search(p):
        # Actual residual footer variants verified in RC3. Preserve any
        # preceding author text and editorial footnote markers.
        tail=re.search(r"(?<=\.)\s+(?:\d+\s+)?(?:Бесіда\s+\d+\.|На слова:|Його ж слово про лагідність|На святу П[’']ятдесятницю|Дві молитви Іоана Золотоустого|Про терпіння, кінець цього віку)[^|]*\|\s*(?:Зміст|Содержание)\s*\|[^|]*$",p,re.I)
        if not tail:
            tail=re.search(r"(?<=[.!?])\s+\d+\s+Бесіда\s+\d+\.[^|]*\|\s*(?:Зміст|Содержание)\s*\|[^|]*$",p,re.I)
        if tail:p=p[:tail.start()].strip()
        else:
            p=NAV.sub("",p).strip()
            if NAV_ANY.search(p) and re.match(r"^(?:Псалом Давида про день восьмий|На решту із 50-го псалма|Бесіда па псалом 92|Порядок Божественної Літургії|Про нове воскресіння і про апостола Фому|Бесіда 3\.)",p) and len(p)<400:
                p=""
    if CLOSED.fullmatch(p) or NUM_NAV.fullmatch(p):return ""
    if re.fullmatch(r"(?:←\s*→|→\s*←|↑|↓|←|→)",p):return ""
    if re.fullmatch(r"(?:Умовляння|Слова|Бесіди|Глави):(?:\s+\d+){2,}",p,re.I):return ""
    p=EDITOR.sub("",p).strip()
    if re.fullmatch(r"Переклад\s+П\.\s*Юнгерова\s*[-—–]\s*Редакція\s*[«\"“]?\s*Азбуки\s+В[еі]р[иы][»\"”]?[.]?",p,re.I):return ""
    p=re.sub(r"\s*[-—–]\s*Редакція\s*[«\"“]?\s*Азбуки\s+В[еі]р[иы][»\"”]?[.]?$","",p,flags=re.I).strip()
    p=ARROWS.sub("",p).strip()
    return p
def apply_cleanup(e):
    before=e["paragraphs"]
    assert digest(before)==e["sha256"]
    after=[q for p in before if (q:=clean_paragraph(p))]
    assert after and all(after)
    if before!=after:e["preCleanupSha256"]=e["sha256"]
    e["paragraphs"]=after
    e["sha256"]=digest(after)
    return sum(p!=clean_paragraph(p) for p in before)
def add_explicit_toc(e,toc,tables):
    # Match the numbered cycle AND the start of the published lemma to an
    # independently published NPNF contents range; never infer intervening verses.
    b=e.get("seriesBook"); n=e.get("number")
    if not e.get("seriesVerified") or (b,n) not in toc:return False
    anchor,url=toc[(b,n)]
    if e["verseRanges"]:return False
    first=e["paragraphs"][:3]
    found=None
    for p in first:
        m=PATTERNS[b].match(p.strip())
        if m:found=(int(m[1]),int(m[2]));break
    if found!=(anchor[1],anchor[2]):return False
    ranges=expanded_ranges(anchor,tables)
    if not ranges:return False
    e["verseRanges"]=ranges
    e["referenceSource"]=url
    return True
def load_toc():
    from urllib.request import Request,urlopen
    from bs4 import BeautifulSoup
    result={}; failures=[]
    for book,code,name in ((60,"2401","John"),(74,"2201","1 Corinthians"),(75,"2202","2 Corinthians")):
        url=f"https://www.newadvent.org/fathers/{code}.htm"
        try:
            with urlopen(Request(url,headers={"User-Agent":"Bibliia-UPCKP/3.0 (bibliographic index)"}),timeout=25) as r:
                if urlsplit(r.geturl()).hostname not in ("www.newadvent.org","newadvent.org"):raise ValueError("Unexpected redirect")
                data=r.read(2*1024*1024+1)
            if len(data)>2*1024*1024:raise ValueError("Index too large")
            soup=BeautifulSoup(data,"html.parser")
            # The links and their immediate siblings are the explicit index.
            for a in soup.find_all("a",href=True):
                m=re.fullmatch(r"Homily\s+(\d+)",a.get_text(" ",strip=True),re.I)
                if not m:continue
                href=urlsplit(a["href"]).path
                if not re.fullmatch(r"(?:.*/)?"+code+r"\d{2}\.htm",href):continue
                if not isinstance(a.next_sibling,str):continue
                t=a.next_sibling.strip()
                v=re.fullmatch(re.escape(name)+r"\s+(\d+):(\d+)(?:[-–—](\d+)(?::(\d+))?)?",t)
                if not v:continue
                c,f=int(v[1]),int(v[2]);ec=int(v[3]) if v[4] else c;ev=int(v[4] or v[3] or f)
                result[(book,int(m[1]))]=((book,c,f,ec,ev,t),url)
        except Exception as ex:failures.append({"source":url,"error":str(ex)})
    return result,failures
def audit(entries,tables):
    seen=set();counts=Counter();numbered={b:set() for b in EXPECTED};duplicates=[];unverified=[]
    for e in entries:
        assert e["id"] not in seen;seen.add(e["id"])
        assert digest(e["paragraphs"])==e["sha256"]
        assert not any(NAV_ANY.search(p) or CLOSED.fullmatch(p) or NUM_NAV.fullmatch(p) for p in e["paragraphs"]),e["id"]
        assert e["referenceSchema"]==1
        for r in e["verseRanges"]:
            b,c,f,l=r["book"],r["chapter"],r["first"],r["last"]
            assert r["evidence"]=="editorial-lemma" and r["anchor"]
            assert 1<=c<=len(tables[b]) and 1<=f<=l and set(range(f,l+1))<=tables[b][c-1],e["id"]
            counts[b]+=1
        if cr:=e.get("chapterReference"):
            assert cr["evidence"]=="explicit-heading" and 1<=cr["chapter"]<=len(tables[cr["book"]])
        b,n=e.get("seriesBook"),e.get("number")
        if e.get("seriesVerified") and b in numbered and isinstance(n,int):
            if b!=0 or e["cycleTitle"]=="Бесіди на книгу Буття":
                if n in numbered[b]:duplicates.append({"book":b,"number":n,"id":e["id"]})
                numbered[b].add(n)
        if not e["verseRanges"] and not e.get("chapterReference"):unverified.append(e["id"])
    cycles=[{"book":b,"name":NAMES[b],"expected":total,"present":len(numbered[b]&set(range(1,total+1))),"missing":sorted(set(range(1,total+1))-numbered[b])} for b,total in EXPECTED.items()]
    assert len(unverified)==sum(not e["verseRanges"] and not e.get("chapterReference") for e in entries)
    return {"works":len(entries),"verse_indexed":sum(bool(e["verseRanges"]) for e in entries),"chapter_indexed":sum(bool(e.get("chapterReference")) for e in entries),"unindexed":len(unverified),"ranges_per_book":dict(counts),"cycles":cycles,"duplicate_numbers":duplicates,"complete_numbered_cycles":all(not c["missing"] for c in cycles),"unindexed_ids":unverified}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--pack",type=Path,required=True);p.add_argument("--report",type=Path,required=True);p.add_argument("--toc",action="store_true")
    a=p.parse_args();d=json.loads(a.pack.read_text(encoding="utf-8"));tables=chapter_tables()
    toc,failures=load_toc() if a.toc else ({},[])
    cleaned=added=0
    for e in d["entries"]:
        cleaned+=apply_cleanup(e)
        # Correct the one misspelled ordinal after verifying its exact original URL and title.
        if e["source"]=="Наша Парафія" and e["volume"]=="Том IV, книга 1" and urlsplit(e["url"]).path.endswith("/besida-dvadtsyat-persha") and e["title"].rstrip(".")=="Бесіда двадцята перша":
            e.update(seriesBook=0,seriesVerified=True,number=21,cycleTitle="Бесіди на книгу Буття")
            if not e["verseRanges"]:e["verseRanges"]=expanded_ranges(first_lemma(e["title"],e["paragraphs"],0),tables)
        added+=add_explicit_toc(e,toc,tables)
    report=audit(d["entries"],tables)
    report.update(changed_paragraphs=cleaned,additional_explicit_indexed_works=added,toc_failures=failures)
    a.pack.write_text(json.dumps(d,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in report.items() if k not in ("unindexed_ids","duplicate_numbers")},ensure_ascii=False))
if __name__=="__main__":main()
