"""A separate comparison of paired sizes and labels without garment charts."""
import json

TITLE='What changes from 4XL to 5XL?'
LEAD=('In 5XL, Strawberry Chantilly and Gothic Maid Wardrobe both measure 110 cm at the waist. '
      'Strawberry Chantilly has a 130 cm bust. Gothic Maid Wardrobe has a 120 cm bust in both lengths.')
SCOPE=('LolitaFetch sells these pieces. We checked the selected options and US prices before shipping on 29 December 2026. '
       'The tables use published garment measurements. These examples sit outside the 23 designs in the filter and CSV.')
GROUPS={
    'op':('Strawberry Chantilly','Short-sleeved dress without the hat'),
    'mint':('Choco Mint Froufrou','Mint JSK with mini top hat'),
    'short':('Gothic Maid Wardrobe · short','Short dress with apron and detachable sleeves'),
    'long':('Gothic Maid Wardrobe · long','Long dress with apron and detachable sleeves'),
}
LAYER='Does the matching blouse fit too?'
LAYER_NOTE=('The 5XL Choco Mint Froufrou chart gives a bust range of 124–134 cm for the jumper skirt and a single figure of 124 cm for the short-sleeved blouse. '
            'Compare the blouse with one you can button comfortably. If you have one already, the mint JSK with its hat costs $19 less than the set.')
SIX='Which dresses have a 6XL option?'
LIMIT=('We found four jumper skirts with a 6XL option we could select. None of the four listings gave both a confirmed garment bust and waist for that size. '
       'Before ordering, ask for the finished bust, waist and length in centimetres. For shirring, ask for relaxed and stretched measurements.')
SIXES={
    'berry':('Berry Country Picnic','Long JSK with belt','This option includes the belt. Choose a separate bundle if you need a bonnet or petticoat.'),
    'jade':('Starlight Nocturne by Jade Star River','Black JSK only','The back has shirring and adjustable lacing. The necklace, cuffs and headwear are separate options on the same page.'),
    'pink':('Pastel Bow Princess','Pink JSK only','The veil, train and hair ribbon come with the full set. Check the option name for a petticoat.'),
    'moon':('Moonlit Bridal','White JSK','The label says “bust 130” without identifying whether it refers to the body or the dress. Leave that figure out of a garment comparison until confirmed.'),
}

def render(root,url,date):
    data=json.loads((root/f'extended-{date}.json').read_text())
    assert len(data)==len({r['url'] for r in data.values()})==14
    assert data['op5']['waist']==data['short5']['waist']==data['long5']['waist']=='110'
    assert data['op5']['bust']=='130' and data['short5']['bust']==data['long5']['bust']=='120'
    assert data['set5']['bust']=='124–134' and data['set5']['blouse_bust']=='124'
    anchor=url+'#extended'
    md=[f'## [{TITLE}]({anchor})','',LEAD,'',SCOPE,'']
    tables=[]
    for key,(design,piece) in GROUPS.items():
        md.extend([f'### {design}', '',piece,'','| Size | Bust (cm) | Waist (cm) | Length (cm) | USD |','|---|---:|---:|---:|---:|'])
        rows=[]
        for n in ('4','5'):
            v=data[key+n]
            assert v['size']==n+'XL'
            size,link,cost=v['size'],v['url'],'$'+str(v['usd'])
            v.update(design=design,piece=piece)
            cells=''.join(f'<td data-label="{k.title()}" data-cm="{v[k]}">{v[k]}</td>' for k in ('bust','waist','length'))
            rows.append(f'<tr><th scope="row"><a class="ref" aria-label="{design}, {size}" href="{link}">{size} ↗</a></th>{cells}<td data-label="USD">{cost}</td></tr>')
            md.append(f'| [{size}]({link}) | {v["bust"]} | {v["waist"]} | {v["length"]} | {cost} |')
        md.append('')
        tables.append(f'''<table><caption>{design}<small>{piece} · <span class="extended-unit">cm</span></small></caption>
            <thead><tr><th scope="col">Size</th><th scope="col">Bust</th><th scope="col">Waist</th><th scope="col">Length</th><th scope="col">USD</th></tr></thead>
            <tbody>{''.join(rows)}</tbody></table>''')
    md.extend(['### '+LAYER,'',LAYER_NOTE,''])
    links=[]
    for n in ('4','5'):
        v=data['set'+n]
        alt=data['mint'+n]
        assert v['usd']-alt['usd']==19 and all(v[k]==alt[k] for k in ('size','bust','waist','length'))
        v.update(design=GROUPS['mint'][0],piece='Mint JSK, mini top hat and short-sleeved blouse')
        label=f'{v["size"]} set · {v["blouse_bust"]} cm blouse bust · ${v["usd"]}'
        links.append(f'<a class="ref" href="{v["url"]}">{label} ↗</a>')
        md.append(f'- [{label}]({v["url"]})')
    md.extend(['',f'### [{SIX}]({url}#six-xl)','',LIMIT,''])
    items=[]
    for key,(design,piece,note) in SIXES.items():
        v=data[key]
        assert v['size']=='6XL' and set(v)=={'url','usd','size'}
        v.update(design=design,piece=piece,note=note)
        label=f'{piece} · 6XL · ${v["usd"]}'
        items.append(f'<div><dt>{design}</dt><dd>{note} <a class="ref" href="{v["url"]}">{label} ↗</a></dd></div>')
        md.extend([f'**{design}** · [{label}]({v["url"]})','',note,''])
    html=f'''<section class="wrap reference" id="extended" aria-labelledby="extended-title">
    <h2 id="extended-title">{TITLE}</h2>
    <p>{LEAD}</p><p class="note">{SCOPE}</p>
    <button hidden type="button" id="extended-switch">Show dress charts in inches</button>
    <div class="blouse-charts">{''.join(tables)}</div>
    <h3>{LAYER}</h3><p>{LAYER_NOTE}</p><div class="layer-links">{''.join(links)}</div>
    <h3 id="six-xl">{SIX}</h3><p>{LIMIT}</p><dl>{''.join(items)}</dl>
    </section>'''
    return dict(url=anchor,checked=date,scope=SCOPE,currency='USD',measurement_unit='cm',comparison=LEAD,
                layering=LAYER_NOTE,limits_6xl=LIMIT,options=list(data.values())),html,md
