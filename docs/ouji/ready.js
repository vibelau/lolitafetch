// Read the same size rows that remain available without JavaScript.
function matchesReady(row, filters) {
  if (row.bust) return (!filters.bust || Number(row.bust) >= Number(filters.bust))
    && (!filters.sleeve || Number(row.sleeve) >= Number(filters.sleeve))
  const [from, to = from] = row.waist.split('-').map(Number)
  return (!filters.waist || (from <= +filters.waist && +filters.waist <= to))
    && (!filters.hips || Number(row.hips) >= Number(filters.hips))
}
if (typeof module !== 'undefined') module.exports = matchesReady
if (typeof document !== 'undefined') {
  const el = name => document.getElementById('rs-' + name)
  const names = ['bust','sleeve','waist','hips','piece','limit']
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
    el('result').textContent = pairs ? pairs + (pairs === 1 ? ' pairing' : ' pairings') + ' of ' + el('controls').dataset.total : 'No pairings match. Try clearing a filter.'
  }
  function setReady(preset) {
    for (const key of names) el(key).value = preset[key] || ''
    renderReady()
  }
  for (const key of names) el(key).addEventListener('change', renderReady)
  el('clear').addEventListener('click',()=>setReady({}))
  el('example').addEventListener('click',()=>setReady({waist:'72',limit:'50'}))
  el('long').addEventListener('click',()=>setReady({sleeve:'57',piece:'trousers'}))
  window.addEventListener('pageshow',renderReady)
  renderReady()
  el('controls').hidden=false
}

// UTC midnight represents a calendar day. The shopper's time zone only sets today's default.
function planProm(order, event, margin, stock, calendar = null) {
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
  const excluded = new Set(calendar ? calendar[2].map(stamp) : [])
  const processing = t => weekday(t) && !excluded.has(t)
  function shift(t, n, working, direction = 1) {
    while (n > 0) {
      t += direction * day
      if (working(t)) n--
    }
    return t
  }
  const dispatch = shift(start,3,processing)
  const first = shift(dispatch,8,weekday), last = shift(dispatch,15,weekday)
  // Work backwards from the last possible weekday for the fitting. Allow all 15
  // weekdays of transit, then find a dispatch day and three days to process.
  const latestArrival = shift(fit+day,1,weekday,-1)
  const cutoff = shift(latestArrival,15,weekday,-1)
  const dispatchBy = shift(cutoff+day,1,processing,-1)
  const target = shift(dispatchBy,3,processing,-1)
  if (calendar && (Math.min(start,target)<stamp(calendar[0]) ||
      Math.max(dispatch,cutoff)>stamp(calendar[1]))) return {state:'calendar'}
  const skipped = [...excluded].filter(t=>weekday(t) && t>start && t<=dispatch)
  const targetSkipped = [...excluded].filter(t=>weekday(t) && t>target && t<=cutoff)
  const weeks = Math.floor((fit-start)/(7*day))
  let available = weeks * 5
  for (let t = start + (weeks*7+1)*day; t <= fit; t += day) if (weekday(t)) available++
  const spare = available - (18+skipped.length)
  const state = fit < first ? 'short' : fit < last ? 'tight' : spare === 0 ? 'edge' : 'room'
  return {state,fit,dispatch,first,last,available,target,skipped,targetSkipped,spare}
}
if (typeof module !== 'undefined') module.exports.planProm = planProm
if (typeof document !== 'undefined') {
  const get = name => document.getElementById('prom-' + name)
  const dateFormat = new Intl.DateTimeFormat('en-US',{timeZone:'UTC',month:'short',day:'numeric',year:'numeric'})
  const date = value => dateFormat.format(value)
  const advice = {
    dates:['When is your event?', 'Enter both dates, then check the labels on each item.'],
    order:['Check the order date', 'Choose an order date before the event.'],
    margin:['Check the fitting time', 'Enter a whole number from 0 to 365 days.'],
    fitting:['Your fitting is too early', 'Your first fitting falls on or before the order date. Try an earlier order date.'],
    calendar:['Check the holiday calendar', 'The processing dates extend beyond 2026–2029. Turn off the holiday option for a weekday estimate.'],
    mixed:['Check the preorder first', 'Ask when the last piece can ship and whether a separate parcel is possible.'],
    unknown:['Check every piece', 'Confirm the exact sizes are available and marked Ready Stock before estimating arrival.'],
    short:['Too little time for a fitting', 'Consider a local option or pieces you own.'],
    tight:['Your fitting is at risk', 'Only part of the arrival window fits. Order earlier if you can and have a backup.'],
    edge:['No spare weekdays', 'The later estimate leaves no extra weekday for delays. Have a backup.'],
    room:['The estimate fits your schedule', 'Check both pieces with the shop. Delays can still affect your fitting.']
  }
  function renderProm() {
    const calendar = get('bank').checked ? JSON.parse(get('bank').dataset.calendar) : null
    const r = planProm(...['order','event','margin','stock'].map(key => get(key).value),calendar)
    const [title,tip] = advice[r.state]
    const estimated = r.available !== undefined
    const days = n => n + (n === 1 ? ' weekday' : ' weekdays')
    let count = estimated ? days(r.available) + ' until your fitting. ' : ''
    if (r.state === 'short') count += 'Even the earliest estimate misses it by ' + days(-r.spare-7) + '. '
    if (r.state === 'room') count += 'That leaves ' + days(r.spare) + ' beyond the later estimate. '
    get('verdict').textContent = title
    get('tip').textContent = count + tip
    get('dates-list').hidden = !estimated
    get('fitting').textContent = estimated ? date(r.fit) : ''
    get('target').textContent = estimated ? date(r.target) : ''
    get('dispatch').textContent = estimated ? date(r.dispatch) : ''
    get('window').textContent = estimated ? date(r.first) + ' – ' + date(r.last) : ''
    get('context').hidden = !estimated
    get('context').textContent = estimated ? 'The order target allows 15 weekdays in transit. Order earlier for a buffer. Dispatch and arrival use your entered order date.' : ''
    const notes=[]
    if (estimated && calendar) {
      if (r.skipped.length) notes.push('Processing skips '+r.skipped.map(date).join(' and ')+'.')
      if (r.targetSkipped.length && r.targetSkipped.join() !== r.skipped.join()) {
        notes.push('Order target accounts for '+r.targetSkipped.map(date).join(' and ')+'.')
      }
      if (!notes.length) notes.push('No UK bank holidays affect either processing window.')
    }
    get('skip').hidden = !notes.length
    get('skip').textContent = notes.join(' ')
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
