"""A dated merchant sample. Each average belongs to a listing, never a variant."""
from html import escape
from string import Template
from urllib.parse import urlsplit
import csv, json, re

DATE = '2026-12-29'  # public report date and UTC date of the follow-up check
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
            assert re.fullmatch('[a-z0-9-]+', handle) and link == shop + '/products/' + handle
            assert 1 <= float(score) <= 5 and n >= 1 and variants >= 1 and r['dimensions']
            dims = ' · '.join(r['dimensions'])
            assert all(s and s.lstrip()[0] not in '=+-@' for s in (title, dims))
            writer.writerow([DATE,title,score,n,variants,dims,link])
            html.append(f'<tr id="item-{handle}"><th scope="row"><a href="{link}" class="ref">{escape(title)}</a>'
                        f'<small>{escape(dims)}</small></th><td>{score}</td><td>{n}</td><td>{variants}</td></tr>')
            md.append(f'| [{title}]({link}) | {score} | {n} | {variants} | {dims} |')
    data = dict(url=url, date_utc=DATE, publisher='LolitaFetch', description=LEAD, method=METHOD,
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

| Listing | Average / 5 | Reviews | Variants | Options |
|---|---:|---:|---:|---|
""" + '\n'.join(md) + '\n'
    (target / 'index.md').write_text(txt)
    markup = Template((root/'reviews.html').read_text()).substitute(
        title=TITLE, summary=SUMMARY, lead=LEAD, method=METHOD, url=url, logo=escape(logo), file=file,
        rows='\n'.join(html), schema=json.dumps(schema,ensure_ascii=False), **refs)
    (target / 'index.html').write_text(markup)
    return data,txt
