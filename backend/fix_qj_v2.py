from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Fix 1: renderQJBox attachment is happening before box.innerHTML replaces the table
# Move attachment to AFTER box.innerHTML is set by hooking into the search box render
# Instead, store data on the row via data-idx and look it up from the rows array
# Simpler: store rows on the tbody element itself

# Replace the renderQJBox attachment (wrong timing) with a data-idx approach
old1 = "}).join('');\n  tbody.querySelectorAll('tr.qjrow').forEach((tr,i)=>{tr._qjData=rows[i];tr._qjIsQuote=isQuote;});\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\">"
new1 = "}).join('');\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\">"
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: removed wrong-timing attachment from renderQJBox")
else:
    print("MISS old1")

# Instead store rows on box element, attach after box renders
# Find where renderQJBox sets the search input and table
old2 = "  box.innerHTML=`<div style=\"padding:6px 14px 2px\"><input class=\"srch\""
new2 = "  box._qjRows=rows;box._qjIsQuote=isQuote;\n  box.innerHTML=`<div style=\"padding:6px 14px 2px\"><input class=\"srch\""
if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: stored rows on box element")
else:
    print("MISS old2")

# Fix toggleQJDetail to get data from box._qjRows by row index
old3 = """function toggleQJDetail(tr){
  const det=tr.nextElementSibling;
  if(!det||!det.classList.contains('qjdetail'))return;
  const r=tr._qjData;
  if(r&&window.openQJDrawer){window.openQJDrawer(r,tr._qjIsQuote);return;}
  const open=det.style.display!=='none';
  tr.closest('tbody').querySelectorAll('tr.qjdetail').forEach(d=>d.style.display='none');
  if(!open)det.style.display='';
}"""
new3 = """function toggleQJDetail(tr){
  const det=tr.nextElementSibling;
  if(!det||!det.classList.contains('qjdetail'))return;
  const tbody=tr.closest('tbody');
  const box=tr.closest('[id]');
  const rows=box&&box._qjRows;
  if(rows&&window.openQJDrawer){
    const idx=Array.from(tbody.querySelectorAll('tr.qjrow')).indexOf(tr);
    if(idx>=0&&rows[idx]){window.openQJDrawer(rows[idx],box._qjIsQuote);return;}
  }
  const open=det.style.display!=='none';
  tbody.querySelectorAll('tr.qjdetail').forEach(d=>d.style.display='none');
  if(!open)det.style.display='';
}"""
if old3 in html:
    html = html.replace(old3, new3, 1)
    print("OK: toggleQJDetail uses box._qjRows")
else:
    print("MISS old3")

# Fix _renderMainQJRows - store rows on tbody
old4 = "  const _qjRows2=rows;\n  tbody.innerHTML=rows.map(r=>{"
new4 = "  tbody._qjRows=rows;tbody._qjIsQuote=isQuote;\n  tbody.innerHTML=rows.map(r=>{"
if old4 in html:
    html = html.replace(old4, new4, 1)
    print("OK: stored rows on tbody (main)")
else:
    print("MISS old4")

# Remove old _qjRows2 attachment at end of _renderMainQJRows
old5 = "tbody.querySelectorAll('tr.qjrow').forEach((tr,i)=>{tr._qjData=_qjRows2[i];tr._qjIsQuote=isQuote;});\n}"
new5 = "}"
if old5 in html:
    html = html.replace(old5, new5, 1)
    print("OK: removed old attachment from _renderMainQJRows")
else:
    print("MISS old5")

# Fix 2: Clean up drawer CSS - better styling
old_css = ".qj-drawer-head h3{flex:1;margin:0;font-size:15px;font-weight:600;}"
new_css = ".qj-drawer-head h3{flex:1;margin:0;font-size:15px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}"
if old_css in html:
    html = html.replace(old_css, new_css, 1)
    print("OK: drawer head ellipsis")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
