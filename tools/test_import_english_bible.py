"""Regression: layout markers, joined verse numbers and selected-book import."""
import unittest
from import_english_bible import parse_usfm, OT, NT, BOOK_GROUPS, GROUP_BY_ID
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
    def test_inline_marker_preserves_word_boundary(self):
        code,chapters=parse_usfm(r"""\id MAN
\c 1
\v 1 O \nd Lord\nd* Almighty, the \add God\add* of our fathers.
\v 2 \it Word\it*, and \+bd another\+bd* word.
\v 3 \w Lord|lemma="Lord"\w* Almighty.
""")
        self.assertEqual(chapters[0]['rows'],[[1,'O Lord Almighty, the God of our fathers.'],[2,'Word, and another word.'],[3,'Lord Almighty.']])
    def test_native_notes_are_separate(self):
        code,chapters=parse_usfm(r"""\id JHN
\c 1
\v 16 For God \f + \fr 1:16 \ft A textual note.\f* so loved the world. \x - \xo 1:16 \xt John 6:40; Romans 5:8.\x*
\v 17 Next verse.
""")
        self.assertEqual(chapters[0]['rows'],[[16,'For God so loved the world.'],[17,'Next verse.']])
        self.assertEqual(chapters[0]['nativeNotes']['16'],[{'kind':'note','text':'A textual note.'},{'kind':'parallel','text':'John 6:40; Romans 5:8.'}])
    def test_required_books(self):
        self.assertEqual(len(NT),27)
        self.assertEqual(len({x[0] for x in OT+NT}),len(OT+NT))
        self.assertIn('2ES',{x[1] for x in OT})
    def test_book_groups_are_complete_and_ordered(self):
        expected=[bid for _,ids in BOOK_GROUPS for bid in ids]
        actual=[bid for bid,_,_ in OT+NT]
        self.assertEqual(actual,expected)
        self.assertEqual(set(actual),set(GROUP_BY_ID))
        self.assertEqual(len(expected),len(set(expected)))
        self.assertEqual(GROUP_BY_ID[102],'Historical Books')
        self.assertEqual(GROUP_BY_ID[100],GROUP_BY_ID[40])
if __name__=='__main__':unittest.main()
