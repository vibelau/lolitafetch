"""Eight variant links and seven photos. One photo intentionally shows two bow pins."""
from html import escape
import json

def render(root, base, sonata):
    items = json.loads((root / 'separates-2027-01-01.json').read_text())
    labels = dict(white='White jabot', red='Red jabot', black='Black bow jabot', brown='Brown bow jabot',
                  gold='Gold brooch', silver='Silver brooch', bow='Black bow brooch', stripe='Striped bow brooch')
    details = {
        'white':'White pleats and lace with a clear teardrop detail.',
        'red':'Deep red pleats and lace with a clear teardrop detail.',
        'black':'A black bow above pale embroidered ruffles.',
        'brown':'A brown bow above pale embroidered ruffles.',
        'gold':'Gold-tone chains between a star and a flower on a red lapel.',
        'silver':'Silver-tone chains between a star and a flower on a black lapel.',
        'bow':'Two separate brooches. The solid black bow is above the black and gray striped bow.'
    }
    assert set(items)==set(labels) and len({v["variant"] for v in items.values()})==8
    assert items['bow']['photo']==items['stripe']['photo']
    assert len({v['photo'] for v in items.values()})==7
    for k,v in items.items():
        assert v['observed'].startswith('2027-01-01T')
        assert v['photo'].startswith('https://lolitafetch.com/cdn/shop/files/') and v['photo'].endswith('&width=480')
        assert v['url'].startswith('https://lolitafetch.com/products/') and v['url'].endswith('?variant='+v['variant'])
        if k in ('white','red','gold','silver'):
            assert all(sonata["options"][k][f]==v[f] for f in ('usd','url','option'))
            assert v['brand']=='Every Page of The Poem'
            v['series']='Night & Day Sonata'
        else:
            assert v['brand']=='Miss Point' and v['usd']==16
            v['series']='Classical Chocolate'
        v['label']=labels[k]
        v['photo_description']=details.get(k,details['bow'])
    title='Which jabot or brooch can I buy on its own?'
    intro=('LolitaFetch sells individual jabots for $14–$16 and brooches for $11–$16. For a deep V, try a jabot under the collar. '
           'If the vest buttons up to your neck, a brooch on the lapel leaves the collar clear.')
    jabots=('Every Page of The Poem offers white and red jabots in Night & Day Sonata. Choose “Jabot Only” and “One Size”. '
            'Miss Point’s Classical Chocolate jabots both have pale ruffles. Black and brown refer to the bow.')
    pins=('The Night & Day Sonata brooch has a flower and a star linked by chains. Choose “Brooch Only” and “One Size”. '
          'For a fabric bow, look for “Brooch” under Color on the Miss Point hat page.')
    warning=('Use the links below to select one accessory. Without a selection, the Sonata page showed a white shirt '
             'and the Miss Point page showed a bowler hat. Check the option before you add it to your bag.')
    scope='US item prices checked January 1, 2027 (UTC), before shipping and discounts. Check the shop for current prices and dispatch times.'
    url=base+'#jabot-photos'
    md=[f'## [{title}]({url})',intro,warning]
    sections=[]
    for heading,copy,order in [
        ('Jabots for the collar',jabots,[('white',),('red',),('black',),('brown',)]),
        ('Brooches for the lapel',pins,[('gold',),('silver',),('bow','stripe')])]:
        md.extend(['### '+heading,copy])
        cards=[]
        for keys in order:
            k=keys[0]
            img=f'<img src="{escape(items[k]["photo"])}" alt="{escape(details[k])}" width="480" height="520" loading="lazy" decoding="async" referrerpolicy="no-referrer">'
            links=[]
            for key in keys:
                v=items[key]
                position={'bow':'Top · ','stripe':'Bottom · '}.get(key,'')
                label=position+v['label']+' · $'+str(v['usd'])
                links.append(f'<a href="{escape(v["url"])}"><span class="ref">{escape(position+v["label"])} <span class="piece-price">${v["usd"]} ↗</span></span><span>{escape(v["option"])}</span></a>')
                md.append(f'- [{label}]({v["url"]}) · {v["brand"]} · {v["series"]} · {v["option"]}')
            caption='<span>The bows are sold separately.</span>' if len(keys)==2 else ''
            kind=' class="both-bows"' if len(keys)>1 else ''
            cards.append(f'<figure{kind}>{img}<figcaption>{caption}{"".join(links)}</figcaption></figure>')
        sections.append(f'<h3>{heading}</h3><p>{escape(copy)}</p><div class="piece-grid">{"".join(cards)}</div>')
    md.extend([scope,f'[Price a Sonata combination]({sonata["url"]})'])
    html=f"""<section class="wrap" id="jabot-photos" aria-labelledby="separate-title">
<p class="kicker">Four jabots · Four brooches</p>
<h2 id="separate-title">{title}</h2><p>{escape(intro)}</p>
<p class="order-check">{escape(warning)}</p>
{''.join(sections)}
<p class="scope">{escape(scope)}</p><a class="ref" href="#sonata">Price a Sonata combination ↓</a></section>"""
    return dict(url=url,question=title,answer=intro,jabots=jabots,brooches=pins,selection=warning,
                observed='2027-01-01',currency='USD',market='US',scope=scope,shipping_included=False,
                current_offer=False,options=items),html,'\n\n'.join(md)
