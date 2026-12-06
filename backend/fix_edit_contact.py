from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# 1. Add Edit button to contact header
old1 = "<div><h1>${esc(c[0])}</h1>${c[2]?`<div class=\"muted\">${esc(c[2])}</div>`:''}<div class=\"chips\""
new1 = "<div><h1>${esc(c[0])}</h1>${c[2]?`<div class=\"muted\">${esc(c[2])}</div>`:''}<button class=\"btn\" style=\"margin-top:6px;height:28px;padding:0 10px;font-size:12px\" onclick=\"openEditContact(${i})\">Edit contact</button><div class=\"chips\""
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: edit button added")
else:
    print("MISS header")

# 2. Add openEditContact function before window.openNewContact line
js = """
function openEditContact(ci){
  const c=CON[ci];
  let m=document.getElementById('modal');if(!m){m=document.createElement('div');m.id='modal';document.body.appendChild(m);}
  const acctIdx=c[1]>=0?c[1]:-1;
  m.innerHTML=`<div class="scrim" data-scrim><form class="sheet" style="max-width:520px"><header><h2>Edit contact</h2><button type="button" class="btn icon" id="ec_x">&#x2715;</button></header>
    <div class="form">
      <label class="l" for="ec_first">First name</label><input type="text" id="ec_first" value="${esc(c[0].split(' ')[0]||'')}" required>
      <label class="l" for="ec_last">Last name</label><input type="text" id="ec_last" value="${esc(c[0].split(' ').slice(1).join(' ')||'')}">
      <label class="l" for="ec_title">Title</label><input type="text" id="ec_title" value="${esc(c[2]||'')}">
      <label class="l" for="ec_mobile">Mobile</label><input type="text" id="ec_mobile" inputmode="tel" value="${esc(c[5]||'')}">
      <label class="l" for="ec_direct">Direct</label><input type="text" id="ec_direct" inputmode="tel" value="${esc(c[4]||'')}">
      <label class="l" for="ec_email">Email</label><input type="text" id="ec_email" inputmode="email" value="${esc(c[3]||'')}">
      <label class="l" for="ec_linkedin">LinkedIn</label><input type="text" id="ec_linkedin" placeholder="linkedin.com/in/name" value="${esc(c[10]||'')}">
      <label class="l" for="ec_addr">Address</label><input type="text" id="ec_addr" value="${esc(c[6]||'')}">
      <label class="l">City / ST / Zip</label><div style="display:flex;gap:8px">
        <input type="text" id="ec_city" value="${esc(c[7]||'')}" placeholder="City" style="flex:1;min-width:0">
        <input type="text" id="ec_state" value="${esc(c[8]||'')}" placeholder="ST" style="width:60px">
        <input type="text" id="ec_zip" value="${esc(c[9]||'')}" placeholder="Zip" style="width:90px" inputmode="numeric">
      </div>
      <span></span><label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="ec_remote" ${c[11]?'checked':''}> Works remote</label>
    </div>
    <div class="foot"><button type="button" class="btn" id="ec_cancel">Cancel</button><button class="btn primary" type="submit">Save</button></div>
  </form></div>`;
  const close=()=>m.remove();
  document.getElementById('ec_x').onclick=close;
  document.getElementById('ec_cancel').onclick=close;
  m.querySelector('[data-scrim]').onclick=ev=>{if(ev.target===ev.currentTarget)close();};
  setTimeout(()=>{const n=document.getElementById('ec_first');if(n)n.focus();},30);
  m.querySelector('form').onsubmit=async e=>{e.preventDefault();
    const first=document.getElementById('ec_first').value.trim();
    const last=document.getElementById('ec_last').value.trim();
    const full=(first+' '+last).trim();
    if(!full){document.getElementById('ec_first').focus();return;}
    const body={
      name_first:first,name_last:last,
      title:document.getElementById('ec_title').value.trim(),
      email:document.getElementById('ec_email').value.trim(),
      phone_mobile:document.getElementById('ec_mobile').value.trim(),
      phone_direct:document.getElementById('ec_direct').value.trim(),
      linkedin:document.getElementById('ec_linkedin').value.trim(),
      address:document.getElementById('ec_addr').value.trim(),
      city:document.getElementById('ec_city').value.trim(),
      state:document.getElementById('ec_state').value.trim(),
      zip:document.getElementById('ec_zip').value.trim(),
      work_remote:document.getElementById('ec_remote').checked
    };
    try{
      const _cid=window.__K?window.__K.c[ci]:null;
      if(!_cid){toast('Could not find contact ID');return;}
      const r=await EZ.api('/contacts/'+encodeURIComponent(_cid),{method:'PUT',body:JSON.stringify(body)});
      const j=await r.json().catch(()=>({}));
      if(!r.ok){toast(typeof j.detail==='string'?j.detail:'Could not save');return;}
      // Update CON in memory
      CON[ci][0]=full;CON[ci][2]=body.title;CON[ci][3]=body.email;
      CON[ci][4]=body.phone_direct;CON[ci][5]=body.phone_mobile;
      CON[ci][6]=body.address;CON[ci][7]=body.city;CON[ci][8]=body.state;
      CON[ci][9]=body.zip;CON[ci][10]=body.linkedin;CON[ci][11]=body.work_remote;
      close();toast('Contact saved');
      if(window.render)window.render();
    }catch(e){if(!(e&&e.code===401))toast('No connection. Could not save.');}
  };
}
window.openEditContact=openEditContact;
"""
old2 = "\nwindow.openNewContact=openNewContact;"
if old2 in html:
    html = html.replace(old2, js + "\nwindow.openNewContact=openNewContact;", 1)
    print("OK: openEditContact added")
else:
    print("MISS anchor")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
