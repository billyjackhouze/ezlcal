from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Find all _qjRows occurrences
for name in ["_qjRows", "_qjRows2"]:
    idx = 0
    while True:
        idx = html.find(name, idx)
        if idx < 0: break
        print(f"{name} at {idx}:", repr(html[max(0,idx-30):idx+40]))
        idx += 1
