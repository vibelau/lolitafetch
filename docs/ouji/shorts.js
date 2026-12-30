// Use the supplier's centimetres for comparisons, including the ends of each range.
function matchesShorts(row, filters) {
  return (!filters.size || row.size === filters.size) &&
    (!filters.waist || (row.waist_min <= +filters.waist && +filters.waist <= row.waist_max)) &&
    (!filters.hips || row.hips >= +filters.hips) &&
    (!filters.length || row.length <= +filters.length) &&
    (!filters.usd || row.usd <= +filters.usd)
}

// Compare garment dimensions. A range is never converted to a midpoint.
function compareShorts(a,b,unit) {
  const measure = value => unit === 'in' ? (value/2.54).toFixed(1) : String(value)
  const column = row => [
    [...new Set([row.waist_min,row.waist_max])].map(measure).join('–'),
    measure(row.hips),measure(row.length),'$'+row.usd
  ]
  const delta = b.length - a.length
  const price = b.usd - a.usd
  const same = a.waist_min===b.waist_min && a.waist_max===b.waist_max && a.hips===b.hips
  const length = delta ? 'is '+measure(Math.abs(delta))+' '+unit+(delta>0?' longer':' shorter') : 'is the same length'
  const cost = price ? 'costs $'+Math.abs(price)+(price>0?' more':' less') : 'costs the same'
  const text = a.url===b.url ? 'Both columns show the same option. Choose another size or design.' :
    'The second pair '+length+' and '+cost+'.'+(same?' Both pairs have the same waist and hip measurements.':'')
  return {columns:[column(a),column(b)],text}
}
if (typeof module !== 'undefined') {
  module.exports = matchesShorts
  module.exports.compare = compareShorts
}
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
  const chooser = field('pair-controls')
  if (chooser) {
    const table = field('pair-chart')
    const picks = [field('a'),field('b')]
    const links = [...table.querySelectorAll('thead a')]
    const options = rows.map(row=>{
      const link = row.tr.querySelector('th a')
      return {...row,url:link.href,label:link.textContent.replace(/\s*↗$/,'')}
    }).sort((a,b)=>a.label.split(' · ')[0].localeCompare(b.label.split(' · ')[0],'en'))
    const byUrl = new Map(options.map(o=>[o.url,o]))
    picks.forEach((select,i)=>{
      for(const o of options) select.add(new Option(o.label+' · $'+o.usd,o.url))
      select.value=links[i].href
    })
    function compare() {
      const pair=picks.map(p=>byUrl.get(p.value))
      const unit=field('pair-unit').value
      const result=compareShorts(...pair,unit)
      field('pair-units').textContent=unit==='cm'?'cm':'inches (rounded to 0.1 in)'
      field('pair-result').textContent=result.text
      pair.forEach((o,i)=>{
        links[i].textContent=o.label+' ↗'
        links[i].href=o.url
        result.columns[i].forEach((v,j)=>{table.tBodies[0].rows[j].cells[i+1].textContent=v})
      })
    }
    chooser.addEventListener('change',compare)
    compare()
    chooser.hidden=false
  }
}
