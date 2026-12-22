import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import estimate from './docs/calculator.js'

test('regular price and optional promotion', () => {
  assert.equal(estimate('store',100),140)
  assert.equal(estimate('store',100,10),126)
  assert.equal(estimate('store',123.45,15),146.91)
  assert.equal(estimate('store',100,100),0)
})
test('custom sourcing ignores store discounts, rounds half up', () => {
  assert.equal(estimate('request',100,10),110)
  assert.equal(estimate('request',10.05),11.06)
})
test('invalid amounts and discounts', () => {
  for (const x of [0,-1,NaN,0.001,100000000,Infinity]) assert.equal(estimate('store',x),null)
  for (const x of [-1,101,NaN,1.002]) assert.equal(estimate('store',100,x),null)
})
test('published data matches the guide and calculator', () => {
  const read = name => readFileSync('docs/' + name,'utf8')
  const data = JSON.parse(read('lolitafetch.json'))
  const html = read('index.html')
  const graph = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  assert.equal(estimate('store',100),100 * data.pricing.store.multiplier)
  assert.equal(estimate('request',100),100 + 100 * data.pricing.buy_it_for_me.cost_buffer_fraction)
  assert.ok(read('sitemap.xml').includes('<loc>' + data.guide + '</loc>'))
  assert.equal(graph[0].url,data.website)
  assert.equal(graph[3].mainEntity.length,data.faq.length)
  for (const [i,{question,answer}] of data.faq.entries()) {
    assert.equal(graph[3].mainEntity[i].acceptedAnswer.text,answer)
    assert.ok(html.includes('<summary>' + question + '</summary>'))
    assert.ok(read('llms.txt').includes(answer))
  }
})
