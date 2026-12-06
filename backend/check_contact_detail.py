from pathlib import Path
html = Path(r"C:\Apps\ezlcal\web\index.html").read_text(encoding="utf-8")
# Find contact detail render
idx = html.find("function detailHtml(k,i)")
if idx < 0: idx = html.find("detailHtml")
print(repr(html[idx:idx+100]))
# Find where contact detail is rendered
idx2 = html.find("goto=\"c:")
print("\ncontact goto:", repr(html[max(0,idx2-50):idx2+200]))
