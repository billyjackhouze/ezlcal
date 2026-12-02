from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Fix _renderMainQJRows - remove duplicate _qjRows2 decl, keep only _qjRows2
old1 = "  const _qjRows=rows;\n  const _qjRows2=rows;\n  tbody.innerHTML=rows.map"
new1 = "  const _qjRows2=rows;\n  tbody.innerHTML=rows.map"
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: removed duplicate _qjRows in _renderMainQJRows")
else:
    print("MISS dup")

# Fix renderQJBox - add _qjRows declaration before its tbody.innerHTML
# Find the renderQJBox tbody.innerHTML (the one at ~37xxx area)
# It should have the join that ends with box.innerHTML
old2 = "}).join('');\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\">"
new2 = "}).join('');\n  tbody.querySelectorAll('tr.qjrow').forEach((tr,i)=>{tr._qjData=rows[i];tr._qjIsQuote=isQuote;});\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\">"
if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: added attachment to renderQJBox")
else:
    print("MISS renderQJBox join")

# Remove the broken attachment that was added to wrong place
old3 = "}).join('');\n  tbody.querySelectorAll('tr.qjrow').forEach((tr,i)=>{tr._qjData=_qjRows[i];tr._qjIsQuote=isQuote;});\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\">"
# This is the one we just added above - check if old one with _qjRows still exists
idx = html.find("_qjData=_qjRows[i]")
print(f"_qjRows[i] occurrences: {html.count('_qjData=_qjRows[i]')}")
if html.count("_qjData=_qjRows[i]") > 0:
    old4 = "tbody.querySelectorAll('tr.qjrow').forEach((tr,i)=>{tr._qjData=_qjRows[i];tr._qjIsQuote=isQuote;});\n  b"
    new4 = "b"
    html = html.replace(old4, new4, 1)
    print("OK: removed stale _qjRows attachment")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
