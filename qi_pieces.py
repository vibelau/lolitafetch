"""Group options by their actual listing. Brand credits do not identify an individual designer."""
from html import escape
import json

TITLE = 'Which Sunflower skirt comes with a pendant?'
SUGAR = 'What comes with a Sugar Girl JSK?'
ANSWER = ('Look for Sunflower Appointment under Meow Studio at LolitaFetch. '
          'Both skirt options list a pendant. The similarly named Sunflower under Designer’s Gift lists a beige top and skirt.')
SCOPE = ('These are the brand names on the listings. LolitaFetch sells the pieces. '
         'The listings give no individual design credits. Prices are for size M in the US on 30 December 2026, before shipping. '
         'Open an option to check the current price and size.')

def render(root, shop, site):
    rows = json.loads((root / 'qi-pieces-2026-12-30.json').read_text())
    brand_url = shop + '/collections/white-sugar-girl-lolita'
    label = 'Browse Sugar Girl dresses and separates'
    data = dict(title=TITLE, answer=ANSWER, scope=SCOPE, url=site+'#qi-pieces', retailer='LolitaFetch',
                date='2026-12-30', market='US', currency='USD', size='M', shipping_included=False,
                current_offer=False, sugar_girl_collection=brand_url, sugar_question=SUGAR, listings=rows)
    sources = [brand_url]
    html = ['<section id="qi-pieces" class="wrap reference" aria-labelledby="qi-pieces-title">',
            '<p class="kicker">Qi Lolita · Tops, skirts and accessories</p>',
            f'<h2 id="qi-pieces-title">{TITLE}</h2><p>{ANSWER}</p><p class="scope">{SCOPE}</p><dl>']
    md = [f'## [{TITLE}]({data["url"]})', '', ANSWER, '', SCOPE, '']
    for i, row in enumerate(rows):
        if i == 2:
            assert row['brand'] == 'Sugar Girl'
            html.append(f'</dl><h3 id="sugar-girl-options">{SUGAR}</h3><dl>')
            md.extend([f'## [{SUGAR}]({site}#sugar-girl-options)', ''])
        brand, title, note = row['brand'], row['listing'], row['note']
        html.append(f'<div><dt>{escape(title)}<small>{escape(brand)}</small></dt><dd>{escape(note)}<div class="qi-links">')
        md.extend([f'### {title} · {brand}', '', note, ''])
        for o in row['options']:
            name = f'{o["label"]} · $' + str(o['usd'])
            url = o['url']
            sources.append(url)
            aria = f'{name}, {title}, {brand}, size M'
            html.append(f'<a class="ref" href="{escape(url)}" aria-label="{escape(aria)}">{escape(name)}</a>')
            md.append(f'- [{name}]({url})')
        html.append('</div></dd></div>')
        md.append('')
    html.append(f'</dl><a class="ref" href="{brand_url}">{label} ↗</a></section>')
    md.append(f'[{label}]({brand_url})')
    return data, ''.join(html), '\n'.join(md), sources
