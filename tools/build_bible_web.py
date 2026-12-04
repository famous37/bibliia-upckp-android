"""Create a static browser edition from the exact Android reader assets."""
from pathlib import Path
import hashlib, json, shutil, sys, zipfile, re
from collections import Counter
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
apk = Path(sys.argv[1])
assert hashlib.sha256(apk.read_bytes()).hexdigest() == '3db2665a50bb06765625c8538d6f9f21f601280acb565db0a575784f8cc5146d', 'Unexpected APK digest'
out = root / 'dist-web'
if out.exists():
    shutil.rmtree(out)
out.mkdir()
prefix='assets/reader/'
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    for name in z.namelist():
        if name.startswith(prefix) and not name.endswith('/'):
            rel=Path(name[len(prefix):])
            assert not rel.is_absolute() and '..' not in rel.parts
            dest=out/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(z.read(name))
for name in ('offline-commentaries.json','theophylact-commentaries.json','hippolytus-daniel.json'):
    pack=json.loads((out/'data'/name).read_text(encoding='utf-8'))
    assert pack['entries'] and all(e.get('paragraphs') for e in pack['entries']), name
    print(name, len(pack['entries']), 'works')
catalog=json.loads((out/'data/catalog.json').read_text(encoding='utf-8'))
assert Counter(b['section'] for b in catalog)=={'old':50,'new':27,'app':4}
for b in catalog:
    chapters=json.loads((out/'data'/f"{b['id']}.json").read_text(encoding='utf-8'))
    assert len(chapters)==b['count']

english=json.loads((out/'data/en/catalog.json').read_text(encoding='utf-8'))
assert Counter(b['section'] for b in english)=={'old':52,'new':27}
for b in english:
    chapters=json.loads((out/'data/en'/f"{b['id']}.json").read_text(encoding='utf-8'))
    assert len(chapters)==b['count'] and all(ch['rows'] for ch in chapters)
hip=json.loads((out/'data/hippolytus-daniel.json').read_text(encoding='utf-8'))
assert sum(len(e['paragraphs']) for e in hip['entries'])==861
assert sum(len(s['refs']) for e in hip['entries'] for s in e['sections'])==1185
for lang in ('','en/'):
    article=json.loads((out/'data'/lang/'94.json').read_text(encoding='utf-8'))[0]
    assert len(article['sources'])==14 and article['author']

for f in (root / 'web').iterdir():
    if f.is_file():
        shutil.copy2(f, out / f.name)

def change(text, old, new):
    assert text.count(old) == 1, f'Android reader changed: {old}'
    return text.replace(old, new)

p = out / 'index.html'
s = p.read_text(encoding='utf-8')
s = change(s, "connect-src 'self';", "connect-src 'self'; manifest-src 'self'; worker-src 'self';")
s = change(s, '<title>Біблія</title>', '''<title>Біблія УПЦ КП</title>
<meta name="description" content="Українська та англійська Біблія. Переклад Патріарха Філарета, Септуагінта, тлумачення Іполита Римського, Іоана Золотоустого та Феофілакта Болгарського. Offline Ukrainian and English Bible.">
<meta name="theme-color" content="#faf8f2">
<meta name="bible-version" content="3.1.0">
<link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon-192.png">
<link rel="manifest" href="site.webmanifest"><script src="init.js"></script>''')
s = change(s, '<link rel="stylesheet" href="style.css"><script defer src="reader.js"></script>', '<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="browser.css"><script defer src="reader.js"></script><script defer src="browser.js"></script>')
p.write_text(s, encoding='utf-8')
p = out / 'reader.js'
s = p.read_text(encoding='utf-8')
assert s.rstrip().endswith('start();')
p.write_text(s.rstrip()[:-len('start();')]+'\n', encoding='utf-8')

# Orthodox cross matching the current reader, with safe maskable margins.
im=Image.new('RGB',(1080,1080),'#315448')
d=ImageDraw.Draw(im)
for x1,y1,x2,y2 in [(512,220,568,860),(438,292,642,348),(330,428,750,484)]:
    d.rectangle((x1,y1,x2,y2),fill='#F9EDCE')
d.line([(417,624),(663,754)],fill='#F9EDCE',width=56)
for n in (192,512):
    im.resize((n,n),Image.Resampling.LANCZOS).save(out/f'icon-{n}.png',optimize=True)
(out/'.nojekyll').touch()
(out/'version.json').write_text(json.dumps({'version':'3.1.0','apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest()},sort_keys=True)+'\n',encoding='utf-8')
files=sorted(p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file() and p.name not in ('sw.js','.nojekyll'))
digest=hashlib.sha256()
for name in files:
    digest.update(name.encode());digest.update((out/name).read_bytes())
digest.update((out/'sw.js').read_bytes())
p=out/'sw.js'
checksums={name:hashlib.sha256((out/name).read_bytes()).hexdigest() for name in files}
p.write_text(p.read_text().replace('__REVISION__',digest.hexdigest()[:16]).replace('__FILES__',json.dumps(files)).replace('__CHECKSUMS__',json.dumps(checksums)),encoding='utf-8')
# Verify data are byte-identical to the published release.
with zipfile.ZipFile(apk) as z:
    for n in z.namelist():
        if n.startswith(prefix+'data/') and not n.endswith('/'):
            assert z.read(n)==(out/n[len(prefix):]).read_bytes(), n
print(f'Built {len(files)} web assets in {out}')
