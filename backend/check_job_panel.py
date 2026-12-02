from pathlib import Path
html = Path(r"C:\Apps\ezlcal\web\index.html").read_text(encoding="utf-8")

# Find toggleQJDetail function
idx = html.find("function toggleQJDetail")
end = html.find("\nfunction ", idx+1)
print("toggleQJDetail:", repr(html[idx:end]))

# Find qjdetail CSS
idx2 = html.find("qjdetail-body")
print("\nqjdetail-body CSS:", repr(html[max(0,idx2-50):idx2+150]))
