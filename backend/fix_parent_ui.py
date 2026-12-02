from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# Add parent search field to the new account form
old = "<label class=\"l\" for=\"na_addr\">Address<\\/label>"
new = "<label class=\"l\">Parent company<\\/label><div style=\"position:relative\"><input type=\"text\" id=\"na_parent_q\" placeholder=\"Search parent (optional)\" autocomplete=\"off\"><div id=\"na_parent_res\" style=\"position:absolute;left:0;right:0;background:var(--bg);border:1px solid var(--bord);border-radius:4px;z-index:10;display:none;max-height:180px;overflow-y:auto\"></div><div id=\"na_parent_chip\" style=\"margin-top:4px\"></div><\\/div><label class=\"l\" for=\"na_addr\">Address<\\/label>"
if old in html:
    html = html.replace(old, new, 1)
    print("OK: parent field added to form")
else:
    print("MISS form field")

# Add parent search logic and include parent_id in submit body
old2 = "  setTimeout(()=>{const n=document.getElementById('na_name');if(n)n.focus();},30);"
new2 = """  setTimeout(()=>{const n=document.getElementById('na_name');if(n)n.focus();},30);
  let _selParentIdx=-1;
  const pq=document.getElementById('na_parent_q');
  const pres=document.getElementById('na_parent_res');
  const pchip=document.getElementById('na_parent_chip');
  const clearParent=()=>{_selParentIdx=-1;pchip.innerHTML='';pq.value='';pres.style.display='none';};
  const setParent=(idx)=>{_selParentIdx=idx;pq.value='';pres.style.display='none';
    pchip.innerHTML=`<span class="chip a" style="display:inline-flex;align-items:center;gap:6px;padding:3px 8px;background:var(--btnOn);border-radius:12px;font-size:12px">${esc(ACC[idx][0])}<button type="button" class="x" style="background:none;border:none;cursor:pointer;padding:0;font-size:14px" onclick="this.closest('[id]')._clearParent&&this.closest('[id]')._clearParent()">&#x2715;</button></span>`;
    document.getElementById('qjdrawer')||pchip.querySelector('button')&&(pchip.querySelector('button').onclick=clearParent);
  };
  m._clearParent=clearParent;
  pq.oninput=()=>{
    const q=pq.value.trim().toLowerCase();
    if(q.length<2){pres.style.display='none';return;}
    const hits=ACC.map((a,i)=>({i,n:a[0]})).filter(x=>x.n.toLowerCase().includes(q)).slice(0,8);
    if(!hits.length){pres.style.display='none';return;}
    pres.innerHTML=hits.map(x=>`<button type="button" style="display:block;width:100%;text-align:left;padding:7px 10px;background:none;border:none;border-bottom:1px solid var(--hover);cursor:pointer;font-size:13px" data-idx="${x.i}">${esc(x.n)}</button>`).join('');
    pres.querySelectorAll('button').forEach(b=>b.onclick=()=>setParent(+b.dataset.idx));
    pres.style.display='block';
  };"""
if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: parent search logic added")
else:
    print("MISS logic")

# Include parent_id in submit body
old3 = "    const body={name:document.getElementById('na_name').value.trim(),types,address:"
new3 = "    const _pId=_selParentIdx>=0&&window.__accIds?window.__accIds[_selParentIdx]:null;\n    const body={name:document.getElementById('na_name').value.trim(),types,parent_id:_pId,address:"
if old3 in html:
    html = html.replace(old3, new3, 1)
    print("OK: parent_id in body")
else:
    print("MISS body")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
