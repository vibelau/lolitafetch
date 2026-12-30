// Values are minimum dimensions of two finished garments. Never infer a missing waist.
(function(){
  'use strict'
  const labels = ['JSK bust', 'JSK waist', 'Blouse bust']
  const inUnit = (cm,unit)=> unit==='cm' ? +cm.toFixed(2) : +(cm/2.54).toFixed(2)
  function assess(ranges, minimum, unit) {
    const missing=[],stretch=[],below=[]
    minimum.forEach((value,i)=>{
      if(value===null)return
      const range=ranges[i]
      if(!range){missing.push(labels[i]);return}
      const target=inUnit(value,unit)
      if(inUnit(range[1],unit)<target) below.push(labels[i])
      else if(inUnit(range[0],unit)<target) stretch.push(labels[i])
    })
    if(below.length)return {status:'below',note:'Below minimum · '+below.join(', ')}
    if(missing.length)return {status:'unknown',note:'Not listed · '+missing.join(', ')}
    if(stretch.length)return {status:'range',note:'Within range · '+stretch.join(', ')+'. Check stretch.'}
    return {status:'match',note:'Meets entered minimums'}
  }
  if(typeof module!=='undefined')module.exports={assess,inUnit}
  if(typeof document==='undefined')return
  const $=id=>document.getElementById('pair-'+id)
  const table=$('table')
  if(!table)return
  const units=$('units'), size=$('size'), all=$('all')
  const inputs=['bust','waist','blouse'].map($)
  const rows=Array.from(table.tBodies[0].rows,tr=>{
    const cells=[...tr.querySelectorAll('[data-pair-cm]')]
    const ranges=cells.map(td=>{
      if(!td.dataset.pairCm)return null
      const r=td.dataset.pairCm.split('–').map(Number)
      return [r[0],r[r.length-1]]
    })
    return {tr,cells,ranges,reason:tr.querySelector('small[data-result]')}
  })
  const values=[null,null,null]
  function read(i){
    const v=inputs[i].value.trim().replace(',','.')
    const valid=/^\d{1,4}(\.\d{1,2})?$/.test(v)&&Number(v)>0
    values[i]=v===''?null:valid?Number(v)*(units.value==='cm'?1:2.54):NaN
    inputs[i].setAttribute('aria-invalid',String(Number.isNaN(values[i])))
  }
  function draw(){
    const invalid=values.some(Number.isNaN)
    const filtering=!invalid&&values.some(v=>v!==null)
    const counts={below:0,match:0,range:0,unknown:0}
    let n=0
    for(const {tr,ranges,reason} of rows){
      const skip=!!size.value&&size.value!==tr.dataset.size
      const result=filtering?assess(ranges,values,units.value):{status:'match',note:''}
      if(!skip)counts[result.status]++
      tr.hidden=skip||(!all.checked&&['below','unknown'].includes(result.status))
      tr.dataset.result=filtering?result.status:''
      reason.textContent=result.note
      if(!tr.hidden)n++
    }
    $('all-label').hidden=!filtering
    table.hidden=!n
    $('status').textContent=invalid?'Use positive measurements with up to two decimal places. Showing the selected sizes without measurement filters.':
      !filtering?n+' set and size combinations':
      [counts.match+(counts.match===1?' meets':' meet')+' minimums',
        counts.range?counts.range+(counts.range===1?' needs':' need')+' a stretch check':'',
        counts.unknown?counts.unknown+(counts.unknown===1?' lacks':' lack')+' a measurement':'',
        counts.below?counts.below+' below minimum':''].filter(Boolean).join(' · ')
    $('empty').hidden=n>0
  }
  function convert(){
    const unit=units.value
    document.querySelectorAll('#blouse-sets .pair-unit').forEach(el=>{el.textContent=unit})
    values.forEach((v,i)=>{if(Number.isFinite(v))inputs[i].value=String(inUnit(v,unit))})
    for(const {cells,ranges}of rows){
      cells.forEach((td,i)=>{
        const range=ranges[i]
        td.textContent=range?[...new Set(range.map(c=>inUnit(c,unit)))].join('–'):'—'
      })
    }
    draw()
  }
  function fill(example){
    units.value='cm'
    size.value='4XL'
    all.checked=example
    inputs.forEach((input,i)=>{input.value=example?[122,112,124][i]:'';read(i)})
    convert()
  }
  inputs.forEach((input,i)=>{
    read(i)
    input.addEventListener('input',()=>{read(i);draw()})
  })
  size.addEventListener('change',draw)
  units.addEventListener('change',convert)
  all.addEventListener('change',draw)
  $('example').addEventListener('click',()=>fill(true))
  $('reset').addEventListener('click',()=>fill(false))
  convert()
  $('controls').hidden=false
})()
