"""Build a no-script comparison with a direct selection for every listed size."""
import json
from html import escape

def render(root, base, prom):
    data=json.loads((root/'outfits-2026-12-29.json').read_text())
    options=data['options']
    assert len({x['url'] for x in options})==len(options)==17
    groups=[
        ('Shirt','Rabbit Theater shirt','Shoulders / chest','S M L',34),
        ('Shorts','Rabbit Theater shorts','Waist / hips','S M L',21),
        ('Waist Cincher','Rabbit Theater waist cincher','Waist','S M L',48),
        ('alice','Alice in Time','One size choice for both garments','S M L',81),
        ('knight','Knight’s Code','Vest chest / shorts waist','S M L XL',94),
        ('jabot','White jabot','Night & Day Sonata','One Size',14)]
    summary=('On December 29 at LolitaFetch, $48 bought the Rabbit Theater waist cincher alone. '
             'The Princess Chronicles shirt ($34) and shorts ($21) cost $55 together that day. '
             'Add the cincher for a three-piece total of $103. You can choose each size separately.')
    scope=('US item prices for the sizes shown on December 29, 2026, before shipping and discounts. '
           'All measurements below are for the garments, in centimetres.')
    title='What does the $48 Rabbit Theater option include?'
    data.update(url=base+'#whole-outfit',summary=summary,scope=scope,current_offer=False)
    md=[f"## [{title}]({data['url']})",summary,scope]
    def group(i):
        key,name,measure,sizes,price=groups[i]
        rows=[o for o in options if (o['part'] if o['kind']=='separates' else o['kind'])==key]
        assert [r['size'] for r in rows]==(sizes.split() if i!=5 else [sizes])
        links=[]
        refs=[]
        for r in rows:
            assert r['usd']==price and '?variant=' in r['url']
            cm=r['cm']
            if i==0:values=[cm['BLOUSE']['SHOULDER WIDTH'],cm['BLOUSE']['BUST']]
            elif i==1:values=[cm['SHORTS']['WAIST'],cm['SHORTS']['HIPS']]
            elif i==2:values=[cm['WAIST CINCHER']['WAIST']]
            elif i==4:values=[cm['VEST']['BUST'],cm['SHORTS']['WAIST']]
            else:values=[]
            dims=' / '.join(v.replace('-','–') for v in values)
            size=r['size']
            url=r['url']
            label=f"{name}, {size}, " + (f"{measure} in cm, {dims}, " if dims else "") + f"${price}"
            detail=f'<span>{dims}</span>' if dims else ''
            links.append(f'<a href="{escape(url)}" aria-label="{escape(label)}"><b>{size}</b>{detail}</a>')
            refs.append(f'[{size}{" · "+dims if dims else ""}]({url})')
        intro={3:'This set by Your Princess includes a blouse, suspender shorts, a sash and a pocket watch. Choose one size for the blouse and shorts.',
               4:'Knight’s Code by Your Princess pairs a shirt and detachable jabot with a vest and shorts. The vest measures 2 cm less around the chest than the shirt in each listed size.',
               5:'Already have a shirt and vest? Every Page of The Poem sells the white jabot on its own.'}.get(i,'')
        md.append(f"**{name} · ${price}** "+(intro+" " if intro else "")+(measure+'. ' if i!=3 else '')+' · '.join(refs))
        subtitle='' if i==3 else f'<small>{escape(measure)}</small>'
        msg=f'<p>{escape(intro)}</p>' if intro else ''
        return f'<div class="choice"><h4><span>{escape(name)}</span><b>${price}</b></h4>{msg}{subtitle}<div class="picks">{"".join(links)}</div></div>'
    first=''.join(group(i) for i in range(3))
    second=''.join(group(i) for i in range(3,6))
    tip=('A 76 cm waist falls within the M cincher range of 66–80 cm. The M shorts stop at 74 cm, '
         'while the L shorts span 70–78 cm. Compare hips as well as waist before mixing sizes.')
    event='Planning for prom? Check the dispatch estimate on every piece and allow time for delivery and alterations.'
    md.extend([tip,event+f' [Plan around your event date]({prom})'])
    html=f"""<section class="wrap" id="whole-outfit" aria-labelledby="whole-title">
<p class="kicker">Ouji sets and separates</p><h2 id="whole-title">{title}</h2>
<p>{summary}</p><p class="note">{scope} On December 30 the <a href="#shorts">shorts in S, M and L</a> were $20 each.</p>
<div class="routes"><div><h3>Pick each piece</h3>{first}<p>{tip}</p></div>
<div><h3>Choose a set or just the jabot</h3>{second}</div></div>
<p>{event} <a class="ref" href="{escape(prom)}">Plan around your event date ↗</a></p></section>"""
    return data,html,'\n\n'.join(md)
