// Compare the budget with the selected dress price, even when the initial price buys an accessory.
function normalizeJskName(input) {
  return input.normalize('NFKD').toLowerCase().replace(/\p{M}/gu,'').replace(/[’']/gu,'').replace(/[^a-z0-9]+/g,' ').trim()
}
function matchesJsk(row,{name='',start='',budget='',gap=false}) {
  const words=normalizeJskName(name)
  if(name.trim()&&!words)return false
  return (!start || row.card===Number(start)) && (!budget || row.price<Number(budget)) && (!gap || row.extra)
    && words.split(' ').every(s=>row.key.includes(s))
}
if(typeof module!=='undefined')module.exports={normalizeJskName,matchesJsk}
if(typeof document!=='undefined') {
  const el=k=>document.getElementById(k)
  const rows=Array.from(el('results').children,item=>({
    item,key:normalizeJskName([...item.querySelectorAll('.identity small,h2')].map(x=>x.textContent).join(' ')),
    card:Number(item.dataset.start),price:Number(item.dataset.price),extra:item.dataset.extra==='1'
  }))
  function apply(){
    const query={name:el('name').value,start:el('start').value,budget:el('budget').value,gap:el('gap').checked}
    const selected=rows.filter(r=>{
      r.item.hidden=!matchesJsk(r,query)
      return !r.item.hidden
    })
    const n=selected.length
    el('empty').hidden=n!==0
    el('count').textContent=n? n+' of '+rows.length+' listings · JSK from $'+selected[0].price:'No listings match'
  }
  for(const key of ['name','start','budget','gap'])el(key).addEventListener(key==='name'?'input':'change',apply)
  el('reset').addEventListener('click',()=>{
    for(const key of ['name','start','budget'])el(key).value=''
    el('gap').checked=false
    apply()
    el('name').focus()
  })
  el('again').hidden=el('tools').hidden=false
  apply()
}
