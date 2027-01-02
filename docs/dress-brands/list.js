(() => {
  const byId = id => document.getElementById(id)
  const tools = byId('tools')
  const list = byId('brands')
  const search = byId('query')
  const cut = byId('cut')
  const sort = byId('sort')
  const compare = byId('compare')
  const norm = value => value.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim()
  const rows = Array.from(list.children, li => {
    const label = li.querySelector('.credit')
    const words = [label.querySelector('h2'), label.querySelector('.archive'), label.querySelector('.aka'),
      li.querySelector('.piece h3'), li.querySelector('.piece span')].filter(Boolean)
    return {li, extra: Boolean(li.querySelector('.extra')), price: Number(li.dataset.usd),
      text: norm(words.map(el => el.textContent).join(' ') + ' ' + li.dataset.cut)}
  })
  let sorted = ''
  function update() {
    const tokens = norm(search.value).split(' ')
    let count = 0
    for (const row of rows) {
      row.li.hidden = Boolean(cut.value && row.li.dataset.cut !== cut.value) ||
        (compare.checked && !row.extra) || !tokens.every(t => row.text.includes(t))
      if (!row.li.hidden) count++
    }
    if (sorted !== sort.value) {
      const ordered = sort.value === 'price' ? [...rows].sort((a,b) => a.price - b.price) : rows
      list.append(...ordered.map(r => r.li))
      sorted = sort.value
    }
    byId('count').textContent = count ? count + ' of ' + rows.length + ' labels' :
      'No matches. Try a shorter name or reset the filters.'
  }
  function reset() {
    search.value = cut.value = sort.value = ''
    compare.checked = false
    update()
  }
  tools.addEventListener('input', update)
  tools.addEventListener('change', update)
  byId('reset').addEventListener('click', () => { reset(); search.focus() })
  search.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !e.isComposing) reset()
  })
  function reveal() {
    const target = byId(location.hash.slice(1))
    if (!target || target.parentElement !== list) return
    if (target.hidden) reset()
    target.scrollIntoView({block:'start'})
  }
  window.addEventListener('hashchange', reveal)
  window.addEventListener('pageshow', reveal)
  tools.hidden = false
  update()
  reveal()
})()
