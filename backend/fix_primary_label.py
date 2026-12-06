from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

old = '<button type="button" class="linkbtn" style="font-size:11px" onclick="setPrimaryContact(${i},${c})" id="pbc_${i}_${c}"></button>'
new = '${ACC[i][13]&&window.__K&&ACC[i][13]===window.__K.c[c]?\'<span title="Primary contact" style="color:var(--accent);font-size:13px">★</span>\':\'<button type="button" class="linkbtn" style="font-size:11px;color:var(--muted)" onclick="setPrimaryContact(\'+i+\',\'+c+\')" title="Set as primary">☆</button>\'}'
if old in html:
    html = html.replace(old, new, 1)
    print("OK: primary button labeled")
else:
    print("MISS")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
