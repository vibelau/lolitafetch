(() => {
  const panel = document.getElementById('qi-controls')
  if (!panel) return
  const rows = Array.from(document.querySelectorAll('#qi-size tbody tr'))
  const size = panel.querySelector('#qi-select')
  const brand = panel.querySelector('#qi-brand')
  const units = panel.querySelector('#qi-units')
  const count = panel.querySelector('#qi-count')
  const cut = document.getElementById('qi-cut')
  function update() {
    cut.hidden = size.value !== 'L' || (brand.value !== '' && brand.value !== 'Twelve Flowers')
    let shown = 0
    for (const row of rows) {
      row.hidden = Boolean((size.value && size.value !== row.dataset.size) ||
                           (brand.value && brand.value !== row.dataset.brand))
      if (!row.hidden) ++shown
      for (const cell of row.querySelectorAll('[data-cm]')) {
        const values = cell.dataset.cm.split(',')
        const label = units.value === 'cm' ? values : values.map(v => (Number(v) / 2.54).toFixed(1))
        cell.textContent = label.join('–') + ' ' + units.value
      }
    }
    count.textContent = shown + (shown === 1 ? ' dress option' : ' dress options')
  }
  panel.addEventListener('change', update)
  window.addEventListener('pageshow', update)
  update()
  panel.hidden = false
})()
