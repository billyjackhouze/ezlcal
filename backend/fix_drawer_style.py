from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# 1. Wider drawer - 520px -> 640px
old1 = ".qj-drawer{position:fixed;top:0;right:0;width:min(520px,100vw);"
new1 = ".qj-drawer{position:fixed;top:0;right:0;width:min(640px,100vw);"
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: wider drawer")
else:
    print("MISS width")

# 2. Better section separation - more padding and background contrast
old2 = ".qj-section{padding:12px 16px 0;}"
new2 = ".qj-section{padding:16px 20px 0;}"
if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: section padding")

# 3. Section title more prominent
old3 = ".qj-section-title{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:0 0 8px;}"
new3 = ".qj-section-title{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);margin:0 0 10px;padding-bottom:6px;border-bottom:2px solid var(--accent);display:inline-block;}"
if old3 in html:
    html = html.replace(old3, new3, 1)
    print("OK: section title")

# 4. Section dividers more visible - stronger border
old4 = 'style="border-top:1px solid var(--bord);padding-top:14px;margin-top:4px;"'
new4 = 'style="border-top:2px solid var(--bord);padding-top:16px;margin-top:8px;"'
count = html.count(old4)
if count:
    html = html.replace(old4, new4)
    print(f"OK: stronger dividers ({count})")
else:
    print("MISS dividers")

# 5. Bigger bolder total at bottom
old5 = "${fv('Total',r.total_amount?fmt.format(r.total_amount):null)}"
new5 = "${r.total_amount?`<div class=\"qj-field\" style=\"grid-column:1/-1\"><label>Grand total</label><span style=\"font-size:20px;font-weight:700;color:var(--text)\">${fmt.format(r.total_amount)}</span></div>`:''}"
if old5 in html:
    html = html.replace(old5, new5, 1)
    print("OK: bold total")
else:
    print("MISS total")

# 6. Fields section background tint
old6 = '<div class="qj-section" style="padding-top:14px;"><div class="qj-fields">'
new6 = '<div class="qj-section" style="padding-top:16px;background:var(--hover);margin-bottom:4px;padding-bottom:12px;"><div class="qj-fields">'
if old6 in html:
    html = html.replace(old6, new6, 1)
    print("OK: fields tint")
else:
    print("MISS fields tint")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
