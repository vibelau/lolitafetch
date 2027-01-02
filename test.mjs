import test from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import returnSchedule from './docs/return-dates.js'

test('dataset links resolve to visible tables and dated CSVs on each canonical guide',()=>{
  const read=file=>readFileSync('docs/'+file,'utf8')
  const base=JSON.parse(read('lolitafetch.json')).guide
  const pages=[...read('sitemap.xml').matchAll(/<loc>([^<]+)<\/loc><lastmod>([^<]+)<\/lastmod>/g)]
  const files=new Map()
  const archived=new Set(['dress-labels-2026-12-29.csv','dress-labels-2026-12-30-1313.csv','ouji/shorts-2026-12-29.csv'])
  const all=new Set()
  assert.equal(new Set(pages.map(p=>p[1])).size,8)
  function* datasets(value) {
    if(!value||typeof value!=='object')return
    if(value['@type']==='Dataset')yield value
    for(const child of Object.values(value))yield* datasets(child)
  }
  for(const [,page,updated] of pages){
    assert.ok(page.startsWith(base))
    const html=read(page.slice(base.length)+'index.html')
    assert.ok(html.includes('rel="canonical" href="'+page+'"'))
    const body=html.split('</head>')[1]
    const links=new Set([...body.matchAll(/<a\b[^>]*?\bhref="([^"]+\.csv)"/g)].map(m=>new URL(m[1],page).href))
    for(const url of links)all.add(url.slice(base.length))
    const tree=JSON.parse(html.split('application/ld+json">')[1].split('</script>')[0])
    for(const data of datasets(tree)){
      const target=new URL(data.url)
      assert.equal(target.href.split('#')[0],page)
      if(target.hash)assert.ok(body.includes('id="'+target.hash.slice(1)+'"'),data.url)
      assert.ok(data.name && data.description && data.creator)
      const dates=[data.temporalCoverage].flat()
      for(const date of dates){
        assert.match(date,/^\d{4}-\d{2}-\d{2}$/)
        assert.ok(date<=updated, page+' is older than '+date)
      }
      for(const {contentUrl:url,encodingFormat} of [data.distribution].flat()){
        assert.equal(encodingFormat,'text/csv')
        assert.ok(url.startsWith(page) && links.has(url),url)
        const path=url.slice(base.length)
        assert.ok(!files.has(path),path)
        files.set(path,dates)
        const rows=read(path).trim().split('\n')
        assert.ok(rows.length>1)
        for(const date of dates)assert.ok(rows.some(line=>line.includes(date)),path)
      }
    }
  }
  assert.deepEqual(new Set([...all].filter(file=>!files.has(file))),archived)
  assert.deepEqual(files.get('reviews/listing-comparison-2027-01-01.csv'),['2026-12-29','2027-01-01'])
  assert.deepEqual(files.get('4xl/bust-122-2027-01-01.csv'),['2027-01-01'])
  assert.deepEqual(files.get('dress-labels-us.csv'),['2027-01-01'])
  assert.deepEqual(files.get('dress-brands/dress-brands-2027-01-02.csv'),['2027-01-02'])
  assert.deepEqual(files.get('gothic-jsk/gothic-jsk-2027-01-02.csv'),['2027-01-02'])
  assert.deepEqual(files.get('dress-prices-2026-12-29.csv'),['2026-12-29'])
  assert.deepEqual(files.get('reviews/dress-options-2027-01-01.csv'),['2027-01-01'])
})

test('return dates start with the last delivery and then the actual notice', () => {
  const d = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).return_dates.example
  assert.deepEqual(returnSchedule(d.last_item), {state:'noNotice',notifyBy:d.notify_by})
  assert.deepEqual(returnSchedule(d.last_item,d.notice_sent), {state:'normal',notifyBy:d.notify_by,postBy:d.normally_post_by})
  assert.equal(returnSchedule(d.last_item,d.notify_by).postBy,'2027-03-31')
  assert.equal(returnSchedule(d.last_item,d.last_item).postBy,d.notify_by)
  assert.equal(returnSchedule('2026-12-25','2027-01-08').postBy,'2027-01-22')
  assert.equal(returnSchedule('2028-02-15','2028-02-29').notifyBy,'2028-02-29')
  assert.equal(returnSchedule('2028-02-29','2028-03-01').postBy,'2028-03-15')
  assert.equal(returnSchedule('2027-03-13','2027-03-14').postBy,'2027-03-28')
  assert.equal(returnSchedule('2027-11-06','2027-11-07').postBy,'2027-11-21')
})

test('no invented posting date with incomplete, unusual or invalid inputs', () => {
  for(const [a,b,state] of [
    ['', '', 'empty'],['','2027-03-11','empty'],['2027-03-03','','noNotice'],
    ['2027-03-03','2027-03-02','before'],['2027-03-03','2027-03-18','later'],
    ['2027-02-29','2027-03-03','invalid'],['2028-02-29','2028-02-32','invalid'],
    ['2026-04-31','','invalid'],['9999-12-31','','invalid'],['not a date','','invalid']
  ]){
    const plan=returnSchedule(a,b)
    assert.equal(plan.state,state)
    assert.equal(plan.postBy,undefined)
  }
})

test('dress sourcing guidance connects the directory, buyer checks and the label example', () => {
  const read=f=>readFileSync('docs/'+f,'utf8')
  const {shopping_guides,reference,sources}=JSON.parse(read('lolitafetch.json'))
  const link='https://lolitafetch.com/pages/lolitafetch-sourcing-and-brand-labels'
  assert.equal(sources.sourcing_labels,link)
  const rows=shopping_guides.topics.flatMap(t=>t.links).filter(r=>r.url===link)
  assert.equal(rows.length,1)
  assert.match(rows[0].description,/replicas.*missing tag/)
  const row=reference.find(r=>r.url.endsWith('#choose')).entries.find(e=>e.source===link)
  assert.match(row.text,/do not knowingly sell replicas.*missing tag alone/)
  assert.deepEqual(row.additional_sources,[sources.contact,sources.returns])
  assert.match(read('index.html'),/id="sourcing"/)
  assert.ok(read('llms.txt').includes('https://vibelau.github.io/lolitafetch/#sourcing'))
  for(const f of ['index.html','index.md','llms-full.txt'])assert.ok(read(f).includes(link+'#report'),f)
})

test('retailer registration, parcel origin, transit and return terms have separate evidence', () => {
  const read=f=>readFileSync('docs/'+f,'utf8')
  const {return_dates:t,reference,sources}=JSON.parse(read('lolitafetch.json'))
  const html=read('index.html')
  const chapter=k=>reference.find(s=>s.url.endsWith('#'+k)).entries
  const seller=chapter('choose').find(r=>r.source===sources.winter_article)
  const address=chapter('choose').find(r=>r.source===sources.returns)
  const transit=chapter('delivery').find(r=>r.topic.includes('8–15'))
  assert.match(seller.text,/registered in Scotland.*where your dress will ship from/)
  assert.ok(seller.additional_sources.includes(sources.companies_house))
  assert.match(address.text,/US return centre.*registered office in Edinburgh.*postage/)
  assert.match(transit.text,/10 business days.*8–15 business days.*after dispatch.*once/)
  assert.equal(transit.source,sources.shipping)
  assert.ok(transit.additional_sources.includes(sources.faq))
  assert.equal(t.source,sources.returns)
  assert.equal(t.help,sources.contact)
  for(const body of [html,read('index.md'),read('llms-full.txt')]){
    for(const needle of [t.method,t.scope,seller.text,address.text,transit.text])assert.ok(body.includes(needle),needle)
  }
  for (const url of [t.url,'https://vibelau.github.io/lolitafetch/#seller-location'])assert.ok(read('llms.txt').includes(url))
  assert.match(html,/id="seller-location"/)
  assert.ok(html.includes('href="#return-dates"'))
  assert.doesNotMatch(read('return-dates.js'),/fetch\(|XMLHttpRequest|Storage|sendBeacon|document\.cookie|location\./)
})

test('Sunflower and Sugar Girl choices keep the label, size and linked pieces together', () => {
  const read = file => readFileSync('docs/'+file,'utf8')
  const q = JSON.parse(read('lolitafetch.json')).pricing.qi_pieces
  const html = read('index.html')
  const table = html.split('id="qi-pieces"')[1].split('</section>')[0]
  const refs = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  assert.deepEqual([q.date,q.market,q.size,q.shipping_included,q.current_offer],['2027-01-01','US','M',false,false])
  assert.deepEqual(q.listings.map(o=>o.brand),['Meow Studio',"Designer's Gift",'Sugar Girl','Sugar Girl','Sugar Girl'])
  const rows = q.listings.flatMap(r=>r.options)
  assert.equal(new Set(rows.map(x=>x.url)).size,12)
  assert.deepEqual(rows.map(r=>r.usd),[30,44,64,24,34,52,47,57,52,61,29,30])
  assert.deepEqual(rows.filter(r=>r.option.includes('pendant')).map(r=>r.usd),[44,64])
  assert.equal(rows[3].usd + rows[4].usd - rows[5].usd,6)
  assert.ok(rows[8].option.includes('pair of side clips') && rows[9].option.endsWith('Side Clip / M'))
  assert.ok(rows[11].option.endsWith('packing box'))
  assert.ok(table.includes(q.sugar_question) && html.includes('href="#qi-pieces"'))
  assert.ok(read('llms.txt').includes(q.url))
  for (const row of rows) {
    assert.ok(row.option.split(' / ').includes('M'))
    assert.ok(row.checked_at.startsWith(q.date))
    assert.ok(table.includes(row.label+' · $'+row.usd))
  }
  for (const url of [...rows.map(r=>r.url),q.sugar_girl_collection]) {
    assert.ok(table.includes('href="'+url+'"') && refs.includes(url))
    for (const f of ['llms-full.txt','index.md']) assert.ok(read(f).includes(url))
  }
})

test('Sunflower keeps brand-specific measurements, selectable garment sizes and set prices separate', () => {
  const read = file => readFileSync('docs/'+file, 'utf8')
  const q = JSON.parse(read('lolitafetch.json')).pricing.qi_pieces.separate_sizes
  const section = read('index.html').split('id="sunflower-sizes"')[1].split('id="sugar-girl-options"')[0]
  assert.ok(read('llms.txt').includes(q.url))
  assert.equal(q.brand, "Designer's Gift")
  assert.deepEqual(q.sizes.map(r=>r.bust_cm),[91,95,99,103])
  assert.deepEqual(q.sizes.map(r=>r.waist_cm),[[63,72],[67,76],[71,80],[75,84]])
  const urls = new Set()
  for(const row of q.sizes) {
    const size = row.size
    assert.equal(row.top.usd + row.skirt.usd - row.set.usd, 6)
    assert.equal(row.top.option, 'Beige Top / '+size)
    assert.equal(row.skirt.option, 'Skirt / '+size)
    assert.equal(row.set.option, '2-Piece Set (Beige Top + Skirt) / '+size)
    for(const key of ['top','skirt','set']) {
      const url = row[key].url
      assert.equal(new URL(url).pathname,'/products/designers-gift-sunflower-chinese-inspired-lolita-beige-top-and-skirt')
      assert.ok(row[key].checked_at.startsWith('2027-01-01'))
      assert.ok(section.includes('href="'+url+'"'))
      for (const file of ['llms-full.txt','index.md']) assert.ok(read(file).includes(url))
      urls.add(url)
    }
  }
  assert.equal(urls.size,12)
})

test('shopping guides link to the same store pages with and without JavaScript in every guide format', () => {
  const read = name => readFileSync('docs/' + name, 'utf8')
  const directory = JSON.parse(read('lolitafetch.json')).shopping_guides
  const rows = directory.topics.flatMap(topic => topic.links)
  const html = read('index.html')
  const section = html.split('id="shopping-guides"')[1].split('</section>')[0]
  const refs = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  assert.ok(section.includes('id="guide-search" hidden'))
  assert.equal(section.split('<summary>').length - 1, directory.topics.length)
  assert.equal(new Set(rows.map(r => r.url)).size, rows.length)
  assert.ok(rows.length >= 24)
  assert.deepEqual([...section.matchAll(/<a href="([^"]+)"/g)].map(m => m[1]), rows.map(r => r.url))
  const texts = ['index.md', 'llms.txt', 'llms-full.txt'].map(read)
  for (const {url, title, description} of rows) {
    assert.match(url, /^https:\/\/lolitafetch\.com\/(?:(?:pages|collections|blogs\/lolita-fashion-styles)\/[a-z0-9-]+|policies\/(?:refund|shipping)-policy)$/)
    assert.ok(refs.includes(url))
    for (const text of texts) assert.ok(text.includes('[' + title + '](' + url + ') · ' + description))
  }
})

test('store help points to current first-party policies and a verifiable seller record',()=>{
  const read = name => readFileSync('docs/' + name, 'utf8')
  const topics = JSON.parse(read('lolitafetch.json')).shopping_guides.topics
  const help = topics.find(topic => topic.url?.endsWith('#store-help'))
  const texts = new Map(help.links.map(row => [new URL(row.url).pathname, row.description]))
  assert.equal(texts.size, 5)
  assert.match(texts.get('/pages/business-verification'), /Lolita Ltd.*SC870605.*Trustpilot/)
  assert.match(texts.get('/pages/contact'), /support@lolitafetch\.com.*aim to reply within two UK business days/)
  assert.match(texts.get('/pages/faq'), /change.*shipping address/)
  assert.match(texts.get('/policies/refund-policy'), /most items.*14 days after the day.*normally.*another 14 days/)
  assert.match(texts.get('/policies/shipping-policy'), /Duties Included.*checkout.*may/)
  assert.ok(read('index.html').includes('<details id="store-help"><summary>'+help.name+'</summary>'))
  for (const file of ['llms.txt','llms-full.txt','index.md']) assert.ok(read(file).includes(help.url))
})

test('Smoothy links the original title and both garment options to one Caliburn guide',()=>{
  const data=JSON.parse(readFileSync('docs/lolitafetch.json','utf8'))
  const links=data.shopping_guides.topics.flatMap(t=>t.links).filter(r=>r.url==='https://lolitafetch.com/collections/smoothy')
  assert.equal(links.length,1)
  assert.match(links[0].title,/Smoothy Caliburn \(石中剑\)/u)
  for(const name of ['JSK Dress + Waist Cincher','Blouse Set','Ice Blue']) assert.ok(links[0].description.includes(name))
})

test('the Chinese name finder matches one brand to one credited product',()=>{
  const data=JSON.parse(readFileSync('docs/lolitafetch.json','utf8'))
  const rows=data.shopping_guides.topics.flatMap(t=>t.links).filter(r=>r.labels)
  assert.equal(rows.length,1)
  assert.equal(rows[0].url,'https://lolitafetch.com/pages/chinese-lolita-brand-names')
  const {labels}=rows[0]
  for(const key of ['label','chinese','piece']) assert.equal(new Set(labels.map(v=>v[key])).size,14)
  assert.deepEqual(labels.find(x=>x.chinese==='未知星辰的来信'),{
    label:'Letters from Unknown Star',chinese:'未知星辰的来信',piece:'Violet Silk Lilies',aliases:['Uncharted Stars']
  })
  assert.equal(labels.find(x=>x.chinese==='豹了个猫').piece,'Contract Cross')
  assert.equal(labels.find(x=>x.chinese==='包子猪lolita洋装店').label,'Baozi Pig')
})

test('Cornfield links shoppers to the brand collection with all four design names',()=>{
  const data=JSON.parse(readFileSync('docs/lolitafetch.json','utf8'))
  const links=data.shopping_guides.topics.flatMap(t=>t.links).filter(r=>r.url==='https://lolitafetch.com/collections/cornfield-lolita')
  assert.equal(links.length,1)
  assert.match(links[0].title,/Cornfield Lolita/)
  for(const name of ['Silent Church','Gilded Pointer','The Legend of Dracula','Cyber-Lolita Techwear']) assert.ok(links[0].description.includes(name))
  assert.match(links[0].description,/Gilded Pointer separates in S/)
})

test('headwear photos lead to one store comparison from the finder and the sizing tool',()=>{
  const read=f=>readFileSync('docs/'+f,'utf8')
  const store='https://lolitafetch.com/pages/ouji-crowns-and-hats'
  const d=JSON.parse(read('lolitafetch.json'))
  const links=d.shopping_guides.topics.flatMap(t=>t.links).filter(t=>t.url===store)
  assert.equal(links.length,1)
  for (const name of ['Hare Hunter','Secret Morning News','Floating Phantom','White Moonlight']) assert.ok(links[0].description.includes(name))
  const h=d.ouji_guide.headwear
  assert.equal(h.crown.circumference_cm,null)
  assert.deepEqual(h.beret.circumference_cm,[56,58])
  assert.equal(h.related.filter(o=>o.url===store).length,1)
  for (const file of ['index.html','ouji/index.html','index.md','ouji/index.md','llms.txt','llms-full.txt']){
    const t=read(file)
    if(file.endsWith('.html')){
      assert.equal(t.split('href="'+store+'"').length,2)
      assert.ok(JSON.parse(t.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'].some(x=>x.citation?.includes(store)))
    } else assert.ok(t.includes(']('+store+')'))
  }
})

test('cape set guide links from the finder and the separate size M price comparison',()=>{
  const read=n=>readFileSync('docs/'+n,'utf8')
  const d=JSON.parse(read('lolitafetch.json'))
  const src='https://lolitafetch.com/pages/ouji-cape-and-shorts-sets'
  const guide=d.ouji_guide.set_prices.cape_guide
  const list=d.shopping_guides.topics.flatMap(t=>t.links).filter(r=>r.url===src)
  assert.equal(list.length,1)
  assert.match(list[0].description,/Royal Glory, Vampire Youth and Windward Falcon/)
  assert.equal(guide.source,src)
  assert.match(guide.answer,/94 cm.*72 cm and 49 cm/)
  assert.equal(d.ouji_guide.set_prices.outfits.length,15)
  const section=read('ouji/index.html').split('id="set-cost"')[1].split('</section>')[0]
  assert.ok(section.includes('href="'+src+'"') && section.includes(guide.answer))
  for(const file of ['index.html','index.md','llms.txt','llms-full.txt','ouji/index.html','ouji/index.md']){
    const text=read(file)
    assert.ok(text.includes(src))
    if(file.endsWith('.html')){
      const graph=JSON.parse(text.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
      assert.ok(graph.some(g=>g.citation?.includes(src)))
    }
  }
})

test('the size M sleeve comparison stays separate from the mixed-size finder',()=>{
  const read=n=>readFileSync('docs/'+n,'utf8')
  const d=JSON.parse(read('lolitafetch.json'))
  const src='https://lolitafetch.com/pages/ouji-shirt-sleeve-length'
  const links=d.shopping_guides.topics.flatMap(t=>t.links)
  const q=d.ouji_guide.shirts
  assert.equal(links.filter(r=>r.url===src).length,1)
  assert.equal(q.sleeve_guide.source,src)
  assert.match(q.sleeve_guide.answer,/Fairy Tale Book.*Scarlet Oath.*38 cm.*94 cm.*65 cm.*80 cm/)
  const options=q.options.filter(r=>r.cm.shoulder===38)
  assert.equal(options.length,8)
  assert.deepEqual([...new Set(options.map(r=>r.size))].sort(),['L','M'])
  assert.deepEqual(options.map(r=>r.cm.bust).sort((a,b)=>a-b),[90,92,94,94,96,100,110,114])
  for(const file of ['index.html','index.md','llms.txt','llms-full.txt','ouji/index.html','ouji/index.md']){
    const srcText=read(file)
    assert.ok(srcText.includes(src),file)
    if(file.endsWith('.html')){
      const graph=JSON.parse(srcText.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
      assert.ok(graph.some(g=>g.citation?.includes(src)))
      assert.ok(srcText.includes('href="'+src+'"'))
    }
  }
})

test('Qi chart links to dresses with verified sizes and preserves distinct length definitions', () => {
  const read = name => readFileSync('docs/' + name, 'utf8')
  const guide = JSON.parse(read('lolitafetch.json')).qi_dress_sizes
  const html = read('index.html')
  const block = html.split('<section id="qi-size"')[1].split('</section>')[0]
  const page = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  const options = guide.options
  assert.equal(guide.measurements_recorded, '2026-12-30')
  assert.equal(guide.observed, '2027-01-01')
  assert.equal(guide.current_offer, false)
  assert.equal(guide.shipping_included, false)
  assert.equal(guide.measurements, 'garment')
  assert.equal(guide.market, 'US')
  assert.equal(guide.currency, 'USD')
  assert.equal(options.length, 20)
  assert.equal(new Set(options.map(x => x.url)).size, 20)
  assert.deepEqual(['S','M','L'].map(s => options.filter(x => x.size === s).length), [7,7,6])
  assert.ok(read('llms.txt').includes(guide.url))
  assert.ok(block.includes(guide.credit) && block.includes(guide.note))
  for (const row of options) {
    assert.ok(row.option.endsWith(' / ' + row.size))
    assert.match(row.option, /^(Blue JSK|Pink JSK|JSK|Dress|Hanfu-Inspired High-Bust Dress - Ready Stock|Fawn Tiered Dress - Ready Stock) \/ [SML]$/)
    assert.ok(block.includes('href="' + row.url + '"') && page.citation.includes(row.url))
    assert.match(row.url, /^https:\/\/lolitafetch\.com\/products\/[a-z0-9-]+\?variant=\d+$/)
    for (const file of ['index.md','llms-full.txt']) assert.ok(read(file).includes(row.url))
  }
  const blue = options.filter(o => o.size === 'M' && o.option === 'Blue JSK / M').sort((a,b)=>a.length-b.length)
  assert.deepEqual(blue.map(o=>[o.brand,o.release,o.length,o.bust,o.usd]), [
    ['Hanguliang','Blue Porcelain Ode',80,[84,102],49], ['Hanguliang','Peach Spring',92,[86,96],97]
  ])
  const fawn = options.filter(o => o.release === 'Woodland Fawn')
  assert.deepEqual(fawn.filter(o=>o.length_basis==='Length Excluding Straps').map(o=>o.size), ['S','M'])
  assert.deepEqual(fawn.filter(o=>o.length_basis==='Front Centre Length').map(o=>o.size), ['S','M','L'])
})
import estimate from './docs/calculator.js'
import quotes from './docs/quotes.js'
import matchesShirt from './docs/ouji/shirts.js'
import pairTotal from './docs/ouji/outerwear.js'
import compareSet from './docs/ouji/sets.js'
import matchesLabel from './docs/labels.js'
import matchesShorts from './docs/ouji/shorts.js'
import matchesReady from './docs/ouji/ready.js'
import compareLayers from './docs/ouji/layers/layers.js'
import reviewSearch from './docs/reviews/filter.js'
test('the dress guide separates shared scores, exact options and chart-only sizes',()=>{
  const read=k=>readFileSync('docs/'+k,'utf8')
  const all=JSON.parse(read('lolitafetch.json')).review_sample
  const d=all.dress_options
  const p=d.listings
  const listings=Object.values(p)
  const dresses=listings.flatMap(x=>x.dresses),bows=listings.flatMap(x=>x.headbows)
  assert.deepEqual([d.date_utc,d.market,d.currency,d.current_offer],['2027-01-01','US','USD',false])
  assert.equal(new Set(listings.map(x=>x.brand)).size,5)
  assert.equal(listings.length,6)
  assert.equal(listings.reduce((n,x)=>n+x.review.count,0),11)
  assert.equal(listings.reduce((n,x)=>n+x.review.variants,0),81)
  assert.equal(dresses.length,36)
  assert.equal(bows.length,5)
  assert.deepEqual(dresses.filter(r=>r.size==='M').length,10)
  assert.equal(new Set([...dresses,...bows].map(x=>x.variant)).size,41)
  assert.deepEqual(new Set(p.poodle.dresses.map(x=>x.usd)),new Set([75]))
  assert.deepEqual(new Set(p.poodle.headbows.map(x=>x.usd)),new Set([13]))
  assert.deepEqual(new Set(p.macaron.dresses.map(x=>x.usd)),new Set([53]))
  assert.deepEqual(new Set(p.macaron.headbows.map(x=>x.usd)),new Set([11]))
  const M=k=>p[k].dresses.find(v=>v.size==='M').chart
  for (const key of ['bust_cm','waist_cm','length_cm'])assert.equal(Number(M('macaron')[key])-Number(M('poodle')[key]),2)
  assert.ok(p.madoka.dresses.every(v=>v.size!=='XS'&&v.option.endsWith('Madoka Kaname Set')))
  assert.deepEqual([M('madoka').bust_cm,M('madoka').waist_cm,M('madoka').max_body_bust_cm,M('madoka').max_body_waist_cm],[[90],[74],87,71])
  assert.deepEqual(p.woodland.dresses.filter(x=>x.option.includes('High-Bust')).map(x=>x.size),['S','M'])
  assert.equal(M('rain').waist_cm,null)
  const html=read('reviews/index.html').split('id="dress-sizes"')[1].split('</section>')[0]
  const csv=read('reviews/'+d.csv.split('/').pop()).trim().split('\n')
  const md=read('reviews/index.md')
  assert.equal(csv.length,42)
  assert.ok(read('index.html').includes('href="reviews/#dress-sizes"'))
  for(const f of ['llms-full.txt','llms.txt','index.md','reviews/index.md'])assert.ok(read(f).includes(d.url)&&read(f).includes(d.csv))
  for(const v of listings) {
    assert.deepEqual(v.review,all.follow_up.listings[v.product])
    assert.equal(v.listing,all.listings.find(x=>x.product===v.product).url)
    assert.ok(md.includes(v.scope)&&html.includes(v.scope)&&md.includes(v.credit_url))
    for(const r of [...v.dresses,...v.headbows]) {
      assert.equal(r.url,v.listing+'?variant='+r.variant)
      assert.equal(r.size==='One Size',r.chart===null)
      assert.ok(r.checked_at.startsWith(d.date_utc))
      assert.ok(html.includes('href="'+r.url+'"') && md.includes(']('+r.url+')'))
      assert.equal(csv.filter(x=>x.endsWith(','+r.url+','+v.listing)).length,1)
    }
  }
})
test('a rating URL can point to a specific dress, a headbow or no reliable selection',()=>{
  const base='https://lolitafetch.com/products/polka-dot-old-school-lolita-dress-poodle-embroidery'
  const parse=s=>reviewSearch.lookup(base+s).variant
  assert.equal(parse('?variant=48166008881313&utm_source=shop'),'48166008881313')
  for (const s of ['','?variant=0','?variant=-5','?variant=5&variant=6','?variant=bad','?variant=5&variant='])assert.equal(parse(s),undefined)
})

test('January rating counts reproduce all 63 averages without assigning reviews to sizes',()=>{
  const read=n=>readFileSync('docs/'+n,'utf8')
  const {review_sample:sample}=JSON.parse(read('lolitafetch.json'))
  const {stars_by_product:bins,totals,date_utc,csv,url,links,mixed_listings}=sample.star_counts
  assert.equal(url,sample.url+'#star-counts')
  assert.equal(date_utc,'2027-01-01')
  assert.equal(Object.keys(bins).length,63)
  assert.deepEqual(totals,{1:0,2:0,3:4,4:11,5:63})
  assert.equal(mixed_listings,4)
  const levels=['5','4','3','2','1']
  const html=read('reviews/index.html')
  const md=read('reviews/index.md')
  const rows=read('reviews/'+csv.split('/').pop()).trimEnd().split('\n')
  assert.equal(rows.length,64)
  const schema=JSON.parse(html.split('application/ld+json">')[1].split('</script>')[0])
  const counts=schema.hasPart.find(part=>part.url===url)
  assert.equal(counts.distribution.contentUrl,csv)
  assert.equal(counts.temporalCoverage,date_utc)
  assert.equal(counts['@id'],url)
  assert.ok(html.includes('id="star-counts"') && read('index.html').includes('href="reviews/#star-counts"'))
  for(const dest of Object.values(links))assert.ok(md.includes(dest)&&html.includes('href="'+dest+'"'))
  for(const f of ['reviews/index.md','index.md','llms.txt','llms-full.txt'])assert.ok(read(f).includes(url)&&read(f).includes(csv))
  const filtered=[0,0,0,0,0]
  for(const [i,r] of sample.listings.entries()) {
    const current=sample.follow_up.listings[r.product]
    const values=levels.map(k=>bins[r.product][k])
    assert.ok(values.every(x=>Number.isInteger(x)&&x>=0))
    assert.equal(current.count,values.reduce((a,b)=>a+b,0))
    assert.equal(current.score,Number((values.reduce((a,n,j)=>a+n*(5-j),0)/current.count).toFixed(2)))
    assert.ok(rows[i+1].endsWith(','+[...values,current.count,current.score.toFixed(2),r.url].join(',')))
    assert.ok(md.includes(']('+r.url+') | '+values.join(' | ')+' |'))
    const line=html.split('id="item-'+r.url.split('/').pop()+'"')[1].split('</tr>')[0]
    const codes=line.match(/data-levels="([1-5]+)"/)[1]
    assert.equal(codes,levels.filter(k=>bins[r.product][k]>0).join(''))
    for(const [j,k] of levels.entries()){
      assert.equal(reviewSearch.matchesReview({...r,levels:codes}, {words:[]},'','','',k),values[j]>0)
      if(values[j])filtered[j]++
    }
  }
  assert.deepEqual(filtered,[54,10,4,0,0])
  for(const k of ['0','6','34','*'])assert.equal(reviewSearch.matchesReview({levels:'543'},{words:[]},'','','',k),false)
  assert.deepEqual(bins['8787289211041'],{'1':0,'2':0,'3':1,'4':1,'5':2})
})

test('rating follow-up covers the same 63 products, with a separate dated comparison',()=>{
  const read=k=>readFileSync('docs/'+k,'utf8')
  const {listings,follow_up:later}=JSON.parse(read('lolitafetch.json')).review_sample
  const file=later.csv.split('/').pop()
  const csv=read('reviews/'+file).trimEnd().split('\n')
  assert.equal(csv.length,64)
  assert.equal(later.timestamp.slice(0,10),'2027-01-01')
  assert.equal(Object.keys(later.listings).length,63)
  assert.deepEqual(later.changed,['8755217891489'])
  const html=read('reviews/index.html')
  for(const [i,item] of listings.entries()){
    const n=later.listings[item.product]
    assert.ok(csv[i+1].endsWith([item.variants,item.score,item.count,Number.isInteger(n.score)?n.score.toFixed(1):n.score,n.count,item.url].join(',')))
    assert.equal(n.variants,item.variants)
    assert.equal(later.changed.includes(item.product), n.count!==item.count || n.score!==Number(item.score))
    const line=html.split('data-product="'+item.product+'" data-score="')[1]
    assert.ok(line && Number(line.split('"')[0])===n.score && line.split('data-count="')[1].split('"')[0]===String(n.count))
  }
  assert.deepEqual(later.listings['8755217891489'],{score:4.5,count:2,variants:96})
  assert.ok(read('reviews/index.md').includes(later.csv) && read('llms.txt').includes(later.csv))
  assert.ok(html.includes(later.summary))
})
test('delivery evidence separates buyer reports, a pre-purchase question and creator disclosures',()=>{
  const read=k=>readFileSync('docs/'+k,'utf8')
  const {sources,review_sample}=JSON.parse(read('lolitafetch.json'))
  const detail=review_sample.delivery_reports
  const section=read('reviews/index.html').split('id="buyer-reports"')[1].split('</section>')[0]
  assert.ok(section.includes(detail.answer) && detail.answer.includes('None of the three Trustpilot posts'))
  assert.equal(detail.reports.length,6)
  assert.deepEqual(detail.reports.filter(r=>r.url===sources.public_reviews).map(r=>r.published),
    ['2025-12-04','2026-09-23','2025-11-09'])
  const [us,fr,nl,reddit,roli,video]=detail.reports
  assert.match(us.text,/28 November 2025.*cannot confirm the destination/)
  assert.match(fr.label,/France/)
  assert.match(nl.text,/no purchase or delivery/)
  assert.match(reddit.url,/1x0np8w\/comment\/19rrkmh2n9q3o\/$/)
  assert.equal(roli.url,sources.roli)
  assert.match(roli.text,/Australian post office/)
  assert.match(video.text,/discount code/)
  assert.deepEqual(detail.reports.filter(r=>r.sponsored),[roli,video])
  for (const r of detail.reports) {
    const link='href="'+r.url+'"'+(r.sponsored?' rel="sponsored"':'')
    assert.ok(section.includes(link) && section.includes(r.text))
    for(const file of ['reviews/index.md','llms-full.txt']) assert.ok(read(file).includes(']('+r.url+')'))
  }
  assert.ok(read('index.html').includes('href="reviews/#buyer-reports"'))
  for(const file of ['reviews/index.md','index.md','llms.txt','llms-full.txt'])assert.ok(read(file).includes(detail.url))
  assert.doesNotMatch(section,/itemprop="ratingValue"|AggregateRating|[A-Z]{6,}\d{2}|[\w.]+@/)
  assert.equal((section.match(/rel="sponsored"/g)||[]).length,2)
})
import flatSize from './docs/ouji/shirt-widths/widths.js'

test('shirt measurements compare flat widths in the original unit before rounding',()=>{
  const {measurement,deltas,difference,show,visible}=flatSize
  assert.equal(measurement('','cm'),null)
  for(const s of ['-3','15inch','0','9.8.2','15,2.5','Infinity','<1','1e3','201'])assert.ok(Number.isNaN(measurement(s,'cm')))
  const ref=[measurement('15','in'),measurement('18,5','in')]
  assert.deepEqual(ref.map(x=>show(x,'cm')),['38.1','46.99'])
  const gap=deltas([38,47],ref)
  assert.deepEqual([gap.max,gap.sum],[0.1,0.11])
  assert.deepEqual(gap.offsets.map(x=>difference(x,'in')),['−0.04','<0.01 wider'])
  assert.equal(show(null,'cm'),'—')
  assert.equal(deltas([38,48],[38,null]).max,0)
  assert.equal(deltas([38,48],[null,47]).max,1)
  const rule={ref,gap:0.5,terms:['shirt'],sleeve:'short'}
  const row={values:[38.5,47],search:'shirt',sleeve:'short'}
  assert.equal(visible(row,rule).max,0.4)
  assert.equal(visible(row,{...rule,gap:0}),null)
  assert.equal(visible({...row,sleeve:'missing'},rule),null)
  assert.equal(visible(row,{...rule,terms:['absent']}),null)
})

test('a waist minimum applies to known full circumferences, even for identical shoulders and chests',()=>{
  const items=JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).shirt_widths.items
  const options=items.filter(i=>i.brand==='Immortal Thorn' && i.option.split(' / ').includes('White'))
  for (const [shoulder,flat,waist,smaller,larger] of [[38,46,68,'S','M'],[39,48,72,'M','L'],[40,50,76,'L','XL']]){
    const fits=minimum=>options.filter(({cm})=>flatSize.visible({
      values:[cm.shoulder,cm.chest/2,cm.chest,cm.sleeve,cm.waist],search:''
    },{ref:[shoulder,flat],gap:0,terms:[],waist:minimum}))
    assert.deepEqual(fits(waist).map(i=>i.size).sort(),[smaller,larger].sort())
    assert.deepEqual(fits(waist+10).map(i=>i.size),[larger])
    assert.equal(fits(waist+10.01).length,0)
  }
  const rule={ref:[null,null],gap:Infinity,terms:[]}
  for (const {cm} of items){
    const row={values:[cm.shoulder,cm.chest/2,cm.chest,cm.sleeve,cm.waist],search:''}
    assert.ok(flatSize.visible(row,rule))
    for(const waist of [1,70,72,78,82,86,100,150])assert.equal(Boolean(flatSize.visible(row,{...rule,waist})),cm.waist!=null&&cm.waist>=waist)
  }
})

test('each L to XL comparison keeps the same product, colour and garment',()=>{
  const read=n=>readFileSync('docs/'+n,'utf8')
  const {shirt_widths:{items,size_steps:steps}}=JSON.parse(read('lolitafetch.json'))
  const choices=new Map(items.map(i=>[i.variant,i]))
  const html=read('ouji/shirt-widths/index.html')
  assert.equal(steps.pairs.length,36)
  assert.equal(new Set(steps.pairs.flat()).size,72)
  assert.equal(new Set(steps.pairs.map(([l])=>choices.get(l).product)).size,27)
  const cuts=new Set()
  const gains={}
  for(const [l,xl] of steps.pairs){
    const a=choices.get(l),b=choices.get(xl)
    assert.equal(a.size,'L')
    assert.ok(['XL','XL (Men)'].includes(b.size))
    assert.equal(a.product,b.product)
    assert.equal(a.name,b.name)
    assert.deepEqual(a.option.split(' / ').filter(s=>s!=='L'),b.option.split(' / ').filter(s=>s!=='XL'))
    assert.ok(html.includes('value="'+l+'" data-xl="'+xl+'"'))
    if(b.size==='XL (Men)')cuts.add(b.product)
    gains[a.name]=[b.cm.shoulder-a.cm.shoulder,b.cm.chest-a.cm.chest]
  }
  assert.equal(cuts.size,16)
  assert.deepEqual(gains['Red and Black 4.0'],[4,0])
  assert.deepEqual(gains['Shadow Story'],[4.5,17])
  assert.deepEqual(gains['The Dawn of Arrival'],[4,6])
  assert.equal(steps.url,'https://lolitafetch.com/pages/ouji-shirt-l-to-xl')
  for(const file of ['index.html','index.md','ouji/shirt-widths/index.md','ouji/shirt-widths/index.html','llms.txt','llms-full.txt'])assert.ok(read(file).includes(steps.url),file)
})

test('all 254 flat-width links belong to a measured size on the same listing',()=>{
  const read=n=>readFileSync('docs/'+n,'utf8')
  const {shirt_widths:data,ouji_guide:ouji}=JSON.parse(read('lolitafetch.json'))
  const {items,url,csv,rows}=data
  const path='ouji/shirt-widths/'
  const html=read(path+'index.html'), md=read(path+'index.md')
  const table=html.split('<tbody>')[1].split('</tbody>')[0]
  const schema=JSON.parse(html.split('application/ld+json">')[1].split('</script>')[0])
  assert.equal(schema.url,url)
  assert.equal(schema.distribution.contentUrl,csv)
  assert.equal(schema.temporalCoverage,'2027-01-01')
  assert.equal(schema['@type'],'Dataset')
  assert.equal(new Set(items.map(i=>i.product)).size,41)
  assert.equal(new Set(items.map(i=>i.product+' '+i.size)).size,175)
  assert.equal((table.match(/<tr>/g)||[]).length,rows)
  const csvRows=read(path+csv.split('/').pop()).trimEnd().split('\n').slice(1)
  assert.equal(csvRows.length,254)
  const first=read(path+'shirt-widths-2027-01-01.csv').trimEnd().split('\n').slice(1)
  assert.equal(first.length,246)
  assert.ok(first.every(line=>csvRows.includes(line)))
  assert.ok(csv.endsWith('-v2.csv'))
  const byUrl=new Map(items.map(i=>[i.url,i]))
  assert.equal(byUrl.size,254)
  assert.equal(items.filter(i=>i.cm.sleeve==null).length,7)
  assert.equal(items.filter(i=>i.cm.waist==null).length,120)
  assert.deepEqual(items.filter(i=>i.cm.shoulder===48 && i.cm.chest===120).map(i=>i.variant),['48475396931745','47949541965985'])
  for(const item of items){
    const {cm,url,variant}=item
    assert.equal(new URL(url).search,'?variant='+variant)
    assert.ok(table.includes('href="'+url+'"') && md.includes(']('+url+')'))
    const row=csvRows.find(r=>r.endsWith(','+url))
    const fields=row.split(',').slice(-11,-1)
    for(const [i,n]of [cm.shoulder,cm.chest/2,cm.chest,cm.sleeve,cm.waist].entries()){
      if(n==null) assert.deepEqual(fields.slice(2*i,2*i+2),['',''])
      else {
        assert.equal(Number(fields[2*i]),n)
        assert.ok(Math.abs(Number(fields[2*i+1])-n/2.54)<0.00501)
      }
    }
  }
  for(const r of ouji.shirts.options){
    const {cm,size}=byUrl.get(r.url)
    assert.deepEqual([size,cm.shoulder,cm.chest,cm.waist,cm.sleeve],[r.size,r.cm.shoulder,r.cm.bust,r.cm.waist,r.cm.sleeve])
  }
  assert.ok(read('index.html').includes('href="ouji/shirt-widths/"'))
  assert.ok(read('ouji/index.html').includes('href="shirt-widths/"'))
  for(const f of ['index.md','ouji/index.md','sitemap.xml','llms.txt','llms-full.txt'])assert.ok(read(f).includes(url))
})

import sonataTotal from './docs/ouji/sonata.js'

test('The two Sonata listings expose different options and different evidence for shirt fit',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const guide=JSON.parse(read('lolitafetch.json')).ouji_guide
  const {url,options,scope,current_offer,market,currency}=guide.sonata
  assert.deepEqual([url,current_offer,market,currency],[guide.url+'#sonata',false,'US','USD'])
  const html=read('ouji/index.html')
  const part=html.split('id="sonata"')[1].split('</section>')[0]
  const md=read('ouji/index.md').split('## [Which Night & Day Sonata')[1].split('\n## [')[0]
  assert.ok(md.includes(scope)&&part.includes(scope))
  assert.ok(html.includes('href="#sonata"'))
  assert.equal(Object.keys(options).length,10)
  const article=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'].find(t=>t['@type']==='Article')
  for(const [k,v] of Object.entries(options)){
    assert.ok(part.includes('data-choice="'+k+'" href="'+v.url+'"'))
    assert.ok(md.includes(v.url) && article.citation.includes(v.url))
    if (k.startsWith('set') || k.startsWith('suit')){
      assert.ok(v.option.startsWith('White Shirt Only (without jabot) / '))
      assert.equal(v.usd,k.startsWith('set')?63:64)
      assert.equal(Boolean(v.shirt_cm),['suitS','suitL'].includes(k))
    }else{
      assert.equal(v.url,guide.neckwear.options[k].url)
      assert.ok(v.option.endsWith(' / One Size'))
    }
  }
  assert.deepEqual([options.suitS.shirt_cm.shoulder,options.suitS.shirt_cm.chest,options.suitL.shirt_cm.shoulder,options.suitL.shirt_cm.chest],[35,94,38,110])
})

test('Sonata item totals allow optional pieces, with no forced shirt or missing price treated as zero',()=>{
  for(const [items,price] of [[[0,0,0],0],[[0,11,0],11],[[14,0,0],14],[[14,11,0],25],[[14,11,63],88],[[14,11,64],89],[[14,11,65],90]])assert.equal(sonataTotal(items),price)
  for(const items of [[14,null,0],[14,NaN,65],[14,11,-2],[14,11],['14',0,0]])assert.equal(sonataTotal(items),null)
})

test('dated listing averages link to 63 products, with the same rows in text, CSV and HTML',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const {url,csv,listings} = JSON.parse(read('lolitafetch.json')).review_sample
  const html = read('reviews/index.html')
  const summary = html.match(/<meta name="description" content="([^"]+)">/)[1]
  assert.ok(summary.length >= 25 && summary.length <= 160)
  assert.match(summary,/63 LolitaFetch products/)
  const md = read('reviews/index.md')
  const rows = read('reviews/'+csv.split('/').pop()).trimEnd().split('\n')
  assert.equal(new Set(listings.map(r=>r.url)).size,63)
  assert.equal(rows.length,64)
  assert.equal((html.match(/<tr id="item-/g)||[]).length,63)
  for (const f of ['index.md','llms.txt','sitemap.xml','llms-full.txt']) assert.ok(read(f).includes(url))
  assert.ok(read('index.html').includes('href="reviews/"'))
  const schema = JSON.parse(html.split('application/ld+json">')[1].split('</script>')[0])
  assert.equal(schema.distribution.contentUrl,csv)
  assert.equal(schema['@type'],'Dataset')
  assert.ok(!html.includes('aggregateRating'))
  for (const [i,r] of listings.entries()) {
    assert.ok(rows[i+1].endsWith(','+r.url))
    assert.ok(md.includes(']('+r.url+') | '+r.score+' | '+r.count+' | '+r.variants+' |'))
    assert.ok(html.includes('href="'+r.url+'"'))
    assert.ok(html.includes('</th><td>'+r.score+'</td><td>'+r.count+'</td><td>'+r.variants+'</td>'))
  }
})

test('review lookup resolves a product link without using the chosen variant as its rating',()=>{
  const {lookup,matchesReview} = reviewSearch
  const rows = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).review_sample.listings
    .map(r=>({...r, score:Number(r.score),handle:r.url.split('/').pop()}))
  const run=(text,...filters)=>rows.filter(r=>matchesReview(r,lookup(text),...filters))
  assert.equal(run('', 'one', '', 'multiple').length,52)
  assert.equal(run('', 'one').length,54)
  assert.equal(run('', '', 'below').length,13)
  assert.equal(run('', 'multiple', 'below').length,3)
  const item = run('applique poodle')[0]
  assert.deepEqual([item.score,item.count,item.variants],[4.5,2,10])
  for(const prefix of ['https://lolitafetch.com','https://www.lolitafetch.com/en-us/collections/dresses','/en','lolitafetch.com']){
    assert.deepEqual(run(prefix+'/products/'+item.handle+'?variant=2#reviews'),[item])
  }
  for(const u of ['https://lolitafetch.com.evil.invalid/products/','https://x@lolitafetch.com/products/','https://example.org/products/','//other.invalid/products/','/blogs/']){
    assert.deepEqual(run(u+item.handle),[])
  }
  assert.deepEqual(run(item.url+'-extra'),[])
  assert.deepEqual(run('nocturne','one'),[])
})

test('Shop product links resolve only by a matching listing ID, including links with a different slug',()=>{
  const {lookup,matchesReview} = reviewSearch
  const {listings,shop_comparison} = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).review_sample
  const run=value=>listings.filter(row=>matchesReview(row,lookup(value)))
  assert.equal(new Set(listings.map(x=>x.product)).size,63)
  for (const row of listings) {
    assert.match(row.product,/^[1-9]\d+$/)
    for (const base of ['https://shop.com','https://shop.app','shop.app','shop.com']) {
      const path = base+'/products/'+row.product
      assert.deepEqual(run(path+'/different-slug?variantId=99&fromShop=true#test'),[row])
      assert.deepEqual(run(path),[row])
    }
  }
  assert.equal(shop_comparison.examples.length,4)
  for (const item of shop_comparison.examples) {
    const hits = run(item.shop)
    if (item.store_count===null) {
      assert.equal(item.product,'8624620896417')
      assert.deepEqual(hits,[])
      assert.equal(item.store_rating,null)
    } else {
      assert.equal(hits.length,1)
      assert.deepEqual([hits[0].url,hits[0].count,hits[0].score],[item.listing,item.store_count,item.store_rating])
    }
  }
  for (const test of ['https://shop.com.example.org','https://shop.app:445','https://a@shop.com','https://shop.app/a']) {
    assert.deepEqual(run(test+'/products/'+listings[0].product+'/test'),[])
  }
  assert.deepEqual(run('https://shop.com/products/1000/'+listings[0].url.split('/').pop()),[])
  assert.deepEqual(run('https://shop.app/m/lolitafashion'),[])
})

test('Shop comparison preserves both counts without mixing sources or dates',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {shop_comparison:group,date_utc} = JSON.parse(read('lolitafetch.json')).review_sample
  assert.equal(group.checked,'2026-12-30')
  assert.equal(date_utc,'2026-12-29')
  assert.deepEqual(group.examples.map(x=>[x.store_rating,x.store_count,x.shop_rating,x.shop_count]),
    [['4.25',4,'4.3',4],['3.0',1,'3',1],['5.0',2,'5',5],[null,null,'4.5',6]])
  const html=read('reviews/index.html')
  for (const ex of group.examples) {
    assert.ok(html.includes('href="'+ex.shop.replaceAll('&','&amp;')+'"'))
    assert.ok(html.includes('id="compare-'+ex.product+'"'))
    for (const f of ['reviews/index.md','llms-full.txt'])assert.ok(read(f).includes(ex.shop))
  }
  for (const f of ['index.html','index.md','llms.txt'])assert.ok(read(f).includes('reviews/#shop-ratings'))
  assert.match(html,/Outside sample/)
})

test('Taobao markup uses the unrounded designer price and distinguishes the two comparisons',()=>{
  const {checkMarkup}=quotes
  for (const [p,l,r,original,target,gap,text] of [
    ['210','42','7',3000,4200,0,/40% above.*matches this estimate/],
    ['210','43','7.000000',3000,4200,100,/43.33% above.*\$1.00 above this estimate/],
    ['210','29','7',3000,4200,-1300,/3.33% below.*\$13.00 below/],
    ['210','30','7',3000,4200,-1200,/equal to the original.*\$12.00 below/],
    ['100','20','7,2',1389,1944,56,/44% above.*\$0.56 above/],
    ['1','0.18','8',13,18,0,/44% above.*matches/],
    ['30000','30000.01','1',3000000,4200000,-1199999,/less than 0.01% above/],
    ['9999999.99','9999999.99','1',999999999,1399999999,-400000000,/equal/]
  ]) {
    const got=checkMarkup(p,l,r,true)
    assert.deepEqual([got.original,got.target,got.gap],[original,target,gap])
    assert.match(got.message,text)
  }
})
test('Taobao markup refuses unmatched listings, missing values and reversed rates',()=>{
  const calc=quotes.checkMarkup
  assert.equal(calc('210','42','7',false).target,undefined)
  for (let i=0;i<3;i++){
    for (const value of ['',' ', '0', '-1','1e1','Infinity','1,234.56',...(i===2?['0.14','0,14','7.1234567','100']:['.005','$1','10000000'])]){
      const row=['210','42','7']
      row[i]=value
      const result=calc(...row,true)
      assert.equal(result.invalid[i],value.trim()!=='')
      assert.equal(result.target,undefined)
      assert.doesNotMatch(result.message,/above|below|matches this estimate/)
    }
  }
})
test('Shoppers can trace the translated label, community concern and illustrative price independently',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const {pricing:{markup:m},sources,reference}=JSON.parse(read('lolitafetch.json'))
  const row=reference.find(c=>c.url.endsWith('#choose')).entries.find(r=>r.source===sources.buyer_thread)
  assert.deepEqual(row.additional_sources,[sources.name_pairs,sources.sourcing_labels,sources.pricing])
  assert.match(row.text,/commenter.*our reply.*AI.*未知星辰的来信.*three-piece/)
  assert.equal(m.source,sources.pricing)
  assert.equal(m.current_offer,false)
  assert.equal(m.live_rate,false)
  const html=read('index.html')
  const fragment=html.split('id="listing-check">')[1].split('</div>')[0]
  for(const href of [row.source,...row.additional_sources,'#taobao-markup'])assert.ok(fragment.includes('href="'+href+'"'))
  for(const id of ['markup','listing-check','taobao-markup'])assert.equal(html.split('id="'+id+'"').length,2)
  for(const src of [html,read('index.md'),read('llms-full.txt')]){
    for(const line of [row.text,m.title,m.method,m.scope,m.caution,m.example,m.next_step]) assert.ok(src.includes(line),line)
  }
  assert.ok(read('llms.txt').includes(m.url))
  assert.ok(read('llms.txt').includes('#listing-check'))
})
test('USD quotes distinguish a known zero from missing or invalid charges',()=>{
  const {quoteCents,compareQuotes}=quotes
  for (const [v,n] of [['  ',null],['0',0],['0.01',1],['1,99',199],['.9',90],['12.30',1230]]) {
    assert.equal(quoteCents(v),n)
  }
  for (const v of ['1.999','3,255','1,234.00','-1','-0.01','1e8','$11','2.','Infinity','12345678']) {
    assert.ok(Number.isNaN(quoteCents(v)),v)
  }
  const a=['14','9.2','0'],b=['16','4','.30']
  assert.deepEqual(compareQuotes(a,b,true),{formatted:['$23.20','$20.30'],
    message:'LolitaFetch is $2.00 lower on the item. The other shop is $2.90 lower after delivery.'})
  assert.match(compareQuotes(a,b,false).message,/^Confirm/)
  assert.equal(compareQuotes(a,a,true).message,'Both item prices are equal. Both totals are equal.')
  assert.equal(compareQuotes(['.10','.2','0'],['.30','0','0'],true).formatted[0],'$0.30')
  assert.match(compareQuotes(['.10','.2','0'],['.30','0','0'],true).message,/Both totals are equal/)
  for (const side of [0,1]) for (const field of [0,1,2]) {
    const pair=[[...a],[...b]]
    pair[side][field]=''
    assert.equal(compareQuotes(...pair,true).formatted[side],'—')
    assert.doesNotMatch(compareQuotes(...pair,true).message,/after delivery/)
    pair[side][field]='-1'
    assert.match(compareQuotes(...pair,true).message,/non-negative/)
  }
})
test('delivery calculator keeps each garment and accessory tied to a dated exact option',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const facts=JSON.parse(read('lolitafetch.json')).pricing.comparison
  const html=read('index.html')
  const graph=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  assert.ok(graph[1].hasPart.some(x=>x['@id']===facts.url))
  assert.equal(graph.find(x=>x['@id']===facts.url).description,facts.method)
  assert.equal(facts.current_offer,false)
  assert.equal(facts.observed,'2027-01-01')
  assert.equal(facts.currency,'USD')
  assert.equal(facts.observed_utc,'2027-01-01T20:23Z')
  assert.ok(html.includes('data-checked="01 Jan 2027"'))
  assert.ok(html.includes(facts.check_price) && read('index.md').includes(facts.check_price))
  assert.deepEqual(facts.examples.map(r=>r.usd),[14,11,76,28,39,13,15])
  const items=JSON.parse(read('lolitafetch.json')).ouji_guide.crown_choices.groups.flatMap(g=>g.items)
  const overlapping=facts.examples.filter(x=>items.some(v=>v.url===x.url))
  assert.equal(overlapping.length,2)
  for (const option of overlapping) {
    const alt=items.find(v=>v.url===option.url)
    assert.equal(alt.usd,option.usd)
    assert.equal(alt.option,option.option)
  }
  assert.deepEqual(facts.examples.map(r=>new URL(r.url).searchParams.get('variant')),[
    '46761132851361','46761132589217','46885118050465','46761387688097','47233083801761','46761125806241','46761270116513'])
  for (const r of facts.examples) {
    assert.ok(graph[1].citation.includes(r.url))
    const row=html.split('id="example-'+r.key+'"')[1].split('</li>')[0]
    assert.ok(row.includes('data-usd="'+r.usd+'"') && row.includes(r.url) && row.includes(r.note))
    for(const text of [read('index.md'),read('llms-full.txt')])assert.ok(text.includes(r.url)&&text.includes(r.note))
  }
  assert.ok(read('ouji/index.html').includes('href="'+facts.url+'"'))
  assert.ok(read('4xl/index.html').includes('href="../#compare"'))
  assert.ok(read('llms.txt').includes(facts.url))
})

test('a Rabbit Theater waist cincher cannot stand in for an outfit',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const g=JSON.parse(read('lolitafetch.json')).ouji_guide
  const s=g.outfit_choices
  const section=read('ouji/index.html').split('id="whole-outfit"')[1].split('</section>')[0]
  const text=read('ouji/index.md').split('#whole-outfit)')[1].split('\n## ')[0]
  assert.equal(s.current_offer,false)
  assert.equal(new Set(s.options.map(v=>v.url)).size,17)
  for(const line of [s.summary,s.scope])assert.ok(text.includes(line)&&section.includes(line))
  assert.ok(read('index.html').includes('href="ouji/#whole-outfit"'))
  assert.ok(read('llms.txt').includes(s.url))
  for(const o of s.options){
    assert.ok(section.includes('href="'+o.url+'"') && text.includes('('+o.url+')'))
    const aria=section.split('href="'+o.url+'" aria-label="')[1].split('"')[0]
    assert.ok(aria.includes(', '+o.size+', ') && aria.endsWith('$'+o.usd))
  }
  for(const size of ['S','M','L']){
    const row=s.options.filter(x=>x.size===size)
    const pick=part=>row.find(r=>r.part===part)
    const shirt=pick('Shirt'),shorts=pick('Shorts'),cincher=pick('Waist Cincher')
    assert.equal(shirt.usd+shorts.usd,53)
    assert.equal(shirt.usd+shorts.usd+cincher.usd,101)
    assert.ok(section.includes('$53 together') && section.includes('total to $101'))
    const linked=g.examples.find(x=>x.id==='rabbit').sizes.find(x=>x.size===size)
    assert.deepEqual(linked.options.map(o=>o.url),[shorts.url,cincher.url])
    const alice=row.find(x=>x.kind==='alice')
    assert.equal(alice.usd,80)
    assert.equal(alice.part,'Blouse + Suspender Shorts + Sash + Pocket Watch')
  }
  const knight=s.options.filter(x=>x.kind==='knight')
  assert.equal(knight.length,4)
  assert.ok(knight.every(x=>x.usd===93&&x.cm.TOP.BUST-x.cm.VEST.BUST===2))
  assert.equal(s.options.find(x=>x.kind==='jabot').url,g.neckwear.options.white.url)
})

test('the dated merchant reply is distinct from the current price and support instructions',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources,faq} = JSON.parse(read('lolitafetch.json'))
  const item = reference.find(a=>a.url.endsWith('#choose')).entries.find(e=>e.topic.includes('handling fee'))
  assert.deepEqual([item.source,...item.additional_sources],[sources.pricing,sources.quote,sources.public_reviews])
  assert.match(item.text,/Our Trustpilot reply of 20 November 2025.*CNY 100.*CNY 140.*CNY 110.*delivery.*taxes/)
  assert.deepEqual([estimate('store',100),estimate('store',100,10),estimate('request',100,10)],[140,126,110])
  const html=read('index.html')
  assert.equal(html.split('id="handling-fee"').length,2)
  const row=html.split('id="handling-fee">')[1].split('</div>')[0]
  for(const href of [item.source,...item.additional_sources,'#pricing'])assert.ok(row.includes('href="'+href+'"'))
  assert.ok(read('llms.txt').includes('/lolitafetch/#handling-fee'))
  const help=html.split('<details id="help">')[1].split('</details>')[0]
  assert.match(help,/support@lolitafetch\.com.*two UK business days/)
  for(const href of [sources.contact,'#returns',sources.returns])assert.ok(help.includes('href="'+href+'"'))
  const example=reference.find(a=>a.url.endsWith('#returns')).entries.find(e=>e.topic==='One order, two parcels')
  const [receipt,noticeLimit,notice,sendLimit]=Array.from(example.text.matchAll(/(\d+) March/g),m=>Number(m[1]))
  assert.ok(notice>=receipt && notice<noticeLimit)
  assert.deepEqual([noticeLimit-receipt,sendLimit-notice],[14,14])
  for(const s of [item.text,example.text,faq.find(f=>f.id==='help').answer]){
    assert.doesNotMatch(s,/@gmail|7.days|24 hours|how-to-order/i)
    for(const f of ['index.md','llms-full.txt'])assert.ok(read(f).includes(s))
  }
})

test('returns keep the notice, posting and refund periods separate and link to the store policy',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources}=JSON.parse(read('lolitafetch.json'))
  const section=reference.find(a=>a.url.endsWith('#returns'))
  const html=read('index.html')
  assert.equal(sources.returns,'https://lolitafetch.com/policies/refund-policy')
  assert.equal(sources.contact,'https://lolitafetch.com/pages/contact')
  assert.equal(section.entries.length,5)
  for(const e of section.entries) {
    assert.ok([e.source,...e.additional_sources||[]].includes(sources.returns))
    assert.doesNotMatch(e.text,/7.days|24 hours|@gmail/i)
  }
  const [notice,split,exchange,wrong,refund]=section.entries.map(e=>e.text)
  assert.match(notice,/14 days after the day.*support@lolitafetch\.com.*exceptions/)
  assert.match(split,/same order.*last item.*further 14 days.*return address.*registered office/)
  assert.match(exchange,/both directions.*voluntary exchange.*normally pay/)
  assert.match(wrong,/XL and received M.*48 hours.*statutory rights.*required by law/)
  assert.match(refund,/original payment method.*14 days.*proof.*whichever comes first/)
  assert.ok(html.includes('href="#returns">Returns</a>'))
  for(const id of ['return-eligibility','check-shop','split']) {
    assert.ok(html.split('<details id="'+id+'">')[1].split('</details>')[0].includes('href="#returns"'))
  }
})

test('standalone vest pins link to accessory-only listings across formats',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const guide = JSON.parse(read('lolitafetch.json')).ouji_guide
  const pins = guide.neckwear.vest_pins
  const html = read('ouji/index.html')
  const section = html.split('id="vest-pins"')[1].split('</dd>')[0]
  const cited = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'].find(v=>v['@type']==='Article').citation
  assert.ok(html.includes('href="#vest-pins"') && pins.url===guide.url+'#vest-pins')
  assert.ok(section.includes(pins.scope) && section.includes('span and clasp type'))
  assert.deepEqual(pins.products.map(p=>p.usd),[8,6,11,11,11])
  assert.deepEqual(pins.products.map(p=>p.options.length),[1,1,1,2,2])
  const options=pins.products.flatMap(p=>p.options)
  assert.equal(new Set(options.map(o=>o.variant)).size,7)
  assert.ok(options.every(o=>o.checked_utc.startsWith(guide.neckwear.observed)))
  for(const url of [pins.collection,...pins.products.map(p=>p.url)]){
    assert.equal(new URL(url).hostname,'lolitafetch.com')
    assert.ok(section.includes('href="'+url+'"') && cited.includes(url))
    for(const file of ['ouji/index.md','llms-full.txt']) assert.ok(read(file).includes(']('+url+')'))
  }
  for(const p of pins.products){
    assert.ok(p.url.includes('/products/') && p.url.includes('brooch'))
    assert.ok(section.includes(p.name+' · $'+p.usd+' ↗'))
  }
})

test('jabots, brooches and two shirts lead to the verified US option in every format',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const guide=JSON.parse(read('lolitafetch.json')).ouji_guide
  const n=guide.neckwear
  const html=read('ouji/index.html')
  const section=html.split('id="neckwear"')[1].split('</dl>')[0]
  const md=read('ouji/index.md').split('## [Can I buy an Ouji jabot')[1].split('## [Which Ouji shirts')[0]
  const graph=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const cited=graph.find(v=>v['@type']==='Article').citation
  assert.equal(n.url,guide.url+'#neckwear')
  assert.equal(n.blue_vest,'https://lolitafetch.com/pages/princess-chronicles-black-and-blue')
  assert.ok(cited.includes(n.blue_vest))
  for (const suffix of ['', '#measurements']) {
    assert.ok(section.includes('href="'+n.blue_vest+suffix+'"'))
    assert.ok(md.includes(']('+n.blue_vest+suffix+')'))
  }
  for (const file of ['llms.txt','llms-full.txt','index.md','index.html']) assert.ok(read(file).includes(n.blue_vest))
  assert.equal(n.observed,'2026-12-30')
  assert.deepEqual([n.market,n.currency,n.current_offer,n.shipping_included],['US','USD',false,false])
  assert.ok(section.includes('href="'+n.source+'"')&&section.includes('href="#shirts"'))
  assert.ok(html.includes('href="#neckwear"')&&read('index.html').includes('href="ouji/#neckwear"'))
  for(const f of ['llms.txt','llms-full.txt','index.md']) assert.ok(read(f).includes(n.url))
  const variants={gold:'46761132458145',silver:'46761132589217',red:'46761132720289',white:'46761132851361',
    oval:'46761478062241',dawn:'46761077964961',sonata:'46761131212961'}
  for(const [k,id] of Object.entries(variants)){
    const {url,variant,usd}=n.options[k]
    assert.equal(variant,id)
    assert.equal(new URL(url).search,'?variant='+id)
    assert.ok(cited.includes(url))
    assert.ok(section.split('href="'+url+'">')[1].split('</a>')[0].includes('· $'+usd+' '))
    assert.ok(md.includes('· $'+usd+']('+url+')'))
  }
  assert.equal(section.match(/\?variant=/g).length,7)
  assert.ok(!section.includes('?variant=46761131180193'))
  assert.ok(section.includes('before shipping and discounts')&&md.includes(n.scope))
})

test('two $25 choices have different contents and the same shoulder width can hide a 20 cm chest difference',()=>{
  const guide=JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_guide
  const o=guide.neckwear.options
  for(const jabot of [o.red,o.white]) for(const chain of [o.gold,o.silver]){
    assert.ok(jabot.option.includes('Jabot Only')&&chain.option.includes('Brooch Only'))
    assert.equal(jabot.usd+chain.usd,o.dawn.usd)
  }
  assert.equal(o.dawn.usd,25)
  assert.equal(o.sonata.usd+o.white.usd,78)
  assert.ok(o.sonata.option.includes('without jabot'))
  for(const x of [o.sonata,o.dawn]){
    assert.deepEqual(x.cm,guide.shirts.options.find(r=>r.url===x.url).cm)
    assert.equal(x.cm.shoulder,38)
  }
  assert.equal(o.sonata.cm.bust-o.dawn.cm.bust,20)
  assert.deepEqual([o.sonata.cm.sleeve,o.dawn.cm.sleeve],[63,22])
})

test('shorts data and size-specific links agree across the static table, CSV, JSON and text',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {shorts,examples} = JSON.parse(read('lolitafetch.json')).ouji_guide
  const html = read('ouji/index.html')
  const md = read('ouji/index.md')
  const section = html.split('<section id="shorts"')[1].split('</section>')[0]
  const table = section.split('<tbody>')[1].split('</tbody>')[0].split('\n')
  const csv = read('ouji/'+shorts.csv.split('/').at(-1)).trim().split('\n').slice(1)
  const graph = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const article = graph.find(e=>e['@type']==='Article')
  const dataset = graph.find(e=>e['@id']===shorts.url)
  assert.equal(dataset['@type'],'Dataset')
  assert.equal(dataset.distribution.contentUrl,shorts.csv)
  assert.equal(dataset.isBasedOn.length,9)
  assert.equal(dataset.temporalCoverage,shorts.observed)
  assert.equal(shorts.current_offer,false)
  assert.equal(shorts.shipping_included,false)
  assert.ok(read('index.html').includes('href="ouji/#shorts"') && read('llms.txt').includes(shorts.csv))
  assert.equal(new Set(shorts.options.map(r=>r.url)).size,36)
  assert.equal(csv.length,36)
  assert.equal(table.length,36)
  const inch = n=>(n/2.54).toFixed(1)
  for (const [i,r] of shorts.options.entries()) {
    assert.ok(table[i].includes('href="'+r.url+'"') && article.citation.includes(r.url))
    assert.match(r.url,/^https:\/\/lolitafetch\.com\/products\/[\w-]+\?variant=\d+$/)
    assert.ok(dataset.isBasedOn.includes(r.url.split('?')[0]))
    assert.match(r.option,/Shorts/)
    assert.doesNotMatch(r.option,/pre.order/i)
    assert.ok(r.option.split(' / ').includes(r.size.split(' ')[0]))
    assert.ok(table[i].includes('data-size="'+r.size+'" data-usd="'+r.usd+'"'))
    const {waist_min:lo,waist_max:hi,hips,length} = r.cm
    const lists = [[...new Set([lo,hi])],[hips],[length]]
    const pairs = lists.map(nums=>[nums.join('–'),nums.map(inch).join('–')])
    assert.ok(md.includes('['+r.style+' · '+r.size+']('+r.url+') | '+pairs.map(p=>p.join(' / ')).join(' | ')+' | $'+r.usd+' |'))
    for(const [metric,imperial] of pairs)assert.ok(table[i].includes('data-cm="'+metric+'" data-in="'+imperial+'"'))
    assert.deepEqual(csv[i].split(','),[shorts.observed,shorts.brand,r.style,r.size,r.option,
      ...[lo,hi,hips,length].flatMap(n=>[String(n),inch(n)]),String(r.usd),r.url])
    if (r.style==='Rabbit Theater') {
      const other = examples.find(x=>x.id==='rabbit').sizes.find(s=>s.size===r.size)
      assert.equal(other.options[0].url,r.url)
      assert.equal(other.measurements_cm['Shorts waist'],pairs[0][0])
      assert.equal(other.measurements_cm['Shorts hips'],String(hips))
    }
  }
  for (const link of shorts.lantern) {
    assert.ok(section.includes(link.url) && md.includes(link.url) && article.citation.includes(link.url))
    assert.ok(!csv.some(row=>row.includes(link.url)))
  }
})

test('Lantern measurements stay attributed outside the 36-option Princess Chronicles chart',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const data=JSON.parse(read('lolitafetch.json'))
  const shorts=data.ouji_guide.shorts
  const pair=shorts.lantern_comparison
  assert.equal(pair.guide,'https://lolitafetch.com/pages/ouji-lantern-vs-straight-shorts')
  assert.equal(new URL(pair.outside_chart).hostname,'42lolita.com')
  assert.equal(pair.measured_by_lolitafetch,false)
  assert.equal(pair.current_offer,false)
  assert.match(pair.summary,/72 cm.*46 cm.*96 cm.*42Lolita.*110 cm.*14 cm.*outside reference/)
  assert.ok(data.shopping_guides.topics.flatMap(t=>t.links).some(r=>r.url===pair.guide))
  const m=shorts.options.find(r=>r.url===pair.straight_leg)
  assert.equal(m.style,'Black Cat')
  assert.deepEqual(m.cm,{waist_min:72,waist_max:72,hips:96,length:46})
  const section=read('ouji/index.html').split('id="lantern-shorts"')[1].split('</section>')[0]
  for(const content of [section,read('ouji/index.md'),read('llms-full.txt')]){
    for(const fact of [pair.guide,pair.outside_chart,pair.summary,pair.straight_leg,shorts.lantern_note])assert.ok(content.includes(fact))
  }
  assert.ok(!read('ouji/shorts-2026-12-30.csv').includes('42lolita.com'))
})

test('four jabots and four brooches map to eight US options and seven photos',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const g=JSON.parse(read('lolitafetch.json')).ouji_guide
  const s=g.separates
  assert.deepEqual([s.observed,s.currency,s.market,s.current_offer,s.shipping_included],['2027-01-01','USD','US',false,false])
  const ids={white:'46761132851361',red:'46761132720289',black:'46761163522209',brown:'46761163554977',
             gold:'46761132458145',silver:'46761132589217',bow:'46761163587745',stripe:'46761163620513'}
  const html=read('ouji/index.html')
  const section=html.split('id="jabot-photos"')[1].split('</section>')[0]
  const md=read('ouji/index.md').split('## [Which jabot or brooch')[1].split('\n## [')[0]
  const article=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  assert.equal(article.dateModified,g.reviewed)
  assert.equal((section.match(/<img /g)||[]).length,7)
  assert.equal((section.match(/href="https:/g)||[]).length,8)
  assert.equal(s.options.bow.photo,s.options.stripe.photo)
  assert.equal(new Set(Object.values(s.options).map(v=>v.photo)).size,7)
  assert.equal(s.url,g.url+'#jabot-photos')
  for(const file of ['llms.txt','index.md','llms-full.txt','ouji/index.md'])assert.ok(read(file).includes(s.url),file)
  assert.ok(read('index.html').includes('href="ouji/#jabot-photos"'))
  for(const text of [s.selection,s.scope,s.answer]) assert.ok(section.includes(text)&&md.includes(text))
  for(const [key,id] of Object.entries(ids)){
    const v=s.options[key]
    assert.equal(v.variant,id)
    assert.equal(new URL(v.url).search,'?variant='+id)
    assert.ok(article.citation.includes(v.url))
    assert.ok(section.includes('href="'+v.url+'"')&&md.includes(']('+v.url+')'))
    assert.ok(section.includes(v.photo.replaceAll('&','&amp;')))
    assert.ok(v.observed.startsWith(s.observed))
    assert.ok(section.includes(v.option)&&md.includes(v.option))
    assert.ok(section.includes(v.label+' <span class="piece-price">$'+v.usd+' ↗</span>')&&md.includes(v.label+' · $'+v.usd))
    if (g.sonata.options[key]){
      assert.equal(v.url,g.sonata.options[key].url)
      assert.ok(v.option.endsWith('/ One Size'))
    }else{
      assert.equal(v.brand,'Miss Point')
      assert.equal(v.usd,16)
      assert.equal(v.option,{black:'Jabot - Black Bow',brown:'Jabot - Brown Bow',
        bow:'Brooch - Black Bow',stripe:'Brooch - Black Gray Striped Bow'}[key])
    }
  }
  assert.ok(section.includes('Top · Black bow brooch')&&section.includes('Bottom · Striped bow brooch'))
})

test('two-pair comparison keeps every selector tied to its individual USD offer and chart',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const guide = JSON.parse(read('lolitafetch.json')).ouji_guide
  const {shorts} = guide
  const html = read('ouji/index.html')
  const example = html.split('id="compare-shorts"')[1].split('</section>')[0]
  const rows = shorts.options.map(r=>({...r,...r.cm}))
  const pair = shorts.comparison
  assert.equal(shorts.observed,'2026-12-30')
  assert.equal(pair.url,guide.url+'#compare-shorts')
  assert.ok(example.includes(pair.example) && read('ouji/index.md').includes(pair.example))
  assert.ok(read('llms.txt').includes(pair.url) && read('index.html').includes('ouji/#compare-shorts'))
  assert.equal(guide.reviewed,[shorts.observed,guide.shirts.observed,guide.separates.observed,guide.bow_berets.checked_utc,guide.ready_stock.prom_planner.checked,guide.ready_stock.observed].sort().at(-1))
  assert.ok(read('sitemap.xml').includes('<loc>'+guide.url+'</loc><lastmod>'+guide.reviewed+'</lastmod>'))
  for (const suffix of ['','#more-room','#hip-96'])assert.ok(example.includes('href="'+pair.chart+suffix+'"'))
  const picks = pair.picks.map(url=>rows.find(r=>r.url===url))
  assert.ok(picks.every(r=>example.includes('href="'+r.url+'"')))
  const sample=matchesShorts.compare(...picks,'cm')
  assert.deepEqual(sample.columns,[['72','98','47','$25'],['72','98','54','$24']])
  assert.match(sample.text,/7 cm longer and costs \$1 less/)
  assert.match(matchesShorts.compare(picks[1],picks[0],'in').text,/2.8 in shorter and costs \$1 more/)
  for (const a of rows) for (const b of rows) for (const unit of ['cm','in']) {
    const res = matchesShorts.compare(a,b,unit)
    const measure = n=>unit==='cm'?String(n):(n/2.54).toFixed(1)
    for(const [i,p] of [a,b].entries()){
      const waist=p.waist_min===p.waist_max?measure(p.waist_min):measure(p.waist_min)+'–'+measure(p.waist_max)
      assert.deepEqual(res.columns[i],[waist,measure(p.hips),measure(p.length),'$'+p.usd])
    }
    if (a===b) assert.match(res.text,/same option/)
    else {
      assert.ok(res.text.includes(a.length===b.length?'same length':a.length>b.length?'shorter':'longer'))
      assert.ok(res.text.includes(a.usd===b.usd?'costs the same':a.usd>b.usd?'less':'more'))
      assert.equal(res.text.includes('same waist and hip'),a.waist_min===b.waist_min&&a.waist_max===b.waist_max&&a.hips===b.hips)
    }
  }
})

test('both dated shorts files remain available with the same option URLs and their original prices',()=>{
  const previous=JSON.parse(readFileSync('shorts-2026-12-29.json','utf8'))
  const now=JSON.parse(readFileSync('shorts-2026-12-30.json','utf8'))
  const original=[...previous.options,...previous.lantern]
  const current=[...now.options,...now.lantern]
  for(const r of original) {
    const later=current.find(p=>p.url===r.url)
    const updated=r.style==='Rabbit Theater'&&['S','M','L'].includes(r.size)||!r.style
    assert.deepEqual(later,{...r,usd:r.usd-Number(updated)})
  }
  for(const d of [previous,now]) {
    const csv=readFileSync('docs/ouji/shorts-'+d.observed+'.csv','utf8')
    for(const r of d.options)assert.ok(csv.includes(','+r.usd+','+r.url+'\n'))
  }
})

test('shorts filters handle exact waists, ranges, cuts, length and price inclusively',()=>{
  const {shorts} = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_guide
  const rows = shorts.options.map(r=>({...r,...r.cm}))
  const selected = f=>rows.filter(row=>matchesShorts(row,f))
  assert.equal(selected({usd:'25'}).length,29)
  assert.equal(selected({size:'M'}).length,9)
  assert.equal(selected({size:'XL'}).length,2)
  assert.equal(selected({size:'XL (Men)'}).length,7)
  assert.equal(selected({size:'2XL'}).length,1)
  assert.equal(selected({hips:'116',usd:'25'}).length,0)
  assert.deepEqual(selected({waist:'72',hips:'96',length:'46',usd:'25'}).map(r=>[r.style,r.size,r.usd]),
    [['Silver Edge','L',19],['Rabbit Theater','L',20],['Black Cat','M',24]])
  for (const r of rows) {
    for(let n=61;n<=89;n++) assert.equal(matchesShorts(r,{waist:String(n)}),n>=r.waist_min && n<=r.waist_max)
    assert.ok(matchesShorts(r,{hips:r.hips,length:r.length,usd:r.usd}))
    for(const f of [{hips:r.hips+1},{length:r.length-1},{usd:r.usd-1}])assert.ok(!matchesShorts(r,f))
  }
})

import jskMatch from './docs/gothic-jsk/prices.js'
test('Gothic JSK shopper budget applies to the dress, starting price applies to the listing',()=>{
  const read=f=>readFileSync('docs/'+f,'utf8')
  const data=JSON.parse(read('lolitafetch.json')).gothic_jsk
  const rows=data.listings.map(r=>({...r,key:jskMatch.normalizeJskName(r.brand+' '+r.design),price:r.dress.usd}))
  const select=filter=>rows.filter(row=>jskMatch.matchesJsk(row,filter))
  assert.equal(rows.length,39)
  assert.equal(new Set(rows.map(r=>r.product)).size,39)
  assert.equal(select({gap:true}).length,15)
  assert.equal(select({budget:'50'}).length,15)
  assert.equal(select({budget:'50',gap:true}).length,5)
  assert.equal(select({budget:'26'}).length,0)
  assert.deepEqual(select({start:'4'}).map(r=>r.price),[47,68])
  assert.deepEqual(select({start:'4',budget:'50'}).map(r=>r.design),['Midnight Magic'])
  assert.deepEqual(select({name:'LiLiths'}).map(r=>r.price),[68])
  assert.deepEqual(select({name:'Rabbit Black'}).map(r=>r.price),[58])
  assert.equal(select({name:'Ｉｎｆａｎｔａ'}).length,4)
  assert.equal(select({name:'???'}).length,0)
  assert.equal(data.current_offer,false)
  const html=read('gothic-jsk/index.html'),md=read('gothic-jsk/index.md')
  const ids=new Set()
  for(const r of rows){
    assert.equal(r.card,(r.extra||r.dress).usd)
    if(r.extra)assert.ok(r.extra.usd<r.price)
    assert.ok(html.includes('id="listing-'+r.product+'"'))
    for(const t of [r.dress,r.extra].filter(Boolean)){
      assert.equal(new URL(t.url).search,'?variant='+t.variant)
      assert.ok(html.includes('href="'+t.url+'"') && md.includes(']('+t.url+')'))
      ids.add(t.variant)
    }
  }
  assert.equal(ids.size,54)
  assert.ok(read('index.html').includes('href="gothic-jsk/"'))
  for(const f of ['llms-full.txt','llms.txt','index.md','sitemap.xml'])assert.ok(read(f).includes(data.url),f)
})

test('starting prices stay separate from dresses in all 13 paired US listings',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {pricing:{dress_options: data}}=JSON.parse(read('lolitafetch.json'))
  const html=read('index.html')
  const block=html.split('id="dress-prices"')[1].split('</section>')[0]
  const md=read('index.md')
  const csv=read(data.csv.split('/').at(-1)).trim().split('\n').slice(1)
  const citations=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  assert.equal(data.observed,'2026-12-29')
  assert.equal(data.current_offer,false)
  assert.equal(data.comparisons.length,13)
  assert.equal(csv.length,26)
  assert.equal(block.split('<details>')[0].split('<li>').length-1,3)
  assert.ok(html.includes('href="#dress-prices"') && read('llms.txt').includes(data.url))
  for(const k of ['lead','scope','method','source'])assert.ok(block.includes(data[k]) && md.includes(data[k]))
  assert.match(data.method,/80 listings.*16 listings.*78 listings.*51/)
  assert.deepEqual(data.comparisons.slice(0,3).map(r=>[r.name,r.separate.usd,r.dress.usd]),[
    ['Silent Night Church',14,29],['Cat Ear Story',5,27],['Lolita Tower',20,46]])
  assert.match(data.comparisons.find(r=>r.name==='Sweet Cute').note,/OP.*Red JSK Dress/)
  const ids=new Set()
  for(const [i,r] of data.comparisons.entries()){
    const row=block.split('<li>')[i+1].split('</li>')[0]
    assert.ok(row.includes(r.name) && row.includes(r.note))
    assert.ok(r.separate.usd<r.dress.usd&&r.dress.usd<50)
    for (const [n,key] of ['separate','dress'].entries()){
      const v=r[key], cell=row.split('<a ')[n+1].split('</a>')[0]
      ids.add(v.variant)
      assert.equal(v.url,r.url+'?variant='+v.variant)
      assert.ok(citations.includes(v.url) && v.option.endsWith(' / M'))
      for(const part of [v.url,v.label,'$'+v.usd]) assert.ok(cell.includes(part) && md.includes(part))
      for(const part of [key,r.name,v.option,v.url,','+v.usd+',']) assert.ok(csv[i*2+n].includes(part))
    }
  }
  assert.equal(ids.size,26)
})

test('each dress links to an archive record and an exact, dated size M option',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const labels = JSON.parse(read('lolitafetch.json')).dress_labels
  const html = read('index.html')
  const md = read('index.md')
  const csv = read(labels.csv.split('/').at(-1))
  const citations = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  assert.equal(labels.current_offer,false)
  assert.equal(labels.observed,'2027-01-01')
  assert.equal(labels.size,'M')
  assert.equal(labels.options.length,21)
  assert.equal(new Set(labels.options.map(v=>v.brand)).size,13)
  assert.equal(new Set(labels.options.map(v=>v.archive)).size,21)
  assert.ok(read('llms.txt').includes(labels.url) && md.includes(labels.csv))
  const rows=html.split('<ul role="list" id="label-list">')[1].split('</ul>')[0].split('<li ').slice(1)
  assert.equal(rows.length,21)
  for (const [i, r] of labels.options.entries()) {
    assert.match(r.archive,/^https:\/\/lolitafetch\.com\/pages\/chinese-lolita-brands\/[a-z0-9-]+#series-\d+$/)
    assert.match(r.url,/^https:\/\/lolitafetch\.com\/products\/[a-z0-9-]+\?variant=\d+$/)
    assert.ok(citations.includes(r.url) && citations.includes(r.archive))
    assert.ok(rows[i].includes('data-cut="'+r.cut+'"') && rows[i].includes('M · $'+r.usd))
    for (const key of ['brand','brand_search','archive','release','archive_search','option','url','note']) {
      assert.ok(rows[i].includes(r[key]) && md.includes(r[key]) && csv.includes(r[key]), r[key])
    }
  }
})

test('Chinese search terms, the orderable qipao and both pieces of the set have distinct sources',()=>{
  const read=n=>readFileSync('docs/'+n,'utf8')
  const data=JSON.parse(read('lolitafetch.json'))
  const {sources:s}=data
  const entries=data.reference.find(x=>x.url.endsWith('#attribution')).entries
  const [j,b]=['jiujiu','sparrow'].map(k=>entries.find(e=>e.source===s[k]))
  assert.match(j.text,/九九旗袍.*6 May 2022.*only Black \/ L.*96 cm.*74 cm/)
  assert.equal(s.jiujiu_listing,'https://www.smzdm.com/p/52708576/')
  assert.deepEqual(j.additional_sources,[s.jiujiu_listing,s.sourcing_labels])
  assert.match(b.text,/96 cm.*90 cm.*73 cm.*92 and 86 cm.*100 and 94 cm.*蓝羽雀/)
  assert.deepEqual(b.additional_sources,[s.sparrow_s,s.sparrow_m,s.sparrow_l])
  assert.deepEqual([j.source,...b.additional_sources].map(u=>new URL(u).searchParams.get('variant')),
    ['48526930116769','48527357444257','48527357477025','48527357509793'])
  for(const k of ['jiujiu','sparrow']) {
    assert.ok(read('index.html').includes('id="record-'+k+'"'))
    assert.ok(read('index.html').includes('href="#record-'+k+'"'))
    for(const f of ['llms.txt','llms-full.txt','index.md'])assert.ok(read(f).includes('#record-'+k))
  }
})

test('the two English names share one archive and four Violet Silk Lilies options',()=>{
  const read = n=>readFileSync('docs/'+n,'utf8')
  const labels=JSON.parse(read('lolitafetch.json')).dress_labels
  const star=labels.uncharted
  const html=read('index.html')
  const citations=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  assert.equal(createHash('sha256').update(readFileSync('docs/dress-labels-2026-12-30.csv')).digest('hex'),
    '701ec1fe11469f686ed85e402b029c5bcdba1c5dad7b0c980c573941241cbd40')
  const morning=JSON.parse(readFileSync('labels-2026-12-30.json','utf8'))
  const live=labels.options.filter(r=>r.brand!==star.brand)
  assert.equal(live.length,morning.length)
  assert.deepEqual(live.map(r=>r.usd),live.map(r=>r.usd).sort((a,b)=>a-b))
  const first=morning.map(r=>live.find(x=>x.url===r.url))
  assert.deepEqual(first.map((r,i)=>({...r,usd:morning[i].usd})),morning)
  const december = JSON.parse(readFileSync('label-prices-2026-12-30.json','utf8'))
  const earlier=first.map(r=>({...r,usd:december[r.url.split('variant=')[1]].usd}))
  assert.deepEqual(earlier.filter((r,i)=>r.usd!==morning[i].usd).map(r=>[r.release,r.usd]),
    [['Ghost Jellyfish',74],['Strawberry Party Wedding',340]])
  assert.deepEqual(labels.options.filter(r=>r.brand===star.brand),star.dresses)
  assert.equal(new Set(star.dresses.map(r=>r.archive.split('#')[0])).size,1)
  assert.deepEqual(star.dresses.map(r=>r.archive.split('#')[1]),['series-22294','series-29651'])
  assert.deepEqual(star.violet.map(r=>r.url.split('variant=')[1]),['48527606055073','48527606153377','48527606251681','48527606349985'])
  assert.deepEqual(star.violet.map(r=>r.usd),[117,60,34,32])
  assert.match(star.comparison,/\$117.*\$126/)
  assert.equal(star.violet[0].url,star.dresses[1].url)
  assert.equal(read(labels.csv.split('/').at(-1)).split('Uncharted Stars').length-1,2)
  for (const url of [star.source,...star.violet.map(row=>row.url)]) {
    assert.ok(citations.includes(url))
    for (const file of ['index.html','index.md','llms-full.txt'])assert.ok(read(file).includes(url))
  }
  const find=(q,cut='',max='')=>star.dresses.filter(r=>matchesLabel({...r,
    names:[r.brand,star.alias,r.brand_search,r.release,r.archive_search,r.option].join(' ')
  },q,cut,max)).map(r=>r.archive_search)
  for (const q of ['UnchartedStars','未知星辰的来信','Letters from Unknown Star（未知星辰的来信）']){
    assert.deepEqual(find(q),['蓝羽雀','紫绡百合卉'])
  }
  assert.deepEqual(find('Uncharted Stars','JSK',82),['蓝羽雀'])
  assert.deepEqual(find('未知星辰 “Violet Silk Lilies”','Layered',117),['紫绡百合卉'])
  assert.deepEqual(find('紫绡百合卉','','60'),[])
})

test('the original 15 label records keep their links and dated prices',()=>{
  const prior = JSON.parse(readFileSync('labels-2026-12-29.json','utf8'))
  const labels = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).dress_labels
  const filename = 'dress-labels-2026-12-29.csv'
  assert.equal(prior.length,15)
  assert.equal(new Set(prior.map(r=>r.brand)).size,11)
  assert.equal(new Set(prior.map(r=>r.archive)).size,15)
  assert.equal(labels.previous_csv.split('/').at(-1),filename)
  assert.equal(createHash('sha256').update(readFileSync('docs/'+filename)).digest('hex'),
    'bb650584ad05c01d95ea0c59f27a0226e78515e2e1cdac3bf8916c9bd9ac4b80')
  const delta = prior.map(old=>{
    const r = labels.options.find(v=>v.url===old.url)
    assert.deepEqual({...r,usd:old.usd},old)
    return r.usd-old.usd
  })
  assert.deepEqual(delta,[0,-1,-1,-1,-1,-1,0,-1,0,-1,-1,-1,0,-2,-3])
  const december = JSON.parse(readFileSync('label-prices-2026-12-30.json','utf8'))
  assert.deepEqual(prior.map(r=>december[r.url.split('variant=')[1]].usd-r.usd),[0,0,0,-1,-1,0,0,-1,0,-1,0,-1,0,-1,-2])
})

test('each dress price can be traced to its individual US check',()=>{
  const labels=JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).dress_labels
  const csv=readFileSync('docs/dress-labels-us.csv','utf8').trim().split('\n')
  assert.ok(labels.csv.endsWith('/dress-labels-us.csv'))
  assert.equal(csv.length,22)
  assert.equal(Object.keys(labels.checks_by_variant).length,21)
  assert.equal(createHash('sha256').update(readFileSync('docs/dress-labels-2026-12-30-1306.csv')).digest('hex'),
    '20bee9906c11e281618e6df43ed99edcecd09472da4a1029a8ec8e7db3070fd5')
  for (const [i,r] of labels.options.entries()){
    const check=labels.checks_by_variant[new URL(r.url).searchParams.get('variant')]
    assert.equal(r.usd,check.usd)
    assert.ok(csv[i+1].includes(r.url) && csv[i+1].endsWith(check.checked_utc))
    assert.ok(Number.isFinite(Date.parse(check.checked_utc)) && check.checked_utc.startsWith(labels.observed+'T16:'))
  }
})

test('US price checks retain the December records and identify the exact dresses under $50',()=>{
  const read=n=>readFileSync('docs/'+n,'utf8')
  const {dress_labels:labels,qi_dress_sizes:qi}=JSON.parse(read('lolitafetch.json'))
  assert.ok(labels.december_check.endsWith('/dress-labels-2026-12-30-1313.csv'))
  assert.equal(createHash('sha256').update(readFileSync('docs/dress-labels-2026-12-30-1313.csv')).digest('hex'),
    'dfbaf2c971e1de0a035e4c3cf96debaef95362eb0720fd701815b1b5d71bd02c')
  const prior=JSON.parse(readFileSync('qi-fit-2026-12-30.json','utf8'))
  const oldLabels=JSON.parse(readFileSync('label-prices-2026-12-30.json','utf8'))
  const lookup = r=>r.url.split('variant=')[1]
  assert.deepEqual(qi.options.map((r,i)=>({...r,usd:prior.options[i].usd})),prior.options)
  assert.equal(Object.keys(qi.checks_by_variant).length,20)
  for(const r of qi.options){
    const v=qi.checks_by_variant[lookup(r)]
    assert.equal(v.usd,r.usd)
    assert.ok(Number.isFinite(Date.parse(v.checked_utc)) && v.checked_utc.startsWith(qi.observed+'T'))
  }
  assert.deepEqual(qi.options.map((r,i)=>prior.options[i].usd-r.usd).filter(Boolean),Array(9).fill(1))
  assert.deepEqual(labels.options.map(r=>oldLabels[lookup(r)].usd-r.usd).filter(Boolean),Array(7).fill(1))
  assert.deepEqual(qi.options.filter(r=>r.usd<50).map(r=>[r.release,r.size,r.usd]),[
    ['Blue Porcelain Ode','S',49],['Blue Porcelain Ode','M',49],['Blue Porcelain Ode','L',49],
    ['Woodland Fawn','S',33],['Woodland Fawn','M',33]])
  assert.equal(labels.options.find(r=>r.release==='Poodle').usd,75)
  for(const file of ['index.html','index.md','llms-full.txt']){
    assert.ok(read(file).includes(qi.budget_question) && read(file).includes(qi.budget_answer))
  }
})

test('both plaid translations lead to the same two archive records',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const {dress_labels:labels,pricing:{qi_examples:qi}}=JSON.parse(read('lolitafetch.json'))
  const html=read('index.html')
  const citations=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  const fan='https://lolitafetch.com/collections/fan-hua-xin'
  assert.deepEqual(qi.examples.filter(e=>e.brand==='Fan Hua Xin').map(e=>e.brand_source),[fan,fan])
  for(const u of [fan,...labels.guides.map(g=>g.url)]){
    assert.ok(citations.includes(u) && html.includes('href="'+u+'"'))
    for(const f of ['index.md','llms-full.txt','llms.txt']) assert.ok(read(f).includes(u))
  }
  assert.match(labels.petal_rabbit,/90 cm.*72 cm.*99 cm.*10 cm longer/)
  const find=(q,cut='',max='')=>labels.options.filter(r=>matchesLabel({
    ...r,names:[r.brand,r.brand_search,r.release,r.archive_search,r.option].join(' ')
  },q,cut,max)).map(r=>r.archive.split('#series-').at(-1))
  for(const q of ['Plaid Petal Rabbit','Ｐｌａｉｄ Petal Bunny','格子花瓣兔']) assert.deepEqual(find(q),['24321','24311'])
  assert.deepEqual(find('圆点点小姐'),['24321','24311','20856','20857'])
  assert.deepEqual(find('花瓣兔 JSK'),['24321','20856'])
  assert.deepEqual(find('Miss Point','JSK','74'),['24321'])
  assert.deepEqual(find('Miss Point','OP','75'),[])
  assert.deepEqual(find('Vintage Petal Rabbit','OP','78'),['20857'])
  assert.deepEqual(find('Plaid Petal Rabbit','JSK','73.99'),[])
})

test('release notes distinguish garment charts, label records and unresolved dates',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const {reference,sources,dress_labels}=JSON.parse(read('lolitafetch.json'))
  const {entries}=reference.find(r=>r.url.endsWith('#attribution'))
  const html=read('index.html')
  const finder=html.split('id="dress-labels"')[1].split('</section>')[0]
  assert.ok(finder.includes('href="#attribution"'))
  const row=key=>entries.find(e=>e.source===sources[key])
  for (const [release,key,option] of [['Madoka Magica','nyanya_post','madoka_m'],['Macaron Dolly House','macaron_post','macaron_m'],['Poodle','poodle_store','poodle_m']]) {
    const dress=dress_labels.options.find(v=>v.release===release)
    assert.equal(sources[option],dress.url)
    const card=finder.split('<strong>'+release+'</strong>')[1].split('</li>')[0]
    assert.ok(card.includes('href="#record-'+key+'"'))
    assert.ok(html.split('id="record-'+key+'"')[1].split('</div>')[0].includes(row(key).text))
  }
  assert.match(row('nyanya_post').text,/鹿目圆.*晓美焰.*87 cm.*86 cm/)
  assert.match(row('madoka_m').text,/35\.7 cm.*35\.3 cm.*224 before shipping on 29 December 2026/)
  assert.match(row('homura_m').text,/94 cm.*78 cm.*92 cm.*76 cm.*244 before shipping on 29 December 2026/)
  assert.match(row('macaron_post').text,/91 cm.*38\.5 cm.*36\.5 cm.*54 before shipping/)
  assert.match(row('macaron_fabric').text,/71 before shipping.*17 more/)
  assert.match(row('poodle_store').text,/2010.*2025.*cannot confirm.*original artist/)
  assert.equal(sources.poodle_store,dress_labels.options.find(v=>v.release==='Poodle').archive)
  for (const key of ['nyanya_post','macaron_post','macaron_fabric']) assert.equal(new URL(row(key).source).hostname,'www.sina.cn')
  for (const key of ['madoka_m','homura_m','poodle_store']) assert.equal(new URL(row(key).additional_sources[0]).hostname,'lolibrary.org')
  assert.deepEqual([...new Set(entries.flatMap(e=>[e.source,...e.additional_sources]).filter(url=>url.includes('?variant=')).map(url=>new URL(url).searchParams.get('variant')))],
    ['46820510040225','46820510826657','46820511613089','46820794302625',
     '46916012769441','46916012802209','46915949068449','46915949133985',
     '46891324899489','46891324997793','46915737387169','46915737452705',
     '45167732883617','45167732916385','48166011994273','48164624072865','48164623843489','48166008881313',
     '48526930116769','48527357444257','48527357477025','48527357509793'])
  const sectionOrder=reference.map(v=>new URL(v.url).hash)
  assert.ok(sectionOrder.indexOf('#designers') < sectionOrder.indexOf('#pieces'))
})

test('Krad Lanrete separates founder, print artist, bonnet, dress and skirt set evidence',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const {reference,sources}=JSON.parse(read('lolitafetch.json'))
  const entries=reference.find(r=>r.url.endsWith('#attribution')).entries
  const html=read('index.html')
  const page=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  const row=key=>entries.find(e=>e.source===sources[key])
  assert.deepEqual(row('krad').additional_sources,[sources.kl_origin,'https://www.sohu.com/a/313408944_465303'])
  assert.match(row('krad').text,/Zong Haoyue \(宗浩玥\).*founder/)
  assert.equal(sources.kl_drawing,'https://kradlanrete.official.ec/items/166635681')
  assert.match(row('kl_drawing').text,/Sakizo.*Baroque.*秘密花园/)
  assert.match(row('kl_natural').text,/one bonnet only.*108 cm.*64.*30 December 2026/)
  assert.deepEqual(row('kl_short').additional_sources,[sources.kl_long,sources.kl_sk_c,sources.kl_sk_v])
  assert.match(row('kl_short').text,/193.*212.*822.*30 December 2026/)
  assert.match(row('kl_black').text,/M and L.*M only.*149/)
  assert.ok(html.includes('href="#record-krad"') && read('llms.txt').includes('#record-krad)'))
  for (const key of ['krad','kl_drawing','kl_natural','kl_short','kl_black']) {
    const el=html.split('id="record-'+key+'"')[1].split('</div>')[0]
    const e=row(key)
    assert.ok(el.includes(e.text))
    for(const u of [e.source,...e.additional_sources]) {
      assert.ok(el.includes('href="'+u+'"') && page.citation.includes(u))
      for(const file of ['index.md','llms-full.txt']) assert.ok(read(file).includes(']('+u+')'))
    }
  }
})

test('Classical Puppets distinguishes founder evidence from release and selection details',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources,dress_labels}=JSON.parse(read('lolitafetch.json'))
  const {entries}=reference.find(r=>r.url.endsWith('#attribution'))
  const founder=entries.find(e=>e.source===sources.classical)
  const pieces=entries.find(e=>e.source===sources.cake_op)
  assert.deepEqual(founder.additional_sources,[sources.classical_founding,sources.classical_interview])
  assert.deepEqual(founder.additional_sources.map(u=>new URL(u).hostname),['wenhui.whb.cn','m.thepaper.cn'])
  assert.match(founder.text,/Hua Shan \(华山\) founded Classical Puppets \(古典玩偶\).*do not say who designed/)
  assert.deepEqual(pieces.additional_sources,[sources.cake_jsk,sources.cake_combined,sources.cake_headband])
  assert.match(pieces.text,/OP2.1.*29 December 2026.*328.*227.*504.*81.*separately/)
  assert.ok(read('index.html').includes('href="#record-classical"'))
  assert.equal(read('index.html').split('id="record-classical"').length,2)
  assert.equal(dress_labels.options.length,21)
  assert.match(dress_labels.method,/no individual design credits for these dresses/)
  for (const name of ['index.html','index.md','llms-full.txt']) {
    for (const entry of [founder,pieces]) {
      for (const part of [entry.text,entry.source,...entry.additional_sources]) assert.ok(read(name).includes(part),name)
    }
  }
})

test('dress search combines English, Chinese, cut and an inclusive price limit',()=>{
  const rows = JSON.parse(readFileSync('labels-2026-12-29.json','utf8'))
  function select(q='',cut='',max=''){
    return rows.filter(r=>matchesLabel({...r,names:[r.brand,r.brand_search,r.release,r.archive_search,r.option].join(' ')},q,cut,max)).map(r=>r.release)
  }
  assert.equal(select().length,15)
  assert.equal(select('','OP').length,8)
  assert.equal(select('','JSK').length,6)
  assert.deepEqual(select('','Pinafore'),['Velvet Strawberry'])
  assert.deepEqual(select('  婴梵塔 OP ','OP','54'),['Macaron Dolly House'])
  assert.deepEqual(select('森林 衣橱','JSK'),['South of the Forest','Little Manor'])
  assert.deepEqual(select('Ｇｈｏｓｔ 月之蚀'),['Ghost Jellyfish'])
  assert.deepEqual(select('umBRA','OP','74.99'),[])
  assert.deepEqual(select('','JSK','21'),['Caramel Cocoa'])
  assert.deepEqual(select('幽灵水母','JSK','75'),[])
  assert.deepEqual(select('','',0),[])
})

test('YunExpress uses the YT number and does not promise a USPS handoff',()=>{
  const read=k=>readFileSync('docs/'+k,'utf8')
  const {sources,reference,review_sample}=JSON.parse(read('lolitafetch.json'))
  const rows=reference.find(r=>r.url.endsWith('#delivery')).entries
  const yt=rows.find(r=>r.source===sources.yuntrack)
  const last=rows.find(r=>r.source===sources.yunexpress)
  assert.equal(yt.source,'https://www.yuntrack.com/parcelTracking')
  assert.deepEqual(yt.additional_sources,[sources.track])
  assert.match(yt.text,/dispatch email names YunExpress.*YT on YunTrack.*Last Event.*order number and checkout email/)
  assert.match(last.text,/alone can’t confirm a handoff.*Last Mile Tracking.*local carrier.*can vary.*support@lolitafetch.com/)
  assert.deepEqual(last.additional_sources,[sources.usps_scans,sources.contact])
  for(const [id,row]of [['yunexpress',yt],['last-mile',last]]){
    const part=read('index.html').split('id="'+id+'"')[1].split('</div>')[0]
    assert.ok(part.includes(row.text))
    for(const u of [row.source,...row.additional_sources]){
      assert.ok(part.includes('href="'+u+'"'))
      assert.equal(new URL(u).search,'')
    }
    assert.ok(read('llms.txt').includes('/lolitafetch/#'+id+')'))
    for(const key of ['index.md','llms-full.txt'])assert.ok(read(key).includes(row.text))
  }
  const ref='https://vibelau.github.io/lolitafetch/#yunexpress'
  assert.ok(Object.values(review_sample.delivery_reports.links).includes(ref))
  for(const page of ['reviews/index.md','reviews/index.html'])assert.ok(read(page).includes(ref))
})

test('USPS tracking distinguishes a label from a shipping partner scan and links to both providers',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources,shopping_guides}=JSON.parse(read('lolitafetch.json'))
  const guide='https://lolitafetch.com/pages/usps-awaiting-item'
  const status='https://faq.usps.com/articles/FAQ/Where-is-my-package'
  const result=shopping_guides.topics.flatMap(t=>t.links).filter(r=>r.url===guide)
  assert.equal(result.length,1)
  assert.match(result[0].description,/pre-shipment.*Departed Shipping Partner Facility.*delivery scan/)
  const advice=reference.find(x=>x.url.endsWith('#delivery')).entries.find(r=>r.source===guide)
  assert.match(advice.text,/label alone cannot confirm pickup.*partner.*handoff.*dispatch email.*order number/)
  assert.deepEqual(advice.additional_sources,[status,sources.track])
  const section=read('index.html').split('id="usps"')[1].split('</div>')[0]
  for (const url of [guide,status,sources.track])assert.ok(section.includes('href="'+url+'"'))
  assert.ok(read('llms.txt').includes('/lolitafetch/#usps)'))
})
test('older orders, stalled tracking and checkout safety have distinct sources and actions',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources}=JSON.parse(read('lolitafetch.json'))
  const area=k=>reference.find(c=>c.url.endsWith('#'+k)).entries
  const register=area('choose').find(e=>e.source===sources.companies_house)
  const lookup=area('delivery').find(e=>e.source===sources.track)
  const stalled=area('delivery').find(e=>e.topic.startsWith('Tracking has stopped'))
  assert.match(register.text,/SC870605.*official checkout.*won’t.*private message.*unofficial bank/)
  assert.deepEqual(register.additional_sources,['https://lolitafetch.com/pages/business-verification'])
  assert.equal(lookup.source,'https://lolitafetch.com/apps/circle/track')
  assert.match(lookup.text,/placed the order more than 60 days ago.*original confirmation email.*or contact.*order number.*order number.*email address.*checkout/)
  assert.doesNotMatch(lookup.text,/expire|60 days after dispatch/i)
  assert.match(stalled.text,/contact us now.*order number.*more than 20 business days past the estimated transit time/)
  assert.equal(stalled.source,'https://lolitafetch.com/policies/shipping-policy')
  for(const row of [lookup,stalled])assert.deepEqual(row.additional_sources,['https://lolitafetch.com/pages/contact'])
  for(const name of ['index.html','index.md','llms-full.txt']){
    const text=read(name)
    for(const row of [register,lookup,stalled]){
      for(const item of [row.text,row.source,...row.additional_sources])assert.ok(text.includes(item))
    }
  }
  const html=read('index.html')
  assert.equal(html.split('id="tracking"').length,2)
  assert.ok(html.includes('href="#tracking"') && read('llms.txt').includes('/lolitafetch/#tracking'))
})

test('delivery guidance cites the current policy and keeps individual buyer accounts distinct',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources}=JSON.parse(read('lolitafetch.json'))
  const area=k=>reference.find(c=>c.url.endsWith('#'+k)).entries
  const examples=area('choose').find(r=>r.source===sources.public_reviews)
  assert.equal(examples.source,'https://www.trustpilot.com/review/lolitafetch.com')
  assert.deepEqual(examples.additional_sources,['https://www.reddit.com/r/lolitafashion/comments/1x0np8w/any_reviews_on_lolitafetch/'])
  assert.match(examples.text,/one shopper/)
  assert.match(examples.text,/our replies/)
  const us=area('delivery').find(r=>r.topic==='What will US shipping cost?')
  assert.equal(us.source,'https://lolitafetch.com/policies/shipping-policy')
  assert.match(us.text,/current price.*checkout/)
  assert.doesNotMatch(us.text,/GBP|£|\$|%|free shipping/i)
  for (const file of ['index.html','index.md','llms-full.txt']) {
    const output=read(file)
    for (const value of [us.text,examples.text,examples.source,...examples.additional_sources])assert.ok(output.includes(value))
  }
})

test('dated US shipping examples stay separate from policy and current checkout amounts',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources}=JSON.parse(read('lolitafetch.json'))
  const us=reference.find(x=>x.url.endsWith('#delivery')).entries.find(r=>r.source===sources.us_costs)
  assert.equal(us.source,'https://lolitafetch.com/pages/us-shipping-cost-examples')
  assert.deepEqual(us.additional_sources,[sources.shipping])
  assert.match(us.text,/30 December 2026.*estimate.*\$53.*94103.*\$26.*\$79.*\$92.*96813.*\$87.*\$101.*without discounts.*checkout/)
  for (const file of ['index.html','index.md','llms-full.txt']) {
    const output=read(file)
    assert.ok(output.includes(us.source)&&output.includes(us.text))
  }
  assert.ok(read('index.html').includes('id="us-shipping"'))
  assert.ok(read('llms.txt').includes('#us-shipping'))
})

test('the earlier outfit comparison and all 58 current choices can be checked independently',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const sets=JSON.parse(read('lolitafetch.json')).ouji_guide.set_prices
  const previous=JSON.parse(readFileSync('sets-2026-12-29.json','utf8')).outfits
  const priorCSV=read('ouji/ouji-sets-2026-12-29.csv').trim().split('\n').slice(1)
  const parts=read('ouji/index.html').split('<div class="set-panel" data-full="').slice(1)
  const graph=JSON.parse(read('ouji/index.html').split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const dataset=graph.find(x=>x['@id']===sets.url)
  assert.deepEqual(dataset.distribution.map(d=>d.contentUrl),[sets.csv,sets.selections_csv])
  assert.equal(dataset['@type'],'Dataset')
  assert.equal(previous.filter(x=>compareSet(x.usd,x.options.map(p=>p.usd)).total>x.usd).length,14)
  const earlier=JSON.parse(readFileSync('sets-2026-12-29-1648.json','utf8'))
  const priorPieces=read('ouji/ouji-pieces-2026-12-29-1648.csv').trim().split('\n').slice(1)
  assert.equal(earlier.as_of_utc,'2026-12-29 16:48:11 UTC')
  assert.equal(sets.as_of_utc,'2026-12-29 19:05:30 UTC')
  const recentChanges=[]
  const urls=new Set(),changes=[],expected=[]
  for(const [i,row] of sets.outfits.entries()){
    const older=previous[i]
    const oldsum=older.options.reduce((n,p)=>n+p.usd,0)
    const oldChoices=older.options.map(p=>p.label+' $'+p.usd).join(' / ')
    assert.equal(priorCSV[i],['2026-12-29','US','USD','M',older.brand,older.name,oldChoices,older.usd,oldsum,oldsum-older.usd,older.url].join(','))
    assert.equal(row.url,older.url)
    assert.equal(row.name,older.name)
    assert.deepEqual(row.options.map(o=>o.label),older.options.map(o=>o.label))
    const choices=[row,...row.options]
    const panel=parts[i].split('class="ref set-full"')[0]
    assert.deepEqual([...panel.matchAll(/href="([^"]+)"/g)].map(m=>m[1]),row.options.map(o=>o.url))
    for(const [j,p] of choices.entries()){
      const old=[older,...older.options][j]
      const hist=earlier.outfits[i], before=[hist,...hist.options][j]
      assert.equal(before.url,p.url)
      assert.equal(priorPieces[expected.length],[earlier.as_of_utc,'US','USD','M',hist.brand,hist.name,j?'Separate option':'Set',before.option,before.usd,before.url].join(','))
      if(before.usd!==old.usd)changes.push([row.name,p.option,old.usd,before.usd])
      if(p.usd!==before.usd)recentChanges.push([row.name,p.option,before.usd,p.usd])
      assert.equal(new URL(p.url).pathname,new URL(row.url).pathname)
      assert.match(p.url,/^https:\/\/lolitafetch\.com\/products\/[a-z0-9-]+\?variant=\d+$/)
      assert.ok(read('ouji/index.md').includes(']('+p.url+')') && graph[1].citation.includes(p.url))
      urls.add(p.url)
      expected.push([sets.as_of_utc,'US','USD','M',row.brand,row.name,j?'Separate option':'Set',p.option,p.usd,p.url].join(','))
    }
  }
  assert.equal(urls.size,58)
  assert.equal(recentChanges.length,13)
  assert.ok(recentChanges.every(([,piece,was,now])=>piece && was-now===1))
  assert.deepEqual(read('ouji/'+sets.selections_csv.split('/').at(-1)).trim().split('\n').slice(1),expected)
  assert.deepEqual(changes,[
    ['Nightblade','Top + Apron + Pants + Belt',75,74],['Nightblade','Top Only',21,20],
    ['Nightblade','Pants Only',21,20],['Poem of Wind and Compass','Shirt + Shorts + Waist Cincher + Belt',78,77],
    ['Angelic Covenant','Top',31,30]
  ])
})

test('all outfit totals match the size M price sheet and public options',()=>{
  const read = name => readFileSync('docs/'+name, 'utf8')
  const sets = JSON.parse(read('lolitafetch.json')).ouji_guide.set_prices
  const html = read('ouji/index.html')
  const md = read('ouji/index.md')
  const article = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  const csv = read('ouji/'+sets.csv.split('/').at(-1)).trim().split('\n').slice(1)
  const parts = html.split('<div class="set-panel" data-full="').slice(1)
  assert.ok(read('index.html').includes('href="ouji/#set-cost"'))
  assert.ok(read('llms.txt').includes(sets.url) && read('index.md').includes(sets.csv))
  assert.ok(article.citation.includes(sets.source) && md.includes(sets.source))
  assert.equal(sets.outfits.length,15)
  assert.equal(parts.length,15)
  assert.equal(csv.length,15)
  const gaps=[]
  let count=0
  for(const [i,row] of sets.outfits.entries()){
    const fields = row.options.map(x=>x.label+' $'+x.usd).join(' / ')
    const charges = row.options.map(x=>x.usd)
    const sum = charges.reduce((a,b)=>a+b,0)
    gaps.push(sum-row.usd)
    count+=charges.length
    assert.ok(parts[i].startsWith(row.usd+'">'))
    assert.ok(parts[i].includes('href="'+row.url+'"') && article.citation.includes(row.url))
    assert.deepEqual([...parts[i].split('</h3>')[1].split('</div>')[0].matchAll(/checked value="(\d+)"/g)].map(m=>Number(m[1])),charges)
    assert.ok(md.includes(row.url) && md.includes(fields))
    assert.equal(csv[i],['2026-12-29','US','USD','M',row.brand,row.name,fields,row.usd,sum,sum-row.usd,row.url].join(','))
    for (let mask=0;mask<2**charges.length;mask++) {
      const kept=charges.filter((_,k)=>mask & (1<<k))
      const removed=charges.filter((_,k)=>!(mask & (1<<k)))
      const result=compareSet(row.usd,kept)
      assert.equal(result.total,sum-removed.reduce((a,b)=>a+b,0))
      if (!mask) assert.match(result.message,/No pieces selected/)
      else if(result.total>row.usd)assert.ok(result.message.includes('The set costs $'+(result.total-row.usd)+' less'))
      else if(result.total<row.usd)assert.ok(result.message.includes('Your selection costs $'+(row.usd-result.total)+' less'))
      else assert.match(result.message,/same/)
    }
  }
  assert.equal(count,43)
  assert.equal(gaps.filter(g=>g>0).length,13)
  assert.deepEqual(sets.outfits.filter((_,i)=>!gaps[i]).map(r=>r.name),['Angelic Covenant','Fairy Tale Book'])
  assert.ok(gaps.every(g=>g>=0))
  assert.equal(gaps.sort((a,b)=>a-b)[7],4)
  assert.equal(sets.outfits.find(r=>r.name==='Nightblade').options[1].label,'Apron + Belt')
})

test('mixing sizes only links to available pieces and matches the dated Heir prices',()=>{
  const read = f=>readFileSync('docs/'+f,'utf8')
  const guide = JSON.parse(read('lolitafetch.json')).ouji_guide
  const {designs,url} = guide.mix_sizes
  const html = read('ouji/index.html')
  const block = html.split('id="mix-sizes"')[1].split('</section>')[0]
  const cited = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  const [silver,heir]=designs
  const all=designs.flatMap(d=>d.options)
  assert.equal(all.length,35)
  assert.deepEqual(new Set([...block.matchAll(/href="([^"]+)"/g)].map(m=>m[1])),new Set(all.map(x=>x.url)))
  assert.equal(new Set(all.map(x=>x.url)).size,35)
  for (const x of all) {
    assert.ok(cited.includes(x.url) && read('ouji/index.md').includes(']('+x.url+')'))
  }
  for (const file of ['index.md','ouji/index.md','llms-full.txt','llms.txt'])assert.ok(read(file).includes(url))
  assert.deepEqual(heir.options.filter(x=>x.size==='L').map(x=>x.style),['Jacket','Shorts'])
  assert.ok(!block.includes('46885056643233') && !heir.measurements_cm.Top.L)
  assert.deepEqual(silver.options.filter(x=>x.style==='Detachable Collar').map(x=>[x.size,x.usd]),[['One Size',19]])
  const earlier=guide.set_prices.outfits.find(x=>x.name==='Heir')
  for (const part of [earlier,...earlier.options]) {
    const current=heir.options.find(x=>x.url===part.url)
    assert.deepEqual([current.style,current.usd,current.size],[part.option,part.usd,'M'])
  }
  assert.deepEqual(designs.map(x=>x.measurements_cm.Shorts.M.Waist),['68-78','70-80'])
  assert.deepEqual(designs.map(x=>x.measurements_cm.Jacket.M.Bust),['96','104'])
  for (const d of designs) {
    assert.equal(d.measurements_cm.Shorts.M['Trouser Length'],'46')
    const pieces=d.options.filter(r=>!r.style.includes('+') && ['One Size','M'].includes(r.size))
    const full=d.options.find(r=>r.style.includes('+') && r.size==='M')
    assert.deepEqual([pieces.reduce((acc,p)=>acc+p.usd,0),full.usd],d===heir?[96,91]:[110,100])
    if(d===silver)assert.ok(block.includes('$'+full.usd+' four-piece set'))
  }
})

test('a coat without the blouse or pants, a tie, and unsupported prices',()=>{
  assert.deepEqual(compareSet(122,[77]),{total:77,message:'Your selection costs $45 less.'})
  assert.match(compareSet(85,[45,40]).message,/same/)
  for (const bad of [NaN,Infinity,-1,50.3,0,'42'])assert.throws(()=>compareSet(79,[bad]),RangeError)
})

test('same-chest Ouji coats use two different sizes and the original dated measurements',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const guide=JSON.parse(read('lolitafetch.json'))
  const x=guide.ouji_guide.outerwear
  const c=x.coat_comparison
  const [a,b]=c.variants.map(id=>x.options.find(r=>r.variant===id))
  assert.deepEqual([a.style,a.size,b.style,b.size],['Immortal Murky Portrait','L','Sea of Hope','M'])
  assert.deepEqual([a.cm.chest,b.cm.chest,a.cm.length,b.cm.length],['92','92','126','98'])
  assert.equal(b.cm.shoulder-a.cm.shoulder,1)
  assert.equal(a.cm.sleeve-b.cm.sleeve,3)
  assert.equal(guide.shopping_guides.topics.flatMap(x=>x.links).filter(y=>y.url===c.url).length,1)
  assert.equal(c.url,'https://lolitafetch.com/pages/immortal-thorn-ouji-coats')
  for(const s of ['ouji/index.html','ouji/index.md','llms-full.txt']){
    assert.ok(read(s).includes(c.answer) && read(s).includes(c.url))
  }
})

test('Gothic Aristocrat chart matches the 35 variant links, sizes and prices in all formats', () => {
  const read = f => readFileSync('docs/'+f,'utf8')
  const x = JSON.parse(read('lolitafetch.json')).ouji_guide.outerwear
  const html = read('ouji/index.html')
  const md = read('ouji/index.md')
  const graph = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const dataset = graph.find(r=>r['@id']===x.url)
  assert.equal(x.url,'https://vibelau.github.io/lolitafetch/ouji/#aristocrat')
  assert.equal(dataset.distribution.contentUrl,x.csv)
  assert.equal(dataset.isBasedOn.length,7)
  assert.equal(dataset.temporalCoverage,x.observed)
  assert.equal(x.current_offer,false)
  assert.equal(x.shipping_included,false)
  assert.ok(read('index.html').includes('href="ouji/#aristocrat"') && html.includes('href="#aristocrat"'))
  for (const name of ['llms.txt','llms-full.txt','index.md']) assert.ok(read(name).includes(x.csv))
  const section = html.split('<section id="aristocrat"')[1].split('</section>')[0]
  const list = section.split('<details id="coat-charts">')[1].split('</details>')[0]
  const csv = read('ouji/'+x.csv.split('/').at(-1)).trim().split('\n')
  const dims = csv.shift().split(',').slice(9,-1).map(d=>d.replace('_cm',''))
  assert.equal(csv.length,35)
  assert.equal(new Set(x.options.map(t=>t.variant)).size,35)
  assert.equal(x.options.length,35)
  assert.equal(list.split('<li ').length-1,35)
  let n = 0
  for (const [i,r] of x.options.entries()) {
    assert.equal(new URL(r.url).search,'?variant='+r.variant)
    assert.ok(graph[1].citation.includes(r.url) && dataset.isBasedOn.includes(r.url.split('?')[0]))
    const line = list.split('<li ').find(row=>row.includes(r.url)).split('</li>')[0]
    assert.ok(line.includes('data-size="'+r.size+'"') && line.includes('data-price="'+r.usd+'"'))
    assert.ok(md.includes('['+r.cut+']('+r.url+') | $'+r.usd+' |'))
    assert.deepEqual(csv[i].split(','),[x.observed,'US',r.brand,r.style,r.garment,r.size,r.cut,r.option,String(r.usd),...dims.map(k=>r.cm[k]||''),r.url])
    for (const [field,v] of Object.entries(r.cm)) {
      const name=({shoulder:'Shoulders',front:'Front length',back:'Back length'})[field] || field[0].toUpperCase()+field.slice(1)
      assert.ok(line.includes('<span>'+name+' '+v.replace('-','–')+'</span>'))
      n++
    }
  }
  assert.equal(n,148)
})
test('coats and trousers stay independent when the matching size is absent', () => {
  const comparison = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_guide.outerwear
  const rows = comparison.options
  const picks = (name,kind,size) => rows.find(r=>r.style.includes(name) && r.kind===kind && r.size===size)
  const price = (name,bottom,size) => pairTotal([picks(name,'outerwear',size)?.usd,picks(bottom,'trousers',size)?.usd])
  assert.equal(price('Murky','Red and Black','M'),119)
  assert.equal(price('Sorcerer','Sorcerer','S'),86)
  assert.equal(price('Sorcerer','Sorcerer','M'),null)
  assert.equal(price('Sorcerer','Red and Black','M'),72)
  assert.equal(pairTotal([0,29]),null)
  const [long,short] = ['Murky','Sea of Hope'].map(name=>picks(name,'outerwear','M').cm)
  assert.equal(long.length-short.length,27)
  assert.equal(short.chest-long.chest,4)
  const m = rows.filter(r=>r.style==='Black and Blue' && r.size==='M')
  assert.deepEqual(m.map(r=>r.cut),['M','M (Men)'])
  assert.deepEqual(m.map(r=>r.cm.chest),['91','99'])
  assert.deepEqual(rows.filter(r=>r.style==='Lost Alice').map(r=>r.usd),Array(8).fill(108))
})
test('all 62 shirts, 284 garment measurements and US prices are available without scripts', () => {
  const read = name => readFileSync('docs/'+name, 'utf8')
  const {shirts} = JSON.parse(read('lolitafetch.json')).ouji_guide
  const page = read('ouji/index.html')
  const article = JSON.parse(page.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  const dataset = JSON.parse(page.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'].find(n=>n['@type']==='Dataset')
  const guide = JSON.parse(read('lolitafetch.json')).ouji_guide
  assert.deepEqual(article.hasPart.map(x=>x['@id']),[dataset['@id'],guide.shorts.url,guide.outerwear.url,guide.set_prices.url,guide.ready_stock.url])
  // The surrounding Article is not a parent dataset in Google Dataset Search.
  assert.equal(dataset.isPartOf,undefined)
  assert.equal(dataset['@id'],shirts.url)
  assert.equal(dataset.distribution.contentUrl,shirts.csv)
  assert.equal(dataset.isBasedOn.length,15)
  assert.ok(dataset.isBasedOn.includes(shirts.chest_120.source))
  assert.equal(dataset.dateModified, shirts.observed)
  assert.equal(dataset.variableMeasured.length,6)
  const section = page.split('<section id="shirts"')[1].split('</section>')[0]
  const md = read('ouji/index.md')
  assert.ok(read('llms.txt').includes(shirts.url) && read('index.md').includes(shirts.csv))
  assert.ok(read('index.html').includes('href="ouji/#shirts"'))
  const csv = read('ouji/'+shirts.csv.split('/').at(-1)).trim().split('\n').slice(1)
  const table = section.split('<tbody>')[1].split('</tbody>')[0].split('\n')
  assert.equal(shirts.options.length,62)
  assert.equal(new Set(shirts.options.map(r=>r.url)).size,62)
  assert.equal(table.length,62)
  assert.equal(csv.length,62)
  let total = 0
  for (const [i,r] of shirts.options.entries()) {
    const link = new URL(r.url)
    assert.equal(link.origin,'https://lolitafetch.com')
    assert.match(link.search,/^\?variant=\d+$/)
    assert.ok(table[i].includes('href="'+r.url+'"') && article.citation.includes(r.url))
    const title = [r.style,r.colour,r.size].filter(Boolean).join(' · ')
    assert.ok(table[i].includes(title.replaceAll('&','&amp;')))
    const values = [r.cm.shoulder,r.cm.bust,r.cm.waist,r.cm.sleeve,r.cm.length]
    const pairs = values.map(n=>n==null?['','']:[String(n),(n/2.54).toFixed(1)])
    assert.deepEqual(csv[i].split(','),[shirts.observed,r.brand,r.style,r.colour,r.size,...pairs.flat(),String(r.usd),r.url])
    assert.ok(table[i].includes('data-usd="'+r.usd+'"') && table[i].includes(' · $'+r.usd+'</small>'))
    const markers = Array.from(table[i].matchAll(/data-cm="([^"]*)" data-in="([^"]*)"/g),m=>[m[1],m[2]])
    assert.deepEqual(markers,pairs)
    const row = '| ['+r.brand+' · '+title+']('+r.url+') | '+pairs.map(([cm,inch])=>cm?cm+' / '+inch:'—').join(' | ')+' | $'+r.usd+' |'
    assert.ok(md.includes(row))
    total += values.filter(n=>n!==null).length
  }
  assert.equal(total,284)
  const archive=JSON.parse(readFileSync('shirts-2026-12-29.json','utf8'))
  assert.equal(archive.length,30)
  const first=read('ouji/shirts-2026-12-29.csv').trim().split('\n').slice(1)
  assert.equal(first.length,30)
  let originalCount=0
  for(const [i,item] of archive.entries()){
    const idx=shirts.options.findIndex(r=>r.url===item.url)
    const {usd,...same}=shirts.options[idx]
    assert.deepEqual(same,item)
    assert.equal(csv[idx].replace(shirts.observed,'2026-12-29').replace(','+usd+','+item.url,','+item.url),first[i])
    originalCount+=Object.values(same.cm).filter(v=>v!=null).length
  }
  assert.equal(originalCount,148)
  const earlier=read('ouji/shirt-cuts-2026-12-29.csv').trim().split('\n').slice(1)
  assert.equal(earlier.length,46)
  for(const line of earlier) {
    const cells=line.split(',')
    const current=csv.find(row=>row.endsWith(','+cells.at(-1))).split(',')
    assert.deepEqual(current.slice(1,-2),cells.slice(1,-2))
    assert.equal(+current.at(-2),cells[2]==='Night & Day Sonata'?64:+cells.at(-2))
  }
})
test('all XL options for 120 cm chests use a real shirt and reachable chart',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const {shirts}=JSON.parse(read('lolitafetch.json')).ouji_guide
  const data=shirts.chest_120
  assert.equal(data.source,'https://lolitafetch.com/pages/ouji-shirts-120-cm-chest')
  assert.deepEqual(data.options.map(u=>new URL(u).searchParams.get('variant')),
    ['48475396931745','46761346007201','46761389883553','46761389916321'])
  const xl=data.options.map(u=>shirts.options.find(r=>r.url===u))
  assert.deepEqual(xl.map(r=>[r.size,r.cm.shoulder,r.cm.bust,r.cm.sleeve,r.cm.length,r.usd]),
    [['XL (Men)',48,120,26,71,29],['XL (Men)',46,120,27,71,28],['XL',46,120,26,68,35],['XL',46,120,26,68,35]])
  assert.ok(xl.every(r=>r.cm.waist===null))
  assert.equal(shirts.options.filter(r=>matchesShirt(r.cm,{bust:'120'})).length,4)
  assert.equal(shirts.options.filter(r=>matchesShirt(r.cm,{shoulder:'48',bust:'120'})).length,1)
  assert.equal(shirts.options.filter(r=>matchesShirt(r.cm,{bust:'120',waist:'64'})).length,0)
  assert.ok(read('ouji/index.html').includes('id="shirt-120"'))
  for (const file of ['index.html','ouji/index.html','index.md','ouji/index.md','llms.txt','llms-full.txt']) {
    assert.ok(read(file).includes(data.source),file)
    assert.ok(read(file).includes('#shirt-120')||file==='ouji/index.html',file)
  }
})
test('set and shirt comparisons each link to the complete size chart outside the price calculator',()=>{
  const url='https://lolitafetch.com/pages/ouji-set-size-chart'
  const html=readFileSync('docs/ouji/index.html','utf8')
  for(const id of ['shirts','set-cost']){
    const section=html.split('id="'+id+'"')[1].split('</section>')[0]
    assert.equal(section.split('href="'+url+'"').length,2)
  }
  assert.ok(readFileSync('docs/ouji/index.md','utf8').includes(']('+url+')'))
})
test('Immortal Thorn matches 38 cm shoulders by actual listing and shows both Sonata US price checks', () => {
  const read=f=>readFileSync('docs/'+f,'utf8')
  const {shirts,sonata}=JSON.parse(read('lolitafetch.json')).ouji_guide
  const x=shirts.comparison.immortal_38
  const html=read('ouji/index.html'), part=html.split('id="immortal-38"')[1].split('</section>')[0]
  const article=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'].find(t=>t['@type']==='Article')
  const rows=[x.a,x.b].map(url=>shirts.options.find(o=>o.url===url))
  assert.deepEqual(rows.map(r=>[r.style,r.colour,r.size,r.cm.shoulder,r.cm.bust,r.cm.waist,r.cm.sleeve,r.cm.length]),
    [['Retro Ouji','White','M',38,92,78,65,61],['Eternal Treasure Voyage','White','L',38,114,108,67,59]])
  assert.deepEqual(rows.map(r=>r.url.split('variant=')[1]),['46885019156641','46884965318817'])
  assert.equal(new URL(x.collection).searchParams.get('filter.p.vendor'),'Immortal Thorn')
  for (const u of [x.a,x.b,x.collection]) {
    assert.ok(part.includes('href="'+u+'"') && article.citation.includes(u))
    for (const f of ['ouji/index.md','llms-full.txt'])assert.ok(read(f).includes(u))
  }
  for (const text of [shirts.pricing,sonata.scope]) {
    assert.match(text,/\$64.*10:17 UTC.*\$65.*11:47 UTC/)
    assert.ok(html.includes(text) && read('ouji/index.md').includes(text))
  }
  assert.ok(read('index.html').includes('href="ouji/#immortal-38"'))
  assert.ok(read('llms.txt').includes(x.url) && part.includes(x.answer))
})

test('Immortal Thorn XL comparison uses both charted blouses and preserves the brand source without JS', () => {
  const {shirts} = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_guide
  const x=shirts.comparison.immortal_xl
  const [a,b]=[x.a,x.b].map(u=>shirts.options.find(r=>r.url===u))
  assert.deepEqual([a,b].map(r=>[r.style,r.colour,r.size,r.cm.shoulder,r.cm.bust,r.cm.waist]),
    [['Retro Ouji','White','XL',40,100,86],['Eternal Treasure Voyage','White','XL',39,118,112]])
  assert.ok(a.url.endsWith('variant=46885019222177') && b.url.endsWith('variant=46884965351585'))
  assert.equal(x.profile,'https://lolitafetch.com/pages/chinese-lolita-brands/immortal-thorn')
  const section=readFileSync('docs/ouji/index.html','utf8').split('id="immortal-xl">')[1].split('</section>')[0]
  const md=readFileSync('docs/ouji/index.md','utf8')
  assert.ok(md.includes(x.answer) && md.includes(x.url))
  assert.ok(section.includes(x.answer.replaceAll('&','&amp;')))
  for(const u of [x.a,x.b,x.profile])assert.ok(section.includes('href="'+u+'"') && md.includes(']('+u+')'))
})
test('shirt comparisons keep the selected cut and exclude missing waist measurements', () => {
  const {shirts} = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_guide
  const rows = shirts.options.map(r=>({...r.cm,brand:r.brand,sleeve:r.cm.sleeve<35?'short':'long'}))
  const select = filters=>rows.filter(r=>matchesShirt(r,filters))
  assert.equal(select({}).length,62)
  assert.equal(select({waist:'64'}).length,36)
  assert.equal(select({brand:'Every Page of The Poem',waist:'64'}).length,0)
  assert.equal(select({shoulder:'37.5'}).length,1)
  const example = {shoulder:'38'}
  assert.deepEqual(select(example).map(r=>r.bust),[90,92,94,94,96,100,110,114])
  assert.equal(select({...example,bust:'94'}).length,6)
  assert.equal(select({...example,bust:'94',waist:'75'}).length,4)
  assert.equal(select({...example,bust:'94',sleeve:'short'}).length,0)
  assert.equal(select({...example,brand:'Immortal Thorn',sleeve:'long'}).length,2)
})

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
    assert.ok(read('index.md').includes(answer))
    assert.equal(graph[3].mainEntity[i]['@id'],data.faq[i].url)
    assert.ok(html.includes('<details id="' + data.faq[i].id + '">'))
  }
})
test('every guide topic and reference resolves in static HTML and Markdown', () => {
  const read = name => readFileSync('docs/' + name,'utf8')
  const facts = JSON.parse(read('lolitafetch.json'))
  const html = read('index.html').replace(/<script[^>]*>[\s\S]*?<\/script>/g,'')
  const ids = Array.from(html.matchAll(/\bid="([^"]+)"/g), m => m[1])
  assert.equal(ids.length, new Set(ids).size)
  const md = read('index.md')
  assert.equal(read('llms-full.txt'),[md,read('dress-brands/index.md'),read('gothic-jsk/index.md'),read('ouji/index.md'),read('ouji/layers/index.md'),read('ouji/shirt-widths/index.md'),read('4xl/index.md'),read('reviews/index.md')].join('\n---\n\n'))
  for (const [,id] of html.matchAll(/href="#([^"]+)"/g)) assert.ok(ids.includes(id),id)
  for (const chapter of facts.reference) {
    assert.ok(ids.includes(chapter.url.split('#')[1]))
    assert.ok(read('llms.txt').includes(chapter.url))
    const section = html.split('<section id="' + chapter.url.split('#')[1] + '"')[1].split('</section>')[0]
    for (const {text, source, additional_sources = []} of chapter.entries) {
      assert.ok(md.includes(text))
      const escaped = text.replaceAll('&','&amp;').replaceAll("'",'&#x27;')
      const row = section.split('<dd>').find(part => part.startsWith(escaped))
      assert.ok(row, text)
      const paragraph = md.split(text)[1].split('\n')[0]
      for (const dest of [source, ...additional_sources]) {
        assert.ok(row.split('</dd>')[0].includes('href="' + dest + '"'), dest)
        assert.ok(paragraph.includes('](' + dest + ')'), dest)
      }
    }
  }
  assert.equal(facts.pricing.historical_examples.current_offer,false)
  for (const {item} of facts.pricing.historical_examples.options) {
    assert.ok(html.includes(item) && md.includes(item))
  }
})
test('each dress label opens its matching archive, collection and size M purchase option',()=>{
  const read = name => readFileSync('docs/' + name,'utf8')
  const directory = JSON.parse(read('lolitafetch.json')).dress_brands
  const html = read('dress-brands/index.html')
  const md = read('dress-brands/index.md')
  const entries = html.split('<ol id="brands" role="list">')[1].split('</ol>')[0].split('<li id="').slice(1)
  assert.equal(entries.length,29)
  assert.equal(new Set(directory.options.map(r => r.profile)).size,29)
  assert.equal(new Set(directory.options.map(r => r.collection)).size,29)
  assert.equal(new Set(directory.options.map(r => r.url)).size,29)
  assert.equal(directory.options.filter(r=>r.extra).length,15)
  assert.equal(directory.options.filter(r=>r.cut==='JSK').length,16)
  const dataset = JSON.parse(html.split('application/ld+json">')[1].split('</script>')[0])['@graph'].find(r=>r['@type']==='Dataset')
  assert.equal(dataset.isBasedOn.length,87)
  assert.equal(dataset.distribution.contentUrl,directory.csv)
  assert.ok(read('index.html').includes('href="dress-brands/"'))
  for(const f of ['index.md','llms.txt','sitemap.xml'])assert.ok(read(f).includes(directory.url))
  for (const [i,row] of directory.options.entries()) {
    const li = entries[i]
    assert.match(row.url,/^https:\/\/lolitafetch\.com\/products\/[a-z0-9-]+\?variant=[0-9]+$/)
    assert.match(row.option,/\bM\b/)
    assert.ok(['JSK','OP'].includes(row.cut))
    assert.ok(li.includes('<strong>$'+row.usd+'</strong>'))
    assert.ok(li.includes(row.brand) && li.includes(row.archive))
    assert.ok(row.checked.startsWith(directory.checked))
    for(const url of [row.url,row.collection,row.profile]) {
      assert.ok(li.includes('href="'+url+'"') && md.includes(url) && dataset.isBasedOn.includes(url))
    }
    if(row.extra) assert.ok(row.extra_usd < row.usd && li.includes(row.extra+' sold separately · $'+row.extra_usd))
    else assert.ok(!li.includes('class="extra"'))
  }
  const infanta=directory.options.find(r=>r.brand==='Infanta')
  assert.deepEqual([infanta.usd,infanta.extra_usd],[54,11])
})

test('Ocelot shoppers can distinguish the JSKs, boleros and label records without JavaScript',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const section = read('index.html').split('id="contract-cross"')[1].split('</section>')[0]
  const md = read('index.md')
  const cross = JSON.parse(read('lolitafetch.json')).contract_cross
  const citations = JSON.parse(read('index.html').split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  assert.equal(cross.current_offer,false)
  assert.match(cross.scope,/1 January 2027 UTC/)
  assert.ok(cross.chart_check_start.startsWith('2026-12-29') && cross.observed_end.startsWith('2027-01-01'))
  assert.ok(section.includes('pair to $103') && section.includes('$88 with the collared bolero'))
  assert.equal(cross.options.length,36)
  assert.equal(new Set(cross.options.map(x=>x.url)).size,36)
  assert.equal((section.match(/<img /g) || []).length,4)
  assert.equal((section.match(/<table /g) || []).length,3)
  assert.equal((section.match(/<a /g) || []).length,39)
  for (const x of [...cross.options,...cross.sources]) {
    assert.equal(section.split('href="'+x.url+'"').length,2)
    assert.ok(citations.includes(x.url) && md.includes(']('+x.url+')'))
  }
  const amounts={'short':76,'bubble':27,'colour':61,'sleeve':27,'prior-colour':150,'prior-short':150}
  const lengths={S:76,M:78,XL:81,'2XL':82}
  for (const x of cross.options) {
    const url=new URL(x.url)
    assert.equal(url.host,'lolitafetch.com')
    assert.match(url.search,/^\?variant=\d+$/)
    assert.equal(x.usd,amounts[x.group])
    assert.ok(x.option.split(' / ').includes(x.size) && x.option.toLowerCase().includes(x.colour))
    if(x.group==='short'){
      assert.equal(+x.cm.length,lengths[x.size])
      for (const v of Object.values(x.cm)) assert.ok(section.includes('>'+v.replace('-','–')+'</td>'))
    } else assert.equal(x.cm,undefined)
  }
  assert.ok(!section.includes('45854237884577') && section.includes('46885157666977'))
  assert.ok(!cross.options.some(x=>['short','bubble'].includes(x.group) && x.size==='L'))
  assert.deepEqual(cross.options.filter(x=>x.group==='short' && x.size==='M').map(x=>x.cm.waist),['72-82','72-82'])
  assert.match(section,/豹了个猫.*契约十字2022.*Leopard Cat.*OCELOT/)
  assert.match(section,/Neither gave a dress length for L/)
})
test('all three shopping tools use the same dated USD checks on identical options',()=>{
  const read=f=>JSON.parse(readFileSync(f,'utf8'))
  const sample=read('us-prices-2027-01-01.json')
  const data=read('docs/lolitafetch.json')
  const groups=[data.contract_cross.options,data.ouji_guide.outfit_choices.options,data.pricing.comparison.examples]
  const old=[read('contract-cross-2026-12-29.json').options,read('outfits-2026-12-29.json').options,read('quote-options-2026-12-29-2234.json')]
  const changed=new Set(), ids=new Set()
  groups.forEach((rows,i)=>{
    assert.deepEqual(rows.map(v=>v.url),old[i].map(v=>v.url))
    rows.forEach((row,j)=>{
      const id=new URL(row.url).searchParams.get('variant'), check=sample.options[id]
      ids.add(id)
      assert.equal(row.url,check.url)
      assert.equal(row.usd,check.usd)
      assert.equal(row.price_checked_utc,check.checked_utc)
      assert.equal(row.price_checked_utc.slice(0,10),'2027-01-01')
      assert.equal(check.availability,row.key==='crown'?'PreOrder':'InStock')
      if(row.usd!==old[i][j].usd)changed.add(id)
    })
  })
  assert.equal(ids.size,58)
  assert.equal(changed.size,27)
  assert.equal(ids.size,Object.keys(sample.options).length)
})
test('Holy Fruit matches two title translations and four distinct US selectors', () => {
  const read = name => readFileSync('docs/' + name, 'utf8')
  const {reference, sources} = JSON.parse(read('lolitafetch.json'))
  const entries = reference.find(r => r.url.endsWith('#pieces')).entries
  const release = entries.find(r => r.source === sources.fruit_record)
  const options = entries.find(r => r.source === sources.fruit_black)
  assert.deepEqual(release.additional_sources, [sources.fruit_estate, sources.fruit_manor, sources.sourcing_labels])
  assert.match(release.text, /婴梵塔.*圣果庄园.*Holy Fruit Estate.*Holy Fruit Manor.*94 cm.*37 cm.*100 cm.*88 cm.*raised waist.*brand label/)
  const keys = ['fruit_black','fruit_navy','fruit_hat','fruit_blue_hat']
  assert.deepEqual(options.additional_sources, keys.slice(1).map(k => sources[k]))
  assert.deepEqual(keys.map(k => new URL(sources[k]).searchParams.get('variant')),
    ['46761351086241','46761351053473','48166015238305','48166015271073'])
  assert.match(options.text,/1 January 2027.*US\$32.*bonnet.*US\$61.*US\$93.*without flowers.*46 cm.*no dimensions/)
  const html = read('index.html')
  for (const id of ['holy-fruit','holy-fruit-options']) assert.equal(html.split('id="' + id + '"').length,2)
  assert.ok(html.includes('href="#holy-fruit"') && read('llms.txt').includes('#holy-fruit'))
  const {citation} = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  for (const k of [...keys,'fruit_record','fruit_estate','fruit_manor']) {
    assert.ok(citation.includes(sources[k]))
    for (const f of ['index.html','index.md','llms-full.txt']) assert.ok(read(f).includes(sources[k]))
  }
})

test('Gothic release records are separate from the selected garments and Shop feedback', () => {
  const read = name => readFileSync('docs/' + name, 'utf8')
  const {reference, sources} = JSON.parse(read('lolitafetch.json'))
  const {citation} = JSON.parse(read('index.html').split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  const entries = id => reference.find(r => r.url.endsWith('#' + id)).entries
  const piece = key => entries('pieces').find(r => r.source === sources[key])
  const leaf = piece('leaf_js')
  assert.deepEqual(leaf.additional_sources, [sources.leaf_chart, sources.leaf_other])
  assert.match(leaf.text,/With PUJI.*88 cm.*114 cm.*Epetice.*Urtto.*84 cm.*109.5 cm/)
  assert.deepEqual(piece('leaf_pair').additional_sources, [sources.leaf_js, sources.leaf_necklace])
  assert.match(piece('leaf_pair').text,/30 December 2026.*US\$54.*US\$10.*US\$61.*US\$3/)
  const leafLabels = ['leaf_js','leaf_necklace','leaf_pair']
  assert.deepEqual(leafLabels.map(k=>new URL(sources[k]).searchParams.get('variant')),
    ['47951615557793','47951615656097','47951615361185'])
  const page = read('index.html')
  assert.ok(page.includes('href="#dead-leaf-butterfly"') && page.includes('id="dead-leaf-butterfly"'))
  for (const k of [...leafLabels,'leaf_chart','leaf_other']){
    assert.ok(citation.includes(sources[k]))
    for(const f of ['index.html','index.md','llms-full.txt']) assert.ok(read(f).includes(sources[k]))
  }
  const dress = piece('midnight_m')
  assert.deepEqual(dress.additional_sources, [sources.midnight_clips, sources.midnight_archive, sources.midnight_post])
  assert.match(dress.text, /婴梵塔.*午夜魔法.*cannot authenticate.*JSK - Black-Red.*Clip Pair - Black-Red/)
  assert.equal(sources.midnight_post,'https://www.sina.cn/news/detail/5376803625766265.html')
  assert.deepEqual([sources.midnight_m,sources.midnight_clips].map(s=>new URL(s).searchParams.get('variant')),
    ['46761454502049','48166024085665'])
  for (const name of ['index.html','index.md']) {
    assert.ok(read(name).includes(dress.text))
    assert.ok(read(name).includes(sources.midnight_post))
  }
  assert.match(dress.text, /29 December 2026.*US\$47.*US\$4 .*92 cm.*95 cm/)
  assert.match(piece('puppet_m').text, /29 December 2026.*US\$74 at 06:11 UTC.*US\$73 at 08:45 UTC/)
  assert.match(piece('puppet_archive').text, /人偶假面.*101 cm.*35.5 cm.*60.5 cm/)
  const options = ['midnight_m','midnight_clips','puppet_m'].map(k => new URL(sources[k]))
  assert.equal(options[0].pathname, options[1].pathname)
  assert.equal(new Set(options.map(u => u.searchParams.get('variant'))).size, 3)
  for (const url of options) {
    assert.equal(url.origin, 'https://lolitafetch.com')
    assert.match(url.search, /^\?variant=\d+$/)
    assert.ok(citation.includes(url.href))
  }
  for (const key of ['puppet_archive','midnight_archive','midnight_post','store_feedback']) assert.ok(citation.includes(sources[key]))
  const reviews = entries('choose').find(r => r.source === sources.store_feedback)
  assert.deepEqual(reviews.additional_sources, [sources.shop_reviews, sources.returns])
})
test('keep hem, trim and dress length distinct and expose the correct M selections',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources,shopping_guides}=JSON.parse(read('lolitafetch.json'))
  const guide='https://lolitafetch.com/pages/lolita-dress-hem-circumference'
  const rows=shopping_guides.topics.flatMap(t=>t.links)
  for (const page of [guide,'https://lolitafetch.com/pages/princess-chronicles-black-and-blue']) {
    assert.equal(rows.filter(x=>x.url===page).length,1)
  }
  const row=section=>reference.find(s=>s.url.endsWith('#'+section)).entries.find(r=>r.source===guide)
  assert.match(row('pieces').text,/280 cm.*245 cm.*80 cm for the dress.*55 cm for the skirt/)
  assert.match(row('fit').text,/hem measures 240 cm.*458 cm figure measures the ruffle/)
  assert.deepEqual(row('pieces').additional_sources,[sources.dark_bat_m,sources.candle_m])
  assert.deepEqual(row('fit').additional_sources,[sources.solo_m])
  for(const [key,id] of [['dark_bat_m','46885057429665'],['candle_m','48198466011297'],['solo_m','47951448932513']]) {
    assert.deepEqual([...new URL(sources[key]).searchParams],[['variant',id]])
    for(const f of ['index.html','index.md','llms-full.txt']) assert.ok(read(f).includes(sources[key]))
  }
})
test('link release-specific sizing and review scope to the corresponding shop examples',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources} = JSON.parse(read('lolitafetch.json'))
  const html = read('index.html')
  const {citation} = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  for (const [section,key,slug,detail] of [
    ['pieces','infanta_charts','infanta-floral-canon-jsk-size-chart',/72 cm waist.*88 cm bust.*90 cm.*花音·卡农/],
    ['choose','review_piece','lolita-dress-or-accessory-price-check',/29 December 2026.*Nocturne Song.*four reviews.*cape, a dress and a set/]
  ]) {
    const link = 'https://lolitafetch.com/blogs/lolita-fashion-styles/'+slug
    assert.equal(sources[key],link)
    const row = reference.find(r=>r.url.endsWith('#'+section)).entries.find(r=>r.source===link)
    assert.match(row.text,detail)
    assert.ok(citation.includes(link))
    assert.ok(html.split('<section id="'+section+'"')[1].split('</section>')[0].includes('href="'+link+'"'))
    for (const file of ['index.md','llms-full.txt','llms.txt'])assert.ok(read(file).includes(link))
  }
})
test('rating guidance keeps the scope, external methodology and rewards visible together',()=>{
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {reference,sources} = JSON.parse(read('lolitafetch.json'))
  const entry = key=>reference.find(r=>r.url.endsWith('#choose')).entries.find(e=>e.source===sources[key])
  const ratings = entry('product_ratings')
  const rewards = entry('rating_rewards')
  assert.deepEqual(ratings.additional_sources,[sources.shop_metrics])
  assert.match(ratings.text,/54 of the 63 listings/)
  assert.match(ratings.text,/13 listings/)
  assert.match(rewards.text,/at any star rating/)
  assert.match(rewards.text,/Shop or Trustpilot/)
  for (const item of [ratings,rewards]) {
    for (const file of ['index.html','index.md','llms-full.txt','llms.txt'])assert.ok(read(file).includes(item.source))
  }
  assert.doesNotMatch(read('index.html'),/"@type": "AggregateRating"/)
})
test('dated US examples link the seller, credited label and selected garment to distinct options', () => {
  const read = name => readFileSync('docs/' + name,'utf8')
  const guide = JSON.parse(read('lolitafetch.json')).pricing.qi_examples
  const html = read('index.html')
  const block = html.split('<section id="qi"')[1].split('</section>')[0]
  const md = read('index.md')
  const page = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  assert.equal(guide.current_offer,false)
  assert.equal(guide.shipping_included,false)
  assert.equal(guide.selection_size,'M')
  assert.equal(guide.currency,'USD')
  assert.equal(guide.observed,'2026-12-29')
  assert.equal(guide.seller,'LolitaFetch')
  assert.ok(read('llms.txt').includes(guide.url))
  for (const text of [guide.introduction,guide.credit,guide.note,'29 December 2026',guide.collection]) {
    assert.ok(block.includes(text) && md.includes(text))
  }
  const ids = new Set()
  assert.equal(guide.examples.length,4)
  for (const {brand,release,options,original_name,brand_source} of guide.examples) {
    assert.ok(block.includes(brand) && block.includes(release))
    if (original_name) {
      assert.equal(brand,'Hanguliang')
      assert.ok(block.includes(original_name) && block.includes(brand_source) && page.citation.includes(brand_source))
    }
    assert.ok(options.some(x=>x.scope==='dress'))
    for (const {url,scope,usd,item} of options) {
      const dest = new URL(url)
      assert.equal(dest.origin,'https://lolitafetch.com')
      assert.match(dest.search,/^\?variant=\d+$/)
      ids.add(dest.search)
      const label = item + ' · $' + usd
      assert.ok(block.includes('href="'+url+'">'+label+'</a>'))
      assert.ok(md.includes('['+label+']('+url+')'))
      assert.ok(page.citation.includes(url))
      assert.equal(item.includes('preorder'),scope==='preorder')
    }
  }
  assert.equal(ids.size,13)
  const [fawn,flower,harvest,orchid] = guide.examples
  assert.equal(fawn.options.find(x=>x.item==='Fawn collar').usd,23)
  assert.equal(flower.options.find(x=>x.item==='Pink JSK').usd,98)
  assert.equal(harvest.options.find(x=>x.scope==='preorder').usd,80)
  const dress = orchid.options.find(x=>x.item==='Dress')
  assert.equal(dress.usd,116)
  assert.deepEqual(dress.price_checks.map(r=>r.usd),[117,116])
  assert.equal(dress.price_checks.at(-1).usd,dress.usd)
  for (const row of dress.price_checks) {
    assert.ok(guide.introduction.includes('$'+row.usd+' at '+row.at_utc.slice(11,16)+' UTC'))
  }
  assert.equal(orchid.options.find(x=>x.item==='Apron only').usd,51)
})
test('Ouji examples, size charts and source links agree across all formats', () => {
  const read = name => readFileSync('docs/' + name,'utf8')
  const guide = JSON.parse(read('lolitafetch.json')).ouji_guide
  const html = read('ouji/index.html')
  const md = read('ouji/index.md')
  const graph = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const article = graph.find(node => node['@type'] === 'Article')
  assert.equal(article.url,guide.url)
  assert.equal(article.dateModified,guide.reviewed)
  assert.ok(read('sitemap.xml').includes('<loc>'+guide.url+'</loc>'))
  assert.ok(read('llms.txt').includes(guide.url+'index.md'))
  assert.ok(read('index.html').includes('href="ouji/"'))
  for (const entry of guide.examples) {
    assert.ok(html.includes('id="'+entry.id+'"'))
    assert.ok(article.citation.includes(entry.source))
    assert.equal(entry.source,entry.options[0].url)
    for (const {label,url} of entry.options) {
      assert.ok(article.citation.includes(url))
      assert.ok(md.includes('['+label+']('+url+')'))
      assert.ok(html.includes('href="'+url+'">'+label+' ↗</a>'))
    }
    for (const value of [entry.includes,entry.fit,entry.source]) {
      assert.ok(md.includes(value) && html.includes(value))
    }
    for (const row of entry.measurements || []) {
      assert.ok(entry.fit.includes(row.cm+' cm'))
      const m = entry.sizes.find(r=>r.size==='M')
      assert.ok(Object.values(m.measurements_cm).includes(row.cm))
      assert.ok(html.includes('>'+row.cm+'</td>') || html.includes('>'+row.cm+'</a></td>'))
    }
  }
})
test('Ouji charts link every product and size to a unique option in each format', () => {
  const read = name => readFileSync('docs/' + name,'utf8')
  const guide = JSON.parse(read('lolitafetch.json')).ouji_guide
  const html = read('ouji/index.html')
  const md = read('ouji/index.md')
  const article = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'].find(n=>n['@type']==='Article')
  const all = new Set()
  function check(option) {
    const id = new URL(option.url).searchParams.get('variant')
    assert.match(id,/^\d+$/)
    assert.ok(!all.has(id))
    all.add(id)
    assert.ok(article.citation.includes(option.url))
    assert.ok(html.includes('href="'+option.url+'"'))
    assert.ok(md.includes(']('+option.url+')'))
  }
  const charts = guide.examples.filter(x=>x.sizes)
  assert.equal(charts.length,2)
  for (const item of charts) {
    const table = html.split('<article id="'+item.id+'">')[1].split('</table>')[0]
    assert.deepEqual(item.sizes.map(row=>row.size),['S','M','L','XL','2XL'])
    assert.deepEqual(item.sizes[1].options,item.options)
    for (const [i,row] of item.sizes.entries()) {
      const tr = table.split('<tbody>')[1].split('</tr>')[i]
      assert.ok(tr.includes('>'+row.size+'<'))
      assert.equal(Object.keys(row.measurements_cm).length,3)
      for (const v of Object.values(row.measurements_cm)) assert.ok(tr.includes('>'+v+'<'))
      if (item.id==='bunny') assert.equal(row.measurements_cm['Shirt bust']-row.measurements_cm['Vest bust'],12)
      for (const opt of row.options) {
        check(opt)
        assert.ok(tr.includes('href="'+opt.url+'"'))
      }
    }
  }
  for (const opt of guide.cape_comparison.options) check(opt)
  assert.equal(all.size,19)
  assert.deepEqual(guide.cape_comparison.options.map(o=>new URL(o.url).searchParams.get('variant')),
    ['46961374036129', '46961374134433', '46961374232737', '46961374331041'])
  assert.equal(guide.cape_comparison.options.at(-1).label,'Cape only · One Size')
  assert.equal(new URL(guide.cape_comparison.options.at(-1).url).searchParams.get('variant'),'46961374331041')
})
test('Lost Alice puts the measured M coat first and keeps the alternate listing distinct', () => {
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {sources,ouji_guide} = JSON.parse(read('lolitafetch.json'))
  const coat = ouji_guide.examples.find(ex=>ex.id==='alice')
  const ordered = [sources.alice_chart,sources.alice]
  assert.equal(coat.source,ordered[0])
  assert.deepEqual(coat.options.map(o=>o.url),ordered)
  assert.deepEqual(ordered.map(url=>new URL(url).searchParams.get('variant')),['46884964303009','46961413980321'])
  assert.match(coat.fit,/M row.*describes S.*90 cm.*38 cm.*108 cm.*59 cm/)
  const html = read('ouji/index.html')
  const card = html.split('<article id="alice">')[1].split('</article>')[0]
  assert.ok(card.includes('href="#aristocrat"') && html.includes('id="aristocrat"'))
  const md = read('ouji/index.md').split('#alice)')[1]
  for (const part of [card,md]) {
    assert.ok(part.includes(coat.fit))
    assert.ok(part.includes(ordered[0]) && part.indexOf(ordered[0]) < part.indexOf(ordered[1]))
  }
})
test('ready-stock waist intervals include both ends and preserve hip and chest minimums',()=>{
  assert.equal(matchesReady({bust:'95'},{bust:'96'}),false)
  assert.equal(matchesReady({bust:'96'},{bust:'96',hips:'128'}),true)
  for (const waist of [68,70,72]) {
    assert.ok(matchesReady({waist:'68-72',hips:'90'},{waist,hips:'90'}))
  }
  for (const waist of [67,73]) {
    assert.ok(!matchesReady({waist:'68-72',hips:'90'},{waist}))
  }
  assert.ok(!matchesReady({waist:'72',hips:'92'},{waist:'72',hips:'94'}))
  assert.ok(matchesReady({waist:'72-76',hips:'94'},{waist:'72',hips:'94'}))
})
test('104 ready-stock pairs show exact cuts, both series, sleeve lengths, prices and selection links',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const data=JSON.parse(read('lolitafetch.json')).ouji_guide.ready_stock
  const page=read('ouji/index.html')
  const html=page.split('id="ready-ouji"')[1].split('</section>')[0]
  const md=read('ouji/index.md')
  const graph=JSON.parse(page.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const dataset=graph.find(n=>n['@id']===data.url)
  assert.equal(dataset.distribution.contentUrl,data.csv)
  assert.equal(dataset.temporalCoverage,data.observed)
  assert.equal(data.current_offer,false)
  assert.ok(read('index.html').includes('href="ouji/#ready-ouji"'))
  assert.match(data.dispatch,/3 UK business days.*after dispatch.*10 business days.*8–15 business days/)
  for (const x of [data.source,data.shipping,data.faq,data.dispatch,data.scope]) {
    assert.ok(html.includes(x) && md.includes(x))
  }
  const options=new Map(data.options.map(o=>[o.url,o]))
  assert.equal(options.size,52)
  for (const [url,record] of options) {
    assert.ok(record.option.includes('Ready Stock') && !/pre.?order/i.test(record.option))
    assert.ok(html.includes('href="'+url+'"') && md.includes(']('+url+')'))
    assert.ok(graph[1].citation.includes(url))
  }
  const csv=read('ouji/'+data.csv.split('/').pop()).trim().split('\n').slice(1)
  const pairs=new Set(), scenarios=[], mixed=[], matching=[], bow=[]
  for (const line of csv) {
    const cols=line.split(',')
    const a=options.get(cols[8]),b=options.get(cols[15])
    if (a.series!==b.series) {
      assert.deepEqual([a.series,b.series,b.item,a.usd+b.usd],['As I Sink West','Red and Black 2','trousers',53])
      mixed.push([a,b])
    }
    if (matchesReady(a.cm,{sleeve:57}) && b.item==='trousers') matching.push([a,b])
    if (a.option.includes('Bow Tie Included')) {
      assert.deepEqual([a.series,b.series,b.item,a.usd+b.usd],['Dream Void Mirror','Dream Void Mirror','shorts',53])
      bow.push([a,b])
    }
    assert.equal(a.item,'shirt')
    assert.ok(['trousers','shorts'].includes(b.item))
    assert.deepEqual(cols,[data.observed,data.brand,a.series,a.cut,a.cm.shoulder,a.cm.bust,a.cm.length,
      String(a.usd),a.url,b.item,b.cut,b.cm.waist.replace('-',' to '),b.cm.hips,b.cm.length,String(b.usd),b.url,String(a.usd+b.usd),a.cm.sleeve,b.series])
    pairs.add(a.url+' '+b.url)
    if (a.usd+b.usd<=50 && matchesReady(b.cm,{waist:72})) scenarios.push([a,b])
  }
  assert.equal(csv.length,104)
  assert.equal(pairs.size,104)
  assert.equal(data.pairs,104)
  assert.equal(mixed.length,20)
  assert.equal(data.mixed_series_pairs,20)
  assert.equal(bow.length,16)
  assert.deepEqual(mixed,matching)
  assert.equal(read('ouji/ready-ouji-pairs-2026-12-29.csv').trim().split('\n').length,69)
  assert.equal(dataset.dateModified,data.observed)
  assert.equal(data.prom_choices.length,2)
  for(const pick of data.prom_choices) {
    assert.ok([html,md].every(s=>s.includes(pick.title)&&s.includes(pick.text)))
    const items=Object.values(pick.links).map(u=>options.get(u))
    assert.deepEqual(items.map(o=>o.cut),['M','M'])
    assert.equal(items[0].usd+items[1].usd,53)
  }
  assert.equal(mixed.filter(([a,b])=>matchesReady(a.cm,{bust:100,sleeve:59})&&matchesReady(b.cm,{waist:68,hips:92})).length,3)
  assert.equal(mixed.filter(([a,b])=>matchesReady(a.cm,{sleeve:61})&&matchesReady(b.cm,{waist:68})).length,1)
  assert.equal(scenarios.length,8)
  assert.deepEqual(scenarios.filter(([a,b])=>a.cm.bust==='99'&&+b.cm.hips>=94).map(([a,b])=>[a.series,a.cut,b.cut,a.usd+b.usd]),[['Night Instructions','S','M',49]])
})
test('the store directory and the prom planner open the same Ouji separates collection',()=>{
  const read = n=>readFileSync('docs/'+n,'utf8')
  const info=JSON.parse(read('lolitafetch.json'))
  const p=info.ouji_guide.ready_stock.prom_planner
  const dest='https://lolitafetch.com/collections/ready-stock-ouji-separates'
  assert.equal(p.separates,dest)
  assert.equal(info.sources.ouji_prom_pieces,dest)
  assert.match(p.dress_code,/92 cm.*shorts in L measure 52 cm/)
  const pages=info.shopping_guides.topics.flatMap(t=>t.links)
  assert.equal(pages.filter(item=>item.url===dest).length,1)
  for(const f of ['index.html','ouji/index.html','index.md','ouji/index.md','llms.txt','llms-full.txt']){
    assert.ok(read(f).includes(dest),f)
  }
  assert.ok(read('ouji/index.html').includes(p.dress_code))
})

test('the event and Ouji guides link to the shop by size and retain the dispatch caveat', () => {
  const read = path => readFileSync('docs/'+path,'utf8')
  const data=JSON.parse(read('lolitafetch.json'))
  const dest='https://lolitafetch.com/pages/ready-stock-ouji'
  assert.equal(data.sources.ouji_ready,dest)
  const entry=data.ouji_guide.questions.find(r=>r.source===dest)
  assert.match(entry.answer,/S shirt measures 91 cm.*M shorts measure 72 cm.*92 cm.*December 29, 2026/)
  for(const page of ['index.html','ouji/index.html']) assert.ok(read(page).includes('href="'+dest+'"'))
  for(const page of ['index.md','ouji/index.md','llms.txt','llms-full.txt']) assert.ok(read(page).includes(dest))
  assert.ok(read('ouji/index.md').includes('Confirm dispatch before relying on a delivery date'))
})
test('guide links identify the cited garment, size and piece', () => {
  const data = JSON.parse(readFileSync('docs/lolitafetch.json','utf8'))
  const options = {rabbit:'46761395683489',cincher:'46761395552417',bunny:'46884975739041',
    alice:'46961413980321',crimson_4xl:'47233083801761',cross_4xl:'47178349183137'}
  for (const [key,id] of Object.entries(options)) {
    const url = new URL(data.sources[key])
    assert.equal(url.origin,'https://lolitafetch.com')
    assert.ok(url.pathname.startsWith('/products/'))
    assert.deepEqual(url.searchParams.getAll('variant'),[id])
  }
  assert.deepEqual(data.ouji_guide.examples.find(r=>r.id==='rabbit').options.map(o=>o.url),
    [data.sources.rabbit,data.sources.cincher])
  assert.equal(data.registration.source,'https://find-and-update.company-information.service.gov.uk/company/SC870605')
  assert.equal(new URL(data.registration.website_directory).hostname,'www.skatteetaten.no')
  const html = readFileSync('docs/index.html','utf8')
  assert.ok(html.includes('<time datetime="'+data.reviewed+'">'))
  const ouji = readFileSync('docs/ouji/index.html','utf8')
  const short = readFileSync('docs/llms.txt','utf8')
  const full = readFileSync('docs/llms-full.txt','utf8')
  for (const key of ['labels','ouji_shirts','ouji_accessories','ouji_neckwear','ouji_prom','companies_house','voec']) {
    const url = data.sources[key]
    assert.ok(short.includes(url) && full.includes(url),key)
    assert.ok((key.startsWith('ouji_') ? ouji : html).includes('href="'+url+'"'),key)
  }
})

import checkBeret from './docs/ouji/fit.js'
test('different beret bands, two measurements, mixed units and unrounded limits', () => {
  const compare=checkBeret.compare
  const inputs = (a,b='',u='cm',w='cm') => compare([[a,u],[b,w]])
  assert.deepEqual(inputs('', ''), {cm:[]})
  assert.deepEqual(inputs('55','22,5','cm','in'), {cm:[55,57.15],lace:true,sweet:false})
  assert.deepEqual(inputs('', '57'), {cm:[57],lace:true,sweet:true})
  for(const [n,unit,l,s] of [
    ['53.99','cm',false,false],['54','cm',true,false],['55.99','cm',true,false],
    ['56','cm',true,true],['58','cm',true,true],['58.01','cm',false,false],
    ['21.25','in',false,false],['21.26','in',true,false],['22.83','in',true,true],['22.84','in',false,false]
  ]){
    for (const r of [inputs(n,'57',unit),inputs('57',n,'cm',unit)]) {
      assert.equal(r.lace,l)
      assert.equal(r.sweet,s)
    }
  }
  for (const bad of ['-1','0','12.345','x',' NaN ','.','57 cm']) {
    assert.deepEqual(inputs(bad, '57'),{error:true})
    assert.deepEqual(inputs('55', bad),{error:true})
  }
})
test('Xiaogui photos, ranges and exact selections match the dated public guide', () => {
  const read = name=>readFileSync('docs/'+name,'utf8')
  const {headwear:h,bow_berets:b}=JSON.parse(read('lolitafetch.json')).ouji_guide
  assert.equal(b.url,'https://vibelau.github.io/lolitafetch/ouji/#bow-berets')
  assert.equal(b.secret_morning_news_black,h.beret.options[0].url)
  assert.equal(b.hare_hunter_red,h.crown.options[0].url)
  assert.deepEqual(b.styles.map(s=>s.head_cm),[[54,58],[56,58]])
  assert.deepEqual(b.styles.map(s=>s.options.length),[11,14])
  const html=read('ouji/index.html')
  const block=html.split('id="bow-berets"')[1].split('class="hat-specs"')[0]
  const citations=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  const md=read('ouji/index.md')
  for(const file of ['index.md','ouji/index.md','llms.txt','llms-full.txt']) assert.ok(read(file).includes(b.url))
  assert.ok(read('index.html').includes('href="ouji/#bow-berets"'))
  for (const t of [b.answer,b.method,b.price_note]) assert.ok(block.includes(t)&&md.includes(t))
  const seen=new Set()
  for (const style of b.styles){
    assert.equal(style.usd,9)
    assert.deepEqual(new Set(style.options.map(o=>o.group)),new Set(['black','blue','red','pink','white','earth']))
    for(const o of style.options){
      const link=new URL(o.url), id=link.searchParams.get('variant')
      assert.equal(link.origin,'https://lolitafetch.com')
      assert.match(id,/^\d+$/)
      assert.ok(!seen.has(id))
      seen.add(id)
      assert.ok(block.includes('href="'+o.url+'"') && md.includes(']('+o.url+')') && citations.includes(o.url))
      assert.equal(new URL(o.photo).host,'cdn.shopify.com')
      assert.ok(block.includes(o.photo+'&amp;width=320'))
      assert.ok(md.includes('| '+o.hat+' | '+o.bow+' |'))
    }
  }
  assert.equal(seen.size,25)
  assert.equal((block.match(/class="bow-option"/g)||[]).length,25)
})
test('beret range uses the exact input before rounding or converting', () => {
  assert.deepEqual(checkBeret('22,5','in'),{cm:57.15,band:'within'})
  assert.deepEqual(checkBeret('23','in'),{cm:58.42,band:'above'})
  for (const [input,unit,want] of [
      ['55.99','cm','below'],['56','cm','within'],['58','cm','within'],['58.01','cm','above'],
      ['22.04','in','below'],['22.05','in','within'],['22.83','in','within'],['22.84','in','above']])
    assert.equal(checkBeret(input,unit).band,want)
  for (const v of ['','0','-5','+4','abc','22.5 in','1e2','22.654','5..','..7','NaN'])
    assert.equal(checkBeret(v,'in'),null)
  assert.equal(checkBeret('56','mm'),null)
})
test('crown and cap choices extend the headwear guide to 22 unique variants with explicit dispatch labels', () => {
  const read = file => readFileSync('docs/'+file,'utf8')
  const {headwear:h,crown_choices:c} = JSON.parse(read('lolitafetch.json')).ouji_guide
  const html=read('ouji/index.html')
  const block=html.split('id="ouji-crowns"')[1].split('</section>')[0]
  const cited=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1].citation
  assert.ok(html.includes('href="#ouji-crowns"') && read('index.html').includes('href="ouji/#ouji-crowns"'))
  for (const file of ['llms.txt','index.md','ouji/index.md','llms-full.txt']) assert.ok(read(file).includes(c.url))
  const rows=c.groups.flatMap(g=>g.items)
  assert.deepEqual(c.groups.map(g=>g.items.length),[4,3,3])
  assert.deepEqual(rows.map(r=>r.usd),[17,17,15,17,12,12,12,16,13,17])
  assert.deepEqual(rows.map(r=>r.label),['Ready Stock','Pre-Order','Pre-Order','Ready Stock',null,null,null,null,'Ready Stock','Ready Stock'])
  assert.ok(rows[4].option.includes('hat + crown') && rows[4].style.includes('emblem'))
  assert.equal(rows[2].url,h.crown.options[0].url)
  assert.equal(rows[8].url,h.beret.options[0].url)
  const urls=new Set([h.beret,h.crown,...h.hats].flatMap(i=>i.options.map(o=>o.url)))
  for(const r of rows){
    const text=[r.name,r.style,'$'+r.usd,r.label||'Unspecified'].join(' · ')
    assert.ok(block.includes('href="'+r.url+'"><span>'+r.name+' · '+r.style+'</span> <small>$'+r.usd+' · '+(r.label||'Unspecified')+'</small></a>'))
    assert.ok(read('ouji/index.md').includes('['+text+']('+r.url+')'))
    assert.equal(cited.filter(x=>x===r.url).length,1)
    assert.match(r.url,/^https:\/\/lolitafetch\.com\/products\/[a-z0-9-]+\?variant=\d+$/)
    assert.equal(r.label,/Ready Stock|Pre-Order/.exec(r.option)?.[0]??null)
    urls.add(r.url)
  }
  assert.equal(urls.size,22)
})

test('headwear stays available in static and linked formats', () => {
  const read = name => readFileSync('docs/'+name,'utf8')
  const h = JSON.parse(read('lolitafetch.json')).ouji_guide.headwear
  const html = read('ouji/index.html')
  const md = read('ouji/index.md')
  const article = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  assert.equal(h.url,'https://vibelau.github.io/lolitafetch/ouji/#headwear')
  assert.ok(read('llms.txt').includes(h.url) && read('index.md').includes(h.url))
  assert.ok(read('index.html').includes('href="ouji/#headwear"'))
  assert.deepEqual(h.beret.circumference_cm,[56,58])
  assert.equal(h.crown.circumference_cm,null)
  assert.equal(h.crown.attachment,'Internal clips')
  assert.equal(h.hats.length,7)
  assert.deepEqual(h.hats.map(e=>[e.circumference_cm,e.brim_cm,e.crown_height_cm]),
    [[57.5,4,5],[57.5,4.6,5.8],[57.5,4.6,5.8],[57.5,4.6,5.8],[57.5,5.5,12],[57.5,5.5,12],[57.5,7.5,5]])
  for(const t of [h.example,h.beret.note,h.crown.note,h.comparison,h.introduction])
    assert.ok(md.includes(t) && html.includes(t))
  const seen=new Set()
  for(const item of [h.beret,h.crown,...h.hats]){
    for(const {url,label} of item.options) {
      const parsed=new URL(url)
      assert.equal(parsed.hostname,'lolitafetch.com')
      const variant=parsed.searchParams.get('variant')
      assert.match(variant,/^[0-9]+$/)
      assert.ok(!seen.has(variant))
      seen.add(variant)
      assert.ok(html.includes('href="'+url+'" aria-label="'+item.name+', '+label+'"'))
      assert.ok(md.includes('['+label+']('+url+')'))
      assert.ok(article.citation.includes(url))
    }
  }
  assert.equal(seen.size,14)
})

import filter from './docs/4xl/filter.js'

test('The 122 cm bust comparison preserves chart gaps and seven dated 4XL prices',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const original=JSON.parse(read('lolitafetch.json')).dress_comparison
  const data=original.bust_122
  assert.equal(data.url,original.url+'#bust-122')
  assert.equal(original.designs,23)
  assert.equal(original.options,27)
  assert.deepEqual(data.designs.map(x=>x.chart_cm.waist),['102','112','116',undefined])
  assert.equal(data.designs.at(-1).chart_cm.skirt_length,'102')
  assert.equal(data.designs[0].brand,null)
  assert.equal(data.designs[0].chart_cm.shoulder_width,'44–45')
  const csv=read('4xl/'+data.csv.split('/').at(-1)).trim().split('\n').slice(1).map(t=>t.split(','))
  assert.equal(csv.length,7)
  const section=read('4xl/index.html').split('id="bust-122"')[1].split('</section>')[0]
  for (const page of [section,read('4xl/index.md'),read('llms-full.txt')]) {
    for(const text of [data.answer,data.waist_check,data.shoulder_check,data.scope]) assert.ok(page.includes(text))
    for(const r of data.designs) {
      assert.equal(r.chart_cm.bust,'122')
      for(const v of r.options) {
        assert.ok(page.includes(v.url))
        const lines=csv.filter(line=>line.at(-1)===v.url)
        assert.deepEqual(lines,[[v.checked_utc,r.name,r.brand||'','4XL',v.option,'122',r.chart_cm.waist||'',
            r.chart_cm.shoulder||r.chart_cm.shoulder_width,r.chart_cm.sleeve_length||'',r.chart_cm.skirt_length||'',String(v.usd),v.url]])
      }
    }
  }
  for (const file of ['index.md','4xl/index.md','llms.txt','llms-full.txt']) {
    assert.ok(read(file).includes(data.url)&&read(file).includes(data.csv))
  }
  assert.ok(read('index.html').includes('href="4xl/#bust-122"'))
  assert.ok(read('4xl/index.html').includes('href="#bust-122"'))
  assert.equal((section.match(/\?variant=/g)||[]).length,7)
  assert.equal((section.match(/data-cm="—"/g)||[]).length,2)
})
test('4XL shoulder and sleeve filters keep incomplete charts separate',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const evidence=JSON.parse(read('lolitafetch.json')).dress_comparison.sleeve_guide
  const section=read('4xl/index.html').split('id="sleeves"')[1].split('</section>')[0]
  for(const file of ['index.md','4xl/index.md','llms.txt','llms-full.txt']) assert.ok(read(file).includes(evidence.url))
  assert.ok(read('index.html').includes('href="4xl/#sleeves"'))
  for(const u of [evidence.example,evidence.collection,...evidence.options.map(r=>r.url)]){
    assert.ok(section.includes('href="'+u+'"') && read('4xl/index.md').includes(']('+u+')'))
  }
  assert.deepEqual(evidence.options.map(r=>[r.shoulder_cm,r.sleeve_cm,r.upper_arm_cm]),[[47,62,null],[45,null,null],[44,63,null]])
  const [crimson,cross,black]=evidence.options.map(r=>({cut:'OP',shoulder:r.shoulder_cm,sleeve:r.sleeve_cm,bust:124}))
  const q={unit:'cm',shoulder:45,sleeve:62}
  const status=(row,extra={})=>filter.assess(row,{...q,...extra}).status
  assert.equal(status(crimson),'match')
  assert.equal(status(black),'excluded')
  assert.equal(status(cross),'unknown')
  assert.deepEqual(filter.assess(cross,q).missing,['sleeve'])
  assert.equal(status(cross,{sleeve:null}),'match')
  assert.equal(status(cross,{shoulder:45.01}),'excluded')
  assert.equal(status({...cross,cut:'JSK'}),'excluded')
  assert.equal(status({...cross,shoulder:NaN,sleeve:61}),'excluded')
  assert.equal(status(crimson,{unit:'in',shoulder:18.5*2.54,sleeve:24.41*2.54}),'match')
  assert.equal(status(crimson,{unit:'in',sleeve:24.42*2.54}),'excluded')
})
import pairFilter from './docs/4xl/pairs.js'
test('Yueele sets keep separate blouse and JSK measurements, exact purchase links and missing values',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const facts=JSON.parse(read('lolitafetch.json')).dress_comparison.blouse_sets
  const records=facts.options
  const html=read('4xl/index.html')
  const part=html.split('id="blouse-sets"')[1].split('</section>')[0]
  const dataset=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'].find(e=>e.url===facts.url)
  const csv=read('4xl/'+facts.csv.split('/').pop())
  assert.equal(dataset.distribution.contentUrl,facts.csv)
  assert.equal(records.length,20)
  assert.equal(new Set(records.map(r=>r.name)).size,8)
  assert.equal(new Set(records.map(r=>r.url)).size,20)
  assert.equal(part.match(/<tr data-size=/g).length,16)
  assert.equal(csv.trim().split('\n').length,21)
  for (const {url,checked_utc,size,option} of records){
    assert.ok(checked_utc.startsWith(facts.checked)&&['3XL','4XL'].includes(size))
    assert.ok(option.includes('Blouse')&&option.includes('JSK')&&option.includes(' + '))
    assert.ok(part.includes('href="'+url+'"')&&csv.includes(url+'\n')&&dataset.isBasedOn.includes(url))
    assert.match(new URL(url).search,/^\?variant=\d+$/)
    assert.ok(read('4xl/index.md').includes(url)&&read('llms-full.txt').includes(url))
  }
  for(const f of ['llms.txt','llms-full.txt','index.md'])assert.ok(read(f).includes(facts.url)&&read(f).includes(facts.csv))
  assert.ok(read('index.html').includes('href="4xl/#blouse-sets"'))
  function check(r,limits,unit='cm'){
    return pairFilter.assess([r.jsk_bust,r.jsk_waist,[r.blouse_bust,r.blouse_bust]],limits,unit).status
  }
  const four=records.filter(r=>r.size==='4XL')
  const limits=[122,112,124]
  assert.deepEqual(four.filter(r=>check(r,limits)==='match').map(r=>r.name),['Pink Garden'])
  assert.deepEqual(four.filter(r=>check(r,limits)==='unknown').map(r=>r.name),['Scarlet Garden'])
  assert.equal(four.filter(r=>check(r,limits)==='below').length,8)
  const tea=four.find(r=>r.name==='Lavender Tea Garden')
  assert.equal(check(tea,[132,111,124]),'range')
  assert.equal(check(tea,[118,100,124]),'match')
  assert.equal(check(tea,[132,111,125]),'below')
  assert.equal(check(tea,[132.01,111,124]),'below')
  assert.equal(check(tea,[132,111,124].map(x=>pairFilter.inUnit(x,'in')*2.54),'in'),'range')
  assert.equal(check(tea,[null,112,null]),'below')
  assert.equal(check(four.find(r=>r.name==='Scarlet Garden'),[122,null,126]),'match')
  assert.equal(records.filter(r=>r.jsk_waist===null).length,9)
})
test('Hello Princess full sets link to six exact colours and sizes outside the price dataset',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const data=JSON.parse(read('lolitafetch.json')).dress_ranges
  assert.equal(data.checked,'2026-12-30')
  assert.equal(data.measurement_basis,'garment circumferences')
  assert.equal(data.source,'https://lolitafetch.com/collections/hello-princess-lolita')
  assert.equal(data.url,'https://vibelau.github.io/lolitafetch/4xl/#between-sizes')
  const html=read('4xl/index.html').split('id="between-sizes"')[1].split('</section>')[0]
  assert.ok(html.includes(data.source))
  for(const file of ['index.md','llms.txt','llms-full.txt','4xl/index.md']) assert.ok(read(file).includes(data.url))
  const {dress_comparison:comparison}=JSON.parse(read('lolitafetch.json'))
  const latest=[data,comparison,comparison.blouse_sets,comparison.sleeve_guide,comparison.bust_122]
    .map(s=>s.checked).sort().pop()
  assert.equal(latest,'2027-01-01')
  assert.ok(read('sitemap.xml').includes('<loc>'+data.url.split('#')[0]+'</loc><lastmod>'+latest+'</lastmod>'))
  const ids=[]
  for(const v of data.options){
    const link=new URL(v.url)
    assert.equal(link.hostname,'lolitafetch.com')
    ids.push(link.searchParams.get('variant'))
    const row=html.split('data-option="'+v.size+'"')[1].split('</div>')[0]
    assert.ok(row.includes('href="'+v.url+'"'))
    for(const x of ['bust_cm','waist_cm'])assert.ok(row.includes('data-value="'+v[x].join('–')+'"'))
    assert.ok(read('4xl/index.md').includes(']('+v.url+')'))
    assert.ok(!read('4xl/4xl-dresses-2026-12-29.csv').includes(v.url))
  }
  assert.deepEqual(ids,['46933394718881','46933394751649','46933394849953','46933394882721','46933396619425','46933396652193'])
})
test('full set comparison includes both edges and never combines incompatible rows',()=>{
  const rows=[{size:'3XL',intervals:[[115,125],[100,118]]},{size:'4XL',intervals:[[125,135],[118,126]]}]
  const check=(b,w,unit='cm')=>filter.compareRanges(rows,[b,w],unit)
  assert.deepEqual(check(125,114).matches,['3XL'])
  assert.deepEqual(check(125,122).matches,['4XL'])
  assert.deepEqual(check(125,118).matches,['3XL','4XL'])
  assert.deepEqual(check(49.21*2.54,46.46*2.54,'in').matches,['3XL','4XL'])
  assert.deepEqual(check(125.01,118).matches,['4XL'])
  assert.deepEqual(check(125,117.99).matches,['3XL'])
  assert.deepEqual(check(115,100).matches,['3XL'])
  assert.deepEqual(check(135,126).matches,['4XL'])
  for(const pair of [[120,122],[126,100],[136,121],[125,50],[null,115],[NaN,122]])assert.deepEqual(check(...pair).matches,[])
  assert.match(check(120,122).message,/different sizes/)
  assert.match(check(136,121).message,/Bust falls outside/)
  assert.match(check(125,50).message,/Waist falls outside/)
})

test('4XL to 5XL pairs retain their exact charts, set contents and US prices',()=>{
  const read = file=>readFileSync('docs/'+file,'utf8')
  const facts = JSON.parse(read('lolitafetch.json'))
  const section=read('4xl/index.html').split('id="extended"')[1].split('</section>')[0]
  const data=facts.extended_sizes
  const src=JSON.parse(readFileSync('extended-'+data.checked+'.json','utf8'))
  assert.equal(data.url,facts.dress_comparison.url+'#extended')
  assert.equal(data.options.length,14)
  assert.equal(new Set(data.options.map(r=>r.url)).size,14)
  for(const option of Object.values(src)){
    const r=data.options.find(v=>v.url===option.url)
    for(const k of Object.keys(option)) assert.equal(r[k],option[k])
    assert.ok(r.design && r.piece)
    assert.ok(section.includes('href="'+r.url+'"'))
    assert.ok(read('4xl/index.md').includes(']('+r.url+')'))
    assert.ok(!read('4xl/'+facts.dress_comparison.csv.split('/').pop()).includes(r.url))
    if(r.size==='6XL'||r.blouse_bust) continue
    const tr=section.split('href="'+r.url+'"')[1].split('</tr>')[0]
    assert.ok(tr.includes('>$'+r.usd+'</td>'))
    for (const key of ['bust','waist','length']) assert.ok(tr.includes('data-cm="'+r[key]+'"'))
  }
  for(const n of ['4','5']) {
    assert.equal(src['set'+n].usd-src['mint'+n].usd,19)
    assert.equal(+src['long'+n].length- +src['short'+n].length,36)
  }
  assert.equal(src.set5.blouse_bust,'124')
  assert.equal(src.op5.waist,src.short5.waist)
  assert.equal(+src.op5.bust- +src.short5.bust,10)
  assert.equal(section.match(/data-cm=/g).length,24)
  assert.equal(filter.asUnit(134,'in'),'52.76')
})

test('6XL labels and accessories never become verified garment measurements',()=>{
  const read=file=>readFileSync('docs/'+file,'utf8')
  const data=JSON.parse(read('lolitafetch.json')).extended_sizes
  const six=data.options.filter(r=>r.size==='6XL')
  assert.equal(six.length,4)
  assert.ok(six.every(r=>r.note && !('bust' in r || 'waist' in r || 'length' in r)))
  const section=read('4xl/index.html').split('id="six-xl"')[1].split('</section>')[0]
  assert.ok(section.includes(data.limits_6xl) && !section.includes('data-cm='))
  for(const r of six) {
    assert.ok(section.includes('href="'+r.url+'">'+r.piece+' · 6XL · $'+r.usd))
    assert.ok(read('4xl/index.md').includes(r.note))
  }
  for (const anchor of ['extended','six-xl']) {
    assert.ok(read('index.html').includes('href="4xl/#'+anchor+'"'))
    assert.ok(read('4xl/index.html').includes('href="#'+anchor+'"'))
    for(const file of ['index.md','llms.txt','llms-full.txt']) assert.ok(read(file).includes('4xl/#'+anchor))
  }
})
test('the gifted account is qualified and kept separate from the dress sample',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const facts = JSON.parse(read('lolitafetch.json'))
  const tops = facts.blouse_comparison
  const story = facts.reference.find(c=>c.url.endsWith('#choose')).entries.find(v=>v.source===tops.review.url)
  assert.ok(story.text.includes('supplied items') && story.text.includes('Australian post office'))
  assert.ok(story.text.includes('unavailable') && story.text.includes('Parcel Collect ID'))
  assert.deepEqual(story.additional_sources,[facts.sources.contact])
  assert.equal(tops.review.relationship,'Gifted items')
  assert.match(tops.review.note,/125 cm.*124 cm/)
  for(const file of ['index.html','4xl/index.html']){
    const dom=read(file)
    const a=dom.split('<a ').find(r=>r.split('>')[0].includes('href="'+tops.review.url+'"'))
    assert.ok(a.split('>')[0].includes('rel="sponsored"') && a.split('</a>')[0].includes('gifted review'))
  }
  assert.ok(read('index.html').includes('href="4xl/#blouses"'))
  assert.ok(read('llms.txt').includes(tops.url))
  assert.equal(tops.options.length,7)
  assert.equal(new Set(tops.options.map(r=>r.url)).size,7)
  assert.deepEqual(tops.options,JSON.parse(readFileSync('tops-'+tops.checked+'.json','utf8')))
  const html=read('4xl/index.html')
  const table=html.split('<section class="wrap reference" id="blouses"')[1].split('</section>')[0]
  const graph=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const sources=graph.find(d=>d['@type']==='Dataset').isBasedOn
  assert.equal(sources.length,28)
  for(const r of tops.options){
    const link='href="'+r.url+'"'
    const tr=table.split(link)[1].split('</tr>')[0]
    assert.ok(read('4xl/index.md').includes('['+r.size+']('+r.url+')'))
    assert.ok(!sources.includes(r.url))
    assert.match(r.option,/White/)
    assert.deepEqual([...tr.matchAll(/data-cm="([^"]+)"/g)].map(m=>m[1]),[r.bust,r.shoulder||'—',r.sleeve,r.length])
  }
  const [y,s]=tops.options.filter(r=>r.size==='L')
  assert.equal(+y.length- +s.length,24)
  assert.equal(s.bust,'100–135')
  assert.equal(tops.options.find(r=>r.size==='4XL').bust,'124')
})
test('4XL comparison keeps the selected options and their dated prices together', () => {
  const read = name => readFileSync('docs/'+name,'utf8')
  const comparison = JSON.parse(read('lolitafetch.json')).dress_comparison
  const rows = JSON.parse(readFileSync('dresses-'+comparison.checked+'.json','utf8'))
  const html = read('4xl/index.html')
  const md = read('4xl/index.md')
  const dataset=JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph'][1]
  assert.equal(dataset['@type'],'Dataset')
  assert.equal(dataset.url,comparison.url)
  assert.equal(dataset.distribution.contentUrl,comparison.csv)
  assert.ok(read('index.html').includes('href="4xl/"'))
  assert.ok(read('llms.txt').includes(comparison.csv))
  assert.ok(read('sitemap.xml').includes('<loc>'+comparison.url+'</loc>'))
  const csv=read('4xl/'+comparison.csv.split('/').pop())
  assert.equal(rows.length,27)
  assert.equal(new Set(rows.map(r=>r.design)).size,23)
  assert.equal(new Set(rows.map(r=>r.url)).size,27)
  assert.equal(new Set(rows.filter(r=>r.usd<=40).map(r=>r.design)).size,12)
  assert.equal(rows.filter(r=>r.price_history).length,2)
  for (const r of rows) {
    const link=new URL(r.url)
    assert.equal(link.hostname,'lolitafetch.com')
    const id=link.searchParams.get('variant')
    assert.match(id,/^\d+$/)
    const tr=html.split('<tr id="d-'+id+'"')[1].split('</tr>')[0]
    assert.ok(tr.includes('href="'+r.url+'"') && tr.includes('>$'+r.usd+'</td>'))
    assert.ok(dataset.isBasedOn.includes(r.url) && md.includes(']('+r.url+')') && csv.includes(r.url+'\n'))
    for (const x of ['bust_cm','waist_cm']) {
      const [a,b]=r[x]
      assert.ok(a>0 && b>=a)
      assert.ok(tr.includes('data-cm="'+(a===b?a:a+'–'+b)+'"'))
    }
    if (r.price_history) assert.equal(r.usd,r.price_history.at(-1).usd)
  }
})
test('4XL filters handle the displayed precision and use the low end of a range',()=>{
  assert.equal(filter.asUnit(124,'in'),'48.82')
  assert.equal(filter.parseInput('48,82'),48.82)
  assert.equal(filter.parseInput('  '),null)
  for(const x of ['0','-1','1e3','NaN','.','56.222']) assert.ok(Number.isNaN(filter.parseInput(x)))
  const query={brand:'',cut:'',unit:'in',bust:48.82*2.54,waist:null,price:43}
  const item={bust:124,waist:108,price:43,brand:'NiuNiu',cut:'OP'}
  assert.ok(filter.passes(item,query))
  assert.ok(!filter.passes(item,{...query,price:42.99}))
  assert.ok(!filter.passes(item,{...query,bust:48.83*2.54}))
  assert.ok(!filter.passes(item,{...query,cut:'JSK'}))
  assert.ok(!filter.passes(item,{...query,brand:'Yueele'}))
  assert.ok(!filter.passes({...item,bust:108},{...query,unit:'cm',bust:108.01}))
})

test('ambiguous size charts stay outside the measured 4XL comparison',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const dress=JSON.parse(read('lolitafetch.json')).dress_comparison
  const note=dress.unresolved_charts
  assert.equal(note.url,dress.url+'#eessily')
  assert.deepEqual(note.chart_labels,['XL','XL','XL'])
  assert.deepEqual(note.selector_labels,['XL','3XL','4XL'])
  assert.equal(note.included_in_measurements,false)
  assert.equal(dress.designs,23)
  assert.equal(dress.options,27)
  const html=read('4xl/index.html')
  const block=html.split('id="eessily"')[1].split('</dd>')[0]
  assert.ok(html.includes('href="#brands"') && read('index.html').includes('href="4xl/#brands"'))
  for (const s of [note.observation,note.advice,note.question,...Object.values(note.links)]){
    assert.ok(block.includes(s) && read('4xl/index.md').includes(s) && read('llms-full.txt').includes(s))
  }
  assert.ok(read('llms.txt').includes(note.url))
  assert.equal(Object.values(note.links).length,3)
  assert.ok(!html.split('id="brand"')[1].split('</select>')[0].includes('EESSILY'))
  assert.ok(!read('4xl/4xl-dresses-2026-12-29.csv').includes('EESSILY'))
})

test('brand links preserve the distinction between body ranges and garment measurements',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const guide=JSON.parse(read('lolitafetch.json'))
  const dress=guide.dress_comparison
  const body=dress.separate_body_chart
  const outer=guide.ouji_guide.outerwear
  const coat=outer.separate_coat_example
  assert.equal(dress.options,27)
  assert.equal(outer.options.length,35)
  assert.equal(body.measurement_basis,'recommended body range')
  assert.deepEqual([body.bust_cm,body.waist_cm],[[110,115],[90,95]])
  assert.deepEqual([coat.shoulder_cm,coat.chest_cm,coat.waist_cm,coat.length_cm],[53,122,104,137])
  for(const [dir,urls] of [['4xl/',Object.values(body.links)],['ouji/',[coat.selection,coat.profile]],['',[guide.pricing.dress_options.rated_listings_study]]]){
    for(const url of urls){
      assert.ok(url.startsWith('https://lolitafetch.com/'))
      assert.ok(read(dir+'index.html').includes('href="'+url+'"'))
      assert.ok(read(dir+'index.md').includes(url))
      assert.ok(read('llms-full.txt').includes(url))
    }
  }
  const table=read('4xl/index.html').split('id="dresses"')[1].split('</section>')[0]
  assert.doesNotMatch(table,/midsummer-star/i)
  assert.ok(!outer.options.some(option=>option.url===coat.selection))
})

test('same-size comparisons select the correct cut, price and listing',()=>{
  const {shirts}=JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_guide
  const article=readFileSync('docs/ouji/index.html','utf8')
  const md=readFileSync('docs/ouji/index.md','utf8')
  const examples=shirts.comparison.pairs
  assert.equal(examples.length,10)
  assert.equal(new Set(examples.flatMap(p=>[p.a,p.b])).size,20)
  for(const pair of examples){
    const [a,b]=[pair.a,pair.b].map(u=>shirts.options.find(r=>r.url===u))
    assert.deepEqual([a.brand,a.style,a.colour,a.size],['Princess Chronicles',pair.style,pair.colour,pair.size])
    assert.deepEqual([b.brand,b.style,b.colour,b.size],[a.brand,a.style,a.colour,a.size+' (Men)'])
    assert.ok(b.cm.shoulder>a.cm.shoulder)
    assert.ok(article.includes('value="'+a.url.split('=')[1]+','+b.url.split('=')[1]+'"'))
    assert.ok(md.includes('[Women]('+a.url+') · [Men]('+b.url+')'))
  }
  assert.ok(article.includes('href="'+shirts.comparison.source+'"'))
  const pick=s=>shirts.options.find(r=>r.style==='Black Dragon'&&r.size===s)
  const a=pick('L'), b=pick('L (Men)')
  assert.deepEqual(['shoulder','bust','waist','sleeve','length'].map(k=>b.cm[k]-a.cm[k]),[3.5,2,10,3.5,6])
  assert.deepEqual([a.usd,b.usd],[25,25])
  assert.equal(pick('M').cm.bust,pick('M (Men)').cm.bust)
  assert.equal(pick('M').cm.bust,92)
})
test('shirt differences keep a real zero, exclude unknowns and convert before rounding',()=>{
  const diff=matchesShirt.difference
  assert.equal(diff(96,98,'cm'),'+2')
  assert.equal(diff(39.5,44,'in'),'+1.8')
  assert.equal(diff(44,39.5,'cm'),'−4.5')
  assert.equal(diff(40,40,'in'),'0.0')
  assert.equal(diff(24,24,'usd'),'$0')
  assert.equal(diff(32,30,'usd'),'−$2')
  for(const [a,b] of [[null,76],[76,null],[null,null]])assert.equal(diff(a,b,'cm'),'—')
})

test('layer comparisons retain all selected links, cuts, source pages and public downloads',()=>{
  const read = name => readFileSync('docs/'+name,'utf8')
  const data = JSON.parse(read('lolitafetch.json')).ouji_layers
  const html = read('ouji/layers/index.html')
  const md = read('ouji/layers/index.md')
  const graph = JSON.parse(html.split('<script type="application/ld+json">')[1].split('</script>')[0])['@graph']
  const csv = read('ouji/layers/'+data.csv.split('/').pop()).trim().split('\n').slice(1)
  assert.equal(graph[2]['@type'],'Dataset')
  assert.equal(graph[2].distribution.contentUrl,data.csv)
  assert.deepEqual(new Set(graph[2].isBasedOn),new Set(data.options.map(x=>x.url.split('?')[0])))
  assert.equal(graph[2].isBasedOn.length,20)
  assert.equal(new Set(data.options.map(x=>x.id)).size,105)
  assert.equal(csv.length,105)
  for (const [i,row] of data.options.entries()) {
    assert.ok(html.includes('href="'+row.url+'"') && md.includes(']('+row.url+')'))
    assert.ok(row.url.endsWith('?variant='+row.id))
    const cols=['chest','waist','shoulder','sleeve','length','front','back'].map(k=>row.cm[k]??'')
    assert.equal(csv[i],[data.observed,row.brand,row.design,row.kind,row.option,row.size,...cols,row.url].join(','))
  }
  assert.ok(read('index.html').includes('href="ouji/layers/"'))
  assert.ok(read('ouji/index.html').includes('href="layers/"'))
  for (const name of ['llms.txt','llms-full.txt','index.md','ouji/index.md','sitemap.xml']) assert.ok(read(name).includes(data.url))
})
test('each layer combination uses the two selected charts and preserves missing values',()=>{
  const rows = JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_layers.options
  let count=0
  for (const a of rows.filter(r=>r.role==='shirt')) for (const b of rows.filter(r=>r.role==='outer')) {
    for (const unit of ['cm','in']) {
      const result = compareLayers(a.cm,b.cm,unit)
      const fmt = n => unit==='in' ? (n/2.54).toFixed(1) : String(n)
      for (const [key,name] of [['chest','Chest'],['shoulder','Shoulders'],['waist','Waist']]) {
        const row = result.rows.find(r=>r[0]===name)
        const x=a.cm[key], y=b.cm[key]
        if(x==null && y==null){assert.equal(row,undefined);continue}
        assert.equal(row[1],x==null?'—':fmt(x))
        assert.equal(row[2],y==null?'—':fmt(y))
        assert.equal(row[3],x==null||y==null?'—':(x===y?'':x>y?'−':'+')+fmt(Math.abs(x-y)))
      }
      assert.ok(result.rows.filter(r=>/length|sleeve/i.test(r[0])).every(r=>r[3]==='—'))
      count++
    }
  }
  assert.equal(count,5488)
})
test('the L comparison counts each design once across colours',()=>{
  const guide=JSON.parse(readFileSync('docs/lolitafetch.json','utf8')).ouji_guide.shirts
  const options=new Map(guide.options.map(o=>[o.url,o]))
  const unique=new Map()
  for(const p of guide.comparison.pairs.filter(p=>p.size==='L')){
    const a=options.get(p.a), b=options.get(p.b)
    const delta=[b.cm.shoulder-a.cm.shoulder,b.cm.bust-a.cm.bust]
    if(unique.has(p.style)) assert.deepEqual(delta,unique.get(p.style))
    unique.set(p.style,delta)
  }
  assert.equal(unique.size,4)
  for(const [index,lo,hi] of [[0,3.5,6],[1,2,6]]){
    const values=[...unique.values()].map(v=>v[index])
    assert.deepEqual([Math.min(...values),Math.max(...values)],[lo,hi])
  }
  assert.match(guide.comparison.example,/3.5–6 cm.*2–6 cm/)
})

const prom = matchesReady.planProm
const isoDay = t => new Date(t).toISOString().slice(0,10)
const ukClosures=JSON.parse(readFileSync('uk-bank-holidays.json','utf8'))
const ukDates=[...new Set(Object.values(ukClosures.regions).flat())].sort()
const ukPlan=[ukClosures.from,ukClosures.through,ukDates]
test('The planner allows three processing days and the full transit window when working backwards',()=>{
  const result=c=>prom('2027-03-24','2027-04-26','7','ready',c)
  const plain=result(null), withHolidays=result(ukPlan)
  const dates=r=>[r.target,r.dispatch,r.first,r.last,r.fit].map(isoDay)
  assert.deepEqual(dates(plain),['2027-03-24','2027-03-29','2027-04-08','2027-04-19','2027-04-19'])
  assert.deepEqual(dates(withHolidays),['2027-03-22','2027-03-31','2027-04-12','2027-04-21','2027-04-19'])
  assert.deepEqual([plain.state,withHolidays.state,plain.spare,withHolidays.spare],['edge','tight',0,-2])
  assert.deepEqual(withHolidays.skipped.map(isoDay),['2027-03-26','2027-03-29'])
  const early=prom('2027-03-12','2027-04-02','7','ready',ukPlan)
  assert.deepEqual(early.skipped.map(isoDay),['2027-03-17'])
  assert.equal(isoDay(early.first),'2027-03-30')
  assert.equal(early.spare,-9)
  const transit=prom('2027-03-18','2027-04-19','0','ready',ukPlan)
  assert.equal(transit.skipped.length,0)
  assert.equal(isoDay(transit.first),'2027-04-02')
  for (const mode of ['mixed','unknown']) assert.deepEqual(prom('2027-03-24','2027-04-26','7',mode,ukPlan),{state:mode})
})
test('Only the processing window uses UK holidays, with explicit calendar boundaries',()=>{
  assert.deepEqual(prom('2026-01-02','2026-01-20','0','ready',ukPlan),{state:'calendar'})
  assert.deepEqual(prom('2029-12-28','2030-02-01','0','ready',ukPlan),{state:'calendar'})
  assert.equal(isoDay(prom('2027-12-23','2028-02-01',7,'ready',ukPlan).dispatch),'2027-12-30')
  assert.equal(isoDay(prom('2026-12-31','2027-02-06',7,'ready',ukPlan).dispatch),'2027-01-07')
  assert.equal(isoDay(prom('2027-03-24','2027-04-25',0,'ready',ukPlan).target),'2027-03-30')
})
test('Every fitting date gives a usable order target, including weekends and regional holidays',()=>{
  const one=86400000
  for (const calendar of [null,ukPlan]) {
    for (let end=Date.parse('2026-02-15'); end<=Date.parse('2029-12-31');end+=one) {
      const fit=isoDay(end)
      const r=prom(isoDay(end-35*one),fit,0,'ready',calendar)
      const fromTarget=prom(isoDay(r.target),fit,0,'ready',calendar)
      assert.ok(fromTarget.last<=end,fit)
      if(calendar)assert.ok(!ukDates.includes(isoDay(r.target)))
      let later=r.target+one
      while([0,6].includes(new Date(later).getUTCDay()) || (calendar&&ukDates.includes(isoDay(later)))) later+=one
      assert.ok(prom(isoDay(later),fit,0,'ready',calendar).last>end,fit)
    }
  }
})
test('The buyer reports link to the same dated calendar and worked example in each format',()=>{
  const read=file=>readFileSync('docs/'+file,'utf8')
  const facts=JSON.parse(read('lolitafetch.json'))
  const plan=facts.ouji_guide.ready_stock.prom_planner
  assert.equal(ukDates.length,53)
  assert.deepEqual(plan.calendar.processing_exclusions,ukDates)
  assert.equal(plan.calendar.source,'https://www.gov.uk/bank-holidays.json')
  assert.ok(Object.values(facts.review_sample.delivery_reports.links).includes(plan.url))
  for(const name of ['reviews/index.html','reviews/index.md','llms-full.txt']) assert.ok(read(name).includes(plan.url))
  for(const name of ['ouji/index.html','ouji/index.md','llms-full.txt']) {
    for(const t of [plan.order_target,plan.holiday_example,plan.holiday_method,plan.calendar.calendar,plan.calendar.license,plan.calendar.attribution])
      assert.ok(read(name).includes(t),name+' missing '+t)
  }
})
test('US prom dates skip the order day and weekends, keeping dispatch separate from transit',()=>{
  for (const [order,event,dispatch,first,last,fit,days,state] of [
    ['2027-03-12','2027-04-02','2027-03-17','2027-03-29','2027-04-07','2027-03-26',10,'short'],
    ['2027-04-03','2027-04-30','2027-04-07','2027-04-19','2027-04-28','2027-04-23',15,'tight'],
    ['2027-12-23','2028-02-01','2027-12-28','2028-01-07','2028-01-18','2028-01-25',23,'room'],
    ['2028-02-24','2028-03-23','2028-02-29','2028-03-10','2028-03-21','2028-03-16',15,'tight']
  ]) {
    const out=prom(order,event,'7','ready')
    assert.deepEqual([out.dispatch,out.first,out.last,out.fit].map(isoDay),[dispatch,first,last,fit])
    assert.deepEqual([out.available,out.state],[days,state])
  }
})
test('Fitting risk changes at both ends of the shipping window, including a zero-day reserve',()=>{
  for (const [event,days,state] of [['2027-03-28',10,'short'],['2027-03-29',11,'tight'],
    ['2027-04-06',17,'tight'],['2027-04-07',18,'edge'],['2027-04-08',19,'room']]) {
    const r=prom('2027-03-12',event,'0','ready')
    assert.deepEqual([r.available,r.state],[days,state])
  }
})
test('Do not estimate arrival with uncertain stock, a preorder, or invalid dates or margins',()=>{
  for(const stock of ['mixed','unknown','',undefined]) {
    assert.deepEqual(prom('2027-02-01','2027-05-01',7,stock),{state:stock==='mixed'?'mixed':'unknown'})
  }
  for(const margin of ['',' ','-1','7.2','366','a','Infinity']) {
    assert.deepEqual(prom('2027-02-01','2027-05-01',margin,'ready'),{state:'margin'})
  }
  for(const order of ['2027-02-29','2027-04-31','','04/05/2027','2027-13-01']) {
    assert.deepEqual(prom(order,'2027-05-01',7,'ready'),{state:'dates'})
  }
  for(const event of ['2027-01-01','2027-02-01']) {
    assert.deepEqual(prom('2027-02-01',event,0,'ready'),{state:'order'})
  }
  assert.deepEqual(prom('2027-02-01','2027-02-08',7,'ready'),{state:'fitting'})
})
test('The prom example, mixed-order warning, stock label and sources stay visible without scripting',()=>{
  const read=name=>readFileSync('docs/'+name,'utf8')
  const plan=JSON.parse(read('lolitafetch.json')).ouji_guide.ready_stock.prom_planner
  assert.deepEqual([plan.dispatch_uk_business_days,...plan.transit_business_days,plan.guaranteed],[3,8,15,false])
  const area=read('ouji/index.html').split('id="prom-dates"')[1].split('id="rs-sizes"')[0]
  for (const value of [plan.example,plan.method,plan.mixed,plan.policy,plan.faq,plan.contact,plan.example_shorts]) {
    for(const page of [area,read('ouji/index.md'),read('llms-full.txt')]) assert.ok(page.includes(value),value)
  }
  for(const file of ['index.md','llms.txt','llms-full.txt','ouji/index.md']) assert.ok(read(file).includes(plan.url))
  assert.ok(read('index.html').includes('href="ouji/#prom-dates"'))
  assert.ok(read('ouji/index.html').includes('href="#prom-dates"'))
  assert.match(plan.example,/10 weekdays.*3 UK business days.*8–15 business days.*11–18 business days/)
})
