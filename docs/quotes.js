// Amounts stay in this document. Keep missing amounts distinct from known zeroes.
function quoteCents(value) {
  const raw = String(value).trim()
  if (!raw) return null
  if (!/^(?:\d{1,7}(?:[.,]\d{1,2})?|[.,]\d{1,2})$/.test(raw)) return NaN
  const [whole, cents = ''] = raw.split(/[.,]/)
  return Number(whole) * 100 + Number(cents.padEnd(2, '0'))
}

function compareQuotes(left, right, same) {
  const money = value => (value / 100).toLocaleString('en-US', {style: 'currency', currency: 'USD'})
  const sum = row => row.every(Number.isInteger) ? row.reduce((a,b)=>a+b,0) : null
  const a = left.map(quoteCents)
  const b = right.map(quoteCents)
  const totals = [sum(a),sum(b)]
  const formatted = totals.map(total=>total === null ? '—' : money(total))
  function result(message) { return {formatted, message} }
  const names = ['LolitaFetch','The other shop']
  const diff = (d,what) => d===0 ? 'Both '+what+' are equal.' :
    names[d<0 ? 0 : 1]+' is '+money(Math.abs(d))+' lower '+(what==='totals' ? 'after delivery.' : 'on the item.')
  if ([...a,...b].some(Number.isNaN)) return result('Enter non-negative amounts with up to two decimal places and no thousands separators.')
  if (a[0]===null || b[0]===null) return result('Enter both item prices to begin.')
  if (!same) return result('Confirm that both quotes cover the same purchase before comparing prices.')
  const line = diff(a[0]-b[0],'item prices')
  if (totals.includes(null)) return result(line+' Add the remaining charges to compare delivered totals.')
  return result(line+' '+diff(totals[0]-totals[1],'totals'))
}
if (typeof module!=='undefined') module.exports = {quoteCents,compareQuotes}
if (typeof document!=='undefined') {
  const el = id=>document.getElementById(id)
  const panel = el('quote-math')
  const selector = el('quote-example')
  const match = el('quote-same')
  const side = prefix=>['item','ship','extras'].map(k=>el('quote-'+prefix+'-'+k))
  const left = side('lf'), right = side('other')
  const fields = [...left,...right]
  const values = row=>row.map(input=>input.value)
  function update() {
    fields.forEach(input=>input.setAttribute('aria-invalid',String(Number.isNaN(quoteCents(input.value)))))
    const {formatted,message} = compareQuotes(values(left),values(right),match.checked)
    el('quote-lf-total').textContent = formatted[0]
    el('quote-other-total').textContent = formatted[1]
    el('quote-verdict').textContent = message
  }
  function start() {
    fields.forEach(input=>{input.value=''})
    match.checked=false
    const box=el('quote-choice')
    box.replaceChildren()
    if (selector.value) {
      const row=el('example-'+selector.value)
      left[0].value=row.dataset.usd
      const date=document.createElement('small')
      date.textContent=el('pick-quote').dataset.checked+' · Check today’s price and edit the item amount if it has changed.'
      box.append(...Array.from(row.children,node=>node.cloneNode(true)),date)
    }
    update()
  }
  selector.addEventListener('change',start)
  el('clear-quotes').addEventListener('click',()=>{
    selector.value=''
    start()
    left[0].focus()
  })
  panel.addEventListener('input',update)
  panel.hidden=false
  el('pick-quote').hidden=false
  start()
}
