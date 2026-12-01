from import_church_appendices import extract,content,flatten,sections
html='<article><div class="entry-content"><p>ВЕРЕСЕНЬ</p><p>Бут. <strong>1</strong>, 1–3.<br>Далі</p><table><tr><th colspan="2">Заголовок</th></tr><tr><td>А</td><td><em>Б</em></td></tr></table><p>СЕРПЕНЬ</p><p>Останній текст</p></div><footer>Сміття</footer></article>'.encode()
bs=extract(content(html,["ВЕРЕСЕНЬ","Останній текст"]))
assert len(bs)==5
assert any(t=="1" and b for t,b,i,v in bs[1]["runs"])
assert bs[2]["rows"][0][0]["colspan"]==2
assert "Сміття" not in flatten(bs)
assert flatten([b for s in sections(bs,"paremii") for b in s["blocks"]])==flatten(bs)
print("Appendix import: ordered content, chapter emphasis, tables, section splitting passed")
