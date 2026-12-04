# Semantic biblical-reference audit — batch 001

Scope: I.1.1–I.3.7 (18 consecutive sections). 2026-12-05.
Basis: preserved parallel corpus in data/book-1.json (blob 36a68f2512eb00070fdba8723585ec06a44049d6), Ukrainian Filaret reader files 12, 13, 14, 35, 39, 40, 59. This is a targeted editorial audit, not a critical-apparatus collation. Proposed amendments below are staged, not yet applied to the corpus or reverse index.

## Structural check
All four book JSONs: 180 + 195 + 163 + 323 = 861 unique IDs; 985 ranges; 2625 distinct verse/section/relation triples; no missing or extra triples versus data/verse-index.json; no duplicate expanded triples. Index metadata source_blobs for books 3 and 4 is stale despite matching triples:
- book-3.json actual a2d4983f8f44eaeba71e57e30391160275b3c708, recorded 68589a30f5b95d370036920ab157ff14e822e5a0
- book-4.json actual 57ece85dfc955eeaf99d53d157b70eb584e69eef, recorded 269fb11f90c36af2b98e5509e44c1a59b2eafdeb
Regenerate source_blobs from current corpus when applying amendments.

## Section decisions
| Section | Decision / evidence |
|---|---|
| 1.1.1 | Dan 1:3–7 relevant to education; additionally examine Dan 2:19–30 and Dan 3 for revelation and martyr typology; not yet assigned. |
| 1.1.2 | Dan 1:1–3 and Jer 1:1–3 relevant; preserve Greek lacuna. |
| 1.1.3 | Dan 13:45–59 retained; add Lk 2:42 and 2:46–47 (allusion), corresponding to twelve years and temple teachers. Hippolytus' interpretation is not a direct Gospel quotation. |
| 1.1.4 | Dan 13:5–23 relevant; add Dan 13:28–41 as commentary on intended execution and false testimony. |
| 1.1.5 | Dan 13:45–64 retained. |
| 1.2.1 | Introductory methodological paragraph; no specific verse required. |
| 1.2.2 | 1 Chr 3:15–16 retained as allusion, not identical genealogy; do not harmonize names or number of sons. |
| 1.2.3 | 4 Kgdms 23:31 retained. |
| 1.2.4 | 2 Chr 36:2–5 and 4 Kgdms 23:31–36 relevant; amounts differ across witnesses. Record discrepancy (Hippolytus ten talents gold; Filaret 2 Chr one talent, 4 Kgdms bracketed one hundred). |
| 1.2.5 | Dan 1:1–2 and 2 Chr 36:6–7 retained. |
| 1.2.6 | 4 Kgdms 25:27–30; Jer 52:31–34 retained as allusions, not verbatim. Bible records 37th year; Hippolytus 30th and haircut. Do not harmonize. |
| 1.3.1 | 4 Kgdms 24:8 retained as allusion; three months in Bible vs three years in Ukrainian corpus; verify Greek and German before final textual decision. |
| 1.3.2 | 4 Kgdms 24:10–17 relevant; change relation to allusion given differing names and added oath. Add Ezek 17:13–14 (allusion) for oath and covenant. |
| 1.3.3 | 4 Kgdms 24:18–20 retained; add Ezek 17:15 (allusion) for appeal to Egypt. |
| 1.3.4 | 4 Kgdms 25:1–10 retained as narrative parallel; change relation to allusion because chronology differs and text combines events. Add 4 Kgdms 25:11 (allusion) for deportation. |
| 1.3.5 | 4 Kgdms 25:4–6 and 13–17 retained as narrative parallels; change relation to allusion to distinguish narrative additions (700 men, names). |
| 1.3.6 | Ezek 17:18–19 retained; add 17:20 (allusion) for judgment. |
| 1.3.7 | 4 Kgdms 25:7 and Jer 52:10–11 relevant; change relation to allusion because grinding in prison and iron chains are not stated in these verses. |

Next section: 1.3.8 if present, otherwise next corpus section after 1.3.7. Do not mark the 18 sections as final critical-edition verified. Apply staged changes in one consistent corpus/index revision, with refreshed manifest counts and blob metadata. No Android/web changes in this batch.
