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
if (typeof module !== 'undefined') module.exports = checkBeret
if (typeof document !== 'undefined') {
  const input = document.getElementById('head-measure')
  const unit = document.getElementById('head-unit')
  const output = document.getElementById('head-result')
  function updateFit() {
    const measurement = checkBeret(input.value, unit.value)
    input.placeholder = unit.value === 'cm' ? 'e.g. 57' : 'e.g. 22.5'
    input.setAttribute('aria-invalid',String(!measurement && !!input.value.trim()))
    if (!measurement) {
      output.textContent = input.value.trim() ?
        'Enter a positive measurement with up to two decimal places.' :
        'Check your measurement against the 56–58 cm beret range. This check runs on your device.'
      return
    }
    const {cm, band} = measurement
    const advice = {
      within: 'Allow for comfort and check the band before ordering.',
      above: 'Ask about a larger band before ordering.',
      below: 'Ask whether the band can be tightened.'
    }
    output.textContent = cm + ' cm is ' + band + ' the listed beret range. ' + advice[band]
  }
  input.addEventListener('input',updateFit)
  unit.addEventListener('change',updateFit)
  updateFit()
  document.getElementById('band-check').hidden = false
}
