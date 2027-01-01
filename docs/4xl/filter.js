// Retain the source measurement through unit changes. Compare the displayed precision.
function parseInput(text) {
  const raw = text.trim().replace(',', '.')
  if (!raw) return null
  if (!/^\d{1,4}(\.\d{1,2})?$/.test(raw) || Number(raw) <= 0) return NaN
  return Number(raw)
}
const measurements=['bust','waist','shoulder','sleeve']
function assess(row, f) {
  if ((f.brand && row.brand!==f.brand) || (f.cut && row.cut!==f.cut) ||
      (f.price!=null && row.price>f.price)) return {status:'excluded'}
  const missing=[]
  for (const key of measurements) {
    if (f[key]==null) continue
    if (!Number.isFinite(f[key])) return {status:'excluded'}
    if (row.cut==='JSK' && (key==='shoulder'||key==='sleeve')) return {status:'excluded'}
    if (!Number.isFinite(row[key])) missing.push(key)
    else if (+asUnit(row[key],f.unit)<+asUnit(f[key],f.unit)) return {status:'excluded'}
  }
  return {status:missing.length?'unknown':'match',missing}
}
function passes(row, f) {return assess(row,f).status==='match'}
function asUnit(cm, unit) {
  return unit === 'cm' ? String(+cm.toFixed(2)) : String(+(cm/2.54).toFixed(2))
}
// Check full garment circumferences against both ends of each published interval.
function compareRanges(rows, values, unit) {
  const matches=[]
  if (values.some(Number.isNaN)) return {matches,message:'Use positive numbers with up to two decimal places.'}
  if (values.includes(null)) return {matches,message:'Enter both garment measurements to compare the two sizes.'}
  const shown=n=>Number(asUnit(n,unit))
  const covered=[false,false]
  for (const {size,intervals} of rows) {
    const tests=intervals.map(([low,high],i)=>{
      const ok=shown(low)<=shown(values[i]) && shown(values[i])<=shown(high)
      if (ok) covered[i]=true
      return ok
    })
    if (tests.every(Boolean)) matches.push(size)
  }
  if (matches.length===2) return {matches,message:'Both sizes include these measurements at their edges. Ask for relaxed bust and waist measurements before choosing.'}
  if (matches.length===1) return {matches,message:matches[0]+' is the only chart row that includes both measurements. Check how much the fabric stretches before choosing.'}
  if (covered.every(Boolean)) return {matches,message:'Bust and waist fall in different sizes. Neither row includes both. Ask for measurements of the same dress before ordering.'}
  const outside=covered[0]?'Waist falls':covered[1]?'Bust falls':'Both measurements fall'
  return {matches,message:outside+' outside these two ranges. Try another cut or ask for the full size chart.'}
}
if (typeof module !== 'undefined') module.exports = {parseInput,passes,asUnit,compareRanges,assess}
if (typeof document !== 'undefined') {
  const el = id => document.getElementById(id)
  const fields = ['price',...measurements]
  const rows = Array.from(el('dresses').querySelectorAll('tbody tr'), tr => {
    const cells = Array.from(tr.querySelectorAll('[data-cm]'))
    const [bust,waist,shoulder,sleeve] = cells.map(td=>Number(td.dataset.cm.split('–')[0]))
    return {tr,cells,bust,waist,shoulder,sleeve,design:tr.dataset.design,brand:tr.dataset.brand,cut:tr.dataset.cut,price:Number(tr.dataset.usd)}
  })
  const values = {}
  function read(field) {
    const v = parseInput(el(field).value)
    values[field] = v !== null && field !== 'price' && el('units').value === 'in' ? v*2.54 : v
    el(field).setAttribute('aria-invalid',String(Number.isNaN(v)))
  }
  function draw() {
    const invalid = fields.some(f=>Number.isNaN(values[f]))
    const f = {...values, brand:el('brand').value, cut:el('cut').value,unit:el('units').value}
    const styles = new Set()
    const other=el('unmeasured-items')
    other.replaceChildren()
    let n = 0
    for (const row of rows) {
      const result=assess(row,f)
      row.tr.hidden = !invalid && result.status!=='match'
      if (!invalid && result.status==='unknown') {
        const li=document.createElement('li')
        const a=row.tr.querySelector('a').cloneNode(true)
        a.querySelector('span').prepend(' ')
        const names={shoulder:'shoulder width',sleeve:'sleeve length',bust:'bust',waist:'waist'}
        li.append(a,' · Ask for '+result.missing.map(k=>names[k]).join(' and '))
        other.append(li)
      }
      if (!row.tr.hidden) {
        styles.add(row.design)
        n++
      }
    }
    el('found').textContent = invalid ? 'Showing all options until the highlighted entries are valid' :
      styles.size+' design'+(styles.size===1?'':'s')+' · '+n+' option'+(n===1?'':'s')
    el('dresses').hidden = n===0
    const count=other.childElementCount
    el('unmeasured').hidden=count===0
    if (!count) el('unmeasured').open=false
    el('unmeasured-label').textContent=count+(count===1?' other option needs':' other options need')+' a measurement'
    el('advice').hidden = !invalid && n>0
    el('advice').textContent = invalid ? 'Enter positive numbers with up to two decimals, or leave the field blank.' :
      f.cut==='JSK' && (f.shoulder!=null || f.sleeve!=null) ? 'Jumper skirts are sleeveless. Clear the shoulder and sleeve fields or choose one-piece dresses.' :
      count ? 'No confirmed matches. Open the list below to see which measurements to ask for.' :
      'No option meets those filters. Try clearing a filter or checking another brand.'
  }
  function changeUnits() {
    const unit=el('units').value
    document.querySelectorAll('.unit').forEach(s=>s.textContent=unit)
    for (const key of measurements) {
      if (Number.isFinite(values[key])) el(key).value=asUnit(values[key],unit)
    }
    for (const row of rows) {
      for (const td of row.cells) {
        const original=td.dataset.cm
        td.textContent=original==='—' ? original : original.split('–').map(cm=>asUnit(+cm,unit)).join('–')
      }
    }
    draw()
  }
  for (const field of fields) {
    read(field)
    el(field).addEventListener('input',()=>{read(field);draw()})
  }
  for (const name of ['brand','cut']) el(name).addEventListener('change',draw)
  el('units').addEventListener('change',changeUnits)
  el('clear').addEventListener('click',()=>{
    for (const key of fields) {el(key).value=''; read(key)}
    el('brand').value=''
    el('cut').value=''
    el('units').value='cm'
    changeUnits()
  })
  changeUnits()
  el('controls').hidden=el('clear').hidden=false

  // These controls are independent of the 27-option filters.
  if (el('range-fields')) {
    const inputs=[el('range-bust'),el('range-waist')]
    const units=el('range-units')
    const choices=Array.from(el('between-sizes').querySelectorAll('[data-option]'),item=>({
      item,size:item.dataset.option,
      intervals:Array.from(item.querySelectorAll('[data-value]'),n=>n.dataset.value.split('–').map(Number))
    }))
    const inCm=input=>{
      const n=parseInput(input.value)
      return n===null || units.value==='cm' ? n : n*2.54
    }
    const source=inputs.map(inCm)
    function showRanges(){
      const {message,matches}=compareRanges(choices,source,units.value)
      el('range-result').textContent=message
      for (const c of choices) c.item.dataset.match=matches.includes(c.size)?'yes':'no'
      inputs.forEach((input,i)=>input.setAttribute('aria-invalid',String(Number.isNaN(source[i]))))
    }
    function showUnits(){
      document.querySelectorAll('.range-unit').forEach(n=>n.textContent=units.value)
      for (const c of choices) {
        c.item.querySelectorAll('[data-value]').forEach((n,i)=>{
          n.textContent=c.intervals[i].map(v=>asUnit(v,units.value)).join('–')
        })
      }
      inputs.forEach((input,i)=>{
        if (Number.isFinite(source[i])) input.value=asUnit(source[i],units.value)
      })
      showRanges()
    }
    inputs.forEach((input,i)=>input.addEventListener('input',()=>{
      source[i]=inCm(input)
      showRanges()
    }))
    units.addEventListener('change',showUnits)
    el('range-reset').addEventListener('click',()=>{
      for (const input of inputs) input.value=''
      source.fill(null)
      showRanges()
      inputs[0].focus()
    })
    showUnits()
    el('range-fields').hidden=false
  }
  for (const [id,prefix,label] of [['blouses','blouse','blouse'],['extended','extended','dress'],['bust-122','waist','4XL']]) {
    const switcher=el(prefix+'-switch')
    if (!switcher) continue
    let unit='cm'
    switcher.addEventListener('click',()=>{
      unit=unit==='cm'?'in':'cm'
      el(id).querySelectorAll('.'+prefix+'-unit').forEach(s=>s.textContent=unit==='in'?'inches':unit)
      el(id).querySelectorAll('[data-cm]').forEach(td=>{
        const source=td.dataset.cm
        td.textContent=source==='—'?source:source.split('–').map(cm=>asUnit(+cm,unit)).join('–')
      })
      switcher.textContent='Show '+label+' charts in '+(unit==='cm'?'inches':'cm')
    })
    switcher.hidden=false
  }
}
