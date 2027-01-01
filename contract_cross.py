"""Render a dress and bolero selection guide from the same dated observations in all formats."""
from html import escape as e
from urllib.parse import urlsplit
import json
from us_prices import refresh

TITLE='Which Ocelot Contract Cross listing is the dress?'
LEAD=('The Ocelot Contract Cross short jumper skirt (JSK) was $76 in black or white at LolitaFetch. '
      'The rounded bolero cost $27 separately, bringing the pair to $103. '
      'The six-colour JSK was $61, or $88 with the collared bolero.')
SCOPE=('US prices checked on 1 January 2027 UTC, before shipping. '
       'Photos show styling ideas. Each link selects one garment. Check the price and stock for your size before ordering.')
SHORT='The short JSK includes a chest pad, removable chain and bow. The dress and the rounded bolero skip L. Choose a colour for each piece.'
COLOUR=('The six-colour JSK has a detachable chest bow. The bolero has a pointed collar and removable butterfly cuff accents. '
        'Ask for both size charts before selecting a pair.')
LARGE=('The short JSK page links to a different listing for black L. It showed $150 for the dress alone. '
       'The six-colour listing also had a black L at $61. Neither gave a dress length for L. We could not confirm the cuts were identical. '
       'Ask for the length, relaxed bust and stretched bust of the exact option. The short JSK chart applies only to the first table.')
BRAND=('Our label directory pairs Ocelot with 豹了个猫 and records 契约十字2022 as a JSK. '
       'The community archive Lolibrary uses Leopard Cat for a bolero and OCELOT for a vest. '
       'Those measurements describe tops. To check a particular dress, ask the seller for the release year and photos of its sewn-in label and trim.')
SOURCES=[
    ('Ocelot · 契约十字2022','https://lolitafetch.com/pages/chinese-lolita-brands/bao-le-ge-mao#series-27729'),
    ('Leopard Cat bolero · Lolibrary','https://lolibrary.org/items/chinese-indie-leopard-cat-contract-cross-bolero'),
    ('OCELOT vest · Lolibrary','https://lolibrary.org/items/indie-ocelot-contract-cross-gothic-elegant-bubble-sleeve-bolero')]
NAMES={'short':'Short JSK','bubble':'Rounded bolero','colour':'Six-colour JSK','sleeve':'Collared bolero',
       'prior-short':'Black or white JSK','prior-colour':'Tiered JSK'}
ALT={'short':'White Contract Cross short dress styled with short sleeves',
     'bubble':'Black bolero with a rounded front and puff sleeves',
     'colour':'Black Contract Cross dress styled with dark sleeves',
     'sleeve':'Red bolero with a pointed collar and cross pendants'}

def render(root,site):
    data=json.loads((root/'contract-cross-2026-12-29.json').read_text())
    assert data['observed_start'].startswith('2026-12-29T17:23') and data['observed_end'].startswith('2026-12-29T17:26')
    options=data['options']
    first, last = refresh(root, options)
    data.update(chart_check_start=data['observed_start'], chart_check_end=data['observed_end'],
                observed_start=first.isoformat(), observed_end=last.isoformat())
    by_key={(x['group'],x['colour'],x['size']):x for x in options}
    assert len(by_key)==len(options)==len({x['url'] for x in options})==36
    prices={k:{x['usd'] for x in options if x['group']==k} for k in NAMES}
    assert [prices[k] for k in NAMES]==[{76},{27},{61},{27},{150},{150}]
    assert all(urlsplit(x['url']).hostname=='lolitafetch.com' and urlsplit(x['url']).query.startswith('variant=') for x in options)
    data.update(title=TITLE,url=site+'#contract-cross',market='US',currency='USD',current_offer=False,
                summary=LEAD,scope=SCOPE,guide=[SHORT,COLOUR,LARGE,BRAND],garments=NAMES,
                sources=[dict(title=t,url=u) for t,u in SOURCES])
    used=set()
    def buy(group,colour,size,label):
        k=(group,colour,size)
        assert k not in used
        used.add(k)
        x=by_key[k]
        title=f'{NAMES[group]}, {colour}, {size}, ${x["usd"]}'
        return (f'<a class="ref" href="{e(x["url"])}" aria-label="{e(title)}">{e(label)}</a>',f'[{label}]({x["url"]})')
    def pair(a,b):
        return '<div class="cc-pair">'+''.join(
            f'<figure><img src="{e(data["images"][k])}" loading="lazy" alt="{e(ALT[k])}" width="114" height="138">'
            f'<figcaption>{NAMES[k]}<strong>${next(iter(prices[k]))}</strong></figcaption></figure>' for k in (a,b))+'</div>'
    md=[f'## [{TITLE}]({data["url"]})',LEAD,SCOPE,'### Short JSK size chart (cm)',SHORT]
    def table(label,head,body):
        md.append('| '+' | '.join(head)+' |\n|'+'---|'*len(head)+'\n'+'\n'.join('| '+' | '.join(x[1] for x in row)+' |' for row in body))
        return f'<table aria-label="{e(label)}"><thead><tr>'+''.join(f'<th scope="col">{e(t)}</th>' for t in head)+'</tr></thead><tbody>'+''.join(
            f'<tr><th scope="row">{row[0][0]}</th>'+''.join(f'<td>{col[0]}</td>' for col in row[1:])+'</tr>' for row in body)+'</tbody></table>'
    def txt(s):return e(s),s
    def bw(k,sz):
        items=[buy(k,c,sz,c.title()) for c in ('black','white')]
        return '<span class="cc-links">'+''.join(a for a,b in items)+'</span>',' / '.join(b for a,b in items)
    short=[]
    chart=[]
    for sz in ('S','M','XL','2XL'):
        m=by_key['short','black',sz]['cm']
        assert m==by_key['short','white',sz]['cm']
        chart.append([txt(sz)]+[txt(m[k].replace('-','–')) for k in ('bust','waist','length','hem')])
        short.append([txt(sz),bw('short',sz),bw('bubble',sz)])
    chart_html=table('Short JSK in centimetres',['Size','Bust','Waist','Length','Hem'],chart)
    short_html=table('Short dress and rounded bolero sold separately',['Size','JSK · $76','Bolero · $27'],short)
    md.extend(['### Six-colour dress and collared bolero',COLOUR])
    colors=[[txt(c.title()+' · '+sz),buy('colour',c,sz,'JSK · $61'),buy('sleeve',c,sz,'Bolero · $27')]
            for c,sz in [(c,'M') for c in ('black','white','red','blue','purple','pink')]+[('black','L')]]
    color_html=table('Six-colour dress and collared bolero sold separately',['Option','Dress','Bolero'],colors)
    md.extend(['### What if I need a black L?',LARGE])
    other=[]
    for k in ('prior-short','prior-colour'):
        cells=[buy(k,c,sz,c.title()+' '+sz) for c,sz in [('black','M'),('white','M'),('black','L')]]
        cell='<span class="cc-links">'+''.join(a for a,b in cells)+'</span>',' / '.join(b for a,b in cells)
        other.append((NAMES[k],cell))
        md.append(f'{NAMES[k]} · $150 · {cell[1]}')
    assert used==set(by_key)
    md.extend(['### How to look up the label',BRAND,' · '.join(f'[{a}]({b})' for a,b in SOURCES)])
    refs=''.join(f'<a class="ref" href="{u}">{e(t)} ↗</a>' for t,u in SOURCES)
    compare=''.join(f'<div><strong>{e(name)} · $150</strong>{links[0]}</div>' for name,links in other)
    html=f"""<section class="wrap reference" id="contract-cross" aria-labelledby="cross-heading">
<p class="kicker">Gothic Lolita · Ocelot</p><h2 id="cross-heading">{TITLE}</h2>
<p>{LEAD}</p><p class="cc-note">{SCOPE}</p>
<div class="cc-grid">
<div>{pair('short','bubble')}<p>{SHORT}</p><h3>Short JSK size chart (cm)</h3>{chart_html}{short_html}</div>
<div>{pair('colour','sleeve')}<p>{COLOUR}</p>{color_html}</div>
</div>
<div class="cc-grid cc-more">
<div><h3>What if I need a black L?</h3><p>{LARGE}</p>{compare}</div>
<div><h3>How to look up the label</h3><p>{BRAND}</p><div class="cc-refs">{refs}</div></div>
</div></section>"""
    return data,html,'\n\n'.join(md),[b for a,b in SOURCES]+[x['url'] for x in options]
