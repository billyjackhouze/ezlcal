from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# The issue: onclick="setPrimaryContact(${i},${c})" - i is acctIdx, c is conIdx
# but a[13] in the onclick refers to ACC[i][13] which is fine
# Real issue: the extra <td> breaks the table colspan or causes JS error

# Check if the new td broke something - revert to simpler inline approach
# Remove the extra <td> we added, put the button inside the name cell instead
old1 = "data-goto=\"c:${c}\"><b>${esc(C[0])}</b></button>${C[2]?`<div class=\"muted\" style=\"font-size:12px\">${esc(C[2])}</div>`:\'\'}</td><td>${(()=>{const isPrimary=a[13]&&window.__K&&a[13]===window.__K.c[c];return `<button type=\"button\" class=\"linkbtn\" style=\"font-size:11px;color:${isPrimary?'var(--accent)':'var(--muted)'}\" onclick=\"setPrimaryContact(${i},${c})\">${isPrimary?'★ Primary':'☆ Set primary'}</button>`;})()}</td>"
new1 = "data-goto=\"c:${c}\"><b>${esc(C[0])}</b></button>${C[2]?`<div class=\"muted\" style=\"font-size:12px\">${esc(C[2])}</div>`:\'\'}<button type=\"button\" class=\"linkbtn\" style=\"font-size:10px;color:${ACC[i][13]&&window.__K&&ACC[i][13]===window.__K.c[c]?'var(--accent)':'var(--muted)'}\" onclick=\"setPrimaryContact(${i},${c})\">${ACC[i][13]&&window.__K&&ACC[i][13]===window.__K.c[c]?'★':'☆'}</button></td>"
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: primary button moved into name cell")
else:
    print("MISS row fix")

# Remove the Primary column header we added
old2 = '<th>Name</th><th>Primary</th><th>Mobile</th><th>Direct</th><th>Email</th>'
new2 = '<th>Name</th><th>Mobile</th><th>Direct</th><th>Email</th>'
if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: removed Primary column header")
else:
    print("MISS header")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
