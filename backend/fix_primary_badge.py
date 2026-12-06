from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Find the contact row in the account contacts table
idx = html.find("data-goto=\"c:${c}\"")
print("Contact row at:", idx)
print(repr(html[idx:idx+200]))
