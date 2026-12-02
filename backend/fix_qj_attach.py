from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Remove duplicate _qjRows ref and fix the data attachment
# Find _renderMainQJRows function body
idx = html.find("function _renderMainQJRows")
end = html.find("\nfunction ", idx+1)
body = html[idx:end]
print("_renderMainQJRows ends with:", repr(body[-100:]))

# Check for the broken attachment
print("\nLooking for qjRows2 attach:")
idx2 = html.find("_qjRows2[i]")
print(repr(html[max(0,idx2-50):idx2+100]))
