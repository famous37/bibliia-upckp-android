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
TITUS_REVISIONS=json.loads("[[1,0,\"a1f6f0282ce2e265bb471da5cad88d47defe0508cc681dd7f4861459bbb98deb\",\"7bd67aae571331c57a741629ea8a351ae285c96270d410f73275ae1c6b58b5d7\",\"Тлумачення на Послання до Тита\"],[1,1,\"7087808720f4d74f028c2235bebfb4cced219512c307ef0e3e5a65266dfdcd54\",\"3bd684882fd05da6739d6c8ef8ccf5047b758e5f8448ef6800e7a02a94c5e2d5\",\"«Павло, раб Божий і апостол Ісуса Христа, за вірою обранців Божих і пізнанням істини, [що належить] до благочестя, у надії вічного життя, яке обіцяв незмінний у Своєму слові Бог ще перед вічними віками, а свого часу явив Своє слово у проповіді, довіреній мені за велінням Спасителя нашого, Бога, — Титові, істинному синові за спільною вірою: благодать, милість і мир від Бога Отця і Господа Ісуса Христа, Спасителя нашого» (Тит. 1:1–4).\"],[1,2,\"5a45cf0dae67af9daedbdc9fb34de9a6fda65032ceed907bfb925a8aa130a27d\",\"e93e6314d9928683274e528a61e84bea975183a9a95a101364aaa045dd8ff76a\",\"Час написання послання. — Яким є пізнання істини через віру. — Слід проповідувати з дерзновенням. — Обов’язки й труднощі єпископського служіння.\"],[2,0,\"75005a63a4f79c1f04004c978b68adcb3204d392eb8923502d2acca0ad2db974\",\"1dfcc9ed4a62138e48384cb25fee86282119c582fbfba05af561369a589f1b88\",\"«Для того я залишив тебе на Криті, щоб ти довершив незакінчене й поставив у всіх містах пресвітерів, як я тобі наказував: як я тобі наказував: якщо хто непорочний, чоловік однієї дружини, має вірних дітей, яких не звинувачують у розпусті чи непокорі» (Тит. 1:5–6).\"],[2,1,\"431ffceab601a4aab995b583dec4333eb80c189aa492c3a38b7cac13e0108f13\",\"b4a1548f3ae391f91edbbc3ac04e5ce7ac73eb5526f391547348643204e7b565\",\"Труди апостолів. — Обов’язок пастиря. — Павло зробив більше, ніж Платон. — Людині важко знехтувати славою і честю. — Не слід шукати почестей у цьому житті.\"],[3,0,\"c9ebf3764ff5a4457fd0b1a2e48b963be69ac447d1aa41f5724f17b4e9e2181b\",\"5424c0c66cd409e4d60ba65f6248659c2803f541b0c8dce8c05f9c3efa0d5ce5\",\"«Один із них, їхній власний поет, сказав: “Критяни завжди брехуни, злі звірі, ліниві утроби”. Це свідчення справедливе. Тому викривай їх суворо, щоб вони були здорові у вірі, не прислухаючись до юдейських байок і постанов людей, які відвертаються від істини» (Тит. 1:12–14).\"],[3,1,\"036bf032b096aa56a03dd24eaa9c5b12d1749640445c9a7e52b9913ff1ee0deb\",\"15fbc3a16692ccb5a3fca78e2bff818017421b0cfa5c39a484dcfc35f30e701b\",\"Пояснення слів Павла і його посилань на язичницьких письменників. — Чому волхвів вела зоря. — Способи викриття й виправлення. — Про чисте й нечисте. — Гріх є нечистотою, якої слід уникати.\"],[4,0,\"5e7c971604413d0324967da9ed5b5866337ac345a70e148dc513b3c933a6fe05\",\"bdf466ca4396894422deefe88b51494eb6856f007b54b495323f7e504e1765ae\",\"«Щоб літні чоловіки були пильні, поважні, цнотливі, здорові у вірі, у любові, у терпінні; щоб і літні жінки вдягалися так, як личить святим, не були наклепницями, не поневолювалися пияцтвом, навчали добра; щоб наставляли молодих жінок любити чоловіків, любити дітей, бути цнотливими, чистими, дбайливими про дім, добрими, покірними своїм чоловікам, щоб не зневажалося слово Боже» (Тит. 2:2–5).\"],[4,1,\"8690d3d1ff27fde327656ea81668afe8c52c660749970a11ee54713ab1447c6e\",\"25b36466b23a761bdf40ee37985f50fc24e499cb1631bb1de7324804ac1e2a72\",\"Недоліки старості. — Згода подружжя — велике благо. — Риси доброго слуги. — Йосиф у Єгипті. — Добрі звичаї приваблюють.\"],[5,0,\"ad99e9c7b92f5d83ec8d1c280200f9880e089f97d8f7a2ef06a2fbe52dc3a275\",\"905e884b1fa9bb251ee08d7e1757fe1d3e9dc4a8d4c8431ed2717df4242a2f5a\",\"«Бо явилася благодать Божа, спасительна для всіх людей, яка навчає нас, щоб ми, відкинувши нечестя і світські пожадання, цнотливо, праведно й благочестиво жили в нинішньому віці, очікуючи блаженної надії та явлення слави великого Бога і Спасителя нашого Ісуса Христа, Який віддав Себе за нас, щоб визволити нас від усякого беззаконня й очистити Собі особливий народ, ревний до добрих діл. Це говори, умовляй і викривай з усією владою, щоб ніхто не нехтував тобою» (Тит. 2:11–14).\"],[5,1,\"bac54a8f9d33e9bf818e8afa0ecbd5ecba5767e016b08f7dfe13af4524ab0857\",\"cafb9f31e6c0b6be1f4da617b1efff14d0edb232fbe51d07382d85f65b32a595\",\"Дієвість благодаті Божої. — У чому полягають світські пожадання. — Шкода користолюбства. — Проти тих, хто говорить, ніби Син менший за Отця. — Треба утримуватися від докорів. — Історія Андрогея.\"],[6,0,\"735d5bad52f7c85bd935b7b74108cc5838f725b567e1ab7c92029807e1dbc966\",\"ec2b724a91b1d3048a3c0d5c6285ea0e4555710b3be5e8a3f757b8a3f1312bb6\",\"«І я бажаю, щоб ти це утверджував, аби ті, хто увірував у Бога, старалися бути ревними до добрих діл: це добре й корисне людям. Нерозумних же змагань і родоводів, і суперечок [1], і чвар про закон уникай, бо вони безкорисні й марні. Від єретика після першого й другого напоумлення відвертайся, знаючи, що такий розбестився й грішить, сам себе засудивши» (Тит. 3:8–11).\"],[6,1,\"3b8377d23b45b7d83fcd24375f82056404579da022e8ae4e375dc781770a838a\",\"8e1741743241e4562a157459673a17e7917afabd036b047a718aa1b51a06f04b\",\"Слід уникати суперечок із єретиками. — Треба дбайливо відшукувати бідних. — Той, хто подає милостиню, здобуває більше, ніж той, хто її приймає. — Тісний шлях. — Багатство є терням. — Слід терпеливо переносити скорботи. — Історія двох мучеників.\"]]")
def polish(e):
    if e.get("translation")!="machine":return 0
    before=e["paragraphs"][:]
    after=[HEADINGS.get(p.strip(),p) for p in before]
    reviewed=[]
    for n,i,translated_sha,source_sha,revised in TITUS_REVISIONS:
        if e["id"]!=f"historical-titus-{n}":continue
        original=e["originalAnchor"]["opening"][i]
        assert hashlib.sha256(original.encode()).hexdigest()==source_sha
        assert hashlib.sha256(before[i].encode()).hexdigest()==translated_sha
        after[i]=revised;reviewed.append(i+1)
    if reviewed:e["sourceComparedParagraphs"]=reviewed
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
            queue.append({"id":e["id"],"title":e["title"],"source":e["source"],"url":e["url"],"sha256":e["sha256"],"sourceSha256":e.get("sourceSha256"),"status":e["editorialStatus"],"paragraphs":len(e["paragraphs"]),"word_count":sum(len(p.split()) for p in e["paragraphs"]),"source_compared_paragraphs":e.get("sourceComparedParagraphs",[]),"flagged_paragraphs":issues})
    visible=[e for e in entries.values() if e.get("editorialStatus")!="quarantined"]
    report=audit(visible,tables)
    report.update({"test_only":True,"all_entries":len(entries),"new_translations":new,"quarantined":len(entries)-len(visible),"machine_review_pending":sum(e.get("translation")=="machine" for e in visible),"fully_editorially_verified":False,"editorial_paragraph_corrections":edited,"source_compared_paragraphs":sum(len(e.get("sourceComparedParagraphs",[])) for e in visible),"checkpoint_reports":reports,"semantic_review_required":True,"bible_unchanged":True})
    # Preserve rejected source record separately in the audit package, not reader data.
    pack["entries"]=visible
    a.out.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    a.queue.write_text(json.dumps(queue,ensure_ascii=False,indent=2),encoding="utf-8")
    a.report.with_name("quarantined-source-records.json").write_text(json.dumps([wrong],ensure_ascii=False,indent=2),encoding="utf-8")
    print("RC5 test corpus:",len(visible),"readable;",new,"new;",report["machine_review_pending"],"machine translations pending review",flush=True)
if __name__=="__main__":main()
