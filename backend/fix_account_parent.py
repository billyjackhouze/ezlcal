from pathlib import Path
f = Path(r"C:\Apps\ezlcal\backend\app\main.py")
src = f.read_text(encoding="utf-8")

# Add parent_id to AccountIn model
old1 = "    homepage: str = \"\"\n\n\n@app.post(\"/api/accounts\")"
new1 = "    homepage: str = \"\"\n    parent_id: str | None = None\n\n\n@app.post(\"/api/accounts\")"
if old1 in src:
    src = src.replace(old1, new1, 1)
    print("OK: parent_id in AccountIn")
else:
    print("MISS model")

# Add parent_id to INSERT
old2 = '            """INSERT INTO accounts (id,name,types,address,city,state,zip,homepage,\n               sales_ytd,sales_py,quotes_ytd,updated_at)\n               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,0,0,0,now())""",\n            (acct_id, name, types, body.address.strip()[:300], body.city.strip()[:120],\n             body.state.strip()[:40], body.zip.strip()[:20], body.homepage.strip()[:300]),'
new2 = '            """INSERT INTO accounts (id,name,types,address,city,state,zip,homepage,parent_id,root_id,\n               sales_ytd,sales_py,quotes_ytd,updated_at)\n               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,0,0,0,now())""",\n            (acct_id, name, types, body.address.strip()[:300], body.city.strip()[:120],\n             body.state.strip()[:40], body.zip.strip()[:20], body.homepage.strip()[:300],\n             body.parent_id or None, body.parent_id or None),'
if old2 in src:
    src = src.replace(old2, new2, 1)
    print("OK: parent_id in INSERT")
else:
    print("MISS INSERT")

f.write_text(src, encoding="utf-8")
print("Done")
