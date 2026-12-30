// Metric values remain the source of truth when the shopper changes units.
function matchesShirt(row, filters) {
  return (!filters.brand || row.brand === filters.brand) &&
    (!filters.shoulder || row.shoulder === Number(filters.shoulder)) &&
    (!filters.bust || row.bust >= Number(filters.bust)) &&
    (!filters.waist || (row.waist != null && row.waist >= Number(filters.waist))) &&
    (!filters.sleeve || row.sleeve === filters.sleeve)
}
if (typeof module !== 'undefined') module.exports = matchesShirt
if (typeof document !== 'undefined') {
  const field = name => document.getElementById('shirt-'+name)
  const rows = Array.from(field('chart').tBodies[0].rows, tr => {
    const cells = Array.from(tr.querySelectorAll('td'))
    const [shoulder,bust,waist,sleeve] = cells.map(cell => cell.dataset.cm ? Number(cell.dataset.cm) : null)
    return {tr,cells,shoulder,bust,waist,brand:tr.dataset.label,sleeve:sleeve < 35 ? 'short' : 'long'}
  })
  const names = ['brand','shoulder','bust','waist','sleeve']
  for (const brand of Array.from(new Set(rows.map(r=>r.brand))).sort()) field('brand').add(new Option(brand, brand))
  const measures = ['shoulder','bust','waist']
  measures.forEach((name,i) => {
    const options = new Map(rows.filter(row=>row[name]!=null).map(row=>[row[name],row.cells[i].dataset.in]))
    for (const cm of Array.from(options.keys()).sort((a,b)=>a-b)) {
      const opt = new Option(cm+' cm',String(cm))
      opt.dataset.in = options.get(cm)
      opt.dataset.cm = String(cm)
      field(name).add(opt)
    }
  })
  function update() {
    const filters = Object.fromEntries(names.map(name=>[name,field(name).value]))
    const unit = field('unit').value
    for (const name of measures) {
      for (const opt of Array.from(field(name).options).slice(1)) {
        opt.textContent = opt.dataset[unit]+' '+unit
      }
    }
    field('example').textContent = 'Compare '+(unit==='cm'?'38 cm':'15.0 in')+' shoulders'
    field('wide').textContent = 'Filter by '+(unit==='cm'?'120 cm':'47.2 in')+' chest'
    field('units').textContent = unit==='cm' ? 'cm' : 'inches (rounded to 0.1 in)'
    let count = 0
    for (const row of rows) {
      row.tr.hidden = !matchesShirt(row,filters)
      if (!row.tr.hidden) count++
      for (const c of row.cells) c.querySelector('b').textContent = c.dataset[unit] || '—'
    }
    const missing = filters.waist && !count && rows.some(row =>
      row.waist == null && matchesShirt(row,{...filters,waist:''}))
    field('count').textContent = count ? count+' of '+rows.length+' options' +
        (filters.waist ? ' · Unlisted waists excluded' : '') : missing ?
        'No confirmed waist match. Clear the minimum waist to see shirts with no listed waist.' :
        'No matches. Try another shoulder width or clear the filters.'
    field('chart').hidden = !count
  }
  function reset(filters={}) {
    for (const name of names) field(name).value = filters[name] || ''
    update()
  }
  field('controls').addEventListener('change',update)
  field('example').addEventListener('click',()=>reset({shoulder:'38'}))
  field('wide').addEventListener('click',()=>reset({bust:'120'}))
  field('clear').addEventListener('click',()=>reset())
  const applyLink=()=>{
    if(location.hash==='#shirt-120') reset({bust:'120'})
    if(location.hash==='#shirts') reset()
  }
  window.addEventListener('hashchange',applyLink)
  update()
  applyLink()
  field('controls').hidden = false
}

// All readings start in cm. Calculate the difference before rounding to inches.
function shirtDifference(a,b,unit) {
  if (a==null || b==null) return '—'
  const diff=b-a
  const n=unit==='in' ? (Math.abs(diff)/2.54).toFixed(1) : String(Math.abs(diff))
  return (diff>0?'+':diff<0?'−':'')+(unit==='usd'?'$':'')+n
}
if (typeof module !== 'undefined') module.exports.difference=shirtDifference
if (typeof document !== 'undefined' && document.getElementById('cut-controls')) {
  const el=name=>document.getElementById('cut-'+name)
  const control=el('controls'), left=el('a'), right=el('b'), pair=el('pair')
  const options=new Map()
  for (const tr of document.querySelectorAll('#shirt-chart tbody tr')) {
    const url=tr.querySelector('a').href
    const id=new URL(url).searchParams.get('variant')
    const measure=Array.from(tr.querySelectorAll('td'),cell=>cell.dataset.cm?Number(cell.dataset.cm):null)
    options.set(id,{url,measure,label:tr.dataset.shirt,brand:tr.dataset.label,usd:Number(tr.dataset.usd)})
  }
  const table=el('table')
  const keys=[...options.keys()].sort((x,y)=>options.get(x).label.localeCompare(options.get(y).label,'en',{numeric:true}))
  for(const field of [left,right]){
    for(const id of keys) field.add(new Option(options.get(id).label,id))
  }
  function renderPair() {
    const unit=el('unit').value
    const a=options.get(left.value), b=options.get(right.value)
    if(!a || !b) return
    const fmt=n=>n==null?'—':unit==='cm'?String(n):(n/2.54).toFixed(1)
    const delta=i=>shirtDifference(a.measure[i],b.measure[i],unit)
    for(const [i,tr] of Array.from(table.tBodies[0].rows).entries()) {
      tr.cells[1].textContent=fmt(a.measure[i])
      tr.cells[2].textContent=fmt(b.measure[i])
      tr.cells[3].textContent=delta(i)
    }
    el('caption').textContent=unit==='cm'?'Garment measurements in cm · B minus A':'Inches · B minus A · Rounded after subtraction'
    const price=table.tFoot.rows[0].cells
    price[1].textContent='$'+a.usd
    price[2].textContent='$'+b.usd
    price[3].textContent=shirtDifference(a.usd,b.usd,'usd')
    for(const [key,item] of [['a',a],['b',b]]) {
      const link=el('open-'+key)
      link.href=item.url
      link.textContent=key.toUpperCase()+' · '+item.label+' ↗'
      link.title=item.brand
    }
    const change=(i,part)=>{
      const d=delta(i)
      if (a.measure[i]===b.measure[i]) return 'Both shirts measure '+fmt(a.measure[i])+' '+unit+' '+part+'.'
      return 'B measures '+d.slice(1)+' '+unit+(d.startsWith('+')?' more ':' less ')+part+'.'
    }
    el('summary').textContent=left.value===right.value ? 'Both links open the same shirt. Choose a different option to compare.' :
      change(0,'across the shoulders')+' '+change(1,'around the chest')+
      (delta(2)==='—'?' Waist comparison unavailable.':'')
  }
  function choosePair() {
    if(!pair.value) return
    const [a,b]=pair.value.split(',')
    left.value=a
    right.value=b
    renderPair()
  }
  control.addEventListener('change',e=>{
    if(e.target===pair) return choosePair()
    if(e.target===left||e.target===right) {
      const id=left.value+','+right.value
      pair.value=Array.from(pair.options).some(opt=>opt.value===id)?id:''
    }
    renderPair()
  })
  choosePair()
  control.hidden=false
  function preset(name,hash) {
    const button=el('show-'+name)
    if(!button) return
    const ids=['a','b'].map(key=>new URL(el(name+'-'+key).href).searchParams.get('variant'))
    if(!ids.every(id=>options.has(id))) return
    function apply() {
      pair.value=''
      left.value=ids[0]
      right.value=ids[1]
      renderPair()
    }
    button.hidden=false
    button.addEventListener('click',()=>{
      apply()
      left.focus({preventScroll:true})
      control.scrollIntoView({block:'start'})
    })
    if(hash) {
      const deepLink=()=>{if(location.hash===hash) apply()}
      window.addEventListener('hashchange',deepLink)
      deepLink()
    }
  }
  preset('xl','#immortal-xl')
  preset('shoulder','#immortal-38')
  preset('wide','#shirt-120')
}
