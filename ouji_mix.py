"""Build a dated size comparison and a no-script index of verified US store options."""
from html import escape as e
from urllib.parse import urlsplit
import json

TITLE='Can I mix sizes in an Ouji set?'
def price_example(design):
    values={o['style']:o['usd'] for o in design['options']}
    clothes=sum(values[part] for part in ('Jacket','Shirt','Shorts'))
    collar=values['Detachable Collar']
    bundle,=[v for k,v in values.items() if '+' in k]
    return ('At LolitaFetch, choose the pieces separately to mix sizes. A Silver Covenant jacket in M, '
            f'shirt in L and shorts in M cost ${clothes} together. Add the ${collar} detachable collar for a total of ${clothes+collar}. '
            f'The ${bundle} four-piece set uses one size for all three garments.')
SCOPE=('Letters from Unknown Star, also called Uncharted Stars. US prices before shipping and discounts, '
       'checked 29 December 2026 at 19:04–19:11 UTC. Check your size and the current price again on the product page.')
FIT=('Use a jacket, shirt and shorts that fit you as a guide. These are garment measurements in centimetres. '
     'Allow 2–3 cm for hand measurement. The jacket and shirt have separate charts.')
COMPARE=('Both pairs of shorts measure 46 cm long in M. The Silver Covenant waistband runs from 68 to 78 cm. '
         'Heir runs from 70 to 80 cm. The M jackets measure 96 and 104 cm around the chest, respectively.')
WARN=('Heir has a row for L in the top chart. We found an L jacket and L shorts, but no separate L top. '
      'The L set was sold out. The M top measures 37 cm across the shoulders and the XL measures 39 cm.')
def size_text(c):
    if 'Shoulder Width' in c:
        return ' · '.join(a+' '+c[k] for k,a in [('Shoulder Width','Shoulders'),('Bust','Chest'),('Sleeve Length','Sleeve')])
    return 'Waist '+c['Waist'].replace('-','–')+' · Hips '+c['Hips']+' · Length '+c['Trouser Length']
def render(root,base):
    data=json.loads((root/'mix-2026-12-29.json').read_text())
    assert data['market']=='US' and data['currency']=='USD'
    assert data['from_utc'].startswith('2026-12-29T19:04') and data['to_utc'].startswith('2026-12-29T19:11')
    lead=price_example(data['designs'][0])
    data.update(url=base+'#mix-sizes',scope=SCOPE,fit=FIT,availability_note=WARN,example=lead)
    md=[f"## [{TITLE}]({data['url']})",lead,SCOPE,FIT,COMPARE,WARN]
    sections=[]
    seen=set()
    for i,d in enumerate(data['designs']):
        name=d['name']
        assert name==['Silver Covenant','Heir'][i]
        labels=['Jacket','Shirt' if i==0 else 'Top','Shorts']
        if i==0:labels.append('Detachable Collar')
        bundle=next(r['style']for r in d['options'] if '+' in r['style'])
        assert sorted(bundle.split(' + '))==sorted(labels)
        desc=bundle.replace(' + ', ', ')
        md.extend([f'### {name}',f'The set includes {desc.lower()}.'])
        rows=[]
        for part in [bundle,*labels]:
            choices=[o for o in d['options'] if o['style']==part]
            prices={o['usd']for o in choices}
            assert len(prices)==1
            price,=prices
            display='Full set' if part==bundle else part
            if part=='Detachable Collar':assert [o['size'] for o in choices]==['One Size']
            elif part==bundle:assert [o['size']for o in choices]==(['S','M','L','XL'] if not i else ['S','M','XL','2XL'])
            else:assert list(d['measurements_cm'][part])==[o['size']for o in choices]
            links=[];lines=[]
            for o in choices:
                u=o['url']
                parsed=urlsplit(u)
                assert parsed.hostname=='lolitafetch.com' and parsed.scheme=='https' and parsed.path.startswith('/products/') and parsed.query[8:].isdecimal() and parsed.query.startswith('variant=')
                assert u not in seen
                seen.add(u)
                s=o['size']
                if part==bundle:measure=desc
                elif part=='Detachable Collar':measure='Sold separately in One Size'
                else:measure=size_text(d['measurements_cm'][part][s])
                links.append(f'<a href="{e(u)}" aria-label="{e(name)} {e(display)} {e(s)}, ${price}" data-size="{e(s)}" data-figures="{e(measure)}">{s}</a>')
                lines.append(f'[{s}]({u}) · {measure}')
            rows.append(f'<div class="mx-line" data-piece="{display}" data-usd="{price}"><strong>{display} ${price}</strong><div>{"".join(links)}</div></div>')
            md.append(f'**{display} · ${price}**\n\n'+'\n'.join('- '+s for s in lines))
        sections.append(f'<div class="mx-store" data-name="{name}"><h3>{name}</h3><p>{desc}</p>{"".join(rows)}</div>')
    assert len(seen)==35
    html=f"""<section class="wrap" id="mix-sizes" aria-labelledby="mix-heading">
<div class="mx-intro"><p class="kicker">Ouji separates · US dollars</p><h2 id="mix-heading">{TITLE}</h2>
<p>{lead}</p>
<p>{COMPARE}</p>
<h3>What if I need Heir in L?</h3><p>{WARN}</p><p class="note">{FIT}</p>
<p class="note">{SCOPE}</p></div>
<div class="mx-tool" hidden>
<label for="mx-design">Choose an outfit</label><select id="mx-design"><option>Silver Covenant</option><option>Heir</option></select>
<p class="note">Garment measurements in cm. Each outfit starts in M.</p>
<div id="mx-parts"></div>
<div id="mx-result" role="status" aria-atomic="true"></div>
</div>
<details class="mx-index" open><summary>All 35 store options by piece and size</summary>
<p>Each size opens one option. Use the full set link only if you want every piece in the same clothing size.</p>
<div class="mx-columns">{''.join(sections)}</div>
</details></section>"""
    return data, html,'\n\n'.join(md)
