// Filtering is local. Pasted URLs are never fetched, inserted in links or persisted.
function lookup(value) {
  const text = value.trim()
  if (/^(?:https?:\/\/|www\.|lolitafetch\.com\/|\/)|:\/\/|\/products\//i.test(text)) {
    try {
      const url = new URL(text.startsWith('/') ? text : /^https?:\/\//i.test(text) ? text : 'https://' + text,
        'https://lolitafetch.com')
      if (!['https:', 'http:'].includes(url.protocol) || url.username || url.password || url.port) {
        return { invalid: true }
      }
      if (['shop.com', 'shop.app'].includes(url.hostname)) {
        const match = url.pathname.match(/^\/products\/([1-9]\d{0,19})(?:\/[a-z0-9-]+)?\/?$/i)
        return match ? { product: match[1] } : { invalid: true }
      }
      const product = url.pathname.match(/^\/(?:[a-z]{2}(?:-[a-z]{2,4})?\/)?(?:collections\/[^/]+\/)?products\/([a-z0-9-]+)\/?$/i)
      if (['lolitafetch.com', 'www.lolitafetch.com'].includes(url.hostname) && product) {
        const handle = product[1].toLowerCase()
        const ids = url.searchParams.getAll('variant')
        return ids.length === 1 && /^[1-9]\d{0,19}$/.test(ids[0]) ? {handle,variant:ids[0]} : {handle}
      }
    } catch { /* The user may still be typing. */ }
    return { invalid: true }
  }
  return { words: tokens(text) }
}
function tokens(text) {
  return text.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().match(/[\p{L}\p{N}]+/gu) || []
}
function matchesReview(row, query, count, score, variants, level = '') {
  if (level && (!/^[1-5]$/.test(level) || !row.levels?.includes(level))) return false
  const fits = (n, choice) => !choice || (choice === 'one' ? n === 1 : n > 1)
  if (query.invalid || !fits(row.count, count) || !fits(row.variants, variants)) return false
  if (score && (score === 'five' ? row.score !== 5 : row.score >= 5)) return false
  if (query.product) return row.product === query.product
  if (query.handle) return row.handle === query.handle
  const text = tokens(row.title + ' ' + row.handle).join(' ')
  return query.words.every(word => text.includes(word))
}

if (typeof module !== 'undefined') module.exports = {lookup, matchesReview}
if (typeof document !== 'undefined') {
  const get = id => document.getElementById(id)
  const extraTerms = new Map([...document.querySelectorAll('.dress-group[data-listing]')].map(el => [el.dataset.listing,el.dataset.search]))
  const rows = Array.from(get('scores').tBodies[0].rows, tr => {
    const [th, avg, reviews, variants] = tr.cells
    const split = th.querySelector('.star-split')
    return {tr, split, levels:split.dataset.levels, product:tr.dataset.product, title:th.querySelector('a').textContent+' '+(extraTerms.get(tr.dataset.product)||''), handle:tr.id.slice(5),
      avg, reviews, original:[avg.textContent,reviews.textContent],latest:[tr.dataset.score,tr.dataset.count],
      variants:Number(variants.textContent)}
  })
  const groups = [...document.querySelectorAll('#dress-sizes .dress-group')]
  const label = get('dress-label'), size = get('dress-size'), units = get('dress-unit')
  const dressJump = get('dress-jump')
  function showSizes() {
    let shown = 0
    const unit = units.value === 'inch' ? 'in' : 'cm'
    for (const group of groups) {
      const brandMatch = !label.value || label.value === group.dataset.brand
      let count = 0
      for (const row of group.querySelectorAll('.dress-line')) {
        row.hidden = !brandMatch || (size.value !== '' && size.value !== row.dataset.size)
        if (!row.hidden) count += row.querySelectorAll('a').length
      }
      group.hidden = count === 0
      shown += count
    }
    for (const e of get('dress-sizes').querySelectorAll('[data-cm]')) e.textContent = e.dataset[units.value]
    for (const e of get('dress-sizes').querySelectorAll('[data-unit]')) e.textContent = unit
    get('dress-total').textContent = shown
      ? shown + ' dress or set option' + (shown === 1 ? '' : 's') + ' · Garment measurements in ' + unit
      : 'No matching size in these six listings. Choose another size or show all.'
  }
  function revealSizes(brand = '', choice = '') {
    get('dress-sizes').querySelectorAll('[aria-current]').forEach(a => a.removeAttribute('aria-current'))
    label.value = brand
    size.value = choice
    showSizes()
  }
  get('dress-fields').addEventListener('change', showSizes)
  get('dress-reset').addEventListener('click', () => revealSizes())
  showSizes()
  get('dress-fields').hidden = false
  window.addEventListener('pageshow', showSizes)
  function offerSizes(row, query) {
    const group = row && groups.find(el => el.dataset.listing === row.product)
    dressJump.hidden = !group
    dressJump.onclick = null
    dressJump.setAttribute('href','#dress-sizes')
    if (!group) return
    const name = group.querySelector('h3').textContent
    dressJump.setAttribute('href','#'+group.id)
    const link = query.variant && [...group.querySelectorAll('a')].find(a => new URL(a.href).searchParams.get('variant') === query.variant)
    const line = link && link.closest('.dress-line')
    const headbow = link && link.closest('details')
    const choice = line ? line.dataset.size : ''
    const info = headbow ? 'This link selects a headbow. ' : ''
    dressJump.textContent = info + 'Compare ' + name + (choice ? ' in ' + choice : ' sizes') + ' ↑'
    dressJump.onclick = () => {
      revealSizes(group.dataset.brand,choice)
      if (headbow) headbow.open = true

      if (link) link.setAttribute('aria-current','true')
    }
  }
  function refresh() {
    const query = lookup(get('query').value)
    const match = rows.find(row => (query.product && query.product === row.product) ||
      (query.handle && query.handle === row.handle))
    const example = [...get('sources').tBodies[0].rows].find(tr =>
      (query.product && tr.dataset.product === query.product) ||
      (query.handle && tr.dataset.handle === query.handle))
    let n = 0
    const period = get('observed').value
    const january = period === 'latest'
    get('star-field').hidden = !january
    get('star').disabled = !january
    if (!january) get('star').value = ''
    for (const row of rows) {
      const [score,count] = row[period]
      row.score = Number(score)
      row.count = Number(count)
      if (row.avg.textContent!==score) row.avg.textContent=score
      if (row.reviews.textContent!==count) row.reviews.textContent=count
      row.split.hidden = !january
      row.tr.hidden = !matchesReview(row, query, get('count').value, get('score').value, get('variants').value, get('star').value)
      if (!row.tr.hidden) n++
    }
    get('scores').hidden = !n
    get('total').textContent = query.invalid ? 'Enter a name or the full product URL from LolitaFetch or Shop.' :
      example && !match ? 'Outside the December 29 sample. You can still check the rating on Shop.' :
      match && !n ? 'This listing is in the sample. Change the filters to see its rating.' :
      !match && (query.product || query.handle) ? 'This product is outside the December 29 sample. It may have reviews elsewhere.' :
      !n && ['1','2'].includes(get('star').value) ? 'No listings in the January sample received a ' + get('star').value + '-star rating. Choose another level or clear the filters.' :
      !n ? 'No matches in this dated sample. Check the name or clear the filters.' :
      n + ' of ' + rows.length + ' listings · ' + get('observed').selectedOptions[0].textContent
    const shownRows = rows.filter(row => !row.tr.hidden)
    const single = n === 1 ? shownRows[0] : null
    offerSizes(single, query)
    if (n>1 && n<=groups.length) {
      const hits = groups.filter(el => shownRows.some(row => row.product === el.dataset.listing))
      if (hits.length===n && hits.every(el => el.dataset.brand===hits[0].dataset.brand)) {
        dressJump.hidden=false
        dressJump.textContent='Compare '+hits[0].dataset.brand+' dresses ↑'
        dressJump.onclick=()=>revealSizes(hits[0].dataset.brand)
      }
    }
    const jump = get('comparison')
    jump.hidden = !example
    if (example) {
      jump.href = '#' + example.id
      jump.textContent = 'See the Shop rating for ' + example.querySelector('th a').textContent + ' ↑'
    } else {
      jump.removeAttribute('href')
      jump.textContent = ''
    }
  }
  get('filters').addEventListener('input', refresh)
  get('filters').addEventListener('change', refresh)
  get('reset').addEventListener('click', () => {
    for (const id of ['query','count','score','variants','star']) get(id).value = ''
    refresh()
    get('query').focus()
  })
  window.addEventListener('pageshow', refresh)
  refresh()
  get('filters').hidden = false
}
