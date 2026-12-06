from pathlib import Path
html = Path(r"C:\Apps\ezlcal\web\index.html").read_text(encoding="utf-8")
idx = html.find("setPrimaryContact")
while idx >= 0:
    print(idx, repr(html[max(0,idx-100):idx+100]))
    idx = html.find("setPrimaryContact", idx+1)
    if idx > 90000: break
