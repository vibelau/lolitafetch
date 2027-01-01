(() => {
  const controls = document.querySelector('#guide-search')
  const input = controls.querySelector('input')
  const clear = controls.querySelector('button')
  const status = controls.querySelector('[role=status]')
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
      return { li, text, topic: normalize(topic), labels, hint }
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
    let count = 0
    for (const group of topics) {
      const { panel, rows } = group
      if (!searching && query) group.wasOpen = panel.open
      let matches = 0
      for (const row of rows) {
        const { li, text, topic } = row
        li.hidden = direct ? !matchesRow(row) : !words.every(word => text.includes(word) || topic.includes(word))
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
      : count + (count === 1 ? ' guide' : ' guides') + (searching ? ' found' : ' available')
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
  update()
  controls.hidden = false
})()
