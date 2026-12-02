from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Find what broke in _renderMainQJRows
idx = html.find("_renderMainQJRows")
while idx >= 0:
    chunk = html[idx:idx+50]
    print(idx, repr(chunk))
    idx = html.find("_renderMainQJRows", idx+1)

# Check the join end for main
idx2 = html.find("_qjRows2")
print("\n_qjRows2 context:", repr(html[max(0,idx2-20):idx2+200]))
