"""Regression: layout markers, joined verse numbers and selected-book import."""
import unittest
from import_english_bible import parse_usfm, OT, NT
class TestImport(unittest.TestCase):
    def test_psalm_heading(self):
        code,chapters=parse_usfm(r"""\id PSA
\c 1
\p
\v 1 First verse.
\qc ב BETH.
\v 2 Second \add verse\add*.
\q1
\v 3-4 Joined verses.
""")
        self.assertEqual(code,'PSA')
        self.assertEqual(chapters[0]['rows'],[[1,'First verse.'],[2,'Second verse.'],['3-4','Joined verses.']])
    def test_required_books(self):
        self.assertEqual(len(NT),27)
        self.assertEqual(len({x[0] for x in OT+NT}),len(OT+NT))
        self.assertIn('2ES',{x[1] for x in OT})
if __name__=='__main__':unittest.main()
