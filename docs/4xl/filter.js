// Retain the source measurement through unit changes. Compare the displayed precision.
function parseInput(text) {
  const raw = text.trim().replace(',', '.')
  if (!raw) return null
  if (!/^\d{1,4}(\.\d{1,2})?$/.test(raw) || Number(raw) <= 0) return NaN
  return Number(raw)
}
function passes(row, f) {
  const fits = (v,min) => min === null || +asUnit(v,f.unit) >= +asUnit(min,f.unit)
  return (!f.brand || row.brand === f.brand) && (!f.cut || row.cut === f.cut) &&
    (f.price === null || row.price <= f.price) &&
    fits(row.bust,f.bust) && fits(row.waist,f.waist)
}
function asUnit(cm, unit) {
  return unit === 'cm' ? String(+cm.toFixed(2)) : String(+(cm/2.54).toFixed(2))
}
if (typeof module !== 'undefined') module.exports = {parseInput,passes,asUnit}
if (typeof document !== 'undefined') {
  const el = id => document.getElementById(id)
  const fields = ['price','bust','waist']
  const rows = Array.from(el('dresses').querySelectorAll('tbody tr'), tr => {
    const cells = Array.from(tr.querySelectorAll('[data-cm]'))
    const [bust,waist] = cells.map(td=>Number(td.dataset.cm.split('–')[0]))
    return {tr,cells,bust,waist,design:tr.dataset.design,brand:tr.dataset.brand,cut:tr.dataset.cut,price:Number(tr.dataset.usd)}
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
    let n = 0
    for (const row of rows) {
      row.tr.hidden = !invalid && !passes(row,f)
      if (!row.tr.hidden) {
        styles.add(row.design)
        n++
      }
    }
    el('found').textContent = invalid ? 'Showing all options until the highlighted entries are valid' :
      styles.size+' design'+(styles.size===1?'':'s')+' · '+n+' option'+(n===1?'':'s')
    el('dresses').hidden = n===0
    el('advice').hidden = !invalid && n>0
    el('advice').textContent = invalid ? 'Enter positive numbers with up to two decimals, or leave the field blank.' :
      'No option meets those filters. Try clearing a filter or checking another brand.'
  }
  function changeUnits() {
    const unit=el('units').value
    document.querySelectorAll('.unit').forEach(s=>s.textContent=unit)
    for (const key of ['bust','waist']) {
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

  // The two additional comparisons are independent of the 27-option filters.
  for (const [id,prefix,label] of [['blouses','blouse','blouse'],['extended','extended','dress']]) {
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
