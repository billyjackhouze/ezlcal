from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

old = "data-goto=\"c:${c}\"><b>${esc(C[0])}</b></button>${C[2]?`<div class=\"muted\" style=\"font-size:12px\">${esc(C[2])}</div>`:\'\'}</td>"
new = "data-goto=\"c:${c}\"><b>${esc(C[0])}</b></button>${C[2]?`<div class=\"muted\" style=\"font-size:12px\">${esc(C[2])}</div>`:\'\'}</td><td>${(()=>{const isPrimary=a[13]&&window.__K&&a[13]===window.__K.c[c];return `<button type=\"button\" class=\"linkbtn\" style=\"font-size:11px;color:${isPrimary?'var(--accent)':'var(--muted)'}\" onclick=\"setPrimaryContact(${i},${c})\">${isPrimary?'★ Primary':'☆ Set primary'}</button>`;})()}</td>"

if old in html:
    html = html.replace(old, new, 1)
    print("OK: Primary badge + set button added")
else:
    print("MISS")

# Add setPrimaryContact function before window.openNewContact
js = """
function setPrimaryContact(acctIdx,conIdx){
  const isPrimary=ACC[acctIdx][13]&&window.__K&&ACC[acctIdx][13]===window.__K.c[conIdx];
  const newCid=isPrimary?null:(window.__K?window.__K.c[conIdx]:null);
  EZ.api('/accounts/'+encodeURIComponent(window.__accIds[acctIdx])+'/primary-contact',
    {method:'PATCH',body:JSON.stringify({contact_id:newCid})})
  .then(r=>{if(r&&r.ok){ACC[acctIdx][13]=newCid||'';toast(isPrimary?'Primary contact cleared':'Primary contact set');if(window.render)window.render();}
    else toast('Could not update');});
}
window.setPrimaryContact=setPrimaryContact;
"""
old2 = "\nwindow.openNewContact=openNewContact;"
if old2 in html:
    html = html.replace(old2, js + "\nwindow.openNewContact=openNewContact;", 1)
    print("OK: setPrimaryContact function added")
else:
    print("MISS anchor")

# Add Primary column header to contacts table
old3 = '<th>Name</th><th>Mobile</th><th>Direct</th><th>Email</th><th class="num">Sales YTD</th><th class="num">Prior yr</th><th class="num">Quotes YTD</th>'
new3 = '<th>Name</th><th>Primary</th><th>Mobile</th><th>Direct</th><th>Email</th><th class="num">Sales YTD</th><th class="num">Prior yr</th><th class="num">Quotes YTD</th>'
if old3 in html:
    html = html.replace(old3, new3, 1)
    print("OK: Primary column header added")
else:
    print("MISS table header")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
