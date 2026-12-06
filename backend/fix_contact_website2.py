from pathlib import Path

# 1. Update main.py bootstrap contacts query to include website
f = Path(r"C:\Apps\ezlcal\backend\app\main.py")
src = f.read_text(encoding="utf-8")

old1 = '"SELECT id,name,account_id,title,email,phone_direct,phone_mobile,address,city,state,zip,linkedin,work_remote,active"'
new1 = '"SELECT id,name,account_id,title,email,phone_direct,phone_mobile,address,city,state,zip,linkedin,work_remote,active,website"'
if old1 in src:
    src = src.replace(old1, new1, 1)
    print("OK: contacts query updated")
else:
    print("MISS query")

# Update contacts array builder to include website (index 14 in raw = c[14])
old2 = '"contacts": [[x["id"], x["name"], x["account_id"], x["title"], x["email"], x["phone_direct"], x["phone_mobile"],\n                      x["address"], x["city"], x["state"], x["zip"], x["linkedin"], x["work_remote"], x["active"]] for x in con],'
new2 = '"contacts": [[x["id"], x["name"], x["account_id"], x["title"], x["email"], x["phone_direct"], x["phone_mobile"],\n                      x["address"], x["city"], x["state"], x["zip"], x["linkedin"], x["work_remote"], x["active"], x["website"] or ""] for x in con],'
if old2 in src:
    src = src.replace(old2, new2, 1)
    print("OK: contacts array builder updated")
else:
    print("MISS array builder")

# Update PUT contacts to allow website
old3 = '    allowed = {"name_first","name_last","title","email","phone_mobile","phone_direct",\n               "linkedin","address","city","state","zip","work_remote"}'
new3 = '    allowed = {"name_first","name_last","title","email","phone_mobile","phone_direct",\n               "linkedin","website","address","city","state","zip","work_remote"}'
if old3 in src:
    src = src.replace(old3, new3, 1)
    print("OK: PUT allowed fields updated")
else:
    print("MISS PUT")

f.write_text(src, encoding="utf-8")

# 2. Update web/index.html
f2 = Path(r"C:\Apps\ezlcal\web\index.html")
html = f2.read_text(encoding="utf-8")

# Update contacts bootstrap mapping - add website (c[14] in raw -> mapped index 13 was last)
# CON array: [name,acctIdx,title,email,direct,mobile,addr,city,state,zip,linkedin,work_remote,active]
# Need to add website after active -> index 13
old4 = "contacts:boot.contacts.map(c=>[c[1],c[2]!=null&&IX.a.has(c[2])?IX.a.get(c[2]):-1,c[3]||'',c[4]||'',c[5]||'',c[6]||'',c[7]||'',c[8]||'',c[9]||'',c[10]||'',c[11]||'',!!c[12],c[13]!==false]),"
new4 = "contacts:boot.contacts.map(c=>[c[1],c[2]!=null&&IX.a.has(c[2])?IX.a.get(c[2]):-1,c[3]||'',c[4]||'',c[5]||'',c[6]||'',c[7]||'',c[8]||'',c[9]||'',c[10]||'',c[11]||'',!!c[12],c[13]!==false,c[14]||'']),"
if old4 in html:
    html = html.replace(old4, new4, 1)
    print("OK: CON mapping updated (website=c[13])")
else:
    print("MISS CON mapping")

# Add website to contact detail view - after linkedin line
old5 = "${c[10]?`<dt>LinkedIn</dt><dd><a target=\"_blank\" rel=\"noopener\" href=\"${esc(/^https?:/.test(c[10])?c[10]:'https://'+c[10])}\">Profile</a></dd>`:''}"
new5 = "${c[10]?`<dt>LinkedIn</dt><dd><a target=\"_blank\" rel=\"noopener\" href=\"${esc(/^https?:/.test(c[10])?c[10]:'https://'+c[10])}\">Profile</a></dd>`:''}\n      ${c[13]?`<dt>Website</dt><dd><a target=\"_blank\" rel=\"noopener\" href=\"${esc(/^https?:/.test(c[13])?c[13]:'https://'+c[13])}\">${esc(c[13])}</a></dd>`:''}"
if old5 in html:
    html = html.replace(old5, new5, 1)
    print("OK: website added to detail view")
else:
    print("MISS detail view")

# Add website field to edit form - after linkedin
old6 = "      <label class=\"l\" for=\"ec_linkedin\">LinkedIn</label><input type=\"text\" id=\"ec_linkedin\" placeholder=\"linkedin.com/in/name\" value=\"${esc(c[10]||'')}\">"
new6 = "      <label class=\"l\" for=\"ec_linkedin\">LinkedIn</label><input type=\"text\" id=\"ec_linkedin\" placeholder=\"linkedin.com/in/name\" value=\"${esc(c[10]||'')}\">\n      <label class=\"l\" for=\"ec_website\">Website</label><input type=\"text\" id=\"ec_website\" placeholder=\"company.com\" value=\"${esc(c[13]||'')}\">"
if old6 in html:
    html = html.replace(old6, new6, 1)
    print("OK: website field added to edit form")
else:
    print("MISS edit form")

# Add website to edit submit body
old7 = "      linkedin:document.getElementById('ec_linkedin').value.trim(),"
new7 = "      linkedin:document.getElementById('ec_linkedin').value.trim(),\n      website:document.getElementById('ec_website').value.trim(),"
if old7 in html:
    html = html.replace(old7, new7, 1)
    print("OK: website in submit body")
else:
    print("MISS submit body")

# Update CON[ci] in memory after save to include website
old8 = "CON[ci][9]=body.zip;CON[ci][10]=body.linkedin;CON[ci][11]=body.work_remote;"
new8 = "CON[ci][9]=body.zip;CON[ci][10]=body.linkedin;CON[ci][11]=body.work_remote;CON[ci][13]=body.website||'';"
if old8 in html:
    html = html.replace(old8, new8, 1)
    print("OK: CON memory update includes website")
else:
    print("MISS memory update")

f2.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
