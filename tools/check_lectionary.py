import json
from pathlib import Path
p=Path("app/src/main/assets/reader/data/lectionary.json")
d=json.loads(p.read_text(encoding="utf-8"))
assert d["pages"]==list(range(1057,1063)) and not d["complete"]
assert [m["name"] for m in d["months"]]==["Вересень","Жовтень","Листопад","Грудень","Січень","Лютий","Березень","Квітень","Травень","Червень"]
assert d["months"][0]["entries"][0]["title"].startswith("1. Преподобного Симеона")
assert d["months"][-1]["entries"][-1]["title"].startswith("28. Преподобних Сергія")
assert all(e["title"] and e["lines"] and all(e["lines"]) for m in d["months"] for e in m["entries"])
assert any("17–8" in t for m in d["months"] for e in m["entries"] for t in e["lines"])
print("Text lectionary:",sum(len(m["entries"]) for m in d["months"]),"entries, 10 months; source gaps disclosed")
