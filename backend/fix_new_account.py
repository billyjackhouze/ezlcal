from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

old = "const a=j.account;const newIdx=ACC.length;K.a.push(a[0]);IX.a.set(a[0],newIdx);\n      ACC.push([a[1],a[2]||'',a[3]!=null&&IX.a.has(a[3])?IX.a.get(a[3]):-1,a[4]!=null&&IX.a.has(a[4])?IX.a.get(a[4]):-1,a[5]||0,a[6]||0,a[7]||0,a[8]||'',a[9]||'',a[10]||'',a[11]||'',a[12]||'',a[13]||'']);\n      conByAcct[newIdx]=[];close();toast('Company added');\n      if(onCreated)onCreated(newIdx,a[0]);else{S.view='a';S.sel.a=newIdx;render();}"
new = "const a=j.account;const _ACC=window.__CON?ACC:ACC;const _K=window.__K||{a:[]};const _IX=window.__IX||{a:new Map()};const _cba=window.__conByAcct||conByAcct;const _S=window.__S||S;const _r=window.render||render;const newIdx=ACC.length;_K.a.push(a[0]);_IX.a.set(a[0],newIdx);\n      ACC.push([a[1],a[2]||'',a[3]!=null&&_IX.a.has(a[3])?_IX.a.get(a[3]):-1,a[4]!=null&&_IX.a.has(a[4])?_IX.a.get(a[4]):-1,a[5]||0,a[6]||0,a[7]||0,a[8]||'',a[9]||'',a[10]||'',a[11]||'',a[12]||'',a[13]||'']);\n      _cba[newIdx]=[];close();toast('Company added');\n      if(onCreated)onCreated(newIdx,a[0]);else{_S.view='a';_S.sel.a=newIdx;_r();}"

if old in html:
    html = html.replace(old, new, 1)
    print("OK: openNewAccount success handler fixed")
else:
    print("MISS")
    # Find it
    idx = html.find("const a=j.account;const newIdx=ACC.length;K.a.push")
    print("Context:", repr(html[idx:idx+100]))

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
