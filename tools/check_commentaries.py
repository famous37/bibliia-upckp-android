"""Validate commentary links against the actual Filaret edition catalog."""
import json
from pathlib import Path
from urllib.parse import urlparse

data_dir = Path(__file__).resolve().parents[1] / "app/src/main/assets/reader/data"
catalog = {b["id"]: b for b in json.loads((data_dir / "catalog.json").read_text())}
data = json.loads((data_dir / "commentaries.json").read_text())
assert data["schema"] == 1 and data["author"]
seen = set()
for e in data["entries"]:
    assert e["id"] not in seen
    seen.add(e["id"])
    b = catalog[e["book"]]
    assert 1 <= e["from"] <= e["to"] <= b["count"], e
    assert e["title"] and e["source"] and e["edition"]
    url = urlparse(e["url"])
    assert url.scheme == "https" and url.hostname in {"parafia.org.ua", "blagovist.info"}
    assert url.username is None and url.password is None
    if "chapters" in e:
        assert all(e["from"] <= c <= e["to"] for c in e["chapters"])
    if "verses" in e:
        assert e["from"] == e["to"], e
        chapters = json.loads((data_dir / f'{b["id"]}.json').read_text())
        verses = {v for v, _ in chapters[e["from"] - 1]["rows"] if v > 0}
        lo, hi = e["verses"]
        assert 1 <= lo <= hi and set(range(lo, hi + 1)) <= verses, e
    if "paragraphs" in e:
        assert e.get("license") and all(isinstance(p, str) and p.strip() for p in e["paragraphs"])
assert len(seen) > 0
print(f"Validated {len(seen)} commentary index entries")
