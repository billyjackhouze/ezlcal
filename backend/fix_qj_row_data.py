from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Find the renderQJBox row render - attach _qjData to tr
# The row is built as a template literal string - we need to store data on the tr after render
# Find where renderQJBox builds tbody.innerHTML and add a post-render data attachment

old = "  tbody.innerHTML=rows.map(r=>{\n    const d=((r[dateKey]||r.quote_date||r.job_date)||'').slice(0,10)||'—';"
new = "  const _qjRows=rows;\n  tbody.innerHTML=rows.map(r=>{\n    const d=((r[dateKey]||r.quote_date||r.job_date)||'').slice(0,10)||'—';"
if old in html:
    html = html.replace(old, new, 1)
    print("OK: stored rows ref")
else:
    print("MISS rows ref")

# After tbody.innerHTML is set, attach data to each tr
old2 = "  tbody.innerHTML=rows.map(r=>{\n    const d=((r[dateKey]||r.quote_date||r.job_date)||'').slice(0,10)||'—';"
# Find the join('') that ends the map and attach data after
old3 = "}).join('');\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\">"
new3 = "}).join('');\n  tbody.querySelectorAll('tr.qjrow').forEach((tr,i)=>{tr._qjData=_qjRows[i];tr._qjIsQuote=isQuote;});\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\">"
if old3 in html:
    html = html.replace(old3, new3, 1)
    print("OK: attached row data to trs (renderQJBox)")
else:
    print("MISS renderQJBox join")

# Same for _renderMainQJRows
old4 = "  tbody.innerHTML=rows.map(r=>{\n    const d=((r[dateKey]||r.quote_date||r.job_date)||'').slice(0,10)||'—';\n    const searchStr=[r.job_number,r.buyer_name,r.customer_name,r.account_name"
new4 = "  const _qjRows2=rows;\n  tbody.innerHTML=rows.map(r=>{\n    const d=((r[dateKey]||r.quote_date||r.job_date)||'').slice(0,10)||'—';\n    const searchStr=[r.job_number,r.buyer_name,r.customer_name,r.account_name"
if old4 in html:
    html = html.replace(old4, new4, 1)
    print("OK: stored rows ref (main)")
else:
    print("MISS main rows ref")

old5 = "}).join('');\n}"  # end of _renderMainQJRows
# Be more specific
old5 = "  tbody.innerHTML=rows.map(r=>{\n    const d=((r[dateKey]"
# Find second occurrence - in _renderMainQJRows
idx1 = html.find("}).join('');\n  box.innerHTML=")
idx2 = html.find("}).join('');\n}", idx1+1)
if idx2 >= 0:
    old5 = html[idx2:idx2+20]
    new5 = "}).join('');\n  tbody.querySelectorAll('tr.qjrow').forEach((tr,i)=>{tr._qjData=_qjRows2[i];tr._qjIsQuote=isQuote;});\n}"
    html = html[:idx2] + new5 + html[idx2+len("}).join('');\n}"):]
    print("OK: attached row data to trs (main)")
else:
    print("MISS main join end")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
