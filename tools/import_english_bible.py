"""Download public-domain eBible USFX editions and preserve source verse labels."""
import collections, hashlib, io, json, re, urllib.request, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
ROOT=Path('app/src/main/assets/reader/data/en')
ROOT.mkdir(parents=True,exist_ok=True)
SOURCES={'LXX':'englxxup','ASVBT':'engasvbt'}
NAMES={'LXX':'Updated Brenton English Septuagint','ASVBT':'American Standard Version Byzantine Text'}
def tag(e): return e.tag.rsplit('}',1)[-1]
def fetch(key):
    url='https://ebible.org/Scriptures/'+SOURCES[key]+'_usfx.zip'
    raw=urllib.request.urlopen(url,timeout=120).read()
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        files=[n for n in z.namelist() if n.lower().endswith('.xml')]
        assert files, 'No USFX XML'
        doc=ET.fromstring(z.read(max(files,key=lambda n:z.getinfo(n).file_size)))
    books={}
    for b in doc.iter():
        if tag(b)!='book': continue
        code=b.get('id','').upper()
        chapters=collections.defaultdict(list)
        c=None; v=None; parts=[]
        def flush():
            nonlocal v,parts
            if c and v is not None:
                t=' '.join(''.join(parts).split())
                if t:
                    chapters[c].append([int(v) if v.isdigit() else v,t])
            v=None;parts=[]
        def walk(e):
            nonlocal c,v
            k=tag(e)
            if k=='c':
                flush();c=int(e.get('id','0'));return
            if k=='v':
                flush();v=e.get('id','')
                if not re.fullmatch(r'\d+[a-z]?(?:[-–]\d+[a-z]?)?',v):raise ValueError((code,c,v))
                return
            if k=='ve':flush();return
            if k in {'f','x','fe','ef','ex','note','ref','rem','id','ide','h','h1','h2','toc','toc1','toc2','toc3','mt','mt1','mt2','s','s1','s2','s3','r','cl','cp','ca','va','vp','fig','periph','ms','mr','d','sp','sr','ip','is','io','imt','imt1','im','ipq','iq','ili','ib','ie','iex','table'}:return
            if v is not None and e.text:parts.append(e.text)
            for child in e:
                walk(child)
                if v is not None and child.tail:parts.append(child.tail)
            if k in {'p','q','m','q1','q2','q3','li','li1','li2'} and v is not None:parts.append(' ')
        walk(b);flush()
        if chapters:
            assert set(chapters)==set(range(1,max(chapters)+1)),(key,code,list(chapters))
            books[code]=[{'n':i,'mark':'','rows':chapters[i]} for i in range(1,max(chapters)+1)]
    assert books,(key,'No books parsed')
    print(key,sorted(books),hashlib.sha256(raw).hexdigest())
    return books,{'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'license':'Public Domain'}
# Keep distinct Greek source divisions rather than inventing a Ukrainian verse mapping.
OT=[
(0,'GEN','Genesis'),(1,'EXO','Exodus'),(2,'LEV','Leviticus'),(3,'NUM','Numbers'),(4,'DEU','Deuteronomy'),
(6,'JOS','Joshua'),(7,'JDG','Judges'),(8,'RUT','Ruth'),(9,'1SA','1 Samuel (1 Kingdoms)'),(10,'2SA','2 Samuel (2 Kingdoms)'),(11,'1KI','1 Kings (3 Kingdoms)'),(12,'2KI','2 Kings (4 Kingdoms)'),
(13,'1CH','1 Chronicles'),(14,'2CH','2 Chronicles'),(15,'EZR','Ezra and Nehemiah'),(16,'1ES','1 Esdras (2 Ezra)'),(17,'2ES','2 Esdras (3 Ezra)'),
(19,'TOB','Tobit'),(20,'JDT','Judith'),(21,'ESG','Esther (Greek)'),(22,'1MA','1 Maccabees'),(23,'2MA','2 Maccabees'),(24,'3MA','3 Maccabees'),
(26,'JOB','Job'),(27,'PSA','Psalms'),(28,'PRO','Proverbs'),(29,'ECC','Ecclesiastes'),(30,'SNG','Song of Solomon'),(31,'WIS','Wisdom of Solomon'),(32,'SIR','Sirach'),
(34,'ISA','Isaiah'),(35,'JER','Jeremiah'),(36,'LAM','Lamentations'),(37,'LJE','Epistle of Jeremiah'),(38,'BAR','Baruch'),(39,'EZK','Ezekiel'),(40,'DAG','Daniel (Greek)'),
(100,'SUS','Susanna'),(101,'BEL','Bel and the Dragon'),(45,'HOS','Hosea'),(46,'JOL','Joel'),(47,'AMO','Amos'),(48,'OBA','Obadiah'),(49,'JON','Jonah'),(50,'MIC','Micah'),(51,'NAM','Nahum'),(52,'HAB','Habakkuk'),(53,'ZEP','Zephaniah'),(54,'HAG','Haggai'),(55,'ZEC','Zechariah'),(56,'MAL','Malachi'),(102,'MAN','Prayer of Manasseh')]
NT=[(61,'MAT','Matthew'),(62,'MRK','Mark'),(59,'LUK','Luke'),(60,'JHN','John'),(87,'ACT','Acts'),(65,'JAS','James'),(66,'1PE','1 Peter'),(67,'2PE','2 Peter'),(68,'1JN','1 John'),(69,'2JN','2 John'),(70,'3JN','3 John'),(71,'JUD','Jude'),(73,'ROM','Romans'),(74,'1CO','1 Corinthians'),(75,'2CO','2 Corinthians'),(76,'GAL','Galatians'),(77,'EPH','Ephesians'),(78,'PHP','Philippians'),(79,'COL','Colossians'),(80,'1TH','1 Thessalonians'),(81,'2TH','2 Thessalonians'),(82,'1TI','1 Timothy'),(83,'2TI','2 Timothy'),(84,'TIT','Titus'),(85,'PHM','Philemon'),(86,'HEB','Hebrews'),(88,'REV','Revelation')]
def write(path,value):path.write_text(json.dumps(value,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
def main():
    sources={}; provenance={}
    for k in SOURCES:sources[k],provenance[k]=fetch(k)
    catalog=[];total=0
    for section,spec in [('old',OT),('new',NT)]:
        for ident,code,title in spec:
            key='ASVBT' if section=='new' or code=='2ES' else 'LXX'
            data=sources[key].get(code)
            assert data,(key,code,'Required book missing')
            assert all(ch['rows'] for ch in data),(key,code,'Empty chapter')
            count=sum(len(ch['rows']) for ch in data);total+=count
            aliases=[code,title.split(' (')[0],title.split(' (')[0].replace(' ','')]
            if code=='PSA':aliases+=['Psalm','Ps']
            if code=='JHN':aliases+=['Jn','Joh']
            if code=='MAT':aliases+=['Mt','Matt']
            catalog.append({'id':ident,'title':title,'original':title,'aliases':aliases,'section':section,'group':'Old Testament' if section=='old' else 'New Testament','count':len(data),'edition':NAMES[key],'sourceCode':code})
            write(ROOT/f'{ident}.json',data)
    assert len(NT)==27 and total>30000,(len(NT),total)
    assert 'beginning' in json.loads((ROOT/'0.json').read_text())[0]['rows'][0][1].lower()
    assert any('God so loved' in t for v,t in json.loads((ROOT/'60.json').read_text())[2]['rows'])
    write(ROOT/'catalog.json',catalog)
    write(ROOT/'provenance.json',{'sources':provenance,'books':len(catalog),'rows':total,'versification':'source-native; no cross-edition verse mapping'})
    print('English books:',len(catalog),'verse rows:',total)
if __name__=='__main__':main()
