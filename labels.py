"""Link designer records to dated dress selections in the same first-party catalogue."""
import csv
import json
from html import escape as esc

DATE = '2026-12-29'
TITLE = 'Which label is on this Lolita dress?'
SUMMARY = ('LolitaFetch sells Chinese indie dresses by Infanta, Umbra and nine other labels in this guide. '
           'Select a brand to see our archive or a piece to open the size M listing.')
RECORDS = {
    'Macaron Dolly House': ('macaron_post', 'Compare the OP and JSK'),
    'Poodle': ('poodle_store', 'Check the conflicting release dates'),
    'Madoka Magica': ('nyanya_post', 'Compare the two sets and size charts'),
}
HOW = ('We matched the label and release on each listing to the Chinese name in our archive. '
       'For example, Infanta’s 马卡龙 comes as a one-piece dress (OP) and a jumper skirt (JSK). '
       'The yellow OP links to the dress. The archive link opens the OP record. '
       'LolitaFetch is the retailer. These 15 selections credit the labels. We have no individual design credits for these dresses. '
       'An archive match alone cannot confirm a production run or authenticate a garment.')
SCOPE = ('US prices before shipping on 29 December 2026. Check your size and the current price on the listing.')

def render(root, out, site):
    rows = json.loads((root / f'labels-{DATE}.json').read_text())
    assert len(rows) == len({row['url'] for row in rows}) == 15
    assert len({row['brand'] for row in rows}) == len({row['archive'].split('#')[0] for row in rows}) == 11
    assert len({row['archive'] for row in rows}) == 15
    assert [row['usd'] for row in rows] == sorted(row['usd'] for row in rows)
    filename = f'dress-labels-{DATE}.csv'
    data = dict(url=site+'#dress-labels', retailer='LolitaFetch', market='US', currency='USD', size='M',
                observed=DATE, current_offer=False, summary=SUMMARY, method=HOW, scope=SCOPE, csv=site+filename, options=rows)
    md = [f"## [{TITLE}]({data['url']})", SUMMARY, HOW, SCOPE, f"[Check NyaNya and Infanta against published records]({site}#attribution)", f"[Meet the founder of Classical Puppets and compare dress options]({site}#record-classical)", f"[Download all 15 selections]({data['csv']})",
          "| Brand and archive | Dress and archive search term | Size M option | Fit and contents |\n|---|---|---|---|"]
    cards = []
    with (out / filename).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['observed','market','size',*rows[0]])
        for row in rows:
            assert list(row) == list(rows[0])
            writer.writerow([DATE, 'US', 'M', *row.values()])
            md[-1] += ('\n| [{brand} · {brand_search}]({archive}) | {release} · {archive_search} | '
                       '[{option} · ${usd}]({url}) | {note} |').format(**row)
            record = ''
            if row['release'] in RECORDS:
                key, caption = RECORDS[row['release']]
                record = f' <a class="ref" href="#record-{key}">{esc(caption)}</a>'
            cards.append('''<li data-cut="{cut}" data-usd="{usd}">
  <a class="ref" href="{archive}" aria-label="{brand} design archive for {release}">{brand}<small lang="zh-Hans">{brand_search}</small></a>
  <div><strong>{release}</strong><small lang="zh-Hans">{archive_search}</small></div>
  <a class="ref" href="{url}" aria-label="{option}, M, ${usd} · {brand} {release}">{option}<small>M · ${usd} <span aria-hidden="true">↗</span></small></a>
  <p>{note}{record}</p>
</li>'''.format(record=record, **{k:esc(str(v)) for k,v in row.items()}))
    html = f'''<section class="wrap reference" id="dress-labels" aria-labelledby="labels-title">
  <p class="kicker">Dress finder</p>
  <h2 id="labels-title">{TITLE}</h2>
  <p>{SUMMARY} <a class="ref" href="#attribution">Check NyaNya and Infanta against published records</a> <a class="ref" href="#record-classical">Meet the founder of Classical Puppets and compare dress options</a></p>
  <div id="label-tools" hidden>
    <label>Brand or dress<input type="search" id="label-query" placeholder="Try Ghost Jellyfish or 幽灵水母" autocomplete="off"></label>
    <label>Cut<select id="label-cut"><option value="">All cuts</option><option value="OP">One-piece (OP)</option><option value="JSK">Jumper skirt (JSK)</option><option>Pinafore</option></select></label>
    <label>Max USD<input type="number" min="0" step="0.01" inputmode="decimal" placeholder="Any" id="label-usd"></label>
    <button type="button" id="label-reset">Clear filters</button>
  </div>
  <div class="label-summary"><span role="status" id="label-count">15 options · 11 brands</span><a class="ref" href="{filename}" download>Download all 15 (CSV)</a></div>
  <p class="note">{SCOPE}</p>
  <div class="label-head" aria-hidden="true"><span>Brand archive</span><span>Dress &amp; search term</span><span>Size M · USD</span><span>Fit &amp; contents</span></div>
  <ul role="list" id="label-list">{''.join(cards)}</ul>
  <details><summary>How we matched each dress to a label</summary><p>{HOW}</p></details>
</section>'''
    return data, html, '\n\n'.join(md)
