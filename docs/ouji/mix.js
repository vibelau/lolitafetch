// The visible link list is the data source, including size availability.
(() => {
  const root = document.querySelector('#mix-sizes')
  if (!root) return
  const tool = root.querySelector('.mx-tool')
  const stores = [...root.querySelectorAll('.mx-store')]
  const design = root.querySelector('#mx-design')
  const parts = root.querySelector('#mx-parts')
  const result = root.querySelector('#mx-result')
  function el(tag, text) {
    const node = document.createElement(tag)
    node.textContent = text
    return node
  }
  function buy(source, text, name) {
    const a = el('a', text + ' ↗')
    a.href = source.href
    a.className = 'ref'
    a.setAttribute('aria-label', name + ' · ' + text)
    return a
  }
  function build() {
    const store = stores[design.selectedIndex]
    const [bundle,...lines] = store.querySelectorAll('.mx-line')
    const controls = []
    parts.replaceChildren()
    for (const [i,line] of lines.entries()) {
      const options = [...line.querySelectorAll('a')]
      const box = el('div','')
      box.className = 'mx-choice'
      const part = line.dataset.piece
      const collar = part === 'Detachable Collar'
      const label = el('label', collar ? 'Add detachable collar' : part + ' size')
      const control = el(collar?'input':'select','')
      control.id = 'mx-part-'+i
      label.htmlFor = control.id
      const amount = el('div','')
      const measure = el('span','')
      if (collar) {
        control.type = 'checkbox'
        control.checked = true
        label.prepend(control)
        box.append(label,amount,measure)
      } else {
        for (const a of options) control.add(new Option(a.dataset.size,a.dataset.size))
        control.value = 'M'
        const head = el('div','')
        head.append(label,control)
        box.append(head,amount,measure)
      }
      controls.push({line,part,options,collar,control,amount,measure})
      parts.append(box)
    }
    function show() {
      let sum=0
      const sizes = new Set()
      let withAll=true
      for (const c of controls) {
        const link = c.options[c.collar?0:c.control.selectedIndex]
        const price = Number(c.line.dataset.usd)
        c.amount.replaceChildren()
        if (c.collar && !c.control.checked) {
          c.amount.textContent='Omitted'
          c.measure.textContent=''
          withAll=false
          continue
        }
        if (!c.collar) sizes.add(link.dataset.size)
        sum+=price
        c.amount.append(buy(link,'$'+price+' · '+link.dataset.size,design.value+' '+c.part))
        c.measure.textContent=link.dataset.figures.replace(/ ([0-9])/g,'\u00a0$1')
      }
      const size = [...sizes][0]
      const offer = sizes.size===1 && bundle.querySelector('a[data-size="'+size+'"]')
      const total=el('strong','Separates · $'+sum)
      result.replaceChildren(total)
      if (offer && withAll) {
        const cost=Number(bundle.dataset.usd)
        result.append(el('p','The same pieces cost $'+(sum-cost)+' less as a set.'),
          buy(offer,'Full set in '+size+' · $'+cost,design.value))
      } else if (offer) {
        result.append(el('p','The full set includes a collar. Open the three pieces separately to skip it.'))
      } else {
        result.append(el('p','Mixed sizes. Open each piece separately.'+
          (withAll?'':' The collar is excluded.')))
      }
    }
    for (const x of controls) x.control.addEventListener('change',show)
    show()
  }
  design.addEventListener('change',build)
  build()
  root.querySelector('details').open=false
  tool.hidden=false
})()
