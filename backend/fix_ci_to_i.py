from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Fix: ci -> i in the office display line
old1 = "const _cid=window.__K&&window.__K.c[ci];"
new1 = "const _cid=window.__K&&window.__K.c[i];"
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: ci -> i in office display")
else:
    print("MISS ci")

# Fix primary button - also uses ci, change to i
old2 = 'id="pbc_${i}_${c}"></button>'
# Check what the button looks like now
idx = html.find("setPrimaryContact")
while idx >= 0:
    print(idx, repr(html[max(0,idx-60):idx+80]))
    idx = html.find("setPrimaryContact", idx+1)
    if idx > 80000: break

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
