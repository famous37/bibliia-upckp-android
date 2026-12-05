#!/usr/bin/env python3
"""Build four reproducible Ukrainian reading PDFs from the verified corpus."""
import argparse, json, re, hashlib
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent
INK=colors.HexColor('#26211e')
ACCENT=colors.HexColor('#654e38')
MUTED=colors.HexColor('#544f48')
FONT=Path('/usr/share/fonts/truetype/dejavu')
for name,file in [('Serif','DejaVuSerif.ttf'),('SerifBold','DejaVuSerif-Bold.ttf'),('SerifItalic','DejaVuSerif-Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT/file)))
pdfmetrics.registerFontFamily('Serif',normal='Serif',bold='SerifBold',italic='SerifItalic',boldItalic='SerifBold')
def style(name,**kw):
    return ParagraphStyle(name,fontName='Serif',fontSize=10.3,leading=15,textColor=INK,**kw)
styles={
 'body':style('body',alignment=TA_JUSTIFY,spaceAfter=6,allowWidows=0,allowOrphans=0),
 'heading':ParagraphStyle('heading',fontName='SerifBold',fontSize=15,leading=20,textColor=ACCENT,spaceBefore=13,spaceAfter=10,keepWithNext=True),
 'front':ParagraphStyle('front',fontName='SerifBold',fontSize=19,leading=26,alignment=TA_CENTER,textColor=INK,spaceAfter=16),
 'sub':ParagraphStyle('sub',fontName='Serif',fontSize=12,leading=18,alignment=TA_CENTER,textColor=ACCENT,spaceAfter=10),
 'note':ParagraphStyle('note',fontName='Serif',fontSize=8.5,leading=12,textColor=MUTED,leftIndent=4*mm,spaceAfter=5),
 'refs':ParagraphStyle('refs',fontName='SerifItalic',fontSize=8.2,leading=11.5,textColor=ACCENT,leftIndent=4*mm,spaceAfter=5),
 'end':style('end',spaceAfter=9),
 'toc':ParagraphStyle('toc',fontName='Serif',fontSize=10.5,leading=16,textColor=INK,leftIndent=0,firstLineIndent=0,spaceAfter=3),
}
class Book(SimpleDocTemplate):
    def afterFlowable(self,flowable):
        if isinstance(flowable,Paragraph) and flowable.style.name=='heading' and hasattr(flowable,'chapter_key'):
            key=flowable.chapter_key
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(flowable.getPlainText(),key,level=0,closed=False)
            self.notify('TOCEntry',(0,flowable.getPlainText(),self.page,key))
def paragraph(text,kind='body'):
    return Paragraph(escape(text),styles[kind])
def page(canvas,doc):
    canvas.saveState()
    canvas.setTitle(doc.title)
    if doc.page>1:
        w,h=A5
        canvas.setFont('Serif',8)
        canvas.setFillColor(MUTED)
        canvas.drawCentredString(w/2,h-10*mm,'Іполит Римський  ·  Тлумачення на Даниїла')
        canvas.setStrokeColor(colors.HexColor('#d4c7b5'))
        canvas.line(17*mm,h-13*mm,w-17*mm,h-13*mm)
        canvas.drawCentredString(w/2,9*mm,str(doc.page))
    canvas.restoreState()
def refs_text(refs,names):
    labels={'quotation':'цитата','paraphrase':'парафраз','commentary':'тлумачення','allusion':'алюзія'}
    result=[]
    for r in refs:
        v=str(r['verse_start'])
        if r['verse_end']!=r['verse_start']: v+='–'+str(r['verse_end'])
        result.append(f"{names[r['book_id']]} {r['chapter']}:{v} ({labels[r['relation']]})")
    return '; '.join(result)
def build(n,sections,names,out):
    roman=['I','II','III','IV'][n-1]
    path=out/f'Hippolytus_Daniel_UA_{roman}_2026.pdf'
    title=f'Іполит Римський — Тлумачення на книгу пророка Даниїла. Книга {roman}'
    doc=Book(str(path),pagesize=A5,leftMargin=17*mm,rightMargin=17*mm,topMargin=20*mm,bottomMargin=17*mm,title=title,author='Іполит Римський')
    story=[Spacer(1,34*mm),paragraph('СВЯЩЕННОМУЧЕНИК ІПОЛИТ РИМСЬКИЙ','sub'),
           paragraph('Тлумачення на книгу пророка Даниїла','front'),paragraph('Книга '+roman,'sub'),
           Spacer(1,10*mm),paragraph('Українське видання · 2026','sub'),PageBreak(),
           paragraph('Зміст','front')]
    toc=TableOfContents()
    toc.levelStyles=[styles['toc']]
    toc.dotsMinLevel=0
    story.extend([toc,PageBreak()])
    last=None
    for s in sections:
        chapter=int(s['section'].split('.')[1])
        if chapter!=last:
            h=paragraph(f'Глава {chapter}','heading')
            h.chapter_key=f'book-{n}-chapter-{chapter}'
            story.append(h)
            last=chapter
        text=Paragraph(f"<b>{escape(s['section'])}</b>  {escape(s['uk'])}",styles['body'])
        story.append(text)
        if s['bible_refs']:
            story.append(paragraph('Біблійні відповідники: '+refs_text(s['bible_refs'],names),'refs'))
        note=s.get('literary_revision_note') or s.get('revision_note')
        if note:
            story.append(paragraph('Примітка. '+note,'note'))
    story.extend([PageBreak(),paragraph('Джерела та редакція','front'),
      paragraph('Hippolyt. Kommentar zu Daniel. Georg Nathanael Bonwetsch / Marcel Richard (Hg.). 2. Auflage. Die griechischen christlichen Schriftsteller, Neue Folge 7. Berlin, 2000.','end'),
      Paragraph('Цифрове джерело: <link href="https://github.com/PatristicTextArchive/pta_data/tree/ef861ab391ea35c5d85b41dd8d7ba2bf65530b21/data/pta0037/pta001" color="#654e38">Patristic Text Archive (BBAW), 2020</link>. Ліцензія <link href="https://creativecommons.org/licenses/by/4.0/" color="#654e38">CC BY 4.0</link>. Український переклад і покажчик є похідною редакцією.',styles['end']),
      paragraph('[…] — лакуна; [ ] — редакційне доповнення. Німецький текст використано як відповідник слов’янського свідка. Повний критичний апарат видання 2000 року не входить до цифрового джерела; це видання не претендує на відтворення повного апарату.','end'),
      paragraph('Українська редакція та підготовка видання — Василь Шлемко.','end'),
      paragraph('2026','sub')])
    doc.multiBuild(story)
    pdf=PdfReader(str(path))
    extracted='\n'.join(p.extract_text() or '' for p in pdf.pages)
    found=re.findall(r'(?m)^\s*('+str(n)+r'\.\d+\.\d+)\s',extracted)
    expected=[s['section'] for s in sections]
    if found!=expected:
        raise ValueError(f'{path.name}: extracted section identifiers differ: {len(found)} vs {len(expected)}')
    if len(pdf.outline)!=len({s['section'].split('.')[1] for s in sections}):
        raise ValueError(f'{path.name}: outline mismatch')
    return dict(file=path.name,pages=len(pdf.pages),sections=len(sections),notes=sum(bool(s.get('literary_revision_note') or s.get('revision_note')) for s in sections),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    names={b['id']:b['title'] for b in json.loads(args.catalog.read_text(encoding='utf-8'))}
    args.out.mkdir(parents=True,exist_ok=True)
    books=[json.loads((ROOT/'data'/f'book-{n}.json').read_text(encoding='utf-8')) for n in range(1,5)]
    assert [len(b) for b in books]==[180,195,163,323]
    report=[build(n,b,names,args.out) for n,b in enumerate(books,1)]
    assert sum(x['sections'] for x in report)==861
    assert sum(x['notes'] for x in report)==353
    (args.out/'PDF-AUDIT.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (args.out/'SHA256SUMS.txt').write_text(''.join(f"{x['sha256']}  {x['file']}\n" for x in report),encoding='utf-8')
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':
    main()
