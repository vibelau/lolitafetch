// Read the same size rows that remain available without JavaScript.
function matchesReady(row, filters) {
  if (row.bust) return !filters.bust || Number(row.bust) >= Number(filters.bust)
  const [from, to = from] = row.waist.split('-').map(Number)
  return (!filters.waist || (from <= +filters.waist && +filters.waist <= to))
    && (!filters.hips || Number(row.hips) >= Number(filters.hips))
}
if (typeof module !== 'undefined') module.exports = matchesReady
if (typeof document !== 'undefined') {
  const el = name => document.getElementById('rs-' + name)
  const names = ['bust','waist','hips','piece','limit']
  const groups = Array.from(document.querySelectorAll('#ready-ouji .rs-group'))
  function renderReady() {
    const filters = Object.fromEntries(names.map(n => [n,el(n).value]))
    let pairs = 0
    for (const group of groups) {
      const {price,piece} = group.dataset
      const qualifies = (!filters.piece || piece === filters.piece) && (!filters.limit || +price <= +filters.limit)
      const counts = Array.from(group.querySelectorAll('tbody'), body => {
        let matches = 0
        for (const row of body.rows) {
          row.hidden = !matchesReady(row.dataset, filters)
          if (!row.hidden) matches++
        }
        return matches
      })
      const count = qualifies ? counts[0] * counts[1] : 0
      group.hidden = !count
      pairs += count
    }
    el('result').textContent = pairs ? pairs + (pairs === 1 ? ' pairing' : ' pairings') + ' of 68' : 'No pairings match. Try clearing a filter.'
  }
  function setReady(preset) {
    for (const key of names) el(key).value = preset[key] || ''
    renderReady()
  }
  for (const key of names) el(key).addEventListener('change', renderReady)
  el('clear').addEventListener('click',()=>setReady({}))
  el('example').addEventListener('click',()=>setReady({waist:'72',limit:'50'}))
  window.addEventListener('pageshow',renderReady)
  renderReady()
  el('controls').hidden=false
}

// UTC midnight represents a calendar day. The shopper's time zone only sets today's default.
function planProm(order, event, margin, stock) {
  const day = 86400000
  function stamp(iso) {
    if (!/^20\d\d-\d\d-\d\d$/.test(iso)) return NaN
    const t = Date.parse(iso + 'T00:00:00Z')
    return Number.isFinite(t) && new Date(t).toISOString().slice(0,10) === iso ? t : NaN
  }
  const start = stamp(order), prom = stamp(event)
  if (!Number.isFinite(start) || !Number.isFinite(prom)) return {state:'dates'}
  if (start >= prom) return {state:'order'}
  if (!/^\d{1,3}$/.test(margin) || +margin > 365) return {state:'margin'}
  const fit = prom - Number(margin) * day
  if (fit <= start) return {state:'fitting'}
  if (stock !== 'ready') return {state:stock === 'mixed' ? 'mixed' : 'unknown'}
  const weekday = t => ![0,6].includes(new Date(t).getUTCDay())
  function add(t,n) {
    while (n > 0) {
      t += day
      if (weekday(t)) n--
    }
    return t
  }
  const dispatch = add(start,3)
  const first = add(dispatch,8), last = add(dispatch,15)
  const weeks = Math.floor((fit-start)/(7*day))
  let available = weeks * 5
  for (let t = start + (weeks*7+1)*day; t <= fit; t += day) if (weekday(t)) available++
  const state = fit < first ? 'short' : fit < last ? 'tight' : available === 18 ? 'edge' : 'room'
  return {state,fit,dispatch,first,last,available}
}
if (typeof module !== 'undefined') module.exports.planProm = planProm
if (typeof document !== 'undefined') {
  const get = name => document.getElementById('prom-' + name)
  const dateFormat = new Intl.DateTimeFormat('en-US',{timeZone:'UTC',month:'short',day:'numeric',year:'numeric'})
  const date = value => dateFormat.format(value)
  const advice = {
    dates:['When is prom?', 'Enter both dates, then check the labels on each item.'],
    order:['Check the order date', 'Choose an order date before prom.'],
    margin:['Check the fitting time', 'Enter a whole number from 0 to 365 days.'],
    fitting:['Your fitting is too early', 'Your first fitting falls on or before the order date. Try an earlier order date.'],
    mixed:['Check the preorder first', 'Ask when the last piece can ship and whether a separate parcel is possible.'],
    unknown:['Check every piece', 'Confirm the exact sizes are available and marked Ready Stock before estimating arrival.'],
    short:['Too little time for a fitting', 'Consider a local option or pieces you own.'],
    tight:['Your fitting is at risk', 'Only part of the arrival window fits. Order earlier if you can and have a backup.'],
    edge:['No spare weekdays', 'The later estimate leaves no extra weekday for delays. Have a backup.'],
    room:['The estimate fits your schedule', 'Check both pieces with the shop. Delays can still affect your fitting.']
  }
  function renderProm() {
    const r = planProm(...['order','event','margin','stock'].map(key => get(key).value))
    const [title,tip] = advice[r.state]
    const estimated = r.available !== undefined
    const days = n => n + (n === 1 ? ' weekday' : ' weekdays')
    let count = estimated ? days(r.available) + ' until your fitting. ' : ''
    if (r.state === 'short') count += 'Even the earliest estimate misses it by ' + days(11-r.available) + '. '
    if (r.state === 'room') count += 'That leaves ' + days(r.available-18) + ' beyond the later estimate. '
    get('verdict').textContent = title
    get('tip').textContent = count + tip
    get('dates-list').hidden = !estimated
    get('fitting').textContent = estimated ? date(r.fit) : ''
    get('dispatch').textContent = estimated ? date(r.dispatch) : ''
    get('window').textContent = estimated ? date(r.first) + ' – ' + date(r.last) : ''
  }
  const now = new Date()
  const two = n => String(n).padStart(2,'0')
  if (!get('order').value) get('order').value = [now.getFullYear(),two(now.getMonth()+1),two(now.getDate())].join('-')
  get('tool').addEventListener('input',renderProm)
  get('tool').addEventListener('change',renderProm)
  window.addEventListener('pageshow',renderProm)
  renderProm()
  get('tool').hidden = false
}
