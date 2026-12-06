"""Editorial replacements checked against the Ukrainian appendix text."""
import json,re
from pathlib import Path

def apply_editorial(source,result):
    data=json.loads(Path(__file__).with_name('english_appendix_editorial.json').read_text(encoding='utf-8'))
    docs={d['id']:d for d in result['documents']}
    originals={d['id']:d for d in source['documents']}
    def replace(obj,text):
        # Keep cell and paragraph topology and original dominant emphasis.
        runs=obj['runs'];first=runs[0] if runs else ['',False,False,'']
        obj['runs']=[[text,first[1],first[2],first[3]]]
    def text(obj):return ''.join(r[0] for r in obj['runs']).strip()
    h=docs['harmony']['sections'][0]['blocks']
    uh=originals['harmony']['sections'][0]['blocks']
    rows=h[0]['rows'];urows=uh[0]['rows']
    assert len(rows)==len(urows)
    for c,t in zip(rows[0],['','Gospel narrative','','Chapters and verses of the Evangelists']):replace(c,t)
    for c,t in zip(rows[1],['','Matthew','Mark','Luke','John']):replace(c,t)
    ids=[];s=0
    for row,urow in zip(rows[2:],urows[2:]):
        key=text(urow[0])
        if key.isdigit():
            n=int(key);ids.append(n);replace(row[1],data['harmony'][n-1])
        elif len(row)==1:
            replace(row[0],data['harmonySections'][s]);s+=1
    assert ids==list(range(1,176)) and s==len(data['harmonySections']),(ids,s)
    replace(h[1],'* A bold number indicates the last verse of the specified chapter.')
    c=docs['calendar']['sections'][0]['blocks'];assert len(c)==7
    rows=c[0]['rows'];assert len(rows)==14
    for cell,t in zip(rows[0],['Month number','Ancient and Assyro-Babylonian names, days in the month and special observances','Corresponding modern calendar months']):replace(cell,t)
    for cell,t in zip(rows[1],['Sacred year','Civil year']):replace(cell,t)
    for row,(desc,month) in zip(rows[2:],data['calendar']):
        assert len(row)==4
        replace(row[2],desc);replace(row[3],month)
    for block,t in zip(c[1:],data['calendarProse']):replace(block,t)
    p=docs['psalms']['sections'][0]['blocks'];assert len(p)==5
    for i,t in zip([0,2,4],data['psalmProse']):replace(p[i],t)
    # Keep original comparison layout and subscript/strong spans. In English
    # translate only the repeated phrase; do not compress the column separators.
    for i in (1,3):
        src=originals['psalms']['sections'][0]['blocks'][i]['runs']
        dst=p[i]['runs']
        assert len(src)==len(dst)
        if i==1:
            for a,b in zip(src,dst):
                b[0]=a[0].replace('і т. д.','and so on.')
        else:
            for a,b in zip(src,dst):
                t=a[0]
                if not re.search(r'[А-Яа-яІіЇїЄє]',t):b[0]=t
    replacements={'Неділя про митаря і фарисея':'Sunday of the Publican and the Pharisee','Неділя вербна, або цвітоносна':'Palm Sunday'}
    replacements.update({"24. Ікони Божої Матері “Всіх скорботних радість”":"24. Icon of the Mother of God, Joy of All Who Sorrow","8. Собор архистратига Михаїла":"8. Synaxis of the Archangel Michael","1. Обрізання Господнє. Св. Василія Великого":"1. Circumcision of the Lord; St Basil the Great","5. Навечір’я Богоявлення":"5. Eve of Theophany","17. Преподобного Антонія Великого":"17. Venerable Anthony the Great","20. Преподобного Євфимія Великого":"20. Venerable Euthymius the Great","30. Свв Василія Великого, Григорія Богослова та Іоана Золотоустого":"30. Saints Basil the Great, Gregory the Theologian and John Chrysostom","24. Перше і друге знайдення глави Іоана Предтечі":"24. First and Second Finding of the Head of John the Forerunner","Стрітення Володимирської ікони Пресв. Богородиці":"Meeting of the Vladimir Icon of the Most Holy Theotokos","25. Третє знайдення глави Іоана Предтечі":"25. Third Finding of the Head of John the Forerunner","2. Св. великомученика Іоана Нового":"2. Holy Great Martyr John the New","23. Стрітення Володимирської ікони Пресв. Богородиці":"23. Meeting of the Vladimir Icon of the Most Holy Theotokos","29. Усікновення глави Іоана Предтечі":"29. Beheading of John the Forerunner","П’ята седмиця":"Fifth Week","Субота велика – на ранній, після великого славослів’я: Єзек. 37, 1–14.":"Holy Saturday – at Matins, after the Great Doxology: Ezekiel 37:1–14.","Свята велика середа":"Holy and Great Wednesday"})
    for d in result['documents']:
        if d['id'] not in ('apostol','paremii'):continue
        u=originals[d['id']]
        for sec,usec in zip(d['sections'],u['sections']):
            if usec['title'] in replacements:sec['title']=replacements[usec['title']]
            for b,ub in zip(sec['blocks'],usec['blocks']):
                if b['kind']!='table' and text(ub) in replacements:replace(b,replacements[text(ub)])

    # The two lectionaries have complete deterministic English editorial texts.
    reviewed=json.loads(Path(__file__).with_name('english_lectionary_edited.json').read_text(encoding='utf-8'))
    for doc in reviewed['documents']:
        old=originals[doc['id']]
        assert len(doc['sections'])==len(old['sections'])
        for s,u in zip(doc['sections'],old['sections']):
            assert len(s['blocks'])==len(u['blocks'])
            assert all(b['kind']==c['kind'] for b,c in zip(s['blocks'],u['blocks']))
        index=next(i for i,d in enumerate(result['documents']) if d['id']==doc['id'])
        result['documents'][index]=doc
