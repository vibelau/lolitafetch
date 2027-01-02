// Preserve the original metric input. Inches round only for display.
function measurement(raw,unit) {
  const value=raw.trim().replace(',','.')
  if (!value) return null
  if (!/^(?:\d+(?:\.\d{0,4})?|\.\d{1,4})$/.test(value)) return NaN
  const n=Number(value)*(unit==='in'?2.54:1)
  return n>0 && n<=200 ? n : NaN
}
function show(n,unit) {
  if (n==null) return '—'
  const x=unit==='in'?n/2.54:n
  return String(Math.round((x+1e-10)*100)/100)
}
function deltas(row,ref) {
  const offsets=ref.map((v,i)=>v==null?null:row[i]-v)
  const gaps=offsets.map(v=>Math.round(Math.abs(v||0)*1e8)/1e8)
  return {offsets,max:Math.max(...gaps),sum:gaps[0]+gaps[1]}
}
function difference(n,unit){
  if(n==null)return ''
  if(Math.abs(n)<1e-8)return 'Same'
  const magnitude=show(Math.abs(n),unit)
  if(magnitude==='0')return '<0.01 '+(n>0?'wider':'narrower')
  return (n>0?'+':'−')+magnitude
}
function visible(row,rule) {
  if (rule.waist!=null && (row.values[4]==null || row.values[4]+1e-8<rule.waist)) return null
  const result=deltas(row.values,rule.ref)
  if (result.max>rule.gap || (rule.sleeve && row.sleeve!==rule.sleeve)) return null
  if (!rule.terms.every(word=>row.search.includes(word)))return null
  return result
}
if(typeof module!=='undefined') module.exports={measurement,show,deltas,difference,visible}
if(typeof document!=='undefined'){
  const logo=document.querySelector('svg[data-logo]')
  const art=logo.querySelector('image')
  art.addEventListener('load',()=>{
    logo.removeAttribute('hidden')
    document.querySelector('.shopname').hidden=true
  })
  art.setAttribute('href',logo.dataset.logo)
  const el=id=>document.getElementById(id)
  const inputs=[el('shoulder'),el('flat')]
  const table=el('matches'),body=table.tBodies[0]
  const normalize=s=>s.normalize('NFKD').replace(/\p{M}/gu,'').toLowerCase().replace(/[’']/gu,'')
  const rows=Array.from(body.rows,(tr,order)=>{
    const cells=Array.from(tr.querySelectorAll('[data-cm]'))
    const values=cells.map(c=>c.dataset.cm?Number(c.dataset.cm):null)
    const search=normalize(tr.cells[0].textContent+' '+[...tr.querySelectorAll('a')].map(a=>a.textContent).join(' '))
    return {tr,order,search,cells,values,links:tr.querySelectorAll('a').length,
      sleeve:values[3]==null?'missing':values[3]<35?'short':'long'}
  })
  const unit=()=>el('unit').value
  const stepDesign=el('step-design')
  const stepUnits=el('step-unit')
  const stepRows=new Map()
  for(const row of rows)for(const link of row.tr.querySelectorAll('a')){
    stepRows.set(new URL(link.href).searchParams.get('variant'),{
      href:link.href,values:row.values,size:row.tr.querySelector('strong').textContent
    })
  }
  function compareSizes(){
    const choice=stepDesign.selectedOptions[0]
    const a=stepRows.get(choice.value),b=stepRows.get(choice.dataset.xl)
    const unit=stepUnits.value
    const make=(tag,label)=>{
      const node=document.createElement(tag)
      node.textContent=label
      return node
    }
    const grid=document.createElement('dl')
    grid.setAttribute('aria-label',choice.textContent)
    const names=['Shoulders','Flat chest','Full chest','Sleeve','Full waist']
    names.forEach((name,i)=>{
      const l=a.values[i],xl=b.values[i]
      if(l==null || xl==null)return
      const row=document.createElement('div')
      const value=make('dd',show(l,unit)+' → '+show(xl,unit)+' '+unit)
      value.append(make('strong',l===xl?'Same':difference(xl-l,unit)+' '+unit))
      row.append(make('dt',name),value)
      grid.append(row)
    })
    el('step-result').replaceChildren(make('h3',choice.textContent),grid)
    el('step-links').replaceChildren(...[a,b].map(item=>{
      const link=make('a','Open '+item.size+' ↗')
      link.className='ref'
      link.href=item.href
      link.setAttribute('aria-label','Open '+item.size+' · '+choice.textContent)
      return link
    }))
  }
  stepDesign.addEventListener('change',compareSizes)
  stepUnits.addEventListener('change',compareSizes)
  compareSizes()
  el('step-tool').hidden=false
  let ref=[null,null]
  let waist=null
  const gap=()=>el('gap').value==='all'?Infinity:Number(el('gap').value)
  function convert(){
    const u=unit()
    for (const [i,f] of inputs.entries()){
      f.placeholder='e.g. '+show(i?47:38,u)
      if(!Number.isNaN(ref[i])) f.value=ref[i]==null?'':show(ref[i],u)
    }
    for(const b of document.querySelectorAll('[data-a]')){
      b.textContent=show(Number(b.dataset.a),u)+' × '+show(Number(b.dataset.b),u)+' '+u
    }
    for(const opt of el('gap').options){
      const n=Number(opt.value)
      if(n>0)opt.textContent='Up to '+n+' cm'+(u==='in'?' (≈ '+show(n,u)+' in)':'')
    }
    el('sleeve').options[1].textContent=u==='in'?'Under 13.78 in':'Under 35 cm'
    el('sleeve').options[2].textContent=u==='in'?'13.78 in or longer':'35 cm or longer'
    el('units').textContent=u==='in'?'inches':'cm'
    el('waist-unit').textContent=u
    if(!Number.isNaN(waist)) el('waist').value=waist==null?'':show(waist,u)
    for(const row of rows)row.cells.forEach((cell,i)=>{
      cell.querySelector('b').textContent=show(row.values[i],u)
    })
    refresh()
  }
  function refresh(){
    inputs.forEach((f,i)=>f.setAttribute('aria-invalid',String(Number.isNaN(ref[i]))))
    el('waist').setAttribute('aria-invalid',String(Number.isNaN(waist)))
    if(ref.some(Number.isNaN) || Number.isNaN(waist)){
      el('feedback').textContent='Enter a positive measurement in '+unit()+' using digits and a decimal point or comma.'
      table.hidden=true
      return
    }
    const terms=normalize(el('search').value).trim().split(/\s+/)
    const rule={ref,gap:gap(),terms,sleeve:el('sleeve').value,waist}
    const hits=[]
    for(const row of rows){
      const result=visible(row,rule)
      row.tr.hidden=!result
      if(!result)continue
      hits.push({row,...result})
      result.offsets.forEach((v,i)=>row.cells[i].querySelector('small').textContent=difference(v,unit()))
    }
    hits.sort((a,b)=>a.max-b.max||a.sum-b.sum||a.row.order-b.row.order)
    const frag=document.createDocumentFragment()
    for(const x of hits)frag.appendChild(x.row.tr)
    body.appendChild(frag)
    table.hidden=!hits.length
    const n=hits.reduce((v,x)=>v+x.row.links,0)
    const phrase=(qty,name)=>qty+' '+name+(qty===1?'':'s')
    const chest=ref[1]==null?'':' · Full chest '+show(2*ref[1],unit())+' '+unit()
    const sorted=ref.some(v=>v!=null)?' · Closest first':''
    el('feedback').textContent=hits.length?phrase(hits.length,'row')+' · '+phrase(n,'option')+chest+sorted:
      'No matching charts. Widen the limit or clear a filter.'+chest
  }
  function preset(a=null,b=null){
    ref=[a,b]
    waist=null
    el('gap').value=a==null?'1':'0'
    el('search').value=''
    el('sleeve').value=''
    convert()
  }
  inputs.forEach((f,i)=>f.addEventListener('input',()=>{
    ref[i]=measurement(f.value,unit())
    refresh()
  }))
  el('unit').addEventListener('change',convert)
  for(const key of ['gap','sleeve'])el(key).addEventListener('change',refresh)
  el('search').addEventListener('input',refresh)
  el('waist').addEventListener('input',()=>{
    waist=measurement(el('waist').value,unit())
    refresh()
  })
  el('clear').addEventListener('click',()=>{preset();inputs[0].focus()})
  for(const btn of document.querySelectorAll('[data-a]')){
    btn.addEventListener('click',()=>preset(Number(btn.dataset.a),Number(btn.dataset.b)))
  }
  el('controls').hidden=el('extra').hidden=false
  ref=inputs.map(f=>measurement(f.value,unit()))
  waist=measurement(el('waist').value,unit())
  convert()
}
