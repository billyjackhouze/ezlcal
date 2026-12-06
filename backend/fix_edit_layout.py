from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Fix: wrap address fields in a proper grid-spanning div
old1 = """      <label class="l" for="ec_addr">Address</label><input type="text" id="ec_addr" value="${esc(c[6]||'')}">
      <label class="l">City / ST / Zip</label><div style="display:flex;gap:8px">
        <input type="text" id="ec_city" value="${esc(c[7]||'')}" placeholder="City" style="flex:1;min-width:0">
        <input type="text" id="ec_state" value="${esc(c[8]||'')}" placeholder="ST" style="width:60px">
        <input type="text" id="ec_zip" value="${esc(c[9]||'')}" placeholder="Zip" style="width:90px" inputmode="numeric">
      </div>
      <span></span><label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="ec_remote" ${c[11]?'checked':''}> Works remote</label>"""
new1 = """      <label class="l" for="ec_addr">Address</label><input type="text" id="ec_addr" value="${esc(c[6]||'')}">
      <label class="l">City / ST / Zip</label><div style="display:flex;gap:8px"><input type="text" id="ec_city" value="${esc(c[7]||'')}" placeholder="City" style="flex:1;min-width:0"><input type="text" id="ec_state" value="${esc(c[8]||'')}" placeholder="ST" style="width:60px"><input type="text" id="ec_zip" value="${esc(c[9]||'')}" placeholder="Zip" style="width:90px" inputmode="numeric"></div>
      <span></span><label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="ec_remote" ${c[11]?'checked':''}> Works remote</label>"""

# The real fix: move account chip inside the account field row, not as a separate grid item
old2 = """      <label class="l">Account</label>
      <div style="position:relative">
        <input type="text" id="ec_aq" placeholder="${acctIdx>=0?esc(ACC[acctIdx][0]):'Search to assign an account'}" autocomplete="off">
        <div id="ec_ares" style="position:absolute;left:0;right:0;background:var(--bg);border:1px solid var(--bord);border-radius:4px;z-index:10;display:none;max-height:160px;overflow-y:auto"></div>
      </div>
      <div id="ec_achip" style="margin-top:4px">${acctIdx>=0?`<span class="chip a" style="font-size:12px;display:inline-flex;align-items:center;gap:6px">${esc(ACC[acctIdx][0])}<button type="button" style="background:none;border:none;cursor:pointer;padding:0;font-size:14px" id="ec_aclr">&#x2715;</button></span>`:''}</div>"""
new2 = """      <label class="l">Account</label>
      <div>
        <div style="position:relative">
          <input type="text" id="ec_aq" placeholder="${acctIdx>=0?esc(ACC[acctIdx][0]):'Search to assign an account'}" autocomplete="off" style="width:100%">
          <div id="ec_ares" style="position:absolute;left:0;right:0;background:var(--bg);border:1px solid var(--bord);border-radius:4px;z-index:10;display:none;max-height:160px;overflow-y:auto"></div>
        </div>
        <div id="ec_achip" style="margin-top:4px">${acctIdx>=0?`<span class="chip a" style="font-size:12px;display:inline-flex;align-items:center;gap:6px">${esc(ACC[acctIdx][0])}<button type="button" style="background:none;border:none;cursor:pointer;padding:0;font-size:14px" id="ec_aclr">&#x2715;</button></span>`:''}</div>
      </div>"""

if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: account field wrapped")
else:
    print("MISS account field")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
