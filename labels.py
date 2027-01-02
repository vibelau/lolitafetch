"""Link designer records to dated dress selections in the same first-party catalogue."""
import csv
import json
from html import escape as esc

DATE = '2027-01-01'
RECORD_DATE = '2026-12-30'
PREVIOUS_CHECK = 'dress-labels-2026-12-30-1313.csv'
PRIOR = 'dress-labels-2026-12-29.csv'
TITLE = 'Which label is on this Lolita dress?'
SUMMARY = ('Compare 13 Chinese indie labels at LolitaFetch. Choose a brand to see the Chinese release record '
           'or a dress to open that exact size M option in English.')
QUESTION = 'Is Plaid Petal Bunny the same as Plaid Petal Rabbit?'
PETAL = ('Yes. Look for 格子 in the Chinese name 格子花瓣兔. Our archive lists it as Plaid Petal Rabbit '
         'and our shop lists it as Plaid Petal Bunny. For solid red, look for 花瓣兔 (Vintage Petal Rabbit). '
         'All four size M dresses measure 90 cm at the bust and 72 cm at the waist. '
         'The jumper skirts (JSKs) are 99 cm long, 10 cm longer than the short-sleeved dresses (OPs).')
HELP = [
    ('Compare the four Miss Point dresses and matching accessories', 'https://lolitafetch.com/collections/miss-point-petal-rabbit'),
    ('Ask about fabric and accessories in Chinese', 'https://lolitafetch.com/pages/chinese-lolita-dress-names'),
]
RECORDS = {
    'Macaron Dolly House': ('macaron_post', 'Compare the OP and JSK'),
    'Poodle': ('poodle_store', 'Check the conflicting release dates'),
    'Madoka Magica': ('nyanya_post', 'Compare the two sets and size charts'),
}
HOW = ('We matched the label and release on each listing to the Chinese name in our archive. '
       'For example, Infanta’s 马卡龙 comes as a one-piece dress (OP) and a jumper skirt (JSK). '
       'The yellow OP links to the dress. The archive link opens the OP record. '
       'LolitaFetch is the retailer. We have no individual design credits for these dresses. '
       'An archive match alone cannot confirm a production run or authenticate a garment.')
SCOPE = ('US prices before shipping, checked between {start} and {end} UTC on 1 January 2027. '
         'The budget filter uses the price of the dress or set shown. '
         'The CSV gives the time of each check. Open the listing for current prices.')

def uncharted(root,site):
    star = json.loads((root / f'uncharted-{RECORD_DATE}.json').read_text())
    all_in, *pieces = star['violet']
    blue, violet = star['dresses']
    assert all_in['url'] == violet['url'] and all_in['usd'] == violet['usd']
    assert [r['option'] for r in pieces] == ['Outer Dress / M','Cross-Collar Dress / M','Skirt / M']
    total = sum(r['usd'] for r in pieces)
    question = 'Is Uncharted Stars the same label as Letters from Unknown Star?'
    text = ('Yes. LolitaFetch uses both English names for 未知星辰的来信. '
            'Search our archive for 紫绡百合卉 to find Violet Silk Lilies or 蓝羽雀 for Blue Feather Sparrow. '
            'The names identify the label. We have no individual designer credit for either dress.')
    choice = (f'For Violet Silk Lilies, choose “Outer Dress + Cross-Collar Dress + Skirt” for all three layers. '
              f'In size M the set cost ${all_in["usd"]} and the pieces came to ${total} separately. '
              'The outer dress alone leaves out the cross-collar dress and skirt. '
              'US prices before shipping on 30 December 2026.')
    links = [(f'{name} · ${row["usd"]}',row['url']) for name,row in zip(
        ['Three-piece set','Outer dress','Cross-collar dress','Skirt'], star['violet'])]
    links += [('紫绡百合卉 in our archive',violet['archive']),('蓝羽雀 in our archive',blue['archive']),
              ('Violet Silk Lilies in the Lo研社 catalogue',star['source']),
              ('What if my dress has a different label?', 'https://lolitafetch.com/pages/lolitafetch-sourcing-and-brand-labels#report')]
    url = site+'#label-stars'
    data = dict(url=url, question=question, answer=text, comparison=choice, **star)
    md = [f'**[{question}]({url})** {text}', choice, ' · '.join(f'[{t}]({u})' for t,u in links)]
    md.append(f'[Check the Jiujiu name in Chinese]({site}#record-jiujiu) · [Compare the top and JSK in Blue Feather Sparrow]({site}#record-sparrow)')
    html = f'''<details id="label-stars"><summary>{question}</summary>
    <p>{text}</p><p>{choice}</p>
    <div class="price-links"><a class="ref" href="#record-jiujiu">Check the Jiujiu name in Chinese</a><a class="ref" href="#record-sparrow">Compare the top and JSK in Blue Feather Sparrow</a></div>
    <div class="price-links">{''.join(f'<a class="ref" href="{u}">{t}</a>' for t,u in links[:4])}</div>
    <div class="price-links">{''.join(f'<a class="ref" href="{u}">{t}</a>' for t,u in links[4:])}</div>
  </details>'''
    return data,html,md

def render(root, out, site):
    rows = json.loads((root / f'labels-{RECORD_DATE}.json').read_text())
    star,star_html,star_md = uncharted(root,site)
    prices = json.loads((root / f'label-prices-{DATE}.json').read_text())
    rows += star['dresses']
    def variant(row):
        return row['url'].split('?variant=')[1]
    assert set(prices) == {variant(row) for row in rows}
    for row in rows:
        current = prices[variant(row)]
        assert current['checked_utc'].startswith(DATE+'T') and current['checked_utc'].endswith('+00:00')
        if row in star['dresses']:
            assert row['usd']==current['usd']
        row['usd']=current['usd']
    rows.sort(key=lambda row:row['usd'])
    times = [p['checked_utc'][11:16] for p in prices.values()]
    scope = SCOPE.format(start=min(times),end=max(times))
    count = len(rows)
    brands = len({row['brand'] for row in rows})
    assert count == len({row['url'] for row in rows}) == len({row['archive'] for row in rows}) == 21
    assert brands == len({row['archive'].split('#')[0] for row in rows}) == 13
    assert (out / PRIOR).is_file() and (out / PREVIOUS_CHECK).is_file()
    assert [row['usd'] for row in rows] == sorted(row['usd'] for row in rows)
    filename = 'dress-labels-us.csv'
    data = dict(url=site+'#dress-labels', retailer='LolitaFetch', market='US', currency='USD', size='M',
                observed=DATE, current_offer=False, summary=SUMMARY, method=HOW, scope=scope, csv=site+filename,
                checks_by_variant=prices,
                previous_csv=site+PRIOR, december_check=site+PREVIOUS_CHECK, uncharted=star, petal_question=QUESTION, petal_rabbit=PETAL, guides=[dict(title=t,url=u) for t,u in HELP], options=rows)
    md = [f"## [{TITLE}]({data['url']})", SUMMARY, *star_md, f"**{QUESTION}** {PETAL}", *[f"[{t}]({u})" for t,u in HELP],
          HOW, scope, f"[Check NyaNya and Infanta against published records]({site}#attribution)", f"[Meet the founder of Classical Puppets and compare dress options]({site}#record-classical)", f"[Download all {count} selections]({data['csv']})",
          f"[Prices for these 21 options on 30 December 2026]({data['december_check']})",
          f"[Earlier prices for 15 options on 29 December 2026]({data['previous_csv']})",
          f"[Krad Lanrete · check the print credit and compare dresses with separate pieces]({site}#record-krad)",
          "| Brand and archive | Dress and archive search term | Size M option | Fit and contents |\n|---|---|---|---|"]
    cards = []
    with (out / filename).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['observed','market','size',*rows[0],'also_listed_as','checked_utc'])
        for row in rows:
            assert list(row) == list(rows[0])
            alias = star['alias'] if row['brand']==star['brand'] else ''
            writer.writerow([DATE, 'US', 'M', *row.values(),alias,prices[variant(row)]['checked_utc']])
            md[-1] += ('\n| [{brand} · {brand_search}]({archive}) | {release} · {archive_search} | '
                       '[{option} · ${usd}]({url}) | {note} |').format(**row)
            record = ''
            if row['release'] in RECORDS:
                key, caption = RECORDS[row['release']]
                record = f' <a class="ref" href="#record-{key}">{esc(caption)}</a>'
            if alias:
                record = ' <a class="ref" href="#label-stars">Compare the three layers of Violet Silk Lilies</a>' if row['cut']=='Layered' else ' <a class="ref" href="#label-stars">Check both English names</a>'
            cards.append('''<li data-cut="{cut}" data-usd="{usd}">
  <a class="ref" href="{archive}" aria-label="{brand} {brand_search} {alias} design archive for {release}">{brand}{also}<small lang="zh-Hans">{brand_search}</small></a>
  <div><strong>{release}</strong><small lang="zh-Hans">{archive_search}</small></div>
  <a class="ref" href="{url}" aria-label="{option}, M, ${usd} · {brand} {release}">{option}<small>M · ${usd} <span aria-hidden="true">↗</span></small></a>
  <p>{note}{record}</p>
</li>'''.format(record=record, alias=esc(alias), also=f'<small>{esc(alias)}</small>' if alias else '', **{k:esc(str(v)) for k,v in row.items()}))
    html = f'''<section class="wrap reference" id="dress-labels" aria-labelledby="labels-title">
  <p class="kicker">Dress finder</p>
  <h2 id="labels-title">{TITLE}</h2>
  <p>{SUMMARY}</p>
  <div class="price-links"><a class="ref" href="reviews/#dress-sizes">Compare dress measurements and listing reviews across five labels →</a></div>
  <p><a class="ref" href="#record-krad">Krad Lanrete · check the print credit and compare dresses with separate pieces</a></p>
  {star_html}
  <details id="label-petal"><summary>{QUESTION}</summary>
    <p>{PETAL}</p>
    <div class="price-links">{''.join(f'<a class="ref" href="{u}">{t}</a>' for t,u in HELP)}</div>
  </details>
  <div id="label-tools" hidden>
    <label>Brand or dress<input type="search" id="label-query" placeholder="Try Ghost Jellyfish or 幽灵水母" autocomplete="off"></label>
    <label>Cut<select id="label-cut"><option value="">All cuts</option><option value="OP">One-piece (OP)</option><option value="JSK">Jumper skirt (JSK)</option><option>Pinafore</option><option value="Layered">Layered dress set</option></select></label>
    <label>Max USD<input type="number" min="0" step="0.01" inputmode="decimal" placeholder="Any" id="label-usd"></label>
    <button type="button" id="label-reset">Clear filters</button>
  </div>
  <div class="label-summary"><span role="status" id="label-count" tabindex="-1">{count} options · {brands} brands</span><button type="button" class="ref" id="label-example" hidden>Show four Miss Point dresses</button><a class="ref" href="{filename}" download>Download all {count} (CSV)</a></div>
  <p class="note">{scope}</p>
  <p><a class="ref" href="dress-brands/">Search 29 labels by English or Chinese name and check individual dress prices →</a></p>
  <div class="label-head" aria-hidden="true"><span>Brand archive</span><span>Dress &amp; search term</span><span>Size M · USD</span><span>Fit &amp; contents</span></div>
  <ul role="list" id="label-list">{''.join(cards)}</ul>
  <details><summary>How we matched each dress to a label</summary><p>{HOW}</p>
    <div class="price-links"><a class="ref" href="#attribution">Check NyaNya and Infanta against published records</a><a class="ref" href="#record-classical">Meet the founder of Classical Puppets and compare dress options</a><a class="ref" href="{PREVIOUS_CHECK}" download>Prices for these 21 options on 30 December 2026 (CSV)</a><a class="ref" href="{PRIOR}" download>Earlier prices for 15 options on 29 December 2026 (CSV)</a></div>
  </details>
</section>'''
    return data, html, '\n\n'.join(md)
