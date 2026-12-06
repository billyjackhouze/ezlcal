from pathlib import Path
html = Path(r"C:\Apps\ezlcal\web\index.html").read_text(encoding="utf-8")
idx = html.find("function detailHtml(k,i)")
idx2 = html.find("k==='c'", idx)
end = html.find("} else if(k===", idx2)
print(repr(html[idx2:end]))
