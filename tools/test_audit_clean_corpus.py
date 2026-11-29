import unittest
from audit_clean_corpus import clean_paragraph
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
if __name__=="__main__":unittest.main()
