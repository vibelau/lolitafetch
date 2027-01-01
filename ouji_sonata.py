"""Night & Day Sonata. Sales options, chart coverage and item subtotals are distinct."""
from html import escape
import json


def render(root, base, neckwear):
    pieces = json.loads((root / 'sonata-2026-12-30.json').read_text())
    for key in ('white','red','gold','silver'):
        for field in ('url','usd','variant'):
            assert pieces[key][field] == neckwear['options'][key][field]
    colours = dict(white='White jabot',red='Red jabot',gold='Gold brooch',silver='Silver brooch')
    assert len({p['url'] for p in pieces.values()}) == len(pieces) == 10
    for key,p in pieces.items():
        assert p['url'].startswith('https://lolitafetch.com/products/ouji-lolita-princess-sleeve-shirt-pants-')
        assert p['url'].endswith(('set' if key.startswith('set') else 'suit')+'?variant='+p['variant'])
        if key in colours:
            assert p['option'].lower()==colours[key].lower()+' only (one size) / one size'
        else:
            assert p['option']=='White Shirt Only (without jabot) / '+key[-1]
            assert p['usd']==(63 if key.startswith('set')else 64)
        assert bool(p['shirt_cm'])==(key in ('suitS','suitL'))
    title='Which Night & Day Sonata pieces do I need?'
    intro=('Already have a shirt and vest? A single jabot costs $14, a brooch costs $11 and the two together cost $25. '
           'Every Page of The Poem lists the clothing on two pages. Look for the Jabot Only and Brooch Only options to find all four accessories. '
           'The white shirts on both pages come without a jabot.')
    foot=('LolitaFetch US item prices checked December 30, 2026. The calculator uses $64 for the white shirt on the accessories page. '
          'We saw $64 for S and L at 10:17 UTC and $65 at 11:47 UTC. Check the selected size before ordering. '
          'Shipping and discounts are excluded. Confirm the dispatch date before ordering for an event.')
    groups=[
        ('Jabot','No jabot',['white','red']),
        ('Brooch','No brooch',['gold','silver']),
        ('White shirt','I have a shirt',['setS','setM','setL','suitS','suitM','suitL'])
    ]
    def label(k):
        if k in colours:return colours[k]
        return 'White shirt · '+k[-1]
    def link(k,name):
        return f'<a class="ref" data-choice="{k}" href="{pieces[k]["url"]}">{escape(name)} ↗</a>'
    fields=[]
    for what,empty,keys in groups:
        opts=''.join(f'<option value="{k}" data-price="{pieces[k]["usd"]}">{escape(label(k))} · '+
                     f'${pieces[k]["usd"]}</option>'for k in keys)
        fields.append(f'<label>{what}<select><option value="">{empty}</option>{opts}</select></label>')
    lines=[
        ('One Size','Choose the accessory by colour. Check that the size still reads One Size after switching colours.',list(colours)),
        ('White shirt · $63','The clothing page has no shirt measurement table. Check the shoulder and chest with the shop before ordering.',['setS','setM','setL']),
        ('White shirt · $64','The shirt table on the page with accessories gives shoulder width and chest circumference for S (35 and 94 cm) and L (38 and 110 cm). M is selectable but has no row. The next table gives trouser measurements.',['suitS','suitM','suitL'])]
    url=base+'#sonata'
    md=[f'## [{title}]({url})',intro]
    rows=[]
    for name,info,choices in lines:
        def short(k):return (colours[k] if k in colours else 'White '+k[-1])+' · $'+str(pieces[k]['usd'])
        refs=''.join(link(k,short(k))for k in choices)
        rows.append(f'<div><h3>{name}</h3><p>{info}</p><div class="option-links">{refs}</div></div>')
        md.extend(['### '+name,info,' · '.join(f'[{short(k)}]({pieces[k]["url"]})'for k in choices)])
    caution='A shared design name does not establish that the two shirts have the same cut. Use only the chart on the page you order from.'
    md.extend([caution,foot])
    html=f"""<section class="wrap" id="sonata" aria-labelledby="sonata-title">
<div><p class="kicker">Ouji separates · Every Page of The Poem</p>
<h2 id="sonata-title">{escape(title)}</h2><p>{escape(intro)}</p></div>
<div class="sonata-quote"><div id="sonata-picker" hidden>
<h3>Choose your pieces</h3>{''.join(fields)}
<div id="sonata-result" role="status" aria-atomic="true"></div></div><p class="note">{foot}</p>
<a class="ref" href="#jabot-photos">Compare Sonata with Miss Point ↑</a><br>
<a class="ref" href="{neckwear['source']}">Compare the accessories in photos ↗</a></div>
<div class="sonata-lines">{''.join(rows)}<p class="note">{caution}</p></div></section>"""
    return dict(url=url,observed='2026-12-30',market='US',currency='USD',current_offer=False,
                scope=foot,options=pieces,notes=[info for _,info,_ in lines]+[caution]),html,'\n\n'.join(md)
