"""A paired chart for eight listings. Each link buys both pieces in one size."""
from html import escape
from hashlib import sha256
from collections import defaultdict
import csv, json

TITLE = 'Will both pieces of a 4XL set fit?'
TEXT = ('Compare a blouse and a jumper skirt (JSK) you already wear together. Enter the full circumference of each garment. '
        'One size selection covers both pieces in these Yueele sets.')
EXAMPLE = ('For a 122 cm JSK bust, a 112 cm waist and a 124 cm blouse bust, Pink Garden in 4XL meets all three minimums. '
           'Its skirt waist measures 118 cm. Cocoa Bunny Sailor has the same 122 cm JSK bust but a 106 cm waist.')
DETAIL = ('Lavender Tea Garden and Botanical Tea Garden each list a 4XL JSK bust of 118–132 cm and a blouse bust of 124 cm. '
          'The blouse has its own limit. These are separate listings with matching chart values.')
SCOPE = ('LolitaFetch checked 20 US options across eight Yueele listings on 30 December 2026. '
         'Each colour link opens the named size and includes the blouse. Prices exclude shipping and discounts. '
         'A dash marks a missing measurement. Ask about the waist or fabric stretch before ordering.')
SOURCE = 'https://lolitafetch.com/blogs/lolita-fashion-styles/yueele-plus-size-lolita-jsk-blouse-fit'
FIELDS = ['jsk_bust','jsk_waist','blouse_bust','blouse_shoulder','blouse_sleeve']
LABELS = ['JSK bust','JSK waist','Blouse bust','Shoulder','Sleeve']
def fmt(value):
    if value is None:return ''
    if isinstance(value,int):return str(value)
    a,b=value
    assert 0<a<=b
    return str(a) if a==b else f'{a}–{b}'

def render(root,folder,base,org):
    data=json.loads((root/'yueele-sets-2026-12-30.json').read_text())
    assert len(data)==len({p['url'] for p in data})==20
    name='yueele-sets-2026-12-30.csv'
    grouped=defaultdict(list)
    with (folder/name).open('w',encoding='utf-8',newline='')as raw:
        writer=csv.writer(raw,lineterminator='\n')
        writer.writerow(['checked_utc','brand','listing','size','option',*[f+'_cm' for f in FIELDS],'usd','url'])
        for p in data:
            assert p['url'].startswith('https://lolitafetch.com/products/yueele-')and '?variant='in p['url']
            assert p['size'] in ('3XL','4XL') and p['checked_utc'].startswith('2026-12-30')
            grouped[(p['size'],p['name'])].append(p)
            writer.writerow([p['checked_utc'],'Yueele',p['name'],p['size'],p['option'],*[fmt(p[f])for f in FIELDS],p['usd'],p['url']])
    assert len(grouped)==16
    anchor=base+'#blouse-sets'
    md=[f'## [{TITLE}]({anchor})','',TEXT,'',EXAMPLE,'',DETAIL,'',SCOPE,'',
        '| Yueele size and set | '+ ' | '.join(LABELS)+' | USD |',
        '|---|---:|---:|---:|---:|---:|---:|']
    rows=[]
    for size,title in sorted(grouped,key=lambda key:(key[0]!='4XL',key[1]!='Pink Garden',key[1])):
        options=grouped[size,title]
        p=options[0]
        assert all(x[k]==p[k] for x in options for k in [*FIELDS,'usd'])
        cells='';values=[]
        for key,label in zip(FIELDS,LABELS):
            val=fmt(p[key])
            cells+=f'<td data-label="{label}" data-pair-cm="{val}">{val or "—"}</td>'
            values.append(val or '—')
        links=[]; plain=[]
        for x in options:
            parts=x['option'].split(' + ')
            jsk,=[s.removesuffix(' JSK')for s in parts if s.endswith(' JSK')]
            blouse,=[s.removesuffix(' Blouse') for s in parts if s.endswith(' Blouse')]
            desc=f'{jsk} JSK + {blouse.lower()} blouse'
            url=x['url']
            links.append(f'<a class="ref" href="{escape(url)}" aria-label="{title}, {size}, {desc}">{desc} ↗</a>')
            plain.append(f'[{desc}]({url})')
        amount='$'+str(p['usd'])
        rows.append(f'<tr data-size="{size}"><th scope="row">{title} · {size}<small data-result></small>{"".join(links)}</th>'
                    f'{cells}<td data-label="USD">{amount}</td></tr>')
        md.append('| '+' | '.join([f'{title} · {size} · '+', '.join(plain),*values,amount])+' |')
    md.extend(['',f'[Download the set measurements in centimetres]({base+name}) · [How to measure each piece]({SOURCE})',''])
    fields=''.join(f'<label>{label} (<span class="pair-unit">cm</span>)<input type="text" id="pair-{key}" inputmode="decimal" autocomplete="off" placeholder="Any" aria-describedby="pair-help"></label>'
                   for key,label in zip(['bust','waist','blouse'],LABELS))
    headers=''.join(f'<th scope="col">{label}</th>' for label in LABELS)
    html=f'''<section class="wrap browse" id="blouse-sets" aria-labelledby="pair-title">
    <p class="kicker">Yueele · 3XL and 4XL</p><h2 id="pair-title">{TITLE}</h2>
    <p>{TEXT}</p><p>{EXAMPLE}</p>
    <div id="pair-controls" hidden>
      <div class="filters">
      <label>Set size<select id="pair-size"><option selected>4XL</option><option>3XL</option><option value="">Both</option></select></label>
      <label>Units<select id="pair-units"><option value="cm">cm</option><option value="in">inches</option></select></label>
      {fields}</div>
      <p class="note" id="pair-help">Enter minimum garment measurements. If the lower end of a range falls short, check how far the fabric stretches. Missing values cannot confirm a match. Inches are rounded to two decimals. Measurements stay in your browser.</p>
      <div class="pair-tools"><button id="pair-example" type="button">Try the Pink Garden example</button><button type="button" id="pair-reset">Reset</button></div>
      <p role="status" id="pair-status"></p>
      <label id="pair-all-label" hidden><input type="checkbox" id="pair-all"> Show the other sets and why they were excluded</label>
      <p id="pair-empty" hidden>No confirmed matches. Check the other sets or change a minimum.</p>
    </div>
    <table id="pair-table"><caption>Garment measurements in <span class="pair-unit">cm</span>. Shoulder width and sleeve length refer to the blouse.</caption>
    <thead><tr><th scope="col">Set and colour</th>{headers}<th scope="col">USD</th></tr></thead>
    <tbody>{"".join(rows)}</tbody></table>
    <p>{DETAIL}</p><p class="note">{SCOPE}</p>
    <div class="files"><a href="{name}" download>3XL and 4XL sets <span>CSV ↓</span></a>
    <a href="{SOURCE}">How to measure both pieces <span>Guide ↗</span></a></div></section>'''
    record=dict(url=anchor,brand='Yueele',market='US',currency='USD',unit='cm',checked='2026-12-30',current_offer=False,
                scope=SCOPE,example=EXAMPLE,comparison=DETAIL,guide=SOURCE,csv=base+name,options=data)
    schema={'@type':'Dataset','@id':anchor,'url':anchor,'name':'Yueele JSK and blouse measurements in 3XL and 4XL',
        'description':SCOPE,'datePublished':record['checked'],'temporalCoverage':record['checked'],'creator':{'@id':org['@id']},
        'variableMeasured':LABELS+['Set price (USD)'],'isBasedOn':[x['url'] for x in data],
        'distribution':{'@type':'DataDownload','contentUrl':base+name,'encodingFormat':'text/csv'}}
    versions=[sha256((folder/('pairs.'+kind)).read_bytes()).hexdigest()[:12]for kind in ('js','css')]
    return record,html,md,schema,versions
