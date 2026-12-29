// The static links remain usable if this optional price comparison cannot run.
function subtotal(prices) {
  if (prices.length !== 3 || !prices.every(n => Number.isSafeInteger(n) && n >= 0)) return null
  return prices.reduce((sum,n) => sum+n, 0)
}
if (typeof module !== 'undefined') module.exports = subtotal
if (typeof document !== 'undefined') {
  const panel = document.getElementById('sonata-picker')
  if (panel) {
    const selects = [...panel.querySelectorAll('select')]
    const result = document.getElementById('sonata-result')
    const refs = new Map([...document.querySelectorAll('#sonata [data-choice]')].map(a=>[a.dataset.choice,a]))
    const update = () => {
      const options = selects.map(s=>s.selectedOptions[0])
      const picked = options.filter(o=>o.value)
      const total = subtotal(options.map(o=>o.value ? Number(o.dataset.price) : 0))
      if (total === null || !picked.every(o=>refs.has(o.value))) {
        result.textContent = 'Check each price in the list of separate pieces.'
        return
      }
      const value = document.createElement('strong')
      value.textContent = '$'+total+' USD'
      const note = document.createElement('p')
      note.textContent = picked.length ? picked.length+(picked.length===1?' piece':' pieces')+' before shipping and discounts' : 'Pick any item to see the subtotal.'
      const rows = picked.map(o=>{
        const a = document.createElement('a')
        a.textContent = o.textContent+' ↗'
        a.href = refs.get(o.value).href
        a.className = 'ref'
        return a
      })
      const fit = document.createElement('p')
      const shirt = selects[2].value
      fit.textContent = shirt.startsWith('set') ? 'No shirt chart on this page. Ask for measurements first.' :
        shirt === 'suitM' ? 'M has no shirt chart row. Ask for measurements first.' :
        shirt === 'suitS' ? 'S · 35 cm shoulder, 94 cm chest.' :
        shirt === 'suitL' ? 'L · 38 cm shoulder, 110 cm chest.' : ''
      result.replaceChildren(value,note,...rows,fit)
    }
    panel.addEventListener('change',update)
    window.addEventListener('pageshow',update)
    update()
    panel.hidden = false
  }
}
