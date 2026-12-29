// Use the public measurement rows as the single source for the interactive view.
function compareLayers(shirt, outer, unit) {
  const format = n => n == null ? '—' : unit === 'in' ? (n / 2.54).toFixed(1) : String(n)
  const rows = []
  for (const [key, name] of Object.entries({
    chest:'Chest', shoulder:'Shoulders', waist:'Waist', sleeve:'Sleeve',
    length:'Length', front:'Front length', back:'Back length'
  })) {
    const a = shirt[key], b = outer[key]
    if (a == null && b == null) continue
    const diff = a != null && b != null && ['chest','shoulder','waist'].includes(key) ? b - a : null
    const sign = diff > 0 ? '+' : diff < 0 ? '−' : ''
    rows.push([name, format(a), format(b), diff == null ? '—' : sign + format(Math.abs(diff))])
  }
  const difference = outer.chest - shirt.chest
  const message = difference === 0 ? 'Both garments have the same listed chest circumference.'
    : 'The outer layer measures ' + format(Math.abs(difference)) + ' ' + unit +
      (difference < 0 ? ' less' : ' more') + ' around the chest than the shirt.'
  return { rows, message }
}
if (typeof module !== 'undefined') module.exports = compareLayers
if (typeof document !== 'undefined') {
  const get = id => document.getElementById(id)
  const tool = get('compare')
  const index = new Map()
  const groups = { shirt:[], outer:[] }
  for (const group of document.querySelectorAll('#measurements details')) {
    const {role, brand, label, kind} = group.dataset
    const entry = {brand,label,kind,options:[]}
    groups[role].push(entry)
    for (const li of group.querySelectorAll('li')) {
      const a = li.querySelector('a')
      const cm = Object.fromEntries([...li.querySelectorAll('[data-field]')].map(s => [s.dataset.field, Number(s.dataset.cm)]))
      const item = {entry,role,id:li.dataset.key,size:li.dataset.size,option:a.textContent,url:a.href,cm}
      entry.options.push(item)
      index.set(item.id, item)
    }
  }
  const roles = ['shirt','outer']
  const chosen = role => index.get(get(role+'-size').value)
  const selected = role => groups[role][get(role+'-design').selectedIndex]
  function options(role, item, keepSize) {
    const select = get(role+'-size')
    const group = selected(role)
    const selectItem = item || group.options.find(r => r.size === keepSize) || group.options[0]
    select.replaceChildren(...group.options.map(r => {
      // Show the chart size before the option text on compact screens.
      const size = r.size.split(' ')[0]
      const details = r.option.split(' / ').filter(s => s !== size).join(' / ')
        .replace(/( -)? Ready Stock/g,'').replace(/\bMen\s*/,'').replace(/ -$/,'').trim()
      const label = r.size + (details ? ' · ' + details : '')
      return new Option(label, r.id, false, r === selectItem)
    }))
  }
  function render() {
    const a = chosen('shirt'), b = chosen('outer')
    const unit = get('in').checked ? 'in' : 'cm'
    const {rows,message} = compareLayers(a.cm, b.cm, unit)
    const name = item => item.entry.label + ' · ' + item.size
    for (const item of [a,b]) {
      const a = get(item.role+'-link')
      a.href = item.url
      a.textContent = item.entry.brand + ' · ' + name(item) + ' ↗'
      a.setAttribute('aria-label', item.entry.brand + ' · ' + item.entry.label + ' · ' + item.option)
    }
    const outer = b.entry.kind
    get('outer-type').textContent = outer.charAt(0).toUpperCase() + outer.slice(1)
    tool.querySelector('caption').textContent = 'Garment measurements (' + unit + ')'
    const tbody = tool.querySelector('tbody')
    tbody.replaceChildren(...rows.map(row => {
      const tr = document.createElement('tr')
      row.forEach((value,i) => {
        const cell = document.createElement(i ? 'td' : 'th')
        if (i === 0) cell.scope = 'row'
        cell.textContent = value
        tr.append(cell)
      })
      return tr
    }))
    get('message').textContent = message + (b.cm.waist != null && a.cm.waist != null && b.cm.waist < a.cm.waist
      ? ' Its waist is smaller by ' + (unit === 'cm' ? a.cm.waist - b.cm.waist : ((a.cm.waist - b.cm.waist)/2.54).toFixed(1)) + ' ' + unit + '.' : '')
    get('permalink').href = '#pair-' + a.id + '-' + b.id + '-' + unit
    get('copied').textContent = ''
  }
  function loadPair(hash, move) {
    const m = /^#pair-(\d+)-(\d+)-(cm|in)$/.exec(hash)
    if (!m) return false
    const pair = [index.get(m[1]),index.get(m[2])]
    if (!pair.every((item,i) => item && item.role === roles[i])) return false
    pair.forEach(item => {
      get(item.role+'-design').selectedIndex = groups[item.role].indexOf(item.entry)
      options(item.role,item)
    })
    get(m[3]).checked = true
    render()
    if (move) {
      tool.scrollIntoView({block:'start'})
      get('shirt-design').focus({preventScroll:true})
    }
    return true
  }
  function changed() {
    render()
    if (!location.hash || location.hash.startsWith('#pair-')) {
      history.replaceState(null,'',get('permalink').hash)
    }
  }
  for (const role of roles) {
    const design = get(role+'-design')
    for (const entry of groups[role]) {
      let group = design.lastElementChild
      if (!group || group.label !== entry.brand) {
        group = document.createElement('optgroup')
        group.label = entry.brand
        design.append(group)
      }
      group.append(new Option(entry.label))
    }
    design.addEventListener('change', () => {
      options(role, null, chosen(role).size)
      changed()
    })
    get(role+'-size').addEventListener('change', changed)
  }
  for (const unit of ['cm','in']) get(unit).addEventListener('change',changed)
  if (navigator.clipboard?.writeText) {
    get('copy').hidden = false
    get('copy').addEventListener('click',async () => {
      const target = get('permalink').href
      try {
        await navigator.clipboard.writeText(target)
        if (get('permalink').href === target) get('copied').textContent = 'Copied'
      } catch {
        get('copied').textContent = 'Use “Link to this pair” instead.'
      }
    })
  }
  for (const preset of document.querySelectorAll('.preset, #permalink')) {
    preset.hidden = false
    preset.addEventListener('click',e => {
      if (e.metaKey || e.ctrlKey || e.altKey || e.shiftKey) return
      e.preventDefault()
      if (loadPair(preset.hash,true) && location.hash !== preset.hash) history.pushState(null,'',preset.hash)
    })
  }
  const initial = '#pair-46761387720865-46884964303009-cm'
  window.addEventListener('hashchange', () => loadPair(location.hash || initial,true))
  if (!loadPair(location.hash,false)) loadPair(initial,false)
  tool.hidden = false
  if (location.hash.startsWith('#pair-')) tool.scrollIntoView({block:'start'})
}
