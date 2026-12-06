from pathlib import Path

# ── 1. main.py ──────────────────────────────────────────────────────────────
f = Path(r"C:\Apps\ezlcal\backend\app\main.py")
src = f.read_text(encoding="utf-8")

# Add office_id to contacts query
old1 = '"SELECT id,name,account_id,title,email,phone_direct,phone_mobile,address,city,state,zip,linkedin,work_remote,active,website"'
new1 = '"SELECT id,name,account_id,title,email,phone_direct,phone_mobile,address,city,state,zip,linkedin,work_remote,active,website,office_id"'
if old1 in src:
    src = src.replace(old1, new1, 1)
    print("OK: contacts query + office_id")
else:
    print("MISS contacts query")

# Add office_id to contacts array builder (index 15)
old2 = 'x["website"] or ""] for x in con],'
new2 = 'x["website"] or "", x["office_id"] or ""] for x in con],'
if old2 in src:
    src = src.replace(old2, new2, 1)
    print("OK: contacts array + office_id")
else:
    print("MISS contacts array")

# Add primary_contact_id to accounts query
old3 = '" a.last_order, a.address, a.city, a.state, a.zip, a.homepage"'
new3 = '" a.last_order, a.address, a.city, a.state, a.zip, a.homepage, a.primary_contact_id"'
if old3 in src:
    src = src.replace(old3, new3, 1)
    print("OK: accounts query + primary_contact_id")
else:
    print("MISS accounts query")

# Add primary_contact_id to accounts array builder (index 14, after homepage)
old4 = 'a["last_order"].isoformat() if a["last_order"] else None,\n             a["address"], a["city"], a["state"], a["zip"], a["homepage"]]'
new4 = 'a["last_order"].isoformat() if a["last_order"] else None,\n             a["address"], a["city"], a["state"], a["zip"], a["homepage"], a["primary_contact_id"] or ""]'
if old4 in src:
    src = src.replace(old4, new4, 1)
    print("OK: accounts array + primary_contact_id")
else:
    print("MISS accounts array")

# Allow office_id in contacts PUT
old5 = '    allowed = {"name_first","name_last","title","email","phone_mobile","phone_direct",\n               "linkedin","website","address","city","state","zip","work_remote","account_id"}'
new5 = '    allowed = {"name_first","name_last","title","email","phone_mobile","phone_direct",\n               "linkedin","website","address","city","state","zip","work_remote","account_id","office_id"}'
if old5 in src:
    src = src.replace(old5, new5, 1)
    print("OK: PUT contacts allows office_id")
else:
    print("MISS PUT contacts")

# Add PATCH /api/accounts/{id}/primary-contact endpoint
old6 = "\n@app.patch(\"/api/accounts/{account_id}\")"
new6 = """
@app.patch("/api/accounts/{account_id}/primary-contact")
def set_primary_contact(account_id: str, body: dict, u: dict = Depends(current_user)):
    contact_id = body.get("contact_id")
    with pool.connection() as c, c.transaction():
        c.execute(
            "UPDATE accounts SET primary_contact_id=%s, updated_at=now() WHERE id=%s",
            (contact_id or None, account_id)
        )
    return {"ok": True}

@app.patch("/api/accounts/{account_id}")"""
if old6 in src:
    src = src.replace(old6, new6, 1)
    print("OK: primary-contact endpoint added")
else:
    print("MISS primary-contact endpoint")

f.write_text(src, encoding="utf-8")

# ── 2. index.html ───────────────────────────────────────────────────────────
f2 = Path(r"C:\Apps\ezlcal\web\index.html")
html = f2.read_text(encoding="utf-8")

# Add office_id to CON mapping (index 13 = website, 14 = office_id)
old7 = "contacts:boot.contacts.map(c=>[c[1],c[2]!=null&&IX.a.has(c[2])?IX.a.get(c[2]):-1,c[3]||'',c[4]||'',c[5]||'',c[6]||'',c[7]||'',c[8]||'',c[9]||'',c[10]||'',c[11]||'',!!c[12],c[13]!==false,c[14]||'']),"
new7 = "contacts:boot.contacts.map(c=>[c[1],c[2]!=null&&IX.a.has(c[2])?IX.a.get(c[2]):-1,c[3]||'',c[4]||'',c[5]||'',c[6]||'',c[7]||'',c[8]||'',c[9]||'',c[10]||'',c[11]||'',!!c[12],c[13]!==false,c[14]||'',c[15]||'']),"
if old7 in html:
    html = html.replace(old7, new7, 1)
    print("OK: CON + office_id (c[14])")
else:
    print("MISS CON mapping")

# Add primary_contact_id to ACC mapping (index 13 after homepage)
old8 = "accounts:boot.accounts.map(a=>[a[1],a[2]||'',a[3]!=null&&IX.a.has(a[3])?IX.a.get(a[3]):-1,a[4]!=null&&IX.a.has(a[4])?IX.a.get(a[4]):-1,a[5]||0,a[6]||0,a[7]||0,a[8]||'',a[9]||'',a[10]||'',a[11]||'',a[12]||'',a[13]||'']),"
new8 = "accounts:boot.accounts.map(a=>[a[1],a[2]||'',a[3]!=null&&IX.a.has(a[3])?IX.a.get(a[3]):-1,a[4]!=null&&IX.a.has(a[4])?IX.a.get(a[4]):-1,a[5]||0,a[6]||0,a[7]||0,a[8]||'',a[9]||'',a[10]||'',a[11]||'',a[12]||'',a[13]||'',a[14]||'']),"
if old8 in html:
    html = html.replace(old8, new8, 1)
    print("OK: ACC + primary_contact_id (a[13])")
else:
    print("MISS ACC mapping")

# Show office on contact detail view + Add office button
old9 = "${(()=>{const off=OFF.filter(o=>o.contactId&&window.__K&&window.__K.c[ci]&&o.contactId===window.__K.c[ci]);return off.length?`<dt>office</dt><dd>${off.map(o=>`${esc(o.type)}: ${esc([o.address,o.city,o.state].filter(Boolean).join(', '))}`).join('<br>')}</dd>`:''})()}"
new9 = "${(()=>{const _cid=window.__K&&window.__K.c[ci];const myOff=OFF.filter(o=>!o.deleted&&o.contactId&&o.contactId===_cid);return myOff.length?`<dt>office</dt><dd>${myOff.map(o=>`${esc(o.type)}: ${esc([o.address,o.city,o.state].filter(Boolean).join(', '))}`).join('<br>')}</dd>`:''})()}"
if old9 in html:
    html = html.replace(old9, new9, 1)
    print("OK: office display updated")
else:
    print("MISS office display")

# Add "Set as primary" button to contacts table on account detail
old10 = '`<tr class="${C[12]?\'\':`inactive`}"><td><button class="linkbtn" data-goto="c:${c}"><b>${esc(C[0])}</b></button>${C[2]?`<div class="muted" style="font-size:12px">${esc(C[2])}</div>`:\'\'}</td>'
new10 = '`<tr class="${C[12]?\'\':`inactive`}"><td><button class="linkbtn" data-goto="c:${c}"><b>${esc(C[0])}</b></button>${C[2]?`<div class="muted" style="font-size:12px">${esc(C[2])}</div>`:\'\'}${a[13]&&window.__K&&a[13]===window.__K.c[c]?\'<span class="chip" style="font-size:10px;padding:1px 5px;background:var(--accent);color:#fff">Primary</span>\':\'\'}</td>'
if old10 in html:
    html = html.replace(old10, new10, 1)
    print("OK: Primary badge on contacts table")
else:
    print("MISS contacts table")

# Add Set Primary + Add Office buttons to contacts box header
old11 = '<button class="btn" style="height:26px;padding:0 9px;font-size:12px" onclick="event.stopPropagation();openNewContact(${i})">+ Add contact</button>'
new11 = '<button class="btn" style="height:26px;padding:0 9px;font-size:12px" onclick="event.stopPropagation();openNewContact(${i})">+ Add contact</button>'
# Already fine - leave contacts header as-is

f2.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
