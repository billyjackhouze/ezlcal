from pathlib import Path
f = Path(r"C:\Apps\ezlcal\web\index.html")
html = f.read_text(encoding="utf-8")

# 1. Add _mapTypeFilter variable near _mapMode
old1 = "let _mapInst=null, _mapData=null, _mapMode='nearby', _mapFamily=-1;"
new1 = "let _mapInst=null, _mapData=null, _mapMode='nearby', _mapFamily=-1, _mapTypeFilter=new Set();"
if old1 in html:
    html = html.replace(old1, new1, 1)
    print("OK: _mapTypeFilter added")
else:
    print("MISS mapMode line")

# 2. Apply type filter in drawPins before forEach
old2 = "  offices.forEach(o=>addPin(map,o));\n  fitMap(map,offices);\n}"
new2 = """  if(_mapTypeFilter.size>0){
    offices=offices.filter(o=>{
      const t=o.types||'';
      return [..._mapTypeFilter].some(f=>f==='C'?t.includes('C'):f==='U'?t.includes('U'):f==='G'?t.includes('G'):true);
    });
  }
  offices.forEach(o=>addPin(map,o));
  fitMap(map,offices);
}"""
if old2 in html:
    html = html.replace(old2, new2, 1)
    print("OK: type filter applied in drawPins")
else:
    print("MISS drawPins end")

# 3. Replace legend with clickable filter chips
old3 = """function toggleLegend(){
  const existing=document.querySelector('.legend');
  if(existing){existing.remove();_legendVisible=false;return;}
  _legendVisible=true;
  const el=document.createElement('div');el.className='legend';
  el.innerHTML=`<b>Map pins</b>
    <div class="li"><span class="sw" style="background:#2f8f3a"></span>Customer</div>
    <div class="li"><span class="sw" style="background:#2f6fde"></span>End user</div>
    <div class="li"><span class="sw" style="background:#d4721c"></span>Engineering</div>
    <div class="li"><span class="sw" style="background:#1c7c74"></span>Customer + End user</div>
    <div class="li"><span class="sw" style="background:#7d4fc4"></span>Customer + Engineering</div>
    <b style="margin-top:10px;display:block">Appointment colors</b>
    <div class="li"><span class="bar" style="background:#e53935"></span>Trey Palmer</div>
    <div class="li"><span class="bar" style="background:#2e7d32"></span>Tim Green</div>
    <div class="li"><span class="bar" style="background:#1565c0"></span>Jesse Goodwin</div>
    <div class="li"><span class="bar" style="background:#00796b"></span>Joseph Vela</div>
    <div class="li"><span class="bar" style="background:#5f6b7a"></span>Other staff</div>
    <div class="li"></div>
    <b style="margin-top:10px;display:block">Account list</b>
    <div class="li"><span style="width:4px;height:14px;background:#2f8f3a;border-radius:2px;flex:0 0 4px"></span>Has appointments</div>
    <div class="li"><span style="width:4px;height:14px;background:var(--line);border-radius:2px;flex:0 0 4px"></span>No appointments yet</div>`;
  document.querySelector('main').appendChild(el);
}"""
new3 = """function toggleLegend(){
  const existing=document.querySelector('.legend');
  if(existing){existing.remove();_legendVisible=false;return;}
  _legendVisible=true;
  const el=document.createElement('div');el.className='legend';
  const filters=[['C','Customer','#2f8f3a'],['U','End user','#2f6fde'],['G','Engineering','#d4721c']];
  const renderLegend=()=>{
    el.innerHTML=`<b>Filter by type</b>
    ${filters.map(([k,label,color])=>`<div class="li" style="cursor:pointer;user-select:none;opacity:${_mapTypeFilter.size===0||_mapTypeFilter.has(k)?1:0.4}" onclick="toggleMapFilter('${k}')">
      <span class="sw" style="background:${color};outline:${_mapTypeFilter.has(k)?'2px solid #000':'none'};outline-offset:1px"></span>${label}${_mapTypeFilter.has(k)?' ✓':''}
    </div>`).join('')}
    <div class="li" style="cursor:pointer;font-size:11px;color:var(--accent);margin-top:4px" onclick="toggleMapFilter('')">Clear filter</div>
    <b style="margin-top:10px;display:block">Appointment colors</b>
    <div class="li"><span class="bar" style="background:#e53935"></span>Trey Palmer</div>
    <div class="li"><span class="bar" style="background:#2e7d32"></span>Tim Green</div>
    <div class="li"><span class="bar" style="background:#1565c0"></span>Jesse Goodwin</div>
    <div class="li"><span class="bar" style="background:#00796b"></span>Joseph Vela</div>
    <div class="li"><span class="bar" style="background:#5f6b7a"></span>Other staff</div>`;
  };
  renderLegend();
  document.querySelector('main').appendChild(el);
}
function toggleMapFilter(type){
  if(!type){_mapTypeFilter.clear();}
  else if(_mapTypeFilter.has(type)){_mapTypeFilter.delete(type);}
  else{_mapTypeFilter.add(type);}
  // Re-render legend
  const el=document.querySelector('.legend');
  if(el){const filters=[['C','Customer','#2f8f3a'],['U','End user','#2f6fde'],['G','Engineering','#d4721c']];
    el.innerHTML=`<b>Filter by type</b>
    ${filters.map(([k,label,color])=>`<div class="li" style="cursor:pointer;user-select:none;opacity:${_mapTypeFilter.size===0||_mapTypeFilter.has(k)?1:0.4}" onclick="toggleMapFilter('${k}')">
      <span class="sw" style="background:${color};outline:${_mapTypeFilter.has(k)?'2px solid #000':'none'};outline-offset:1px"></span>${label}${_mapTypeFilter.has(k)?' ✓':''}
    </div>`).join('')}
    <div class="li" style="cursor:pointer;font-size:11px;color:var(--accent);margin-top:4px" onclick="toggleMapFilter('')">Clear filter</div>
    <b style="margin-top:10px;display:block">Appointment colors</b>
    <div class="li"><span class="bar" style="background:#e53935"></span>Trey Palmer</div>
    <div class="li"><span class="bar" style="background:#2e7d32"></span>Tim Green</div>
    <div class="li"><span class="bar" style="background:#1565c0"></span>Jesse Goodwin</div>
    <div class="li"><span class="bar" style="background:#00796b"></span>Joseph Vela</div>
    <div class="li"><span class="bar" style="background:#5f6b7a"></span>Other staff</div>`;}
  if(_mapInst)drawPins(_mapInst);
}
window.toggleMapFilter=toggleMapFilter;"""

if old3 in html:
    html = html.replace(old3, new3, 1)
    print("OK: legend replaced with filter")
else:
    print("MISS legend")

f.write_text(html, encoding="utf-8")
content = open(r"C:\Apps\ezlcal\web\index.html", encoding="utf-8").read()
open(r"C:\Apps\ezlcal\backend\dist\index.html", "w", encoding="utf-8").write(content)
print("Deployed")
