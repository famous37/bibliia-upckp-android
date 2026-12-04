"""Create a static browser edition from the exact Android reader assets."""
from pathlib import Path
import hashlib, json, shutil, sys
from PIL import Image, ImageDraw

root = Path(__file__).resolve().parents[1]
source = root / 'app/src/main/assets/reader'
out = root / 'dist-web'
if out.exists():
    shutil.rmtree(out)
shutil.copytree(source, out)
for f in (root / 'web').iterdir():
    if f.is_file():
        shutil.copy2(f, out / f.name)

def change(text, old, new):
    assert text.count(old) == 1, f'Android reader changed: {old}'
    return text.replace(old, new)

p = out / 'index.html'
s = p.read_text(encoding='utf-8')
s = change(s, "connect-src 'self';", "connect-src 'self'; manifest-src 'self'; worker-src 'self';")
s = change(s, '<title>Біблія УПЦ КП</title>', '''<title>Біблія УПЦ КП</title>
<meta name="description" content="Біблія українською мовою в перекладі Патріарха Філарета. Читання, пошук, закладки та додатки.">
<meta name="theme-color" content="#faf8f2">
<link rel="icon" href="icon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="icon-192.png">
<link rel="manifest" href="site.webmanifest"><script src="init.js"></script>''')
s = change(s, '<link rel="stylesheet" href="style.css"><script defer src="reader.js"></script>', '<link rel="stylesheet" href="style.css"><link rel="stylesheet" href="browser.css"><script defer src="reader.js"></script><script defer src="browser.js"></script>')
s = change(s, '<div class="tools">', '<div class="tools"><button id="focus-mode" class="icon-button" aria-label="Режим читання без панелей" aria-pressed="false"><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 3H3v6m12-6h6v6M3 15v6h6m12-6v6h-6"/></svg></button>')
s = change(s, '</body>', '<button id="exit-focus" class="icon-button" aria-label="Повернути панелі" hidden><svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 9h6V3m12 6h-6V3M9 21v-6H3m12 6v-6h6"/></svg></button></body>')
p.write_text(s, encoding='utf-8')
p = out / 'reader.js'
s = p.read_text(encoding='utf-8')
assert s.rstrip().endswith('start();')
p.write_text(s.rstrip()[:-len('start();')]+'\n', encoding='utf-8')

# PNG versions of the existing Android book mark, with safe maskable margins.
im=Image.new('RGB',(1080,1080),'#315448')
d=ImageDraw.Draw(im)
def poly(points,color): d.polygon([(x*10,y*10) for x,y in points],fill=color)
poly([(26,37),(35,35),(44,37),(52,42),(52,74),(44,70),(35,68),(26,68)],'#F9EDCE')
poly([(82,37),(73,35),(64,37),(56,42),(56,74),(64,70),(73,68),(82,68)],'#F9EDCE')
poly([(36,45),(39,45),(39,50),(44,50),(44,53),(39,53),(39,61),(36,61),(36,53),(31,53),(31,50),(36,50)],'#315448')
for y in (48,55,62):
    d.line([(610,y*10),(680,(y-3)*10),(760,(y-3)*10)],fill='#AD925D',width=17)
for n in (192,512):
    im.resize((n,n),Image.Resampling.LANCZOS).save(out/f'icon-{n}.png',optimize=True)
(out/'.nojekyll').touch()
files=sorted(p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file() and p.name not in ('sw.js','.nojekyll'))
digest=hashlib.sha256()
for name in files:
    digest.update(name.encode());digest.update((out/name).read_bytes())
digest.update((out/'sw.js').read_bytes())
p=out/'sw.js'
p.write_text(p.read_text().replace('__REVISION__',digest.hexdigest()[:16]).replace('__FILES__',json.dumps(files)),encoding='utf-8')
# Verify the original edition is byte-identical.
for folder in ('data','scans'):
    for original in (source/folder).rglob('*'):
        if original.is_file():
            assert original.read_bytes()==(out/original.relative_to(source)).read_bytes()
print(f'Built {len(files)} web assets in {out}')
