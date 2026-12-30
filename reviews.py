"""A dated merchant sample. Each average belongs to a listing, never a variant."""
from html import escape
from string import Template
from urllib.parse import urlsplit
import csv, json, re

DATE = '2026-12-29'  # public report date and UTC date of the follow-up check
CHECKED = '2026-12-30'
EXPLANATION = ('For Nocturne Song, our 4.25 rounds to the 4.3 shown on Shop. Both list four ratings. '
               'For the Chocolate Treats ring, we counted two ratings and Shop showed five. '
               'Shop can include reviews from partner apps, so adding the counts could count the same review twice.')
READING = ('Each score is out of five, with the number of ratings in parentheses. '
           'Open a product name for the store listing or a Shop score to read reviews. '
           'Rabbit Theater was outside our December 29 sample. We have no store score to compare for that set.')
DISPLAY = ('On December 30 we checked all 63 English product pages again. All 50 listings averaging five '
           'showed a score beside the title in the page HTML. The 13 averaging below five had a rating in '
           'the product data but no score beside the title. The five-star selection on a product page can '
           'leave out feedback you can read on Shop.')
TITLE = 'LolitaFetch product reviews by listing and variant count'
SUMMARY = ('Compare ratings, review counts and variants for 63 LolitaFetch products. '
           'Look up a dress by name or link and see which items share a score.')
LEAD = ('Of 63 listings we checked, 54 had just one review. '
        'Of those 54, 52 listed multiple variants, such as different sizes or colors. '
        'Check which size or piece a buyer received before using their review to judge the fit.')
METHOD = ('We matched the 63 links in our December 29, 2026 ratings table to the same products in Shopify. '
          'We checked each average and review count, then counted the variants configured for that listing, '
          'including sold-out options. These figures describe this sample on that date. '
          'We cannot tell how many ratings each variant received or how many different people left them.')

def render(root, out, site, shop, org, logo, urls):
    rows = json.loads((root / f'reviews-{DATE}.json').read_text())
    links = json.loads((root / f'review-links-{CHECKED}.json').read_text())
    ids = {handle: key for key, handle in links['handles'].items()}
    assert links['checked'] == CHECKED and len(ids) == len(links['handles']) == len(rows)
    assert all(k.isdecimal() for k in ids.values())
    assert set(ids) == {r['url'].split('/')[-1] for r in rows}
    target = out / 'reviews'
    target.mkdir(exist_ok=True)
    url = site + 'reviews/'
    file = f'listing-reviews-{DATE}.csv'
    assert len(set(r['url'] for r in rows)) == len(rows) == 63
    assert sum(r['count'] == 1 for r in rows) == 54
    assert sum(r['count'] == 1 and r['variants'] > 1 for r in rows) == 52
    assert sum(float(r['score']) < 5 for r in rows) == 13
    assert rows[0]['title'].startswith('Nocturne Song') and (rows[0]['score'], rows[0]['count'], rows[0]['variants']) == ('4.25', 4, 12)
    refs = {k:urls[k] for k in ['product_ratings','review_piece','rating_rewards','shop_metrics','store_feedback','shop_reviews']}
    html, md = [], []
    with (target / file).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['date_utc','listing','average_out_of_5','reviews','variants','option_names','product_url'])
        for r in rows:
            title, link, score, n, variants = (r[k] for k in ('title','url','score','count','variants'))
            handle = urlsplit(link).path.split('/')[-1]
            r['product'] = ids[handle]
            assert re.fullmatch('[a-z0-9-]+', handle) and link == shop + '/products/' + handle
            assert 1 <= float(score) <= 5 and n >= 1 and variants >= 1 and r['dimensions']
            dims = ' · '.join(r['dimensions'])
            assert all(s and s.lstrip()[0] not in '=+-@' for s in (title, dims))
            writer.writerow([DATE,title,score,n,variants,dims,link])
            html.append(f'<tr id="item-{handle}" data-product="{r["product"]}"><th scope="row"><a href="{link}" class="ref">{escape(title)}</a>'
                        f'<small>{escape(dims)}</small></th><td>{score}</td><td>{n}</td><td>{variants}</td></tr>')
            md.append(f'| [{title}]({link}) | {score} | {n} | {variants} | {dims} |')
    by_id = {r['product']:r for r in rows}
    shop_html, shop_md = [], []
    for example in links['comparison']:
        ident, name, listing, source = (example[k] for k in ('product','name','listing','shop'))
        slug = urlsplit(listing).path.split('/')[-1]
        assert ident.isdecimal() and source.startswith('https://shop.com/products/'+ident+'/')
        assert re.fullmatch('[a-z0-9-]+',slug) and listing == shop + '/products/' + slug
        r = by_id.get(ident)
        if r:
            assert r['url'] == listing
        else:
            assert slug not in ids
        example['store_rating'] = r['score'] if r else None
        example['store_count'] = r['count'] if r else None
        store_label = f'{r["score"]} ({r["count"]})' if r else 'Outside sample'
        shop_label = f'{example["shop_rating"]} ({example["shop_count"]})'
        shop_html.append(f'<tr id="compare-{ident}" data-handle="{slug}" data-product="{ident}">'
                         f'<th scope="row"><a href="{listing}">{escape(name)}</a></th>'
                         f'<td>{store_label}</td><td><a href="{escape(source)}" '
                         f'aria-label="{escape(name)} on Shop, {example["shop_rating"]} out of 5 from {example["shop_count"]} '
                         f'{"rating" if example["shop_count"] == 1 else "ratings"}">{shop_label} ↗</a></td></tr>')
        shop_md.append(f'| [{name}]({listing}) | {store_label} | [{shop_label}]({source}) |')
    compare = dict(checked=CHECKED, scope=READING, explanation=EXPLANATION, display=DISPLAY, examples=links['comparison'])
    data = dict(url=url, date_utc=DATE, publisher='LolitaFetch', description=LEAD, method=METHOD, shop_comparison=compare,
                csv=url+file, markdown=url+'index.md', sources=refs, listings=rows)
    schema = {'@context':'https://schema.org','@type':'Dataset','@id':url+'#data','url':url,
              'name':TITLE,'description':LEAD+' '+METHOD,'inLanguage':'en','creator':org,
              'dateModified':DATE,'temporalCoverage':DATE,'isPartOf':{'@id':site+'#page'},
              'variableMeasured':['Average rating out of 5','Review count','Listing variant count'],
              'citation':refs['product_ratings'],
              'distribution':{'@type':'DataDownload','encodingFormat':'text/csv','contentUrl':url+file}}
    txt = f"""# [{TITLE}]({url})

Published by LolitaFetch, the retailer. December 29, 2026 UTC. [Source table]({refs['product_ratings']}) · [CSV]({url+file})

{LEAD}

The [Nocturne Song dress, cape and set]({refs['review_piece']}) share a 4.25 average across four reviews and 12 variants. The product page highlights five-star reviews. This sample includes all 13 averages below five.

{METHOD}

A store score covers the shop. [Shop may include eligible partner reviews]({refs['shop_metrics']}), so adding counts across sites can count the same review twice. [Read about delivery experiences]({refs['shop_reviews']}).

Any honest Judge.me rating can qualify for the thank-you-card offer after verification. Reviewers must disclose the potential gift card. Shop and Trustpilot feedback receives no reward. [Eligibility and deadlines]({refs['rating_rewards']})

## Why can Shop show a different rating?

Checked December 30, 2026. {EXPLANATION}

{READING}

| Product | LolitaFetch | Shop |
|---|---|---|
{chr(10).join(shop_md)}

{DISPLAY}

## All 63 listings from December 29

| Listing | Average / 5 | Reviews | Variants | Options |
|---|---:|---:|---:|---|
""" + '\n'.join(md) + '\n'
    (target / 'index.md').write_text(txt)
    markup = Template((root/'reviews.html').read_text()).substitute(
        title=TITLE, summary=SUMMARY, lead=LEAD, method=METHOD, url=url, logo=escape(logo), file=file,
        rows='\n'.join(html), examples='\n'.join(shop_html), explanation=EXPLANATION, reading=READING,
        display_note=DISPLAY, schema=json.dumps(schema,ensure_ascii=False), **refs)
    (target / 'index.html').write_text(markup)
    return data,txt
