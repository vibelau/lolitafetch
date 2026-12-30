// The full list remains readable when scripts are disabled.
function matchesLabel(row, query, cut, maximum) {
  if (cut && row.cut !== cut) return false
  if (maximum !== '' && row.usd > Number(maximum)) return false
  const normalize = s => s.normalize('NFKC').toLowerCase().replace(/[\s·()“”"–—-]+/gu, '')
  const words = query.normalize('NFKC').trim().split(/[\s·()“”"–—]+/u)
  const names = normalize(row.names).replace('plaidpetalbunny','plaidpetalbunny plaidpetalrabbit')
  return words.every(word => names.includes(normalize(word)))
}

if (typeof module !== 'undefined') module.exports = matchesLabel
if (typeof document !== 'undefined') {
  const field = id => document.getElementById('label-' + id)
  const rows = Array.from(field('list').children, li => {
    const [archive, title, option] = li.children
    return {li, cut:li.dataset.cut, usd:Number(li.dataset.usd), brand:archive.href.split('#')[0],
      names:[archive.textContent, title.textContent, option.firstChild.textContent].join(' ')}
  })
  function refresh() {
    const valid = field('usd').validity.valid
    const brands = new Set()
    let count = 0
    for (const row of rows) {
      row.li.hidden = !valid || !matchesLabel(row, field('query').value, field('cut').value, field('usd').value)
      if (!row.li.hidden) {
        brands.add(row.brand)
        count++
      }
    }
    field('count').textContent = !valid ? 'Enter a non-negative price with up to two decimal places.' :
      count ? count + (count === 1 ? ' option' : ' options') + ' · ' + brands.size + (brands.size === 1 ? ' brand' : ' brands') :
      'No matches in these ' + rows.length + ' examples. Try a shorter name or clear the filters.'
    document.querySelector('.label-head').hidden = count === 0
  }
  field('tools').addEventListener('input', refresh)
  field('tools').addEventListener('change', refresh)
  function show(query) {
    field('query').value = query
    for (const id of ['cut','usd']) field(id).value = ''
    refresh()
  }
  field('reset').addEventListener('click', () => {
    show('')
    field('query').focus()
  })
  field('example').addEventListener('click', () => {
    show('Miss Point')
    field('petal').open = true
    field('count').focus({preventScroll:true})
    field('count').scrollIntoView({block:'start'})
  })
  field('example').hidden = false
  function revealNames() {
    if (window.location.hash === '#label-stars') field('stars').open = true
  }
  document.querySelectorAll('a[href="#label-stars"]').forEach(link => {
    link.addEventListener('click', () => { field('stars').open = true })
  })
  window.addEventListener('hashchange', revealNames)
  revealNames()
  window.addEventListener('pageshow', refresh)
  refresh()
  field('tools').hidden = false
}
