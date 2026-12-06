from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Add account field to edit form - after website field
old1 = "      <label class=\"l\" for=\"ec_addr\">Address</label>"
new1 = """      <label class="l">Account</label>
      <div style="position:relative">
        <input type="text" id="ec_aq" placeholder="${acctIdx>=0?esc(ACC[acctIdx][0]):'Search to assign an account'}" autocomplete="off">
        <div id="ec_ares" style="position:absolute;left:0;right:0;background:var(--bg);border:1px solid var(--bord);border-radius:4px;z-index:10;display:none;max-height:160px;overflow-y:auto"></div>
      </div>
      <div id="ec_achip" style="margin-top:4px">${acctIdx>=0?`<span class="chip a" style="font-size:12px;display:inline-flex;align-items:center;gap:6px">${esc(ACC[acctIdx][0])}<button type="button" style="background:none;border:none;cursor:pointer;padding:0;font-size:14px" id="ec_aclr">&#x2715;</button></span>`:''}</div>
      <label class="l" for="ec_addr">Address</label>"""
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: account field added to edit form")
else:
    print("MISS form field")

# Add account search logic and tracking to edit form JS
old2 = "  setTimeout(()=>{const n=document.getElementById('ec_first');if(n)n.focus();},30);"
new2 = """  setTimeout(()=>{const n=document.getElementById('ec_first');if(n)n.focus();},30);
  let _ecAcctIdx=acctIdx;
  const ecAq=document.getElementById('ec_aq');
  const ecAres=document.getElementById('ec_ares');
  const ecAchip=document.getElementById('ec_achip');
  const setEcAcct=(idx)=>{_ecAcctIdx=idx;ecAq.value='';ecAres.style.display='none';
    ecAchip.innerHTML=idx>=0?`<span class="chip a" style="font-size:12px;display:inline-flex;align-items:center;gap:6px">${esc(ACC[idx][0])}<button type="button" style="background:none;border:none;cursor:pointer;padding:0;font-size:14px" id="ec_aclr2">&#x2715;</button></span>`:'';
    const clr2=document.getElementById('ec_aclr2');if(clr2)clr2.onclick=()=>setEcAcct(-1);
  };
  const clrBtn=document.getElementById('ec_aclr');if(clrBtn)clrBtn.onclick=()=>setEcAcct(-1);
  if(ecAq)ecAq.oninput=()=>{
    const q=ecAq.value.trim().toLowerCase();
    if(q.length<2){ecAres.style.display='none';return;}
    const hits=ACC.map((a,i)=>({i,n:a[0]})).filter(x=>x.n.toLowerCase().includes(q)).slice(0,8);
    ecAres.innerHTML=hits.map(x=>`<button type="button" style="display:block;width:100%;text-align:left;padding:7px 10px;background:none;border:none;border-bottom:1px solid var(--hover);cursor:pointer;font-size:13px" data-ai="${x.i}">${esc(x.n)}</button>`).join('');
    ecAres.querySelectorAll('button').forEach(b=>b.onclick=()=>setEcAcct(+b.dataset.ai));
    ecAres.style.display=hits.length?'block':'none';
  };"""
if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: account search logic added")
else:
    print("MISS logic")

# Add account_id to submit body
old3 = "      linkedin:document.getElementById('ec_linkedin').value.trim(),"
new3 = "      account_id:_ecAcctIdx>=0&&window.__accIds?window.__accIds[_ecAcctIdx]:null,\n      linkedin:document.getElementById('ec_linkedin').value.trim(),"
if old3 in html:
    html = html.replace(old3, new3, 1)
    print("OK: account_id in submit body")
else:
    print("MISS submit body")

# Allow account_id in PUT endpoint
f2 = Path(r"C:\Apps\ezlcal\backend\app\main.py")
src = f2.read_text(encoding="utf-8")
old4 = '    allowed = {"name_first","name_last","title","email","phone_mobile","phone_direct",\n               "linkedin","website","address","city","state","zip","work_remote"}'
new4 = '    allowed = {"name_first","name_last","title","email","phone_mobile","phone_direct",\n               "linkedin","website","address","city","state","zip","work_remote","account_id"}'
if old4 in src:
    src = src.replace(old4, new4, 1)
    print("OK: account_id allowed in PUT")
else:
    print("MISS PUT allowed")
f2.write_text(src, encoding="utf-8")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
