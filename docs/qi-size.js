(() => {
  const panel = document.getElementById('qi-controls')
  if (!panel) return
  const rows = Array.from(document.querySelectorAll('#qi-size tbody tr'))
  const size = panel.querySelector('#qi-select')
  const brand = panel.querySelector('#qi-brand')
  const units = panel.querySelector('#qi-units')
  const count = panel.querySelector('#qi-count')
  const max = panel.querySelector('#qi-usd')
  const table = document.querySelector('#qi-size table')
  const cut = document.getElementById('qi-cut')
  function update() {
    const valid = max.validity.valid
    const limit = max.value === '' ? Infinity : max.valueAsNumber
    cut.hidden = size.value !== 'L' || (brand.value !== '' && brand.value !== 'Twelve Flowers')
    let shown = 0
    for (const row of rows) {
      row.hidden = Boolean(!valid || Number(row.dataset.usd) > limit || (size.value && size.value !== row.dataset.size) ||
                           (brand.value && brand.value !== row.dataset.brand))
      if (!row.hidden) ++shown
      for (const cell of row.querySelectorAll('[data-cm]')) {
        const values = cell.dataset.cm.split(',')
        const label = units.value === 'cm' ? values : values.map(v => (Number(v) / 2.54).toFixed(1))
        cell.textContent = label.join('–') + ' ' + units.value
      }
    }
    table.hidden = shown === 0
    count.textContent = !valid ? 'Enter a price of zero or more with up to two decimal places.' :
      shown ? shown + (shown === 1 ? ' dress option' : ' dress options') :
      'No matches. Try another size, brand or price limit.'
  }
  max.addEventListener('input', update)
  panel.addEventListener('change', update)
  window.addEventListener('pageshow', update)
  update()
  panel.hidden = false
})()

;(() => {
  const section = document.getElementById('sunflower-sizes')
  if (!section) return
  const el = key => section.querySelector('#sun-' + key)
  const options = new Map([...section.querySelectorAll('.sun-row')].map(row => [row.dataset.size, row]))
  function update() {
    const unit = el('unit').value
    const measure = value => value.split(',').map(v => unit === 'cm' ? v : (Number(v) / 2.54).toFixed(1)).join('–') + ' ' + unit
    const top = options.get(el('top').value)
    const skirt = options.get(el('skirt').value)
    function link(row, key) {
      const src = row.querySelector('[data-part="' + key + '"]')
      const dest = el('buy-' + key)
      dest.href = src.href
      dest.textContent = src.textContent + ' ↗'
      return Number(src.dataset.usd)
    }
    const sum = link(top, 'top') + link(skirt, 'skirt')
    const t = top.dataset
    const s = skirt.dataset
    el('top-fit').textContent = 'Bust ' + measure(t.bust) + ' · Shoulder ' + measure(t.shoulder) + ' · Length ' + measure(t.top)
    el('skirt-fit').textContent = 'Waist ' + measure(s.waist) + ' · Length ' + measure(s.skirt)
    const set = el('buy-set')
    set.hidden = top !== skirt
    if (set.hidden) {
      set.removeAttribute('href')
      set.textContent = ''
      el('price').textContent = 'Separate sizes · $' + sum
    } else {
      const price = link(top, 'set')
      el('price').textContent = '$' + sum + ' separately · Save $' + (sum - price) + ' with the set'
    }
  }
  el('mix').addEventListener('change', update)
  window.addEventListener('pageshow', update)
  update()
  el('mix').hidden = false
  section.querySelector('details').open = false
})()
