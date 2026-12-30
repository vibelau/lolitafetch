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
      return { li, text: normalize(terms.join(' ')), topic: normalize(topic) }
    })
    return { panel, rows }
  })
  let searching = false
  function update() {
    const query = normalize(input.value)
    const words = query ? query.split(' ') : []
    // Prefer words in a specific entry. Fall back to topic names for broader searches.
    const matchesRow = ({ text }) => words.every(word => text.includes(word))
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
