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
    field('units').textContent = unit==='cm' ? 'cm' : 'inches (rounded to 0.1 in)'
    let count = 0
    for (const row of rows) {
      row.tr.hidden = !matchesShirt(row,filters)
      if (!row.tr.hidden) count++
      for (const c of row.cells) c.querySelector('b').textContent = c.dataset[unit] || '—'
    }
    field('count').textContent = count ? count+' of '+rows.length+' options' +
        (filters.waist ? ' · Unlisted waists excluded' : '') :
        'No matches. Try another shoulder width or clear the filters.'
    field('chart').hidden = !count
  }
  function reset(shoulder) {
    for (const name of names) field(name).value = name==='shoulder' ? shoulder : ''
    update()
  }
  field('controls').addEventListener('change',update)
  field('example').addEventListener('click',()=>reset('38'))
  field('clear').addEventListener('click',()=>reset(''))
  update()
  field('controls').hidden = false
}
