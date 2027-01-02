"""One dated merchant sample for the visible list and downloadable directory."""
import csv
import json
import re
from hashlib import sha256
from html import escape
from string import Template

from guide_dataset import csv_dataset

DATE = "2027-01-02"
CAPTION = "US prices on January 2, 2027, before shipping. Check the listing for today’s options and price."
TITLE = "Chinese Lolita dress brands"
SCOPE = ("Each example links the label on a LolitaFetch listing to its archive name, "
         "collection and a size M dress or set containing a dress. LolitaFetch is the retailer. "
         "A brand credit does not identify the individual designer or authenticate a particular garment.")


def identity(row):
    return re.sub('[^a-z0-9]+', '-', row['brand'].lower()).strip('-')


def entry(row):
    e = {k: escape(str(v)) for k, v in row.items()}
    aliases = ''
    if row['aliases']:
        aliases = '<span class="aka">Also listed as ' + escape(' · '.join(row['aliases'])) + '</span>'
    lower = ''
    if row.get('extra'):
        lower = f'<span class="extra">{e["extra"]} sold separately · ${e["extra_usd"]}</span>'
    return f'''<li id="{identity(row)}" data-usd="{e['usd']}" data-cut="{e['cut']}">
      <img loading="lazy" decoding="async" src="{e['image']}" alt="" width="96" height="116">
      <div class="credit"><h2>{e['brand']}</h2><span class="archive" dir="auto">{e['archive']}</span>{aliases}
        <div class="sources"><a href="{e['profile']}" aria-label="{e['brand']} brand profile">Profile</a>
        <a href="{e['collection']}" aria-label="{e['brand']} collection">Collection</a></div></div>
      <div class="piece"><h3>{e['dress']}</h3><span>{e['option']}</span>{lower}</div>
      <div class="offer"><strong>${e['usd']}</strong>
        <a href="{e['url']}" aria-label="Open {e['brand']} {e['dress']} {e['cut']} in M">View {e['cut']} ↗</a></div>
    </li>'''


def render(root, out, site, org, logo):
    folder = out / "dress-brands"
    rows = json.loads((root / f"dress-brands-{DATE}.json").read_text())
    key = "price-sample"
    url = site + "dress-brands/"
    filename = f"dress-brands-{DATE}.csv"
    fields = ("brand", "archive", "aliases", "dress", "cut", "option", "usd", "extra", "extra_usd",
              "profile", "collection", "url", "checked")
    assert len({identity(r) for r in rows}) == len(rows) == len({r['url'] for r in rows})
    assert all(r['checked'].startswith(DATE) and r['cut'] in ('OP', 'JSK') for r in rows)
    count = len(rows)
    extras = sum('extra' in r for r in rows)
    summary = (f"Find {count} Chinese Lolita labels in English and Chinese. Compare US prices for size M dresses "
               f"and see which {extras} listings also offer a less expensive separate piece.")
    with (folder / filename).open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore', lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow(dict(r, aliases=' | '.join(r['aliases'])))
    sources = [r[k] for r in rows for k in ('profile','collection','url')]
    dataset = csv_dataset(url+'#'+key, url+filename, TITLE+' and size M dress prices', summary,
                          DATE, ['Label', 'Archive name', 'Dress option', 'Dress price in USD', 'Separate item price in USD'],
                          sources, org)
    page = {'@type':'CollectionPage', '@id':url, 'url':url, 'inLanguage':'en',
            'name':TITLE, 'description':summary, 'dateModified':DATE,
            'publisher':{'@id':org['@id']}, 'mainEntity':{'@id':dataset['@id']}}
    schema = json.dumps({'@context':'https://schema.org', '@graph':[org, page, dataset]}, ensure_ascii=False)
    facts = dict(url=url, checked=DATE, labels=count, separate_items=extras, scope=SCOPE,
                 csv=url+filename, options=rows)
    lines = [f"# [{TITLE}]({url})", "", summary, "", SCOPE, "", CAPTION, "",
             "OP means a one-piece dress. JSK means a jumper skirt. M varies by label. Compare garment measurements before ordering.",
             "", f"[Download the US sample]({url+filename})", "",
             "| Label and record | Collection | Dress in M | USD | Separate item on this listing |",
             "|---|---|---|---:|---|"]
    for r in rows:
        alias = ''.join(' · '+v for v in r['aliases'])
        extra = f"{r['extra']} · ${r['extra_usd']}" if 'extra' in r else '—'
        lines.append(f"| [{r['brand']} · {r['archive']}]({r['profile']}){alias} | "
                     f"[{r['brand']}]({r['collection']}) | [{r['dress']} · {r['cut']}]({r['url']}) · "
                     f"{r['option']} | ${r['usd']} | {extra} |")
    md = '\n'.join(lines)+'\n'
    version = sha256((folder/'list.js').read_bytes()+(folder/'list.css').read_bytes()).hexdigest()[:12]
    html = Template((root/'brand_dresses.html').read_text()).substitute(
        title=TITLE, summary=escape(summary), url=url, logo=escape(logo), schema=schema.replace('<',r'\u003c'),
        count=count, extras=extras, scope=SCOPE, caption=CAPTION, key=key, version=version, filename=filename,
        items='\n'.join(entry(r) for r in rows))
    (folder/'index.html').write_text(html)
    (folder/'index.md').write_text(md)
    return facts, md
