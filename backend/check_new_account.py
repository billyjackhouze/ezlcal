from pathlib import Path
html = Path(r"C:\Apps\ezlcal\web\index.html").read_text(encoding="utf-8")
idx = html.find("function openNewAccount")
end = html.find("\nfunction ", idx+1)
print(repr(html[idx:end]))
