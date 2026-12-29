// Compare the pieces still needed against the price of one set. Prices here are whole USD.
function compareSet(full, prices) {
  if (![full,...prices].every(p=>Number.isSafeInteger(p) && p>0)) throw RangeError('Expected positive whole dollars')
  const total = prices.reduce((a,b)=>a+b,0)
  const diff = total-full
  let message
  if (!prices.length) message = 'No pieces selected.'
  else if (!diff) message = 'Both options cost the same.'
  else if (diff>0) message = 'The set costs $'+diff+' less.'
  else message = 'Your selection costs $'+(-diff)+' less.'
  return {total,message}
}
if (typeof module!=='undefined') module.exports=compareSet
if (typeof document!=='undefined' && document.querySelector('#set-tools')) {
  const root=document.getElementById('set-cost')
  const picker=root.querySelector('#set-picker')
  const panels=[...root.querySelectorAll('.set-panel')]
  function refresh() {
    for (const [i,part] of panels.entries()) {
      part.hidden=i!==picker.selectedIndex
      if (part.hidden) continue
      const prices=[...part.querySelectorAll('input:checked')].map(input=>Number(input.value))
      const result=compareSet(Number(part.dataset.full),prices)
      part.querySelector('.set-selection b').textContent='$'+result.total
      part.querySelector('.set-result').textContent=result.message
    }
  }
  for (const part of panels) {
    part.querySelector('.set-selection').firstChild.nodeValue='Selected pieces '
    for (const input of part.querySelectorAll('input')) input.hidden=false
  }
  root.addEventListener('change',refresh)
  window.addEventListener('pageshow',refresh)
  refresh()
  root.querySelector('#set-tools').hidden=false
}
