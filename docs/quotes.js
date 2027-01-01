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
// Prices in fen and cents. Keep the rate in millionths of one yuan per USD.
function checkMarkup(retail, listing, rate, matched) {
  const [fen,cents] = [retail,listing].map(quoteCents)
  const fx = String(rate).trim()
  const invalid = [fen,cents].map(p=>p!==null && !(p>0))
  invalid.push(fx!=='' && !/^[1-9]\d?(?:[.,]\d{1,6})?$/.test(fx))
  if (invalid[2]) return {invalid, message:'Check the exchange rate direction. Enter yuan per US$1 from 1 to 99.999999.'}
  if (invalid.some(Boolean)) return {invalid, message:'Enter prices from 0.01 to 9999999.99 with up to two decimals and no thousands separators.'}
  if (!fx || fen===null || cents===null) return {invalid, message:'Enter both prices and the yuan per US dollar.'}
  if (!matched) return {invalid, message:'Check that both listings cover the same purchase before comparing.'}
  const [whole,fraction=''] = fx.split(/[.,]/)
  const divisor = BigInt(whole+fraction.padEnd(6,'0'))
  const base = BigInt(fen)*1000000n
  // The formula and the markup each use the unrounded original.
  const round = (n,d)=>Number((n*2n+d)/(2n*d))
  const original = round(base,divisor)
  const target = round(base*14n,divisor*10n)
  const gap = cents-target
  const delta = BigInt(cents)*divisor-base
  const bp = round((delta<0n ? -delta : delta)*10000n,base)
  const money = n=>(n/100).toLocaleString('en-US',{style:'currency',currency:'USD'})
  const pct = bp===0 ? 'less than 0.01%' : (bp/100).toLocaleString('en-US',{maximumFractionDigits:2})+'%'
  const change = delta===0n ? 'equal to' : pct+(delta<0n ? ' below' : ' above')
  const offset = gap===0 ? 'matches this estimate to the cent' : 'is '+money(Math.abs(gap))+(gap<0?' below':' above')+' this estimate'
  const lines = [
    'Taobao at your rate · '+(original===0?'under $0.01':money(original)),
    'Your listing is '+change+' the original.',
    'Estimate at 1.4× · '+(target===0?'under $0.01':money(target)),
    'Your listing '+offset+'.'
  ]
  return {invalid, original, target, gap, message:lines.join(' '),lines}
}
if (typeof module!=='undefined') module.exports = {quoteCents,compareQuotes,checkMarkup}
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
  const prices=['retail-cny','list-usd','cny-rate'].map(el)
  const confirmed=el('markup-same')
  function showMarkup(){
    const {invalid,message,lines}=checkMarkup(...values(prices),confirmed.checked)
    prices.forEach((input,i)=>input.setAttribute('aria-invalid',String(invalid[i])))
    const status=el('markup-result')
    if (lines) status.replaceChildren(...lines.map((line,i)=>{
      const row=document.createElement(i%2===0?'strong':'span')
      row.textContent=line
      return row
    }))
    else status.textContent=message
  }
  el('markup-math').addEventListener('input',event=>{
    if (prices.includes(event.target)) confirmed.checked=false
    showMarkup()
  })
  el('clear-markup').addEventListener('click',()=>{
    prices.forEach(input=>{input.value=''})
    confirmed.checked=false
    showMarkup()
    prices[0].focus()
  })
  showMarkup()
  el('markup-math').hidden=false
}
