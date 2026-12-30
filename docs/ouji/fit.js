// Keep only the current input in the page. Compare before rounding the display.
function checkBeret(text, unit) {
  const value = text.trim().replace(',', '.')
  if (!/^\d{1,3}(?:\.\d{1,2})?$/.test(value) || !['cm','in'].includes(unit)) return null
  const hundredths = Math.round(Number(value) * 100)
  if (!hundredths) return null
  const raw = hundredths * (unit === 'in' ? 254 : 100)
  const cm = raw / 10000
  const band = raw < 560000 ? 'below' : raw > 580000 ? 'above' : 'within'
  return {cm, band}
}

// Omit a blank measurement. A malformed entry must never produce a match.
function compareBerets(entries) {
  const readings = entries.filter(([text]) => text.trim()).map(([text,unit]) => checkBeret(text,unit))
  if (readings.some(v => !v)) return {error:true}
  const cm = readings.map(v => v.cm)
  if (!cm.length) return {cm}
  const fits = min => cm.every(v => v >= min && v <= 58)
  return {cm, lace:fits(54), sweet:fits(56)}
}

checkBeret.compare = compareBerets
if (typeof module !== 'undefined') module.exports = checkBeret
if (typeof document !== 'undefined' && document.getElementById('bow-berets')) {
  const root = document.getElementById('bow-berets')
  const get = id => document.getElementById(id)
  const inputs = ['head','wig'].map(key => [get(key+'-measure'),get(key+'-unit')])
  const styles = [...root.querySelectorAll('.bow-style')]
  const output = get('head-result')
  function updateFit() {
    const rows = inputs.map(([input,unit],i) => {
      input.placeholder = unit.value === 'in' ? (i?'e.g. 22.5':'e.g. 21.5') : (i?'e.g. 57':'e.g. 55')
      const invalid = input.value.trim() && !checkBeret(input.value,unit.value)
      input.setAttribute('aria-invalid',String(!!invalid))
      return [input.value,unit.value]
    })
    const result = compareBerets(rows)
    const active = !result.error && result.cm.length
    for (const card of styles) {
      const badge = card.querySelector('.band-match')
      const inRange = active && result.cm.every(v => v >= Number(card.dataset.min) && v <= Number(card.dataset.max))
      badge.textContent = !active ? '' : inRange ? 'In range' : 'Outside range'
      badge.classList.toggle('fits',!!inRange)
    }
    if (result.error) {
      output.textContent = 'Enter positive measurements with up to two decimal places. Choose cm or inches beside each number.'
    } else if (!active) {
      output.textContent = 'Check one or both measurements. Your numbers stay on this device.'
    } else {
      const values = result.cm.map(n => n+' cm').join(' and ')
      const text = result.sweet ? 'All three berets cover your measurements.' :
        result.lace ? 'Only the Xiaogui Lace Beret covers your measurements.' :
        'At least one measurement falls outside all three ranges. Ask about the band before ordering.'
      output.textContent = values + '. ' + text.replace('your measurements',active===1?'this measurement':'both measurements')
    }
  }
  const colour = get('hat-colour')
  function updateColour() {
    let n=0
    const options = [...root.querySelectorAll('.bow-option')]
    for (const a of options) {
      a.hidden = colour.value !== 'all' && a.dataset.hat !== colour.value
      if (!a.hidden) n++
    }
    for (const group of root.querySelectorAll('.bow-options')) {
      group.classList.toggle('single', group.querySelectorAll('.bow-option:not([hidden])').length === 1)
    }
    get('bow-count').textContent = n+' of '+options.length+' options'
  }
  for (const [field,unit] of inputs) {
    field.addEventListener('input',updateFit)
    unit.addEventListener('change',updateFit)
  }
  colour.addEventListener('change',updateColour)
  updateColour()
  updateFit()
  root.querySelector('.bow-toolbar').hidden = false
  get('band-check').hidden = false
}
