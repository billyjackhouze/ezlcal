from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# 1. Add Edit parent button to account header subtitle line
old1 = "Independent account\'}</div>\n      <div class=\"chips\""
new1 = "Independent account\'} <button class=\"linkbtn\" style=\"font-size:11px;color:var(--accent)\" onclick=\"openParentEditor(${i})\">edit</button></div>\n      <div class=\"chips\""
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: edit button added")
else:
    print("MISS header")

# 2. Add openParentEditor function before window.openNewContact line
js = """
function openParentEditor(acctIdx){
  const a=ACC[acctIdx];
  const curParentIdx=a[2]>=0?a[2]:-1;
  let m=document.getElementById('modal');if(!m){m=document.createElement('div');m.id='modal';document.body.appendChild(m);}
  const kids=(window.__conByAcct||{})[acctIdx]||[];
  const childList=()=>{
    const children=[];
    ACC.forEach((ca,ci)=>{if(ca[2]===acctIdx&&ci!==acctIdx)children.push(ci);});
    return children;
  };
  const renderChildren=()=>{
    const ch=childList();
    return ch.length?ch.map(ci=>`<div style="display:flex;align-items:center;gap:8px;padding:5px 0;border-bottom:1px solid var(--hover)"><span style="flex:1;font-size:13px">${esc(ACC[ci][0])}</span><button type="button" class="btn" style="height:24px;padding:0 8px;font-size:11px;color:var(--red)" data-remove="${ci}">Remove</button></div>`).join(''):'<div class="muted" style="font-size:13px;padding:8px 0">No children yet</div>';
  };
  let _selNewChild=-1;let _selNewParent=curParentIdx;
  const render=()=>{
    m.innerHTML=`<div class="scrim" data-scrim><div class="sheet" style="max-width:540px"><header><h2>Parent / Children \u00b7 ${esc(a[0])}</h2><button type="button" class="btn icon" id="pe_x">&#x2715;</button></header>
    <div class="form">
      <label class="l">Parent company</label>
      <div style="position:relative">
        <input type="text" id="pe_pq" placeholder="${_selNewParent>=0?esc(ACC[_selNewParent][0]):'None (root account)'}" autocomplete="off">
        <div id="pe_pres" style="position:absolute;left:0;right:0;background:var(--bg);border:1px solid var(--bord);border-radius:4px;z-index:10;display:none;max-height:160px;overflow-y:auto"></div>
      </div>
      ${_selNewParent>=0?`<div style="margin-top:4px;display:flex;align-items:center;gap:8px"><span class="chip a" style="font-size:12px">${esc(ACC[_selNewParent][0])}</span><button type="button" class="linkbtn" style="color:var(--red);font-size:12px" id="pe_clrp">Remove parent</button></div>`:''}
      <label class="l" style="margin-top:16px">Children</label>
      <div id="pe_children">${renderChildren()}</div>
      <div style="margin-top:12px;display:flex;gap:8px;align-items:center">
        <input type="text" id="pe_cq" placeholder="Search to add a child company" autocomplete="off" style="flex:1">
        <div id="pe_cres" style="position:absolute;background:var(--bg);border:1px solid var(--bord);border-radius:4px;z-index:10;display:none;max-height:160px;overflow-y:auto;width:300px"></div>
      </div>
    </div>
    <div class="foot"><button type="button" class="btn" id="pe_cancel">Cancel</button><button type="button" class="btn primary" id="pe_save">Save</button></div>
    </div></div>`;
    const close=()=>m.remove();
    document.getElementById('pe_x').onclick=close;
    document.getElementById('pe_cancel').onclick=close;
    m.querySelector('[data-scrim]').onclick=ev=>{if(ev.target===ev.currentTarget)close();};
    if(document.getElementById('pe_clrp'))document.getElementById('pe_clrp').onclick=()=>{_selNewParent=-1;render();};
    // Parent search
    const pq=document.getElementById('pe_pq');
    const pres=document.getElementById('pe_pres');
    pq.oninput=()=>{
      const q=pq.value.trim().toLowerCase();
      if(q.length<2){pres.style.display='none';return;}
      const hits=ACC.map((ca,ci)=>({ci,n:ca[0]})).filter(x=>x.n.toLowerCase().includes(q)&&x.ci!==acctIdx).slice(0,8);
      pres.innerHTML=hits.map(x=>`<button type="button" style="display:block;width:100%;text-align:left;padding:7px 10px;background:none;border:none;border-bottom:1px solid var(--hover);cursor:pointer;font-size:13px" data-ci="${x.ci}">${esc(x.n)}</button>`).join('');
      pres.querySelectorAll('button').forEach(b=>b.onclick=()=>{_selNewParent=+b.dataset.ci;render();});
      pres.style.display='block';
    };
    // Child remove buttons
    document.getElementById('pe_children').querySelectorAll('[data-remove]').forEach(b=>{
      b.onclick=async()=>{
        const ci=+b.dataset.remove;
        await EZ.api('/accounts/'+encodeURIComponent(window.__accIds[ci]),{method:'PATCH',body:JSON.stringify({parent_id:null})});
        ACC[ci][2]=-1;ACC[ci][3]=-1;render();toast('Child removed');
      };
    });
    // Child search
    const cq=document.getElementById('pe_cq');
    const cres=document.getElementById('pe_cres');
    cq.oninput=()=>{
      const q=cq.value.trim().toLowerCase();
      if(q.length<2){cres.style.display='none';return;}
      const hits=ACC.map((ca,ci)=>({ci,n:ca[0]})).filter(x=>x.n.toLowerCase().includes(q)&&x.ci!==acctIdx&&x[2]!==acctIdx).slice(0,8);
      cres.innerHTML=hits.map(x=>`<button type="button" style="display:block;width:100%;text-align:left;padding:7px 10px;background:none;border:none;border-bottom:1px solid var(--hover);cursor:pointer;font-size:13px" data-ci="${x.ci}">${esc(x.n)}</button>`).join('');
      cres.querySelectorAll('button').forEach(b=>b.onclick=async()=>{
        const ci=+b.dataset.ci;
        const pid=window.__accIds[acctIdx];
        await EZ.api('/accounts/'+encodeURIComponent(window.__accIds[ci]),{method:'PATCH',body:JSON.stringify({parent_id:pid})});
        ACC[ci][2]=acctIdx;cq.value='';cres.style.display='none';render();toast('Child added');
      });
      cres.style.display=hits.length?'block':'none';
    };
    // Save parent
    document.getElementById('pe_save').onclick=async()=>{
      const newPid=_selNewParent>=0&&window.__accIds?window.__accIds[_selNewParent]:null;
      const oldPid=curParentIdx>=0&&window.__accIds?window.__accIds[curParentIdx]:null;
      if(newPid!==oldPid){
        await EZ.api('/accounts/'+encodeURIComponent(window.__accIds[acctIdx]),{method:'PATCH',body:JSON.stringify({parent_id:newPid})});
        ACC[acctIdx][2]=_selNewParent;ACC[acctIdx][3]=_selNewParent>=0?ACC[_selNewParent][3]:acctIdx;
        toast('Parent updated');
      }
      close();render&&window.render&&window.render();
    };
  };
  render();
}
window.openParentEditor=openParentEditor;
"""

old2 = "\nwindow.openNewContact=openNewContact;"
if old2 in html:
    html = html.replace(old2, js + "\nwindow.openNewContact=openNewContact;", 1)
    print("OK: openParentEditor added")
else:
    print("MISS anchor")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
