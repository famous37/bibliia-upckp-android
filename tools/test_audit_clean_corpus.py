import unittest
from audit_clean_corpus import clean_paragraph, audit, digest
class Clean(unittest.TestCase):
    def test_nav(self):
        for p in ("Бесіда 3 | Зміст | Бесіда 5","| Зміст | Бесіда 2","Коментарі закриті.","Бесіда 1 2 3 4 5","Порядок Божественної Літургії | Зміст | Про нове воскресіння і про апостола Фому"):
            self.assertEqual(clean_paragraph(p),"",p)
    def test_preserve_prose(self):
        self.assertEqual(clean_paragraph("Йому слава навіки. Амінь. Бесіда 3 | Зміст | Бесіда 5"),"Йому слава навіки. Амінь.")
        self.assertEqual(clean_paragraph("Примітка перекладача. [ ↩ ]"),"Примітка перекладача.")
        self.assertEqual(clean_paragraph("На слова: «Споконвіку було Слово»"),"На слова: «Споконвіку було Слово»")
        self.assertEqual(clean_paragraph("Зміст: Про віру і любов."),"Зміст: Про віру і любов.")
        self.assertEqual(clean_paragraph("Амінь. На слова: «Споконвіку було Слово» | Зміст | Порядок Божественної Літургії"),"Амінь.")
    def test_editor(self):
        self.assertEqual(clean_paragraph("Абзацы в тексті розставлені нами — Редакція « Азбуки Вери»"),"")
        self.assertEqual(clean_paragraph("Слово перше ↑"),"Слово перше")
    def test_unindexed_supplementary_genesis(self):
        p=["Текст."]
        e={"id":"supplement","paragraphs":p,"sha256":digest(p),
           "referenceSchema":1,"verseRanges":[],"seriesBook":0,
           "seriesVerified":True,"number":1,"cycleTitle":"Вісім слів на книгу Буття"}
        r=audit([e],{})
        self.assertEqual(r["unindexed"],1)
        self.assertEqual(r["unindexed_ids"],["supplement"])
        self.assertEqual(r["cycles"][0]["present"],0)
if __name__=="__main__":unittest.main()
