// Use the supplier's centimetres for comparisons, including the ends of each range.
function matchesShorts(row, filters) {
  return (!filters.size || row.size === filters.size) &&
    (!filters.waist || (row.waist_min <= +filters.waist && +filters.waist <= row.waist_max)) &&
    (!filters.hips || row.hips >= +filters.hips) &&
    (!filters.length || row.length <= +filters.length) &&
    (!filters.usd || row.usd <= +filters.usd)
}

if (typeof module !== 'undefined') module.exports = matchesShorts
if (typeof document !== 'undefined') {
  const field = key => document.getElementById('short-'+key)
  const rows = Array.from(field('chart').tBodies[0].rows, tr => {
    const cells = Array.from(tr.querySelectorAll('td[data-cm]'))
    const [waist,hips,length] = cells.map(c => c.dataset.cm)
    const [lo,hi=lo] = waist.split('–').map(Number)
    return {tr,cells,waist_min:lo,waist_max:hi,hips:+hips,length:+length,usd:+tr.dataset.usd,size:tr.dataset.size}
  })
  const names = ['waist','hips','length','usd','size']
  const units = names.slice(0,3)
  const min = Math.min(...rows.map(r=>r.waist_min))
  const max = Math.max(...rows.map(r=>r.waist_max))
  for (let n=min; n<=max; n++) field('waist').add(new Option(n,String(n)))
  for (const key of ['hips','length','usd']) {
    const values = [...new Set(rows.map(r=>r[key]))].sort((a,b)=>a-b)
    for (const n of values) field(key).add(new Option(key==='usd'?'$'+n:n, String(n)))
  }
  for (const size of ['S','M','L','XL','XL (Men)','2XL']) field('size').add(new Option(size,size))
  function update() {
    const unit = field('unit').value
    const label = n => unit==='cm' ? n+' cm' : (n/2.54).toFixed(1)+' in'
    for (const key of units) {
      for (const opt of Array.from(field(key).options).slice(1)) opt.textContent = label(+opt.value)
    }
    field('example').textContent = 'Try the '+label(72)+' example'
    field('units').textContent = unit==='cm' ? 'cm' : 'inches (rounded to 0.1 in)'
    const filters = Object.fromEntries(names.map(k=>[k,field(k).value]))
    let count = 0
    for (const row of rows) {
      row.tr.hidden = !matchesShorts(row,filters)
      if (!row.tr.hidden) count++
      for (const cell of row.cells) cell.querySelector('b').textContent = cell.dataset[unit]
    }
    field('count').textContent = count ? count+' of '+rows.length+' options' :
      'No matches. Try a wider price or length limit, or clear the filters.'
    field('chart').hidden = !count
  }
  function choose(preset) {
    for (const key of names) field(key).value = preset[key] || ''
    update()
  }
  field('controls').addEventListener('change',update)
  field('budget').addEventListener('click',()=>choose({usd:25}))
  field('example').addEventListener('click',()=>choose({waist:72,hips:96,length:46,usd:25}))
  field('clear').addEventListener('click',()=>choose({}))
  update()
  field('controls').hidden = false
}
