import copy
import unittest
from strict_commentary_refs import explicit_lemma, expanded_ranges, first_lemma, reindex, identify

class StrictReferenceTests(unittest.TestCase):
    def setUp(self):
        self.chapters={0:[set(range(1,32)),set(range(1,26)),{1,2,3}],61:[set(range(1,26)),set(range(1,24))],27:[{1,2},{1,2,3},{1,2,3,4}],86:[{1,2,3,4}]}
    def test_prefix_and_terminal_editorial_lemmas(self):
        self.assertEqual(explicit_lemma("Мф. 1:1-17. Родовід",61)[:5],(61,1,1,1,17))
        self.assertEqual(explicit_lemma("На слова: «Цитата» (Бут. 1, 14)",0)[:5],(0,1,14,1,14))
    def test_reject_incidental_and_ambiguous_references(self):
        for line in ["1. Пояснення (Бут. 1, 14)","Зміст: (Бут. 1, 14)","Порівняй Бут. 1, 14 з іншим місцем","На слова (Бут. 1, 14; Мф. 1, 1)"]:
            self.assertIsNone(explicit_lemma(line,0),line)
        self.assertIsNone(explicit_lemma("Мф. 1:1",0))
    def test_cross_chapter_and_invalid_ranges(self):
        ranges=expanded_ranges(explicit_lemma("Цитата (Бут. 1, 30–2, 2)",0),self.chapters)
        self.assertEqual([(r["chapter"],r["first"],r["last"]) for r in ranges],[(1,30,31),(2,1,2)])
        self.assertEqual(expanded_ranges(explicit_lemma("Бут. 1:32",0),self.chapters),[])
        self.assertEqual(expanded_ranges(explicit_lemma("Бут. 1:10–5",0),self.chapters),[])
    def test_never_scan_body(self):
        self.assertIsNone(first_lemma("Бесіда 1",["Бесіда 1","Зміст: (Бут. 1, 14)","Цитата (Бут. 1, 14)"],0))
        self.assertIsNone(first_lemma("Бесіда 1",["Звичайний вступ","Цитата (Бут. 1, 14)"],0))
    def test_volume_does_not_imply_biblical_cycle(self):
        e={"id":"a","source":"Наша Парафія","title":"Слово 1.","volume":"Том IV, книга 2","url":"https://parafia.org.ua/test/slovo-1-2","seriesBook":0,"book":0,"from":1,"to":50,"direct":True,"paragraphs":["Вступ до слова."]}
        reindex(e,self.chapters)
        self.assertFalse(e["seriesVerified"])
        self.assertEqual(e["cycleTitle"],"П’ять слів про Анну")
        self.assertEqual(e["verseRanges"],[])
        self.assertNotIn("book",e)
    def test_whole_psalm_is_chapter_only(self):
        e={"id":"p","source":"Наша Парафія","title":"Бесіда на псалом 3","volume":"Том V, книга 1","url":"https://parafia.org.ua/test/besida-na-psalom-3","paragraphs":["Псалом Давида","1. Роздуми."]}
        reindex(e,self.chapters)
        self.assertEqual(e["verseRanges"],[])
        self.assertEqual(e["chapterReference"]["chapter"],3)
    def test_opening_lemma_not_body(self):
        e={"id":"b","source":"Наша Парафія","title":"Бесіда шоста","volume":"Том IV, книга 1","url":"https://parafia.org.ua/test/besida-shosta","paragraphs":["Цитата (Бут. 1, 14)","1. Текст. (Бут. 1, 15)"]}
        reindex(e,self.chapters)
        self.assertEqual(e["number"],6)
        self.assertEqual([(r["first"],r["last"]) for r in e["verseRanges"]],[(14,14)])
    def test_translated_text_cannot_create_reference(self):
        e={"id":"historical-gal-1","number":1,"seriesBook":76,"title":"Глава 1","translation":"machine","paragraphs":["Гал. 1:1"],"volume":"Том X"}
        reindex(e,self.chapters)
        self.assertEqual(e["verseRanges"],[])
        self.assertNotIn("chapterReference",e)

if __name__=="__main__":unittest.main()
