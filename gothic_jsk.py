"""Compare prices for the JSK and the cheapest selected item on each listing."""
from csv import writer
from hashlib import sha256
from html import escape as esc
from string import Template
import json,re
DATE='2027-01-02'
TITLE='Gothic Lolita JSK prices at LolitaFetch'
SUMMARY='Check what the starting price buys on 39 Gothic Lolita listings. Find a jumper skirt by name and budget or open the matching accessory on its own.'
LEAD='On 15 of 39 listings, the lowest price bought a separate piece. Infanta’s Midnight Magic hair clips cost $4 and the jumper skirt (JSK) cost $47. For Lilith’s Cage, $4 bought a headdress and $68 bought the navy JSK.'
SCOPE='US prices on 2 January 2027 before shipping and discounts. Each link opens the size and colour we checked. Confirm the current price and availability in the store.'
SOURCE='https://lolitafetch.com/collections/gothic-lolita-jsk-dresses'
COMPARE='https://lolitafetch.com/pages/gothic-jsk-prices'
METHOD='We checked 519 options on 39 product pages. For each listing, we compared the lowest selectable price with the lowest price that included a jumper skirt (JSK). A JSK can come in a set. Where several choices tied, we show one example. Photos show the design and may include styling pieces. Follow the option label for what you get.'
def render(root,out,site,org,logo):
    base=site+'gothic-jsk/'
    target=out/'gothic-jsk'
    file='gothic-jsk-'+DATE+'.csv'
    records=json.loads((root/('gothic-jsk-'+DATE+'.json')).read_text())
    assert len(records)==len({r['product'] for r in records})==39
    assert sum(bool(r['extra'])for r in records)==15 and sum(r['dress']['usd']<50 for r in records)==15
    rows=sorted(records,key=lambda r:(r['dress']['usd'],r['design']))
    values=dict(url=base,csv=base+file,collection=SOURCE,guide=COMPARE,market='US',currency='USD',observed=DATE,
                current_offer=False,method=METHOD,scope=SCOPE,lead=LEAD,listings=rows)
    md=[f'# [{TITLE}]({base})',LEAD,SCOPE,METHOD,
        f'[Gothic JSK collection]({SOURCE}) · [15 dress and accessory pairs]({COMPARE}) · [Price data]({base+file})',
        '| Shop label and design | Lowest price | What it buys | Option with JSK |\n|---|---:|---|---|']
    html=[]
    with (target/file).open('w',encoding='utf-8',newline='')as stream:
        w=writer(stream,lineterminator='\n')
        w.writerow(['date_utc','market','shop_label','design','starting_usd','includes_jsk','item','size','price_usd','url'])
        for r in rows:
            d,x=r['dress'],r['extra']
            name=r['design']
            assert (x or d)['usd']==r['card'] and (not x or x['usd']<d['usd'])
            assert re.fullmatch(r'https://lolitafetch\.com/cdn/shop/files/[^?#]+\?v=\d+&width=240',r['photo'])
            if x:assert x['url'].split('?')[0]==d['url'].split('?')[0]
            def link(item,include):
                url=item['url']
                assert re.fullmatch(r'https://lolitafetch\.com/products/[a-z0-9-]+\?variant='+item['variant'],url)
                cells=[DATE,'US',r['brand'],name,r['card'],'yes' if include else 'no',item['item'],item['size'],item['usd'],url]
                assert all(str(t)[0]not in '=+-@'for t in cells)
                w.writerow(cells)
                label=f'{item["item"]} · {item["size"]}'
                value='$'+str(item['usd'])
                aria=esc(f'{name}, {label}, {value}')
                return (f'<a href="{url}" aria-label="{aria}"><b>{value}</b><span>{esc(label)} ↗</span></a>',f'[{label} · {value}]({url})')
            jsk,jmd=link(d,True)
            if x:low,lmd=link(x,False)
            else:low,lmd='<span class="same">Includes the JSK</span>','Includes the JSK'
            photo=esc(r['photo'])
            row=f"""<li id="listing-{r['product']}" data-index="{r['index']}" data-start="{r['card']}" data-price="{d['usd']}" data-extra="{int(bool(x))}">
  <div class="identity"><img src="{photo}" width="90" height="108" alt="" loading="lazy"><div><small>{esc(r['brand'])}</small><h2>{esc(name)}</h2></div></div>
  <div class="purchase"><small>{'Separate item' if x else 'Starting at $'+str(r['card'])}</small>{low}</div>
  <div class="purchase"><small>With the JSK</small>{jsk}</div>
</li>"""
            html.append(row)
            md.append(f'| {r["brand"]} · {name} | ${r["card"]} | {lmd} | {jmd} |')
    schema={'@context':'https://schema.org','@type':'Dataset','url':base,'@id':base+'#prices','name':TITLE,
            'description':METHOD,'inLanguage':'en','creator':org,'dateModified':DATE,'temporalCoverage':DATE,
            'variableMeasured':['US starting price','US price with JSK','Selected size','Included item'],
            'distribution':{'@type':'DataDownload','contentUrl':base+file,'encodingFormat':'text/csv'}}
    version=sha256((target/'prices.css').read_bytes()+(target/'prices.js').read_bytes()).hexdigest()[:12]
    prices=''.join(f'<option value="{p}">${p}</option>'for p in sorted({r['card']for r in rows}))
    page=Template((root/'gothic_jsk.html').read_text()).substitute(title=TITLE,url=base,logo=esc(logo),version=version,
       summary=esc(SUMMARY),lead=esc(LEAD),scope=esc(SCOPE),source=SOURCE,method=esc(METHOD),compare=COMPARE,
       schema=json.dumps(schema,ensure_ascii=False),prices=prices,rows='\n'.join(html),file=file)
    (target/'index.html').write_text(page)
    doc='\n\n'.join(md[:5])+'\n\n'+'\n'.join(md[5:])+'\n'
    (target/'index.md').write_text(doc)
    return values,doc
