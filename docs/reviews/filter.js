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
        return { handle: product[1].toLowerCase() }
      }
    } catch { /* The user may still be typing. */ }
    return { invalid: true }
  }
  return { words: tokens(text) }
}
function tokens(text) {
  return text.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().match(/[\p{L}\p{N}]+/gu) || []
}
function matchesReview(row, query, count, score, variants) {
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
  const rows = Array.from(get('scores').tBodies[0].rows, tr => {
    const [th, avg, reviews, variants] = tr.cells
    return {tr, product:tr.dataset.product, title:th.querySelector('a').textContent, handle:tr.id.slice(5),
      avg, reviews, original:[avg.textContent,reviews.textContent],latest:[tr.dataset.score,tr.dataset.count],
      variants:Number(variants.textContent)}
  })
  function refresh() {
    const query = lookup(get('query').value)
    const match = rows.find(row => (query.product && query.product === row.product) ||
      (query.handle && query.handle === row.handle))
    const example = [...get('sources').tBodies[0].rows].find(tr =>
      (query.product && tr.dataset.product === query.product) ||
      (query.handle && tr.dataset.handle === query.handle))
    let n = 0
    const period = get('observed').value
    for (const row of rows) {
      const [score,count] = row[period]
      row.score = Number(score)
      row.count = Number(count)
      if (row.avg.textContent!==score) row.avg.textContent=score
      if (row.reviews.textContent!==count) row.reviews.textContent=count
      row.tr.hidden = !matchesReview(row, query, get('count').value, get('score').value, get('variants').value)
      if (!row.tr.hidden) n++
    }
    get('scores').hidden = !n
    get('total').textContent = query.invalid ? 'Enter a name or the full product URL from LolitaFetch or Shop.' :
      example && !match ? 'Outside the December 29 sample. You can still check the rating on Shop.' :
      match && !n ? 'This listing is in the sample. Change the filters to see its rating.' :
      !match && (query.product || query.handle) ? 'This product is outside the December 29 sample. It may have reviews elsewhere.' :
      !n ? 'No matches in this dated sample. Check the name or clear the filters.' :
      n + ' of ' + rows.length + ' listings · ' + get('observed').selectedOptions[0].textContent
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
    for (const id of ['query','count','score','variants']) get(id).value = ''
    refresh()
    get('query').focus()
  })
  window.addEventListener('pageshow', refresh)
  refresh()
  get('filters').hidden = false
}
