"""Join exact prices and garment charts to listing-level review counts."""
from html import escape as esc
from collections import defaultdict
import csv, json

DATE='2027-01-01'
SIZES=['S','M','L','XL','2XL']
TITLE='Which dress does the rating cover?'
INTRO=('At LolitaFetch, Infanta’s Poodle dress costs $75 and its headbow costs $13. '
       'The two reviews cover all ten options. Check which piece the buyer describes.')
METHOD=('We matched six of our 63 rated listings to our Chinese label and Qi dress guides. '
        'LolitaFetch is the retailer. The names below identify the labels behind the designs. '
        'A listing score cannot tell you how a specific size fits.')
NOTE=('US prices on January 1, 2027, before shipping and discounts. Compare the garment measurements with a dress you own. '
      'A dash means the chart gives no waist measurement. Confirm the option, price and availability in the shop.')
DETAILS={
 'macaron':('Macaron Dolly House','The one-piece dress (OP) and headbows share this page. Choose Individual Item and an OP colour for the dress. The length includes lace.'),
 'poodle':('Poodle','Choose an OP colour for the dress. The size M Poodle measures 2 cm less at the bust, waist and length than the size M Macaron Dolly House.'),
 'cocoa':('Caramel Cocoa','The back of this jumper skirt (JSK) stretches. Both bust and waist have a range.'),
 'madoka':('Madoka Magica','The price is for the Madoka Kaname set. Use the dress chart for this set. Homura Akemi has separate charts for the blouse, jacket and skirt.'),
 'rain':('Flower Rain','Choose Pink JSK for the dress alone. The neck accessory, cuffs and gift box are optional. The rating covers those combinations too.'),
 'woodland':('Woodland Fawn','One rating covers two dresses, separates and accessories. The high-bust chart lists L, but we could select only S and M for that cut.')
}
def measure(n):
    return '–'.join(map(str,n)) if n else '—'
def formatted(n):
    if not n:return '—'
    inches='–'.join(f'{x/2.54:.1f}'.removesuffix('.0') for x in n)
    return f'<span data-cm="{measure(n)}" data-inch="{inches}">{measure(n)}</span>'
def choice(k,o):
    text=o['option']
    if k=='madoka':return 'Madoka Kaname set'
    if k=='cocoa':return 'Plaid JSK'
    if k=='rain':return 'Pink JSK'
    if k=='woodland':return 'Tiered dress' if text.startswith('Fawn Tiered') else 'High-bust dress'
    assert text.startswith('Individual Item / ')
    color=text.split(' / ')[1].split(' - ',1)[1].replace('Black - White','Black and white')
    return color+(' headbow' if o['chart'] is None else ' OP')
def build(root, target, site, by_id, latest):
    url=site+'reviews/#dress-sizes'
    items=json.loads((root/f'rated-dresses-{DATE}.json').read_text())
    labels={r['url']:r for r in csv.DictReader((target.parent/'dress-labels-us.csv').read_text(encoding='utf-8-sig').splitlines())}
    qi=json.loads((root/'qi-fit-2026-12-30.json').read_text())['options']
    records={r['url'] for r in qi}|set(labels)
    assert {r.split('?')[0] for r in records}&{r['url'] for r in by_id.values()}=={v['listing'] for v in items.values()}
    groups=[]
    md=[f'## [{TITLE}]({url})',INTRO,METHOD,NOTE]
    csv_rows=[]
    for k,(name,text) in DETAILS.items():
        p=items[k]
        product=p['product']
        assert latest[product]==p['review'] and by_id[product]['url']==p['listing']
        n=p['review']
        rating=f'{n["score"]:g}/5 · {n["count"]} '+('review' if n['count']==1 else 'reviews')+f' across {n["variants"]} options'
        brand=p['brand']
        p.update(name=name,note=text,scope=rating)
        found=[labels[v['url']] for v in p['dresses'] if v['url'] in labels]
        assert all(r['brand']==brand and r['release']==name for r in found)
        if found:
            archive=found[0]['archive']
            caption=found[0]['brand_search']+' · '+found[0]['archive_search']
        elif k=='rain':
            archive='https://lolitafetch.com/pages/chinese-lolita-brands/han-gu-liang'
            caption='Hanguliang · 韩菇凉'
        else:
            assert k=='woodland'
            archive=site+'#qi-size'
            caption='Compare both Qi cuts'
        p.update(credit_url=archive,credit_label=caption)
        md.extend([f'### {brand} · {name}',f'[{caption}]({archive}) · {rating}',text])
        lines=defaultdict(list)
        for r in p['dresses']+p['headbows']:
            assert r['url']==p['listing']+'?variant='+r['variant'] and r['checked_at'].startswith(DATE)
            assert bool(r['chart'])==(r['size'] in SIZES)
            r['short']=choice(k,r)
            c=r['chart'] or {}
            csv_rows.append([DATE,brand,name,r['option'],r['size'],r['usd'],measure(c.get('bust_cm')),measure(c.get('waist_cm')),
                c.get('length_cm',''),c.get('length_basis',''),c.get('max_body_bust_cm',''),c.get('max_body_waist_cm',''),
                n['score'],n['count'],n['variants'],r['url'],p['listing']])
            if c:
                cut='OP' if k in ('poodle','macaron') else r['short']
                lines[(cut,r['size'])].append(r)
        parts=[]
        for (cut,size),rows in sorted(lines.items(),key=lambda t:(t[0][0],SIZES.index(t[0][1]))):
            chart=rows[0]['chart']
            assert all(x['chart']==chart and x['usd']==rows[0]['usd'] for x in rows)
            bust,waist,length=chart['bust_cm'],chart['waist_cm'],[chart['length_cm']]
            price='$'+str(rows[0]['usd'])
            extra=body=''
            if k=='madoka':
                bb,bw=chart['max_body_bust_cm'],chart['max_body_waist_cm']
                extra=f'<p class="max-body">Recommended body maximum · Bust {formatted([bb])} / waist {formatted([bw])} <span data-unit>cm</span></p>'
                body=f' Recommended body maximum {bb} cm bust and {bw} cm waist.'
            basis={'Length Excluding Straps':'Without straps','Front Centre Length':'Front centre'}.get(chart['length_basis'],'Length')
            vals=[('Bust',bust),('Waist',waist),(basis,length)]
            stats=''.join(f'<div><dt>{s}</dt><dd>{formatted(ns)}</dd></div>'for s,ns in vals)
            links=''.join(f'<a class="ref" aria-label="{esc(name+" · "+r["short"]+" · "+size+" · "+price)}" href="{r["url"]}">{esc(r["short"])} ↗</a>' for r in rows)
            parts.append(f"""<div class="dress-line" data-size="{size}">
<div class="dress-title"><strong>{esc(cut)} · {size}</strong><span>{price}</span></div>
<dl>{stats}</dl>{extra}<div class="dress-links">{links}</div></div>""")
            measurements=', '.join(f'{label.lower()} {measure(ns)} cm' if ns else f'{label.lower()} unlisted' for label,ns in vals)
            md.append(f'**{cut} · {size} · {price}** · {measurements}.{body} '+' · '.join(f'[{r["short"]}]({r["url"]})'for r in rows))
        bows=''
        if p['headbows']:
            markup=[]
            for r in p['headbows']:
                label=r['short']+' · $'+str(r['usd'])
                markup.append(f'<a href="{r["url"]}" class="ref">{esc(label)} ↗</a>')
            bows='<details><summary>Headbows sold separately · $'+str(p['headbows'][0]['usd'])+'</summary><div class="dress-links">'+''.join(markup)+'</div></details>'
            md.append('Headbows sold separately · '+' · '.join(f'[{r["short"]} · ${r["usd"]}]({r["url"]})' for r in p['headbows']))
        groups.append(f"""<div class="dress-group" id="rated-{k}" data-brand="{esc(brand)}" data-listing="{product}" data-search="{esc(brand+' '+name+' '+(caption if k!='woodland' else ''))}">
<p class="rated-brand">{esc(brand)}</p><h3>{esc(name)}</h3><p class="rated-summary">{rating}</p>
{''.join(parts)}<p>{esc(text)}</p><a class="ref" href="{archive.replace(site,'../')}">{esc(caption)} ↗</a>
{bows}</div>""")
    assert len(csv_rows)==len({r[-2]for r in csv_rows})==41
    file=f'dress-options-{DATE}.csv'
    with (target/file).open('w',encoding='utf-8',newline='')as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('date_utc brand design option size usd bust_cm waist_cm length_cm length_basis body_bust_max_cm body_waist_max_cm listing_score_out_of_5 listing_review_count listing_variant_count selected_url listing_url'.split())
        writer.writerows(csv_rows)
    scope='Each listing’s rating is repeated for its options. Count each listing only once.'
    download=site+'reviews/'+file
    md.append(f'[{len(csv_rows)} options in CSV]({download}) · {scope}')
    options=lambda names:''.join(f'<option>{esc(v)}</option>'for v in names)
    brands=sorted({p['brand']for p in items.values()})
    size_opts=options(SIZES).replace('<option>M','<option selected>M')
    html=f"""<section id="dress-sizes" class="wrap" aria-labelledby="dress-heading">
<p class="kicker">Five Chinese labels · Six listings</p><h2 id="dress-heading">{TITLE}</h2>
<p>{INTRO}</p><p class="rated-note">US prices before shipping · 1 Jan 2027 · A dash means the waist is unlisted.</p>
<details class="dress-method"><summary>How to read these figures</summary><p>{METHOD}</p><p>{NOTE}</p></details>
<div id="dress-fields" hidden>
<label>Label<select id="dress-label"><option value="">All labels</option>{options(brands)}</select></label>
<label>Dress size<select id="dress-size"><option value="">All sizes</option>{size_opts}</select></label>
<label>Measurements<select id="dress-unit"><option value="cm">Centimetres</option><option value="inch">Inches</option></select></label>
<button type="button" id="dress-reset">Show all</button></div>
<p id="dress-total" role="status" aria-atomic="true">36 dress or set options · Garment measurements in cm</p>
<div class="rated-grid">{''.join(groups)}</div>
<p class="rated-note"><a class="ref" href="#lookup">Search the 63 listings by name or product link ↓</a></p>
<p class="rated-note"><a class="ref" href="{file}" download>Download 36 dress and 5 headbow options ↓</a> {scope}</p>
</section>"""
    return dict(url=url,question=TITLE,answer=INTRO,method=METHOD,date_utc=DATE,market='US',currency='USD',current_offer=False,scope=NOTE,
                csv=download,csv_scope=scope,listings=items),html,'\n\n'.join(md)
