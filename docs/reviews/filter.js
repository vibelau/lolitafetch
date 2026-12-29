// Filtering is local. Pasted URLs are never fetched, inserted in links or persisted.
function lookup(value) {
  const text = value.trim()
  if (/^(?:https?:\/\/|www\.|lolitafetch\.com\/|\/)|:\/\/|\/products\//i.test(text)) {
    try {
      const url = new URL(text.startsWith('/') ? text : /^https?:\/\//i.test(text) ? text : 'https://' + text,
        'https://lolitafetch.com')
      const product = url.pathname.match(/^\/(?:[a-z]{2}(?:-[a-z]{2,4})?\/)?(?:collections\/[^/]+\/)?products\/([a-z0-9-]+)\/?$/i)
      if (['https:', 'http:'].includes(url.protocol) && !url.username && !url.password && !url.port &&
          ['lolitafetch.com', 'www.lolitafetch.com'].includes(url.hostname) && product) {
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
  if (query.handle) return row.handle === query.handle
  const text = tokens(row.title + ' ' + row.handle).join(' ')
  return query.words.every(word => text.includes(word))
}

if (typeof module !== 'undefined') module.exports = {lookup, matchesReview}
if (typeof document !== 'undefined') {
  const get = id => document.getElementById(id)
  const rows = Array.from(get('scores').tBodies[0].rows, tr => {
    const [th, avg, reviews, variants] = tr.cells
    return {tr, title:th.querySelector('a').textContent, handle:tr.id.slice(5), score:Number(avg.textContent),
      count:Number(reviews.textContent), variants:Number(variants.textContent)}
  })
  function refresh() {
    const query = lookup(get('query').value)
    let n = 0
    for (const row of rows) {
      row.tr.hidden = !matchesReview(row, query, get('count').value, get('score').value, get('variants').value)
      if (!row.tr.hidden) n++
    }
    get('scores').hidden = !n
    get('total').textContent = query.invalid ? 'Use a LolitaFetch product link or type a product name.' :
      !n ? 'No matches in this dated sample. Check the name or clear the filters.' :
      n + ' of ' + rows.length + ' listings · December 29, 2026'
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
