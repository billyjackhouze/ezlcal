from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Fix: use type instead of isQuote in _renderMainQJRows
old = "  tbody._qjRows=rows;tbody._qjIsQuote=isQuote;\n  tbody.innerHTML=rows.map(r=>{"
new = "  tbody._qjRows=rows;tbody._qjIsQuote=(type==='quotes');\n  tbody.innerHTML=rows.map(r=>{"
if old in html:
    html = html.replace(old, new, 1)
    print("OK: fixed isQuote in _renderMainQJRows")
else:
    print("MISS")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
