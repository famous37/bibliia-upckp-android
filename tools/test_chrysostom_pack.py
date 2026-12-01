"""Pack builder regression checks; fixture is not distributed with the app."""
import json
import tempfile
import unittest
from pathlib import Path
from build_chrysostom_pack import build

class PackTest(unittest.TestCase):
    def test_preserves_full_text_and_rejects_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sample.txt").write_text("Перший абзац.\n\nДругий абзац.\n", encoding="utf-8")
            item = {"id": "fixture", "title": "Тест", "edition": "Fixture", "license": "Test only",
                    "textFile": "sample.txt", "book": 0, "from": 1, "to": 1, "verses": [1, 1]}
            manifest = root / "manifest.json"
            def write(items):
                manifest.write_text(json.dumps({"authorId": "chrysostom", "entries": items}), encoding="utf-8")
            write([item])
            pack = build(manifest)
            self.assertEqual(pack["entries"][0]["paragraphs"], ["Перший абзац.", "Другий абзац."])
            write([item, item])
            with self.assertRaises(ValueError):
                build(manifest)
            write([dict(item, verses=[999, 999])])
            with self.assertRaises(ValueError):
                build(manifest)

if __name__ == "__main__":
    unittest.main()
