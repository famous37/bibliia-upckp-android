"""Audit actual packaged canonical chapter/verse coverage without inventing references."""
import json
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "app/src/main/assets/reader/data"
catalog = {b["id"]: b for b in json.loads((DATA / "catalog.json").read_text(encoding="utf-8")) if b["section"] != "app"}
chapters = {}
for book in catalog.values():
    for chapter in json.loads((DATA / f"{book['id']}.json").read_text(encoding="utf-8")):
        chapters[(book["id"], chapter["n"])] = {v for v, _ in chapter["rows"] if v > 0}

coverage = defaultdict(set)
chapter_coverage = defaultdict(set)
issues = []
seen = set()
counts = defaultdict(int)

def check_range(r, entry_id):
    if not isinstance(r, dict) or r.get("evidence") != "editorial-lemma" or not isinstance(r.get("anchor"), str) or not r["anchor"].strip():
        issues.append({"entry": entry_id, "reason": "invalid range evidence", "range": r})
        return set()
    key = (r.get("book"), r.get("chapter"))
    first, last = r.get("first"), r.get("last")
    if key not in chapters or type(first) is not int or type(last) is not int or not 1 <= first <= last or last > max(chapters[key]):
        issues.append({"entry": entry_id, "reason": "range outside canonical text", "range": r})
        return set()
    values = set(range(first, last + 1))
    if not values <= chapters[key]:
        issues.append({"entry": entry_id, "reason": "nonexistent verse", "range": r})
        return set()
    return {(key[0], key[1], v) for v in values}

for filename, author in (("offline-commentaries.json", "chrysostom"), ("theophylact-commentaries.json", "theophylact")):
    pack = json.loads((DATA / filename).read_text(encoding="utf-8"))
    for e in pack["entries"]:
        ident = e["id"]
        if ident in seen:
            issues.append({"entry": ident, "reason": "duplicate id"})
        seen.add(ident)
        counts[author] += 1
        paragraphs = e["paragraphs"]
        if not paragraphs or not all(isinstance(p, str) and p.strip() for p in paragraphs):
            issues.append({"entry": ident, "reason": "empty paragraphs"})
        declared = set()
        for r in e.get("verseRanges", []):
            declared |= check_range(r, ident)
        chapter_coverage[author].update((b, c) for b, c, _ in declared)
        r = e.get("chapterReference")
        if r:
            key = (r.get("book"), r.get("chapter"))
            if r.get("evidence") != "explicit-heading" or key not in chapters:
                issues.append({"entry": ident, "reason": "invalid chapter", "reference": r})
            else:
                chapter_coverage[author].add(key)
        if author == "theophylact":
            actual = set()
            for sec in e.get("verseSections", []):
                start, end = sec.get("start"), sec.get("end")
                if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(paragraphs):
                    issues.append({"entry": ident, "reason": "invalid paragraph slice", "start": start, "end": end})
                    continue
                for rr in sec.get("ranges", []):
                    actual |= check_range(rr, ident)
            if actual != declared:
                issues.append({"entry": ident, "reason": "verse index does not match paragraph sections"})
            declared &= actual
        coverage[author] |= declared

authors = ("chrysostom", "theophylact")
all_verses = {(b, c, v) for (b,c), verses in chapters.items() for v in verses}
all_covered = set().union(*(coverage[a] for a in authors))
all_chapters = set().union(*(chapter_coverage[a] for a in authors))
report = {"totals": {"books": len(catalog), "chapters": len(chapters), "verses": len(all_verses)},
          "authors": {a: {"entries": counts[a], "chapters": len(chapter_coverage[a]), "verses": len(coverage[a])} for a in authors},
          "combined": {"chapters": len(all_chapters), "verses": len(all_covered), "uncovered_chapters": len(chapters)-len(all_chapters), "uncovered_verses": len(all_verses)-len(all_covered)},
          "books": [], "invalid_links": issues,
          "scope": "Explicit indexed references only; absence of a link does not establish absence of commentary in the source."}
for b, book in catalog.items():
    rows = []
    for (bid, c), verses in chapters.items():
        if bid != b:
            continue
        missing = sorted(v for v in verses if (b,c,v) not in all_covered)
        rows.append({"chapter": c, "chapter_authors": [a for a in authors if (b,c) in chapter_coverage[a]],
                     "verse_coverage": {a: sum((b,c,v) in coverage[a] for v in verses) for a in authors},
                     "uncovered_verses": missing})
    report["books"].append({"id": b, "title": book["title"], "chapters": rows})
Path("commentary-coverage.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k: v for k,v in report.items() if k not in ("books", "invalid_links")}, ensure_ascii=False, indent=2))
print("Invalid links:", len(issues))
assert not issues, "Invalid commentary references: see commentary-coverage.json"
