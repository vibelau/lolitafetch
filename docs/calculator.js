// Round only the final CNY estimate to fen. Inputs allow up to two decimal places.
function estimate(route, price, discount = 0) {
  const fen = Math.round(price * 100)
  if (!Number.isFinite(price) || price <= 0 || price > 99999999 || Math.abs(price * 100 - fen) > 1e-5) return null
  if (route === 'request') return Math.round(fen * 11 / 10) / 100
  const points = Math.round(discount * 100)
  if (route !== 'store' || !Number.isFinite(discount) || discount < 0 || discount > 100 || Math.abs(discount * 100 - points) > 1e-5) return null
  return Math.round(fen * 14 * (10000 - points) / 100000) / 100
}

if (typeof module !== 'undefined') module.exports = estimate
if (typeof document !== 'undefined') {
  const el = id => document.getElementById(id)
  function calculate() {
    const route = document.querySelector('input[name=route]:checked').value
    const store = route === 'store'
    el('basis').textContent = store ? 'Taobao retail price' : 'Original item price'
    el('discountField').hidden = !store
    const price = el('amount').valueAsNumber
    const discount = el('discount').valueAsNumber
    const result = estimate(route, price, discount)
    el('label').textContent = store ? 'Estimated item price' : 'Item + cost buffer'
    el('formula').textContent = result === null ? '' : store ? '× 1.4' + (discount ? ' less ' + discount + '%' : '') : '+ 10% buffer'
    el('result').textContent = result === null ? '—' : '¥' + result.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    el('charges').textContent = result === null
      ? 'Enter a price from ¥0.01 to ¥99,999,999' + (store ? ' and a discount from 0 to 100%' : '') + '. Use up to two decimals.'
      : store ? 'Before shipping. Check the delivery option for duty coverage.' : 'Before domestic charges, international delivery and applicable taxes or duties. Confirm the full quote.'
  }
  el('interactive').addEventListener('input', calculate)
  calculate()
  el('interactive').hidden = false
}

// Open a cited answer on first load and when following a link on this page.
if (typeof window !== 'undefined') {
  const showAnswer = () => {
    const target = document.getElementById(location.hash.slice(1))
    if (target?.tagName === 'DETAILS') {
      target.open = true
      target.scrollIntoView({block: 'start'})
    }
  }
  window.addEventListener('hashchange', showAnswer)
  // The fragment stays the same when a reader closes an answer and revisits its link.
  document.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return
    const link = event.target.closest?.('a[href^="#"]')
    if (link && location.hash && link.hash === location.hash) showAnswer()
  })
  showAnswer()
}
