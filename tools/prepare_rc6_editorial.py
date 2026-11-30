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
# Source-checked corrections to the body, not just the opening lemma.
# SPb theological academy edition, volume XI.2; NPNF homily 1.
TITUS1_BODY = {
    3: ("b3404990f03ad37234f23a35772a3a481f9e39ae4b8a4ba3225521d749a5db6b", [
        ("Апостол не зодягнув би цього чоловіка права єпископами", "Апостол не наділив би цього чоловіка правом суду над стількома єпископами"),
        ("Не дивуйся, що він вкорочує цілий народ.", "Не дивуйся, що він докоряє цілому народові."),
        ("Це не говорить їм про роздратування, а про любов.", "Це сказано не з роздратування, а з любові."),
        ("Коли б він робив це для своїх користолюбців, то справедливо осудив би його.", "Якби він робив це задля власної вигоди, його можна було б справедливо осудити."),
        ("І раз у раз докоряв письменників та Фарисеїв, та не за себе, а тим, що нищили всїх инших.", "І Христос неодноразово докоряв книжникам і фарисеям, не за Себе, а тому, що вони губили всіх інших."),
        ("Зайди прийти до мене", "Поспіши прийти до мене"),
        ("як байдуже він вживає ці вирази", "як однаково він уживає ці вислови"),
        ("Він — винний і цього мого характеру", "Він — причина й цієї моєї якості"),
        ("Спочатку ми досягли успіху, а потім пізнали; спочатку — познані, а потім досягли; Спочатку були покликані, а потім послухалися.", "Спочатку нас було осягнуто, а потім ми пізнали; спочатку нас було пізнано, а потім ми осягнули; спочатку нас було покликано, а потім ми послухалися."),
    ]),
    4: ("a6707550680037d27ae72c8560e9d354e8be64a46bbba26b1d192741045d27db", [
        ("[відношн до добрості", "[що належить] до благочестя"),
        ("Бог бажає нагородити нас.", "Бог бажає увінчати нас."),
        ("Бачиш, як найпослухливіший у вступі на добро дїла Божі; і все все воно виявляється в основному таким, заохочуючи до найбільших трудів і найбільш сьвятих (Тита), і учеників його.", "Бачиш, як сам вступ сповнений згадок про Божі благодіяння; і все послання має переважно такий характер, заохочуючи до більших трудів самого святого Тита та його учнів."),
        ("образами (істини) і підробкою її", "образами істини та її подобою"),
        ("то побожність було в надії життя справжнім", "те благочестя ґрунтувалося на надії теперішнього життя"),
        ("На другу обіцяв", "Яке обіцяв"),
        ("не тепер, але вичавила Бог полюбив нас", "не тепер, а від самого початку Бог полюбив нас"),
    ]),
    6: ("5a7b7a2e68a0d5cbcb6a898706d729bb5bcb2d728dd7db39c2b2e502427fe432", [
        ("Говоріть на кровопролитах", "Говоріть на покрівлях"),
        ("повідуйте на кровотечках", "проповідуйте на покрівлях"),
        ("А що Він нам дає, залежить від нас.", "А те, що Він нам дозволяє, залежить від нас."),
        ("Чим мені хвалитися, тому що це необхідно моя, і горе мені, якщо не благовіщення", "Немає мені чим хвалитися, бо це мій необхідний обов’язок, і горе мені, якщо не благовістую"),
        ("хто поважно єпископства, не буде невинним", "хто удостоєний єпископського сану, не залишиться невинним"),
        ("Необхідний у слові Бог", "Незмінний у Своєму слові Бог"),
        ("своїм серцем (тробоєм)", "своїм серцем (утробою)"),
        ("Тоу, правдивому синові", "Титові, істинному синові"),
        ("Отець нашого", "Отця нашого"),
    ]),
    7: ("9424a2f6a42495c7c38099f3b867aafff8b76dcd79dcaeee1cab07edf75bc544", [
        ("щоб прогнити Бога", "щоб прогнівити Бога"),
        ("Хто, бувши мирянином, нещасливим, буде ще більш невдячним, коли одержить власть.", "Хто, бувши мирянином, був неблагочестивим, стане ще більш неблагочестивим, коли одержить владу."),
        ("А той, хто поставить такого начальника, буде винний у всіх своїх гріхах і в усьому народі.", "А той, хто поставить такого начальника, відповідатиме за всі гріхи, вчинені ним і всім народом."),
        ("бо не має їжі", "бо не має керма"),
        ("цього годувала — благодаті й миру від Бога", "цього керма — благодаті й миру від Бога"),
        ("за яку людину ти будеш покараний", "за скількох людей ти відповідатимеш"),
    ]),
    8: ("d702c79b37cf506b53a431ac7ed859514bf7b36a50eb99a601adffe6786c0206", [
        ("Він краде, краде, пограбує, поїдає багатство убогих, продає маєток убогих.", "Він краде, розкрадає, поглинає надбання бідних, марнує майно нужденних."),
        ("Не може зробити розправу, тому що (погрожуючи) є його власне утроба.", "Єпископ не може вчинити розправу, бо той, хто докоряє, є його власною утробою."),
        ("Як і врода своєї, хоч би вона розпухла і завдавали болю та тілу", "Як і власній утробі, хоч би вона розпухла й завдавала болю голові та всьому тілу"),
        ("Це чужа душа, яка, якщо необхідно, переносить смуток, аж поки (горець) не зцілиться від своєї хвороби.", "Це чуже батьківській душі, яка мусить терпіти скорботу, доки той, хто її завдає, не зцілиться від своєї хвороби."),
        ("Якщо можливо, то знову починається докір", "Якщо ж він здатний, знову починаються докори"),
        ("побачить його мокрим", "побачить, як він миється"),
        ("і молиться, і їсть", "і миється, і їсть"),
        ("моїм зрадником", "моїм предстоятелем"),
        ("Ти ж на нього кладеш служницю рабів твоїх?", "А ти покладаєш на нього обов’язки своїх рабів?"),
        ("Чи ви хотіли б вислухати апостолів?", "Хочеш почути, як жили апостоли?"),
        ("вільні чоловіки та благородні дружини вважали душі й голови свої", "вільні чоловіки та благородні жінки віддавали за них свої душі й голови"),
    ]),
}
TITUS1_P6_HASH="3cc7705af6420d160ac63366f09e31bc99c73f91674063bfb284dc5209a6b17d"
TITUS1_P6="""2. «Яке обіцяв незмінний у Своєму слові Бог». Якщо Бог не обманює, то неодмінно здійсниться те, що Він обіцяв. Якщо Він не обманює, не слід сумніватися в Його обітниці, хоча вона здійсниться лише після смерті. «Яке обіцяв незмінний у Своєму слові Бог ще перед вічними віками». Словами «ще перед вічними віками» апостол також засвідчує достовірність обітниці. Не тому, каже він, це сталося, що юдеї тепер не навернулися, а тому, що так було визначено від початку. Тож послухай, що він говорить: «А свого часу явив». Чому ж таке зволікання? Через піклування про нас і для того, щоб здійснити це своєчасно. «Час Господеві діяти», — говорить пророк (Пс. 118:126). «Свого часу», тобто у відповідний, належний, слушний час. «Явив, — говорить він, — Своє слово в проповіді, довіреній мені за велінням», тобто довірив мені проповідування. Це благовістя охоплювало все: і теперішнє, і майбутнє, і життя, і благочестя, і віру. «У проповіді», тобто відкрито, з дерзновенням, бо саме це означає проповідування. Як глашатай на видовищі проголошує перед усіма, так і ми звіщаємо, нічого не додаючи, а кажучи те, що самі почули. Гідність провісника полягає в тому, щоб сповістити всім те, що справді сталося, нічого не додаючи й не віднімаючи."""
def revise_titus_body(e):
    edits=[]
    if e["id"]!="historical-titus-1":return edits
    assert e["sourceSha256"]=="ea30d36901ee08e95bdf1b00af4b0fe4e9435234597979ca0e64cfb867fb6ff1"
    source="https://lib.pravmir.ru/library/readbook/1100"
    for i,(h,replacements) in TITUS1_BODY.items():
        p=e["paragraphs"][i]
        assert sha(p)==h,(e["id"],i)
        for old,new in replacements:
            if old==new:continue
            assert p.count(old)==(2 if old=="моїм зрадником" else 1),(i,old)
            p=p.replace(old,new)
        e["paragraphs"][i]=p
        edits.append({"paragraph":i+1,"beforeSha256":h,"basis":"Targeted body corrections against historical edition; remaining paragraph requires collation","source":source,"kind":"body-partial"})
    assert sha(e["paragraphs"][5])==TITUS1_P6_HASH
    e["paragraphs"][5]=TITUS1_P6
    edits.append({"paragraph":6,"beforeSha256":TITUS1_P6_HASH,"basis":"Complete paragraph revised against historical edition; Psalm reference checked against app Bible","source":source,"kind":"body-complete"})
    h="4696c2227a6a98e386785a383628853b26c19ef46291bd36697a03df82849211"
    assert sha(e["paragraphs"][9])==h
    e["paragraphs"][9]="""Є й інші якості, яких апостол вимагає від єпископа: бути непорочним, тверезим, цнотливим, чесним, гостинним, здатним навчати (1 Тим. 3:2; Тит. 1:8). Ось чого вимагає апостол; цього слід вимагати від предстоятеля, і нічого більше. Ти не правіший за Павла, а тим більше — за Святого Духа. Якщо він схильний до бійок, п’яниця, жорстокий або немилосердний, докоряй йому: це негідно єпископа. Якщо він живе в розкошах, це також заслуговує осуду. Але якщо він береже своє тіло, щоб служити тобі, якщо дбає про те, щоб бути корисним тобі, невже слід його за це осуджувати? Хіба ти не знаєш, що тілесна неміч, не менше за душевну, шкодить і нам, і Церкві? Тому й Павло лікує її, коли пише Тимофієві: «Вживай трохи вина заради шлунка твого і частих твоїх недуг» (1 Тим. 5:23). Якби ми могли чинити добро самою лише душею, нам не треба було б піклуватися про тіло. Навіщо ж тоді ми так створені? А якщо тіло має в цьому велику участь, то чи не крайнє безумство нехтувати ним? Уявімо чоловіка, удостоєного єпископського сану й поставленого предстоятелем церковної громади, — людину доброчесну й в інших відношеннях, яка має все належне священнослужителеві, але через тяжку неміч постійно лежить у ліжку: яку користь він може принести, в яку подорож вирушити, кого відвідати, кого викрити, кого напоумити? Сказав я це, щоб ви навчилися не осуджувати єпископів без розбору й приймали їх із більшою прихильністю, а той, хто домагається влади, бачачи стільки докорів, придушував би в собі це бажання. Воістину, велика тут небезпека, і вельми потрібні благодать та мир, яких у достатку випрошуйте в Бога для нас, а ми випрошуватимемо для вас, щоб і ми, і ви, зростаючи в чесноті, досягли обіцяних благ у Христі Ісусі, з Яким Отцю зі Святим Духом слава, держава, честь, нині і повсякчас, і на віки віків. Амінь."""
    edits.append({"paragraph":10,"beforeSha256":h,"basis":"Complete paragraph revised against historical edition","source":source,"kind":"body-complete"})
    h="6dd104ef3dbb76a65efd378cfd587e04d23379474f53e85f0d5666405c98f02e"
    assert sha(e["paragraphs"][10])==h
    e["paragraphs"][10]="[1] Ці бесіди виголошені святителем в Антіохії між 393 і 397 роками."
    edits.append({"paragraph":11,"beforeSha256":h,"basis":"Historical edition footnote restored","source":source,"kind":"body-complete"})
    return edits

def revise(e,tables,data):
    assert digest(e["paragraphs"])==e["sha256"]
    edits=revise_titus_body(e)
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
    assert edits==13
    report=audit(entries,tables)
    queue=[review_entry(e) for e in entries]
    assert len(queue)==867 and report["unindexed"]==468
    report.update(test_only=True,fully_editorially_verified=False,semantic_review_required=True,review_queue_size=len(queue),rc6_edited_opening_paragraphs=5,rc6_edited_body_paragraphs=8,rc6_fully_revised_body_paragraphs=3,machine_review_pending=sum(e.get("translation")=="machine" for e in entries),published_source_review_pending=sum(e.get("translation")!="machine" for e in entries))
    a.out.write_text(json.dumps(pack,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    a.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    a.queue.write_text(json.dumps(queue,ensure_ascii=False,separators=(",",":")),encoding="utf-8")
    print("RC6 incremental test:",report["works"],"works;",report["verse_indexed"],"verse indexed;",report["unindexed"],"unindexed;",edits,"paragraph changes. Full review pending.")
if __name__=="__main__":main()
