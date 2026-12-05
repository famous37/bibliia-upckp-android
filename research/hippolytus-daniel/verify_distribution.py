#!/usr/bin/env python3
"""Cross-check distribution resources against the scholarly corpus.
Run: python verify_distribution.py --reader /path/to/hippolytus-daniel.json
This is a structural/content identity audit, not a critical apparatus review.
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def check_txt(path, expected):
    lines = path.read_text(encoding="utf-8").splitlines()
    pairs = [(line, lines[i+1]) for i, line in enumerate(lines)
             if re.fullmatch(r"\d+\.\d+\.\d+", line)]
    require(pairs == [(s["section"], s["uk"]) for s in expected],
            f"TXT content/order mismatch: {path.name}")

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, required=True)
    args = parser.parse_args()
    books = [load(ROOT / "data" / f"book-{n}.json") for n in range(1, 5)]
    sections = [s for book in books for s in book]
    ids = [s["section"] for s in sections]
    require([len(b) for b in books] == [180, 195, 163, 323], "Book counts")
    require(len(set(ids)) == len(ids) == 861, "Duplicate/missing sections")
    require(all(s["uk"].strip() for s in sections), "Empty source paragraph")
    for n, book in enumerate(books, 1):
        check_txt(ROOT / "txt" / f"book-{n}-uk.txt", book)
    check_txt(ROOT / "txt" / "hippolytus-daniel-all-uk.txt", sections)
    reader = load(args.reader)
    require(len(reader["entries"]) == 162, "Reader chapter count")
    require(reader["license"] == "CC BY 4.0", "Reader attribution")
    require(reader["licenseUrl"] == "https://creativecommons.org/licenses/by/4.0/", "Reader license URL")
    actual = []
    for entry in reader["entries"]:
        require(len(entry["paragraphs"]) == len(entry["sections"]), entry["id"])
        actual.extend(zip(entry["paragraphs"], entry["sections"]))
    require([s["section"] for _, s in actual] == ids, "Reader section order")
    for source, (text, record) in zip(sections, actual):
        sid = source["section"]
        require(text == sid + " " + source["uk"], f"Reader text: {sid}")
        require(record["refs"] == source["bible_refs"], f"Reader references: {sid}")
        require((record.get("note") or "") == (source.get("literary_revision_note") or source.get("revision_note") or ""), f"Reader note: {sid}")
        require(record.get("sourceUrns") == source["source_urns"], f"Reader URNs: {sid}")
        require(record.get("editorial") == source["editorial_greek"], f"Reader editorial flags: {sid}")
        require(record.get("status") == source["translation_status"], f"Reader status: {sid}")
    index = load(ROOT / "data" / "verse-index.json")["verses"]
    expected = set()
    for s in sections:
        for r in s["bible_refs"]:
            require(r["numbering"] == "filaret_app", s["section"])
            require(1 <= r["verse_start"] <= r["verse_end"], s["section"])
            for v in range(r["verse_start"], r["verse_end"] + 1):
                expected.add((f'{r["book_id"]}:{r["chapter"]}:{v}', s["id"], r["relation"]))
    listed = [(v, r["section_id"], r["relation"]) for v, rows in index.items() for r in rows]
    require(len(set(listed)) == len(listed), "Duplicate index triples")
    require(set(listed) == expected, "Reverse index mismatch")
    report = dict(chapters=len(reader["entries"]), sections=len(sections),
                  literary_notes=sum(bool(s.get("literary_revision_note")) for s in sections),
                  displayed_notes=sum(bool(s.get("literary_revision_note") or s.get("revision_note")) for s in sections),
                  ranges=sum(len(s["bible_refs"]) for s in sections),
                  mapped=sum(bool(s["bible_refs"]) for s in sections),
                  indexed_verses=len(index), unique_triples=len(expected),
                  reader_source_commit=reader["sourceCommit"],
                  text_exports=5, content_identity="pass",
                  scope="Data identity only; no critical apparatus or published APK/PDF verification")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
