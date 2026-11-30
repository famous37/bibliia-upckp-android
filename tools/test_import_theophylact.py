import unittest
from import_theophylact import blocks,sections,lemma,chapter
class ImportTests(unittest.TestCase):
    def test_ukrainian_only(self):
        p="Українське пояснення біблійного уривка. "*12
        h=f"""<main><div><h2>Передмова</h2><p>{p}</p><h2>Глава перша</h2>
        <p>Тит. 1:1. Цитата</p><p>{p}</p><p>Тит. 1:2. Цитата</p><p>{p}</p><p>Переклад: Автор</p></div>
        <div><h2>Предисловие</h2><h2>Глава первая</h2><p>Тит. 1:1. Текст</p></div></main>"""
        rows=blocks(h.encode(),1,84,2)
        self.assertIn((0,"Передмова"),rows)
        self.assertTrue(any(t=="Переклад: Автор" for _,t in rows))
        self.assertFalse(any("Предисловие" in t for _,t in rows))
    def test_one_chapter_no_heading(self):
        p="Український текст пояснення. "*15
        h=f"""<main><h2>Зміст послання</h2><p>{p}</p><p>3Ін. 1:1. Цитата</p><p>3Ін. 1:2. Цитата</p><p>{p}</p><h2>Содержание послания</h2><p>Русский текст</p></main>"""
        rows=blocks(h.encode(),1,70,2)
        self.assertEqual(sum(n==1 for n,_ in rows),1)
        self.assertFalse(any("Русский" in t for _,t in rows))
    def test_exact_group_not_cross_reference(self):
        ps=["Мф. 1:1. Початок","Мф. 1:2. Цитата","Тлумачення (Мф. 1:9).","Мф. 1:4. Цитата","Тлумачення."]
        ss=sections(ps,61,1,set(range(1,10)))
        self.assertEqual([(s["start"],s["end"]) for s in ss],[(0,3),(3,5)])
        self.assertEqual([r["first"] for s in ss for r in s["ranges"]],[1,2,4])
        self.assertIsNone(lemma("Див. Мф. 1:3.",61,1,set(range(1,10))))
        self.assertIsNone(lemma("Мф. 2:1. Цитата",61,1,set(range(1,10))))
    def test_chapter_ordinals(self):
        self.assertEqual(chapter("Глава двадцять п’ята"),25)
        self.assertEqual(chapter("Глава 12"),12)
        self.assertEqual(chapter("Глава первая"),1)
        self.assertEqual(chapter("Глава пер ша"),1)
        self.assertEqual(chapter("Глава двадц я ть четверта"),24)
if __name__=="__main__":unittest.main()
