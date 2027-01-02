(() => {
  const controls = document.querySelector('#guide-search')
  const input = controls.querySelector('input')
  const clear = controls.querySelector('button')
  const status = controls.querySelector('[role=status]')
  // Offer a policy when a full question doesn't match a title or description.
  // Keep these separate from brand and measurement matches.
  const refundHelp = /\b(return|returning|refunds?|refunded|exchanges?|returns (policy|window|deadline|allowed|address|period))\b|^returns\b|^(?:how to order .*?)?(?:7|seven) days?$/
  const help = new Map([
    ['/policies/refund-policy', refundHelp],
    ['/policies/shipping-policy', /\b(customs|duties|duty|import (tax|fees?|charges?)|tariffs?)\b/],
    ['/pages/contact', /\b(contact|e ?mail|support|reply|response time|customer service|live chat)\b/],
    ['/pages/business-verification', /\b(legit|legitimate|trustworthy|registered company|company number|trustpilot|safe to buy|buyer protection)\b/],
    ['/pages/faq', /\b(change|changing|update|edit|cancel|cancelling)\b.*\b(order|address|size)\b/]
  ])
  const normalize = text => text.normalize('NFKC').toLowerCase()
    .replace(/(\d)(cm|inches|inch|in)\b/g, '$1 $2')
    .replace(/[^\p{L}\p{N}]+/gu, ' ').trim()
  const topics = Array.from(document.querySelectorAll('#guide-topics details'), panel => {
    const topic = panel.querySelector('summary').textContent
    const rows = Array.from(panel.querySelectorAll('li'), li => {
      const terms = Array.from(li.querySelectorAll('span,small'), el => el.textContent)
      const text = normalize(terms.join(' '))
      const labels = JSON.parse(li.dataset.labels || '[]').map(({label, chinese, piece, aliases}) => {
        const display = [label, ...aliases, chinese, piece].join(' · ')
        return { display, text: normalize(display) }
      })
      let hint
      if (labels.length) {
        hint = document.createElement('small')
        hint.hidden = true
        li.querySelector('a').append(hint)
      }
      const rule = panel.id === 'store-help' && help.get(new URL(li.querySelector('a').href).pathname)
      return { li, text, topic: normalize(topic), labels, hint, rule }
    })
    return { panel, rows }
  })
  let searching = false
  function update() {
    const query = normalize(input.value)
    const words = query ? query.split(' ') : []
    // Prefer words in a specific entry. Fall back to topic names for broader searches.
    // Keep all name and design matches within one label, even across languages.
    for (const { rows } of topics) {
      for (const row of rows) {
        if (!row.hint) continue
        const names = row.labels.filter(item =>
          words.every(w => item.text.includes(w) || row.text.includes(w)) &&
          words.some(w => item.text.includes(w) && !row.text.includes(w)))
        row.match = Boolean(names.length)
        row.hint.hidden = !row.match
        row.hint.textContent = names.length > 3 ? names.length + ' matching labels'
          : names.map(item => item.display).join(' / ')
      }
    }
    const matchesRow = ({ text, match }) => match || words.every(word => text.includes(word))
    const direct = topics.some(group => group.rows.some(matchesRow))
    const suggested = !direct && topics.some(group => group.rows.some(row => row.rule && row.rule.test(query)))
    let count = 0
    for (const group of topics) {
      const { panel, rows } = group
      if (!searching && query) group.wasOpen = panel.open
      let matches = 0
      for (const row of rows) {
        const { li, text, topic } = row
        if (direct) li.hidden = !matchesRow(row)
        else if (suggested) li.hidden = !(row.rule && row.rule.test(query))
        else li.hidden = !words.every(word => text.includes(word) || topic.includes(word))
        if (!li.hidden) matches++
      }
      panel.hidden = matches === 0
      if (query) panel.open = matches > 0
      else if (searching) panel.open = group.wasOpen
      count += matches
    }
    searching = Boolean(query)
    clear.hidden = !input.value
    status.textContent = !count ? 'No matches. Try a brand or a shorter phrase.'
      : suggested ? count + (count === 1 ? ' related guide' : ' related guides')
      : count + (count === 1 ? ' guide' : ' guides') + (searching ? ' found' : ' available')
    if (suggested && refundHelp.test(query) && /\b(7|seven) days?\b/.test(query)) {
      status.textContent = 'Seeing 7 days in How to Order? Check the current Refund & Return Policy for the deadline.'
    }
  }
  function reset() {
    input.value = ''
    update()
    input.focus()
  }
  input.addEventListener('input', update)
  input.addEventListener('keydown', event => {
    if (event.key === 'Escape' && !event.isComposing) reset()
  })
  clear.addEventListener('click', reset)
  function openHelp() {
    if (location.hash !== '#store-help') return
    const panel = document.getElementById('store-help')
    if (!panel) return
    if (input.value) {
      input.value = ''
      update()
    }
    panel.open = true
    panel.scrollIntoView({ block: 'start' })
  }
  window.addEventListener('hashchange', openHelp)
  update()
  controls.hidden = false
  openHelp()
})()
