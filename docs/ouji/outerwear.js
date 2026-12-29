// Each row in the static chart is a real selection, with its own URL and price.
function pairTotal(parts) {
  if (parts.length !== 2 || !parts.every(n => Number.isInteger(n) && n > 0)) return null
  return parts[0] + parts[1]
}
if (typeof module !== 'undefined') module.exports = pairTotal
if (typeof document !== 'undefined') {
  const tool = document.querySelector('#layer-tool')
  const groups = [...document.querySelectorAll('#coat-charts [data-kind]')]
  const panels = [...tool.querySelectorAll('[data-picker]')].map(panel => {
    const styles = groups.filter(group => group.dataset.kind === panel.dataset.picker)
    const style = panel.querySelector('[data-style-select]')
    const size = panel.querySelector('[data-size-select]')
    const selected = panel.querySelector('.layer-choice')
    const brand = selected.querySelector('p')
    const facts = selected.querySelector('.layer-facts')
    const link = selected.querySelector('a')
    for (const [index, group] of styles.entries()) {
      const [name, item] = group.dataset.style.split(' · ')
      const same = styles.filter(g => g.dataset.style.split(' · ')[0] === name)
      const title = same.length > 1 ? name+' · '+item.split(' ')[0] : name
      const start = group.querySelector('a[href$="='+panel.dataset.start+'"]') !== null
      style.add(new Option(title,String(index),start,start))
    }
    function listSizes(wanted) {
      const choices = [...styles[style.selectedIndex].querySelectorAll('li')]
      const found = choices.some(row => row.dataset.size === wanted)
      size.replaceChildren()
      if (!found) {
        const ask = new Option('Choose','',true,true)
        ask.disabled = true
        size.add(ask)
      }
      for (const row of choices) {
        const value = row.dataset.size
        size.add(new Option(value,value,value===wanted,value===wanted))
      }
    }
    function refresh() {
      const group = styles[style.selectedIndex]
      const row = [...group.querySelectorAll('li')].find(r => r.dataset.size === size.value)
      brand.textContent = group.dataset.brand+' · '+group.dataset.style
      link.hidden = !row
      if (!row) {
        facts.textContent = 'Choose an available size for this style.'
        link.removeAttribute('href')
        link.textContent = ''
        return null
      }
      const source = row.querySelector('a')
      link.href = source.href
      link.textContent = 'View '+source.textContent
      link.setAttribute('aria-label',link.textContent.replace(' ↗','')+' · '+brand.textContent)
      facts.replaceChildren(...[...row.querySelectorAll('span')].map(el => {
        const field = el.cloneNode(true)
        field.textContent += ' cm'
        return field
      }))
      return Number(row.dataset.price)
    }
    listSizes('M')
    style.addEventListener('change',() => listSizes(size.value))
    return {refresh, sync:() => listSizes(size.value)}
  })
  function update() {
    const parts = panels.map(p => p.refresh())
    const total = pairTotal(parts)
    tool.querySelector('output').textContent = total ? parts.map(p=>'$'+p).join(' + ')+' = $'+total : 'Select both sizes'
  }
  tool.addEventListener('change',update)
  window.addEventListener('pageshow',() => { panels.forEach(p=>p.sync()); update() })
  update()
  tool.hidden = false
}
