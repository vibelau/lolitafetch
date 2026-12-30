// Work on civil dates in UTC. A local daylight saving change must not shift a date.
function returnSchedule(received, notice = '') {
  const date = text => {
    if (!/^[1-9]\d{3}-\d\d-\d\d$/.test(text) || text > '9998-12-31') return null
    const day = new Date(text + 'T00:00:00.000Z')
    return Number.isFinite(+day) && day.toISOString().slice(0, 10) === text ? day : null
  }
  const add14 = d => {
    const result = new Date(+d)
    result.setUTCDate(result.getUTCDate() + 14)
    return result.toISOString().slice(0, 10)
  }
  const receipt = date(received)
  if (!receipt) return { state: received ? 'invalid' : 'empty' }
  const notifyBy = add14(receipt)
  if (!notice) return { state: 'noNotice', notifyBy }
  const sent = date(notice)
  if (!sent) return { state: 'invalid', notifyBy }
  if (sent < receipt) return { state: 'before', notifyBy }
  if (notice > notifyBy) return { state: 'later', notifyBy }
  return { state: 'normal', notifyBy, postBy: add14(sent) }
}
if (typeof module !== 'undefined') module.exports = returnSchedule
if (typeof document !== 'undefined') {
  const id = key => document.getElementById('rd-' + key)
  const received = id('received')
  const notice = id('notice')
  const fmt = new Intl.DateTimeFormat('en-US', {
    timeZone: 'UTC', month: 'short', day: 'numeric', year: 'numeric', weekday: 'short'
  })
  const show = value => value ? fmt.format(new Date(value + 'T00:00Z')) : '—'
  const guidance = {
    empty: 'Use the date the last item from this order arrived.',
    invalid: 'Enter a complete calendar date in each field you use.',
    noNotice: 'Already emailed us? Enter the date you sent your cancellation notice to see the posting date.',
    before: 'You can give notice before delivery. Contact support for instructions if you cancelled before your last item arrived.',
    later: 'This falls outside the usual notice window. Ask support to check your options. These dates do not determine your rights.',
    normal: 'Ask for the return address before posting and keep proof of postage. Check your carrier’s opening days.'
  }
  function update(sample = false) {
    const plan = returnSchedule(received.validity.valid ? received.value : '?', notice.validity.valid ? notice.value : '?')
    id('contact').textContent = show(plan.notifyBy)
    id('post').textContent = show(plan.postBy)
    id('help').textContent = (sample ? 'Example only. ' : '') + guidance[plan.state]
  }
  for (const input of [received, notice]) {
    input.addEventListener('input', () => update())
    input.addEventListener('change', () => update())
  }
  id('example').addEventListener('click', () => {
    received.value = '2027-03-03'
    notice.value = '2027-03-10'
    update(true)
  })
  id('reset').addEventListener('click', () => {
    received.value = ''
    notice.value = ''
    update()
    received.focus()
  })
  update()
  id('tool').hidden = false
}
