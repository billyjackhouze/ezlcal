from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# 1. Add CSS before </style>
css = """
.qj-drawer{position:fixed;top:0;right:0;width:min(520px,100vw);height:100vh;background:var(--bg);border-left:1px solid var(--bord);box-shadow:-4px 0 24px rgba(0,0,0,.12);z-index:900;display:flex;flex-direction:column;transform:translateX(100%);transition:transform .22s cubic-bezier(.4,0,.2,1);}
.qj-drawer.open{transform:none;}
.qj-drawer-head{display:flex;align-items:center;gap:10px;padding:14px 16px 12px;border-bottom:1px solid var(--bord);flex-shrink:0;}
.qj-drawer-head h3{flex:1;margin:0;font-size:15px;font-weight:600;}
.qj-drawer-body{flex:1;overflow-y:auto;padding:0 0 24px;}
.qj-section{padding:12px 16px 0;}
.qj-section-title{font-size:11px;font-weight:600;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);margin:0 0 8px;}
.qj-fields{display:grid;grid-template-columns:1fr 1fr;gap:4px 16px;margin-bottom:12px;}
.qj-field{display:flex;flex-direction:column;gap:1px;}
.qj-field label{font-size:11px;color:var(--muted);}
.qj-field span{font-size:13px;}
.qj-linetable{width:100%;border-collapse:collapse;font-size:12px;}
.qj-linetable th{text-align:left;font-weight:500;color:var(--muted);padding:4px 8px 4px 0;border-bottom:1px solid var(--bord);}
.qj-linetable td{padding:5px 8px 5px 0;border-bottom:1px solid var(--hover);}
.qj-linetable .num{text-align:right;}
.qj-total-row td{font-weight:600;border-top:1px solid var(--bord);border-bottom:none;padding-top:8px;}
.qj-pending{font-size:12px;color:var(--muted);padding:8px 0;font-style:italic;}
.qj-scrim{position:fixed;inset:0;background:rgba(0,0,0,.18);z-index:899;display:none;}
.qj-scrim.open{display:block;}"""

if "</style>" in html:
    html = html.replace("</style>", css + "\n</style>", 1)
    print("OK: CSS added")
else:
    print("MISS: </style>")

# 2. Add JS functions before closing of __start (before render();)
js = """
function openQJDrawer(r,isQuote){
  let scrim=document.getElementById('qjscrim');
  if(!scrim){scrim=document.createElement('div');scrim.id='qjscrim';scrim.className='qj-scrim';document.body.appendChild(scrim);}
  let drawer=document.getElementById('qjdrawer');
  if(!drawer){drawer=document.createElement('div');drawer.id='qjdrawer';drawer.className='qj-drawer';document.body.appendChild(drawer);}
  const fmt=new Intl.NumberFormat('en-US',{style:'currency',currency:'USD',minimumFractionDigits:0,maximumFractionDigits:0});
  const fmtD=s=>(s||'').slice(0,10)||'\u2014';
  const fv=(label,val)=>val?`<div class="qj-field"><label>${label}</label><span>${val}</span></div>`:'';
  const type=isQuote?'Quote':'Job';
  const dateLabel=isQuote?'Quote Date':'Job Date';
  const dateVal=fmtD(isQuote?r.quote_date:r.job_date);
  const hasClamps=r.clamps_total>0;
  const hasPJ=r.pipejacks_total>0;
  const hasSpec=r.specialty_total>0;
  const sectionTable=(title,total)=>`<div class="qj-section" style="border-top:1px solid var(--bord);padding-top:14px;margin-top:4px;"><div class="qj-section-title">${title}</div><table class="qj-linetable"><thead><tr><th>Qty</th><th>Description</th><th class="num">Price</th></tr></thead><tbody><tr><td colspan="3" class="qj-pending">Line items available after live server sync</td></tr></tbody><tfoot><tr class="qj-total-row"><td colspan="2">Section total</td><td class="num">${fmt.format(total)}</td></tr></tfoot></table></div>`;
  drawer.innerHTML=`<div class="qj-drawer-head"><div><div style="font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em">${type} \u00b7 ${r.job_number||'\u2014'}</div><h3>${r.project||r.customer_name||'\u2014'}</h3></div><button class="btn icon" id="qjdrawer_x" aria-label="Close">&#x2715;</button></div><div class="qj-drawer-body"><div class="qj-section" style="padding-top:14px;"><div class="qj-fields">${fv('Account',r.customer_name||r.account_name)}${fv(dateLabel,dateVal)}${fv('Sales',r.sales_person)}${fv('Buyer',r.buyer_name)}${fv('Status',r.job_status)}${fv('End user ref',r.enduser_ref)}${fv('PO #',r.po_number)}${fv('Invoice #',r.invoice_number)}${fv('Invoice date',fmtD(r.invoice_date))}${fv('Shipped',fmtD(r.date_shipped))}${fv('Terms',r.billing_terms)}${(r.billing_address||r.billing_city)?`<div class="qj-field" style="grid-column:1/-1"><label>Ship to</label><span>${[r.billing_address,r.billing_city,r.billing_state,r.billing_zip].filter(Boolean).join(', ')}</span></div>`:''}</div></div>${hasClamps?sectionTable('Pipe Clamps',r.clamps_total):''}${hasPJ?sectionTable('Pipe Jacks',r.pipejacks_total):''}${hasSpec?sectionTable('Structural / Specialty',r.specialty_total):''}${!hasClamps&&!hasPJ&&!hasSpec?'<div class="qj-section qj-pending" style="padding-top:14px;">No section totals for this '+type.toLowerCase()+'.</div>':''}<div class="qj-section" style="border-top:1px solid var(--bord);padding-top:14px;margin-top:4px;"><div class="qj-fields">${fv('Total',r.total_amount?fmt.format(r.total_amount):null)}</div></div></div>`;
  document.getElementById('qjdrawer_x').onclick=closeQJDrawer;
  scrim.onclick=closeQJDrawer;
  requestAnimationFrame(()=>{drawer.classList.add('open');scrim.classList.add('open');});
}
function closeQJDrawer(){
  const d=document.getElementById('qjdrawer');const s=document.getElementById('qjscrim');
  if(d)d.classList.remove('open');if(s)s.classList.remove('open');
}
window.openQJDrawer=openQJDrawer;
window.closeQJDrawer=closeQJDrawer;
"""

old_render = "\nwindow.openNewContact=openNewContact;"
if old_render in html:
    html = html.replace(old_render, js + "\nwindow.openNewContact=openNewContact;", 1)
    print("OK: drawer JS added")
else:
    print("MISS: render anchor")

# 3. Change toggleQJDetail to open the drawer instead
old_toggle = """function toggleQJDetail(tr){
  const det=tr.nextElementSibling;
  if(!det||!det.classList.contains('qjdetail'))return;
  const open=det.style.display!=='none';
  tr.closest('tbody').querySelectorAll('tr.qjdetail').forEach(d=>d.style.display='none');
  if(!open)det.style.display='';
}"""
new_toggle = """function toggleQJDetail(tr){
  const det=tr.nextElementSibling;
  if(!det||!det.classList.contains('qjdetail'))return;
  const r=tr._qjData;
  if(r&&window.openQJDrawer){window.openQJDrawer(r,tr._qjIsQuote);return;}
  const open=det.style.display!=='none';
  tr.closest('tbody').querySelectorAll('tr.qjdetail').forEach(d=>d.style.display='none');
  if(!open)det.style.display='';
}"""
if old_toggle in html:
    html = html.replace(old_toggle, new_toggle, 1)
    print("OK: toggleQJDetail updated")
else:
    print("MISS: toggleQJDetail")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
