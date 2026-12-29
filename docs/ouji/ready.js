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
