"""Import checksum-verified public-domain eBible USFM editions and preserve source verse labels."""
import collections, hashlib, io, json, re, urllib.request, zipfile
from pathlib import Path
ROOT=Path('app/src/main/assets/reader/data/en')
ROOT.mkdir(parents=True,exist_ok=True)
SOURCES={'LXX':'englxxup','ASVBT':'engasvbt'}
NAMES={'LXX':'Updated Brenton English Septuagint','ASVBT':'American Standard Version Byzantine Text'}
# Archived, unchanged eBible USFM packages; verify the published SHA-256
# rather than relying on a live download from the server returning HTTP 403.
HASHES={'LXX':'2bca3a239561a69ec001c3ca75a3d48dda0c1c715bb5b5dbe6dded117607441e','ASVBT':'cb85ed5119f70ced33d950590220b3dafaf89d4a86304531101aab14025afde1'}
def native_notes(source):
    """Extract edition-native notes independently of the canonical verse rows."""
    notes=collections.defaultdict(lambda:collections.defaultdict(list))
    pattern=re.compile(r'\\(?:c|v)\s+(\d+[a-z]?(?:[-–]\d+[a-z]?)?)|\\(f|fe|x|ef|ex)\s+(.*?)\\\2\*',re.S)
    c=None;v=None
    for m in pattern.finditer(source):
        if m[1]:
            if m[0].startswith('\\c '):c=int(m[1]);v=None
            else:v=m[1]
            continue
        if c is None or v is None:continue
        body=m[3]
        body=re.sub(r'^\s*\S+\s*','',body,count=1)
        body=re.sub(r'\\(?:fr|xo)\s+[^\\]*','',body)
        body=re.sub(r'\\\+?w\s+([^\\|]+)(?:\|[^\\]*?)?\\\+?w\*',r'\1',body)
        body=re.sub(r'\\\+?[a-z][a-z0-9]*(?:\*|[ \t]+)','',body,flags=re.I)
        body=' '.join(body.split())
        if not body or '\\' in body:continue
        notes[c][v].append({'kind':'parallel' if m[2] in ('x','ex') else 'note','text':body})
    return notes

def parse_usfm(source):
    annotations=native_notes(source)
    source=re.sub(r'\\(?:f|fe|ef|x|ex|fig|va|vp|ca)\s.*?\\(?:f|fe|ef|x|ex|fig|va|vp|ca)\*','',source,flags=re.S)
    code=re.search(r'^\\id\s+(\S+)',source,re.M).group(1).upper()
    chapters=collections.defaultdict(list)
    c=None;v=None;parts=[]
    def flush():
        nonlocal v,parts
        if v is not None:
            t=' '.join(' '.join(parts).split())
            # Remove inline word attributes, preserving the displayed word.
            t=re.sub(r'\\\+?w\s+([^\\|]+)(?:\|[^\\]*?)?\\\+?w\*',r'\1',t)
            t=re.sub(r'\\\+?(?:add|nd|wj|it|bd|bdit|em|sc|sup|qt|tl|no|ord|pn|k|sls|sig|bk|dc|rq|qs|qac|lik|liv|rb)(?:\*| )', '',t)
            # Closing markers have no whitespace delimiter: preserve the real following space.
            t=' '.join(t.split())
            assert '\\' not in t,(code,c,v,t[:150])
            if t:chapters[c].append([int(v) if v.isdigit() else v,t])
        v=None;parts=[]
    tokens=re.split(r'(\\(?:c|v)\s+\d+[a-z]?(?:[-–]\d+[a-z]?)?)(?=\s|$)',source)
    for token in tokens:
        if re.fullmatch(r'\\c\s+\d+',token):
            flush();c=int(token.split()[1]);continue
        if re.fullmatch(r'\\v\s+\d+[a-z]?(?:[-–]\d+[a-z]?)?',token):
            flush();v=token.split()[1];continue
        if v is None:continue
        # Section headings, references and metadata belong to presentation,
        # not the preceding verse. Remove only their marked lines.
        token=re.sub(r'(?m)^[ \t]*\\(?:s\d*|ms\d*|mr|r|sr|d|sp|cl|cp|rem|h\d*|toc\d*|mt\d*|mte\d*|qc|b|pb)\b[^\n]*',' ',token)
        token=re.sub(r'\\(?:p|m|q\d*|qm\d*|qr|qa|qd|pi\d*|mi|pc|pr|cls|pmo|pm|pmc|pmr|li\d*|lim\d*|nb|po|ph\d*|b)\b[ \t]*',' ',token)
        parts.append(token)
    flush()
    if not chapters:return code,[]
    for chapter,rows in chapters.items():
        labels=[str(v) for v,t in rows]
        assert len(labels)==len(set(labels)),(code,chapter,'duplicate verse label')
        assert all(t.strip() for v,t in rows),(code,chapter,'empty verse')
    assert set(chapters)==set(range(1,max(chapters)+1)),(code,list(chapters))
    return code,[dict(n=i,mark='',rows=chapters[i],**({'nativeNotes':dict(annotations[i])} if annotations.get(i) else {})) for i in range(1,max(chapters)+1)]
def fetch(key):
    required={code for _,code,_ in NT} | {'2ES'} if key=='ASVBT' else {code for _,code,_ in OT if code!='2ES'}
    filename=SOURCES[key]+'_usfm.zip'
    url='https://raw.githubusercontent.com/basil/bible/master/sources/'+filename
    req=urllib.request.Request(url,headers={'User-Agent':'Bibliia-Android-build/1.0'})
    raw=urllib.request.urlopen(req,timeout=120).read()
    digest=hashlib.sha256(raw).hexdigest()
    assert digest==HASHES[key],(filename,'SHA-256 mismatch',digest)
    books={}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for name in z.namelist():
            if not name.lower().endswith(('.usfm','.sfm')):continue
            source=z.read(name).decode('utf-8-sig')
            if not re.search(r'^\\id\s+',source,re.M) or not re.search(r'\\v\s+\d',source):continue
            code=re.search(r'^\\id\s+(\S+)',source,re.M).group(1).upper()
            if code not in required:continue
            code,data=parse_usfm(source)
            if data:
                assert code not in books,(key,code,'duplicate')
                books[code]=data
    assert set(books)==required,(key,'missing',sorted(required-set(books)))
    print(key,sorted(books),digest,flush=True)
    return books,{'url':url,'original':'https://ebible.org/Scriptures/'+filename,'sha256':digest,'license':'Public Domain'}
# Keep distinct Greek source divisions rather than inventing a Ukrainian verse mapping.
OT=[
(0,'GEN','Genesis'),(1,'EXO','Exodus'),(2,'LEV','Leviticus'),(3,'NUM','Numbers'),(4,'DEU','Deuteronomy'),
(6,'JOS','Joshua'),(7,'JDG','Judges'),(8,'RUT','Ruth'),(9,'1SA','1 Samuel (1 Kingdoms)'),(10,'2SA','2 Samuel (2 Kingdoms)'),(11,'1KI','1 Kings (3 Kingdoms)'),(12,'2KI','2 Kings (4 Kingdoms)'),
(13,'1CH','1 Chronicles'),(14,'2CH','2 Chronicles'),(102,'MAN','Prayer of Manasseh'),(15,'EZR','Ezra and Nehemiah'),(16,'1ES','1 Esdras (2 Ezra)'),(17,'2ES','2 Esdras (3 Ezra)'),
(19,'TOB','Tobit'),(20,'JDT','Judith'),(21,'ESG','Esther (Greek)'),(22,'1MA','1 Maccabees'),(23,'2MA','2 Maccabees'),(24,'3MA','3 Maccabees'),
(26,'JOB','Job'),(27,'PSA','Psalms'),(28,'PRO','Proverbs'),(29,'ECC','Ecclesiastes'),(30,'SNG','Song of Solomon'),(31,'WIS','Wisdom of Solomon'),(32,'SIR','Sirach'),
(34,'ISA','Isaiah'),(35,'JER','Jeremiah'),(36,'LAM','Lamentations'),(37,'LJE','Epistle of Jeremiah'),(38,'BAR','Baruch'),(39,'EZK','Ezekiel'),(40,'DAG','Daniel (Greek)'),
(100,'SUS','Susanna'),(101,'BEL','Bel and the Dragon'),(45,'HOS','Hosea'),(46,'JOL','Joel'),(47,'AMO','Amos'),(48,'OBA','Obadiah'),(49,'JON','Jonah'),(50,'MIC','Micah'),(51,'NAM','Nahum'),(52,'HAB','Habakkuk'),(53,'ZEP','Zephaniah'),(54,'HAG','Haggai'),(55,'ZEC','Zechariah'),(56,'MAL','Malachi')]
NT=[(61,'MAT','Matthew'),(62,'MRK','Mark'),(59,'LUK','Luke'),(60,'JHN','John'),(87,'ACT','Acts'),(65,'JAS','James'),(66,'1PE','1 Peter'),(67,'2PE','2 Peter'),(68,'1JN','1 John'),(69,'2JN','2 John'),(70,'3JN','3 John'),(71,'JUD','Jude'),(73,'ROM','Romans'),(74,'1CO','1 Corinthians'),(75,'2CO','2 Corinthians'),(76,'GAL','Galatians'),(77,'EPH','Ephesians'),(78,'PHP','Philippians'),(79,'COL','Colossians'),(80,'1TH','1 Thessalonians'),(81,'2TH','2 Thessalonians'),(82,'1TI','1 Timothy'),(83,'2TI','2 Timothy'),(84,'TIT','Titus'),(85,'PHM','Philemon'),(86,'HEB','Hebrews'),(88,'REV','Revelation')]
# Use the Ukrainian printed-edition classification, while preserving the English
# edition's distinct books and native verse numbering. The Prayer of Manasseh
# follows Chronicles, where it appears in the Ukrainian edition.
BOOK_GROUPS=[
    ('Pentateuch', [0,1,2,3,4]),
    ('Historical Books', [6,7,8,9,10,11,12,13,14,102,15,16,17,19,20,21,22,23,24]),
    ('Wisdom Books', [26,27,28,29,30,31,32]),
    ('Major Prophets', [34,35,36,37,38,39,40,100,101]),
    ('Minor Prophets', [45,46,47,48,49,50,51,52,53,54,55,56]),
    ('The Holy Gospels', [61,62,59,60]),
    ('Historical Book', [87]),
    ('Catholic Epistles', [65,66,67,68,69,70,71]),
    ('Pauline Epistles', [73,74,75,76,77,78,79,80,81,82,83,84,85,86]),
    ('Prophetic Book', [88]),
]
GROUP_BY_ID={bid:name for name,ids in BOOK_GROUPS for bid in ids}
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
            aliases+= {9:['1 Kingdoms','1 Sam'],10:['2 Kingdoms','2 Sam'],11:['3 Kingdoms','1 Kgs'],12:['4 Kingdoms','2 Kgs'],15:['Ezra','Nehemiah'],16:['2 Ezra'],17:['3 Ezra'],30:['Song of Songs','Canticles'],32:['Ecclesiasticus'],37:['Letter of Jeremiah'],102:['Manasseh']}.get(ident,[])
            if code=='PSA':aliases+=['Psalm','Ps']
            if code=='JHN':aliases+=['Jn','Joh']
            if code=='MAT':aliases+=['Mt','Matt']
            catalog.append({'id':ident,'title':title,'original':title,'aliases':aliases,'section':section,'group':GROUP_BY_ID[ident],'count':len(data),'edition':NAMES[key],'sourceCode':code})
            write(ROOT/f'{ident}.json',data)
    assert len(NT)==27 and total>30000,(len(NT),total)
    assert 'beginning' in json.loads((ROOT/'0.json').read_text())[0]['rows'][0][1].lower()
    assert any('god so loved' in t.lower() for v,t in json.loads((ROOT/'60.json').read_text())[2]['rows'])
    # Keep the four traditional printed-edition articles in both languages.
    for ident,title in [[89,"Monetary Units in the New Testament"],[90,"On Canonical and Non-canonical Books"],[92,"A Sermon on the Bible"],[93,"How to Read Holy Scripture"]]:
        assert (ROOT/f'{ident}.json').is_file(),ident
        catalog.append(dict(id=ident,title=title,original=title,aliases=[],section='app',group='Appendices',count=1))
    write(ROOT/'catalog.json',catalog)
    write(ROOT/'provenance.json',{'sources':provenance,'books':len(catalog),'rows':total,'versification':'source-native; no cross-edition verse mapping'})
    print('English books:',len(catalog),'verse rows:',total)
if __name__=='__main__':main()
