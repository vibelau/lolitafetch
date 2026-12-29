"""Dated US comparisons with the exact pair of options on each listing."""
from html import escape
import csv
import json

DATE = "2026-12-29"
TITLE = "Does the starting price buy the dress?"
LEAD = ("For Sugar Girl’s Silent Night Church, $14 bought the black shawl. "
        "The Gothic jumper skirt (JSK) was $29. Buying both separately would have cost $43 before shipping.")
METHOD = ("We checked all 80 listings in the LolitaFetch Affordable collection on 29 December 2026. "
          "On 16 listings the lowest selectable price bought a separate piece or packaging. "
          "We found a dress option below US$50 on 78 listings. The two others started at $51. "
          "We counted each product page once. The 16 listings with lower-priced extras cover 13 names, so we show one comparison per name.")
SCOPE = ("US prices on 29 December 2026, before shipping. Both links in each row select M. "
         "Your local price and currency may differ. Check the size chart before ordering. OP means a one-piece dress.")

def render(root, out, site, shop):
    rows = json.loads((root / f"dress-prices-{DATE}.json").read_text())
    file = f"dress-prices-{DATE}.csv"
    data = dict(url=site+"#dress-prices", source=shop+"/collections/affordable", observed=DATE,
                currency="USD", market="US", size="M", current_offer=False, lead=LEAD, method=METHOD,
                scope=SCOPE, csv=site+file, comparisons=rows)
    assert len({r['name'] for r in rows}) == len(rows) == 13
    sources = [data['source']]
    parts = []
    md = [f"## [{TITLE}]({data['url']})", LEAD, SCOPE,
          f"{METHOD} [Collection]({data['source']}) · [Download prices and exact options]({data['csv']})"]
    with (out/file).open("w", newline="", encoding="utf-8-sig") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(["checked","market","brand","release","type","description","selected_option","usd","url","note"])
        for r in rows:
            brand,name = r['brand'],r['name']
            note = r['note']
            assert r['url'].startswith(shop+'/products/') and '?' not in r['url']
            assert 0 < r['separate']['usd'] < r['dress']['usd'] < 50
            cells, line = [], []
            for key,description in (('separate','Separate item'),('dress','Dress option')):
                z = r[key]
                assert z['variant'].isdigit() and z['option'].endswith(' / M')
                url = z['url'] = r['url']+'?variant='+z['variant']
                sources.append(url)
                price, label = z['usd'], z['label']
                w.writerow([DATE,'US',brand,name,key,label,z['option'],price,url,note])
                line.append(f"{description} [{label} · ${price}]({url})")
                accessible = escape(f"{name}, {label}, M, ${price}")
                cells.append(f'<a class="ref" aria-label="{accessible}" href="{url}"><small>{description}</small>'
                             f'<span>{escape(label)}</span> <strong>${price}</strong></a>')
            detail = f'<p class="note">{escape(note)}</p>' if note else ''
            parts.append(f'<li><div><small>{escape(brand)}</small><strong>{escape(name)}</strong></div>'
                         + ''.join(cells) + detail + '</li>')
            md.append(f"- **{brand} · {name}** — " + " · ".join(line) + (" · "+note if note else ""))
    assert len(set(sources)) == 27
    study=shop+'/blogs/lolita-fashion-styles/lolita-dress-or-accessory-price-check'
    data['rated_listings_study']=study
    sources.append(study)
    md.append(f'\n[Compare 20 listings with customer ratings]({study}). Eight had a lower price for a separate piece.')
    html = f"""<section class="wrap reference" id="dress-prices" aria-labelledby="price-title">
      <p class="kicker">US dress prices</p>
      <h2 id="price-title">{TITLE}</h2>
      <p>{LEAD}</p><p class="note">{SCOPE}</p>
      <div class="price-head" aria-hidden="true"><span>Design</span><span>Separate item</span><span>Dress option</span></div>
      <ul role="list">{''.join(parts[:3])}</ul>
      <details><summary>Compare 10 more dresses from $21 to $42</summary><ul role="list">{''.join(parts[3:])}</ul></details>
      <p>{METHOD}</p>
      <p>We also checked 20 listings with customer ratings. On eight of them, the lowest price was for a separate piece. For Macaron Dolly House, the headbow was $11 and the dress was $54.</p>
      <div class="price-links"><a class="ref" href="{study}">Compare all 20 rated listings ↗</a>
        <a class="ref" href="{data['source']}">View the Affordable collection ↗</a>
        <a class="ref" href="{file}" download>Download 13 price comparisons (CSV)</a></div>
    </section>"""
    return data, html, "\n\n".join(md[:4])+"\n\n"+"\n".join(md[4:]), sources
