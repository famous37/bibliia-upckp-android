# Distribution identity audit — 2026-12-05

## Checked resources

- Scientific corpus: four JSON books on `hippolytus-daniel-source`, with book blob IDs `97b36758f567d218fad551978700f158dccc4516`, `aabe85c9bb026a32d08b3a82fb72561a05c48470`, `472d85f7c9c870892f7bc38ec4fbc7a049da73e6`, `29ce3405e276506cb79077033d3f76555b054a3d`.
- Android source: `test/bilingual-bible`, reader pack blob `c4a03e6e3ffec61da9ad09087e57a92c77246e6c`, source commit `5749a3a9b7da0f006abc5504cfa5adeea02acabc`; same pack at Android commit `770bb42da22ab2e981b17146582e2153d5c1d8c8`.
- Published tag `v3.1.0`: earlier reader pack blob `80f1c5a8f7d29d279e73dfcfa520545c834962ca`, source commit `50f7965f870925cf82d36550623951fb00ef4c0d`.

## Results of direct JSON and TXT comparisons

| Check | Result |
|---|---:|
| Reader chapters | 162 |
| Source and reader paragraphs, identical text and order | 861/861 |
| Reader bibliographic URNs, editorial flags and translation status | 861/861 |
| Reader reference arrays | 861/861 |
| Reader notes, including empty values | 861/861 |
| Literary notes | 347 |
| First-pass notes used when no literary note exists | 6 |
| Reader nonempty notes | 353 |
| Individual TXT books and combined export | 5/5 |
| Reference ranges | 1185 |
| Mapped paragraphs | 785 |
| Indexed verses | 1373 |
| Unique verse/section/relation triples | 2909 |
| Missing, extra or duplicate index triples | 0 |

All six fallback notes are present in the source revision_note field: 4.54.3, 4.55.2, 4.55.4, 4.56.1, 4.56.3, 4.59.3. The reader must retain these notes, rather than treating them as unauthorized additions.

Compared with the published tag's source pack, four paragraphs differ (1.1.2, 2.27.10, 3.5.1, 4.13.3); 23 reader section records differ. The existing stable release is not the new distribution reference. The main branch web workflow downloads the fixed v3.1.0 signed APK; rerunning it alone cannot introduce the revised reader pack. The Android release workflow also deliberately leaves an existing v3.1.0 release unchanged. A subsequent release needs a new versionCode and versionName, signed build and upgrade testing, and coordinated Pages source selection and live verification.

## Repeatable check

Use `verify_distribution.py --reader /path/to/hippolytus-daniel.json` from this research directory (Python 3). Direct comparisons were performed through GitHub file retrieval; the new Python script was added for subsequent local/CI execution, not executed in this session.

## Critical apparatus and publication limitations

- GCS N.F. 7 (2000), publisher DOI: https://doi.org/10.1515/9783110881110
- Official BBAW GCS catalogue: https://bibelexegese.bbaw.de/publikationsreihen/gcs/
- Earlier 1897 edition: https://archive.org/details/hippolytuswerke01hipp — useful historical control, not a replacement for Richard's revised critical apparatus.
- PTA Greek reading text: https://pta.bbaw.de/de/reader/pta0037.pta001.pta-grc1

No new claim of critical-apparatus clearance is made. This audit verifies data identity, not the scholarly correctness of every reading or reference. The four PDF files, signed distribution binaries and live web deployment were not regenerated or verified in this pass. Do not mark these tasks complete based on this audit.
