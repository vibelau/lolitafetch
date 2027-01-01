"""Dated item prices for two buying decisions, with links to the selected items."""
from html import escape
import json

def render(root, base, source, shirts, blue_vest):
    pieces = json.loads((root / 'neckwear-2026-12-30.json').read_text())
    assert len({v['variant'] for v in pieces.values()}) == len(pieces) == 7
    for item in pieces.values():
        assert item['url'].startswith('https://lolitafetch.com/products/')
        assert item['url'].endswith('?variant=' + item['variant'])
        assert type(item['usd']) is int and item['usd'] > 0
    charts = {row['url']:row for row in shirts['options']}
    for key in ('dawn', 'sonata'):
        item = pieces[key]
        assert charts[item['url']]['usd']==item['usd']
        assert charts[item['url']]['cm'] == item['cm'] and item['cm']['shoulder'] == 38
    prices = {k:v['usd'] for k,v in pieces.items()}
    assert prices['white'] == prices['red'] == 14 and prices['gold'] == prices['silver'] == 11
    assert prices['red'] + prices['gold'] == prices['dawn'] == 25
    assert prices['sonata'] + prices['white'] == 78 and prices['oval'] == 4
    labels = dict(white='White jabot', red='Red jabot', gold='Gold chain brooch', silver='Silver chain brooch',
                  oval='Oval brooch', dawn='Dawn of Arrival · white M', sonata='Night & Day Sonata · white L')
    note = 'US item prices at LolitaFetch on December 30, 2026, before shipping and discounts. The Night & Day Sonata options give no dispatch estimate.'
    rows = [
        ('neckwear','Can I buy an Ouji jabot or brooch for a vest I already own?',
         'Yes. LolitaFetch sells the Night & Day Sonata accessories by Every Page of The Poem individually. '
         'For an open neckline, try a $14 jabot. If your vest buttons high, try an $11 chain brooch on the lapel. '
         'Choose “Jabot Only” or “Brooch Only” and “One Size”. If you see “White Shirt Only”, check the Category again. '
         'For a smaller accent, the oval brooch from Princess Chronicles costs $4.',
         ['white','red','gold','silver','oval']),
        ('shirt-and-jabot','Does $25 include the shirt?',
         'A Night & Day Sonata jabot and chain brooch cost $25 together. You supply the shirt. '
         'The $25 Dawn of Arrival shirt from Princess Chronicles comes with a detachable jabot. The brooch is separate.',
         ['dawn']),
        ('long-sleeves','How much room do I need under my vest?',
         'At 10:17 UTC on December 30, the white Night & Day Sonata shirt in L was $64, or $78 with a jabot added separately. The shirt alone was $65 at 11:47 UTC. '
         'It has a 110 cm chest and 63 cm sleeves. The white Dawn of Arrival in M has a 90 cm chest and 22 cm sleeves. '
         'The two shirts differ by 20 cm at the chest despite the same 38 cm shoulder width. Compare with a shirt you can wear under your buttoned vest.',
         ['sonata'])]
    data = dict(url=base+'#neckwear', source=source, market='US', currency='USD', observed='2026-12-30',
                current_offer=False, shipping_included=False, scope=note, options=pieces, blue_vest=blue_vest)
    questions, html, md = [], [], []
    for anchor, title, answer, keys in rows:
        options = [(f"{labels[k]} · ${prices[k]}", pieces[k]['url']) for k in keys]
        if anchor == 'neckwear':
            options.append(('See four jabots and four brooches side by side',base+'#jabot-photos'))
            options.append(('Compare pin backs, hair clips and linked bows',base+'#vest-pins'))
            options.append(('Choose a colour and price your pieces',base+'#sonata'))
            options.append(('Compare rhombus, oval and teardrop brooches from Black and Blue',blue_vest))
            options.append(('See 14 jabots and brooches in photos',source))
            options.append(('Compare a jabot or brooch with delivery',base.removesuffix('ouji/')+'#compare'))
        if anchor == 'long-sleeves':
            options.append((f"Compare {len(shirts['options'])} shirt options",shirts['url']))
            options.append(('Check the shirt and vest side by side in cm and inches',blue_vest+'#measurements'))
        questions.append(dict(question=title,answer=answer,source=source,options=keys))
        links = ''.join(f'<a class="ref" href="{escape(url.removeprefix(base))}">{escape(label)} {"↓" if url.startswith(base) else "↗"}</a>' for label,url in options)
        text = ' · '.join(f'[{label}]({url})' for label,url in options)
        scope = f'<p class="note">{escape(note)}</p>' if anchor=='neckwear' else ''
        html.append(f'<div id="{anchor}" class="neck-choice"><dt>{escape(title)}</dt><dd>{escape(answer)}'
                    f'<div class="option-links">{links}</div>{scope}</dd></div>')
        md.append(f'## [{title}]({base}#{anchor})\n\n{answer}\n\n{text}' + ('\n\n'+note if scope else ''))
        if anchor == 'neckwear':
            pins = json.loads((root / 'vest-pins-2026-12-30.json').read_text())
            group = 'https://lolitafetch.com/collections/lolita-brooches'
            pin_url = base+'#vest-pins'
            heading = 'Which brooch can I move from my vest to my hair?'
            copy = ('Infanta’s coffee-brown Gemstone Bow and red Cream Rose each have a hair clip and a brooch pin. '
                    'Strange Sugar’s Gothic Moon hangs a crescent and fine chain from a safety-pin-style clasp. '
                    'Infanta’s Candy Town links two bows with a chain. Ask for the span and clasp type before matching it to your lapels. '
                    'For a single bow at the collar or waist, try Infanta’s Floral Ribbon.')
            scope = 'All five listings sell the accessory on its own. Choose a colour on the product page where available. US prices on December 30, 2026, before discounts and shipping.'
            links = [('{} · ${}'.format(p['name'],p['usd']),p['url']) for p in pins]
            links.append(('All brooches at LolitaFetch',group))
            data['vest_pins'] = dict(url=pin_url,collection=group,scope=scope,products=pins)
            questions.append(dict(question=heading,answer=copy,source=group,options=[p['url'] for p in pins]))
            html_links = ''.join(f'<a class="ref" href="{escape(url)}">{escape(label)} ↗</a>' for label,url in links)
            md_links = ' · '.join(f'[{label}]({url})' for label,url in links)
            html.append(f'<div id="vest-pins" class="neck-choice"><dt>{escape(heading)}</dt><dd>{escape(copy)}'
                        f'<div class="option-links">{html_links}</div><p class="note">{escape(scope)}</p></dd></div>')
            md.append(f'## [{heading}]({pin_url})\n\n{copy}\n\n{md_links}\n\n{scope}')
    return data, questions, ''.join(html), md
