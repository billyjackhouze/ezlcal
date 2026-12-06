import psycopg, os
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))

# 1. Update bootstrap to include contact_id on offices
f = Path(r"C:\Apps\ezlcal\backend\app\main.py")
src = f.read_text(encoding="utf-8")

old1 = '"SELECT id,account_id,office_type,address,city,state,zip,phone,email,notes,source FROM account_offices"'
new1 = '"SELECT id,account_id,office_type,address,city,state,zip,phone,email,notes,source,contact_id FROM account_offices"'
if old1 in src:
    src = src.replace(old1, new1, 1)
    print("OK: offices query includes contact_id")
else:
    print("MISS offices query")

# Update offices array builder to include contact_id
old2 = '"offices": [[o["id"], o["account_id"], o["office_type"], o["address"], o["city"], o["state"], o["zip"], o["phone"],\n                     o["email"], o["notes"], o["source"]] for o in off],'
new2 = '"offices": [[o["id"], o["account_id"], o["office_type"], o["address"], o["city"], o["state"], o["zip"], o["phone"],\n                     o["email"], o["notes"], o["source"], o["contact_id"]] for o in off],'
if old2 in src:
    src = src.replace(old2, new2, 1)
    print("OK: offices array includes contact_id")
else:
    print("MISS offices array")

# Add PATCH endpoint for office contact_id
old3 = "\n@app.get(\"/api/map\")"
new3 = """
@app.patch("/api/offices/{office_id}/contact")
def set_office_contact(office_id: str, body: dict, u: dict = Depends(current_user)):
    contact_id = body.get("contact_id")  # None to unlink
    with pool.connection() as c, c.transaction():
        c.execute(
            "UPDATE account_offices SET contact_id=%s, updated_at=now() WHERE id=%s",
            (contact_id, office_id)
        )
    return {"ok": True}

@app.get("/api/map")"""
if old3 in src:
    src = src.replace(old3, new3, 1)
    print("OK: PATCH office contact endpoint added")
else:
    print("MISS map endpoint")

f.write_text(src, encoding="utf-8")

# 2. Update front end
f2 = Path(r"C:\Apps\ezlcal\web\index.html")
html = f2.read_text(encoding="utf-8")

# Update OFF object to include contact_id (index 11)
old4 = "offices:(boot.offices||[]).map(o=>({id:o[0],a:IX.a.has(o[1])?IX.a.get(o[1]):-1,type:o[2]||'',address:o[3]||'',city:o[4]||'',state:o[5]||'',zip:o[6]||'',phone:o[7]||'',email:o[8]||'',notes:o[9]||'',source:o[10]||'web'})).filter(o=>o.a>=0),"
new4 = "offices:(boot.offices||[]).map(o=>({id:o[0],a:IX.a.has(o[1])?IX.a.get(o[1]):-1,type:o[2]||'',address:o[3]||'',city:o[4]||'',state:o[5]||'',zip:o[6]||'',phone:o[7]||'',email:o[8]||'',notes:o[9]||'',source:o[10]||'web',contactId:o[11]||null})).filter(o=>o.a>=0),"
if old4 in html:
    html = html.replace(old4, new4, 1)
    print("OK: OFF includes contactId")
else:
    print("MISS OFF mapping")

# Add office display on contact detail - after appointments line
old5 = "      <dt>appointments</dt><dd>${evs.length}</dd></dl>"
new5 = """      <dt>appointments</dt><dd>${evs.length}</dd>
      ${(()=>{const off=OFF.filter(o=>o.contactId&&window.__K&&window.__K.c[ci]&&o.contactId===window.__K.c[ci]);return off.length?`<dt>office</dt><dd>${off.map(o=>`${esc(o.type)}: ${esc([o.address,o.city,o.state].filter(Boolean).join(', '))}`).join('<br>')}</dd>`:''})()}
      </dl>"""
if old5 in html:
    html = html.replace(old5, new5, 1)
    print("OK: office display on contact detail")
else:
    print("MISS detail display")

# Add office picker to edit form - after works remote
old6 = "      <span></span><label style=\"display:flex;gap:8px;align-items:center\"><input type=\"checkbox\" id=\"ec_remote\" ${c[11]?'checked':''}> Works remote</label>"
new6 = """      <span></span><label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="ec_remote" ${c[11]?'checked':''}> Works remote</label>
      <label class="l">Office</label>
      <div>
        <select id="ec_office" style="width:100%">
          <option value="">— No office assigned —</option>
          ${(()=>{const acctOffs=OFF.filter(o=>o.a===acctIdx||o.a===c[1]);const curOffId=OFF.find(o=>o.contactId&&window.__K&&window.__K.c[ci]&&o.contactId===window.__K.c[ci])?.id||'';return acctOffs.map(o=>`<option value="${esc(o.id)}" ${o.id===curOffId?'selected':''}>${esc(o.type)}: ${esc([o.address,o.city,o.state].filter(Boolean).join(', '))}</option>`).join('');})()}
        </select>
      </div>"""
if old6 in html:
    html = html.replace(old6, new6, 1)
    print("OK: office picker added to edit form")
else:
    print("MISS edit form office")

# Add office save to submit handler - after the main PUT call
old7 = "      close();toast('Contact saved');\n      if(window.render)window.render();"
new7 = """      // Save office assignment
      const offSel=document.getElementById('ec_office');
      if(offSel){
        const newOffId=offSel.value;
        const _cid=window.__K?window.__K.c[ci]:null;
        // Unlink old office if any
        const oldOff=OFF.find(o=>o.contactId&&_cid&&o.contactId===_cid);
        if(oldOff&&oldOff.id!==newOffId){
          await EZ.api('/offices/'+encodeURIComponent(oldOff.id)+'/contact',{method:'PATCH',body:JSON.stringify({contact_id:null})});
          oldOff.contactId=null;
        }
        // Link new office
        if(newOffId){
          await EZ.api('/offices/'+encodeURIComponent(newOffId)+'/contact',{method:'PATCH',body:JSON.stringify({contact_id:_cid})});
          const newOff=OFF.find(o=>o.id===newOffId);if(newOff)newOff.contactId=_cid;
        }
      }
      close();toast('Contact saved');
      if(window.render)window.render();"""
if old7 in html:
    html = html.replace(old7, new7, 1)
    print("OK: office save in submit handler")
else:
    print("MISS submit handler")

f2.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
