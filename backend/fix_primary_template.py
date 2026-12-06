from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# The nested backtick/quote in the style attr is likely breaking the outer template literal
# Fix: use a function call instead of inline expression
old1 = '<button type=\"button\" class=\"linkbtn\" style=\"font-size:10px;color:${ACC[i][13]&&window.__K&&ACC[i][13]===window.__K.c[c]?\'var(--accent)\':\'var(--muted)\'}" onclick=\"setPrimaryContact(${i},${c})\">${ACC[i][13]&&window.__K&&ACC[i][13]===window.__K.c[c]?\'★\':\'☆\'}</button>'
new1 = '<button type="button" class="linkbtn" style="font-size:11px" onclick="setPrimaryContact(${i},${c})" id="pbc_${i}_${c}"></button>'

if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: simplified primary button")
else:
    print("MISS - finding actual string")
    idx = html.find("setPrimaryContact")
    while idx >= 0:
        print(idx, repr(html[max(0,idx-80):idx+60]))
        idx = html.find("setPrimaryContact", idx+1)
        if idx > 80000: break

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
