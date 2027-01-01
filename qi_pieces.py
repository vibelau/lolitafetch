"""Group options by their actual listing. Brand credits do not identify an individual designer."""
from html import escape
import json

TITLE = 'Which Sunflower skirt comes with a pendant?'
SUGAR = 'What comes with a Sugar Girl JSK?'
ANSWER = ('Look for Sunflower Appointment under Meow Studio at LolitaFetch. '
          'Both skirt options list a pendant. The similarly named Sunflower under Designer’s Gift lists a beige top and skirt.')
SCOPE = ('These are the brand names on the listings. LolitaFetch sells the pieces. '
         'The listings give no individual design credits. US prices were checked on 1 January 2027 (UTC), before shipping. '
         'Links open size M unless a different size is shown. '
         'Open an option to check the current price and size.')

def mix_sizes(sizes, site):
    title = 'Can I order a larger top with the Sunflower skirt?'
    answer = ('Yes. For Designer’s Gift, add the L top and M skirt to your bag separately. '
              'The two pieces came to $58. A same-size set was $52.')
    pricing = 'US prices before shipping · 1 January 2027'
    note = ('These are garment measurements for Sunflower by Designer’s Gift. Compare with clothing you own. '
            'Allow 2–3 cm for manual measurement. Meow Studio’s Sunflower Appointment has no size chart on its listing.')
    url = site+'#sunflower-sizes'
    assert [s['size'] for s in sizes] == ['S','M','L','XL']
    assert all([s[k]['usd'] for k in ('top','skirt','set')] == [24,34,52] for s in sizes)
    data = dict(title=title, answer=answer, note=note, pricing=pricing, url=url, brand="Designer's Gift",
                listing='Sunflower', single_size_sets=True, sizes=sizes)
    def controls(label,field,initial):
        opts = ''.join(f'<option{" selected" if value==initial else ""}>{value}</option>' for value in ['S','M','L','XL'])
        return f'<label>{label}<select id="sun-{field}">{opts}</select></label>'
    html = [f'<div id="sunflower-sizes"><h3>{title}</h3><p>{answer}</p><small>{pricing}</small>',
            '<div id="sun-mix" hidden><div class="sun-picks">',
            controls('Top','top','L'),controls('Skirt','skirt','M'),
            '<label>Units<select id="sun-unit"><option>cm</option><option>in</option></select></label></div>',
            '<div id="sun-result" role="status" aria-atomic="true"><div class="sun-parts">',
            '<div><a class="ref" id="sun-buy-top"></a><span id="sun-top-fit"></span></div>',
            '<div><a class="ref" id="sun-buy-skirt"></a><span id="sun-skirt-fit"></span></div></div>',
            '<div class="sun-total"><strong id="sun-price"></strong><a class="ref" id="sun-buy-set"></a></div></div></div>',
            f'<p class="scope">{note}</p>',
            '<details open><summary>All four sizes and purchase links</summary><div class="sun-rows">']
    md = [f'### [{title}]({url})','',answer,'',pricing,'',note,'',
          '| Size | Top · bust / shoulder / length | Skirt · waist / length | Matching size |',
          '|---|---|---|---|']
    for row in sizes:
        size = row['size']
        top = f'{row["bust_cm"]} / {row["shoulder_cm"]} / {row["top_length_cm"]} cm'
        skirt = f'{row["waist_cm"][0]}–{row["waist_cm"][1]} / {row["skirt_length_cm"]} cm'
        info = {'top':f'Bust {row["bust_cm"]} cm · Shoulder {row["shoulder_cm"]} cm · Length {row["top_length_cm"]} cm',
                'skirt':f'Waist {row["waist_cm"][0]}–{row["waist_cm"][1]} cm · Length {row["skirt_length_cm"]} cm'}
        waist_min, waist_max = row['waist_cm']
        html.append(f'<div class="sun-row" data-size="{size}" data-bust="{row["bust_cm"]}" '
                    f'data-shoulder="{row["shoulder_cm"]}" data-top="{row["top_length_cm"]}" '
                    f'data-waist="{waist_min},{waist_max}" data-skirt="{row["skirt_length_cm"]}">')
        cells = []
        for k,price,desc in [('top',24,top),('skirt',34,skirt),('set',52,'')]:
            link = row[k]['url']
            label = f'{size} {k} · ${price}'
            html.append(f'<div><a class="ref" data-part="{k}" data-usd="{price}" href="{escape(link)}">{label}</a><span>{info.get(k,"")}</span></div>')
            cells.append(f'[{label}]({link}) {desc}'.strip())
        html.append('</div>')
        md.append('| '+size+' | '+' | '.join(cells)+' |')
    html.append('</div></details></div>')
    return data, ''.join(html), '\n'.join(md)

def render(root, shop, site):
    snapshot = json.loads((root / 'qi-choices-2027-01-01.json').read_text())
    rows = snapshot['listings']
    mix, mix_html, mix_md = mix_sizes(snapshot['designer_gift_sizes'],site)
    brand_url = shop + '/collections/white-sugar-girl-lolita'
    label = 'Browse Sugar Girl dresses and separates'
    data = dict(title=TITLE, answer=ANSWER, scope=SCOPE, url=site+'#qi-pieces', retailer='LolitaFetch',
                date=snapshot['date_utc'], market='US', currency='USD', size='M', shipping_included=False, separate_sizes=mix,
                current_offer=False, sugar_girl_collection=brand_url, sugar_question=SUGAR, listings=rows)
    sources = [brand_url]+[r[k]['url'] for r in mix['sizes'] for k in ('top','skirt','set')]
    html = ['<section id="qi-pieces" class="wrap reference" aria-labelledby="qi-pieces-title">',
            '<p class="kicker">Qi Lolita · Tops, skirts and accessories</p>',
            f'<h2 id="qi-pieces-title">{TITLE}</h2><p>{ANSWER}</p><p class="scope">{SCOPE}</p><dl>']
    md = [f'## [{TITLE}]({data["url"]})', '', ANSWER, '', SCOPE, '']
    for i, row in enumerate(rows):
        if i == 2:
            assert row['brand'] == 'Sugar Girl'
            html.append(f'</dl>{mix_html}<h3 id="sugar-girl-options">{SUGAR}</h3><dl>')
            md.extend([mix_md, '', f'## [{SUGAR}]({site}#sugar-girl-options)', ''])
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
