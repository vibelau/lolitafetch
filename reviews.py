"""A dated merchant sample. Each average belongs to a listing, never a variant."""
from html import escape
from hashlib import sha256
from string import Template
from urllib.parse import urlsplit
import csv, json, re
import rated_dresses, star_counts
from guide_dataset import csv_dataset

DATE = '2026-12-29'  # public report date and UTC date of the follow-up check
CHECKED = '2026-12-30'
RECHECK = '2027-01-01'
UPDATE = ('On 1 January 2027, 53 of the 63 listings had one review each. Of those 53, 51 offered multiple variants. '
          'Only Aimee’s Ribbon Hymn heels changed, from 4.0 with one review on 29 December to 4.5 with two. '
          'The score covers 96 colour and size options. It cannot tell you how a particular size fits.')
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
SUMMARY = ('Compare ratings and variant counts for 63 LolitaFetch products. '
           'See counts from one to five stars and check which buyers reported delivery dates.')
LEAD = ('We checked the same 63 listings on 29 December 2026 and 1 January 2027. '
        'The number with just one review fell from 54 to 53. Check which size or piece the buyer received before judging the fit.')
METHOD = ('We matched the 63 links in our December 29, 2026 ratings table to the same products in Shopify. '
          'We checked each average and review count, then counted the variants configured for that listing, '
          'including sold-out options. These figures describe this sample on that date. '
          'We cannot tell how many ratings each variant received or how many different people left them.')

def delivery_reports(url,urls):
    question='Can LolitaFetch reviews predict US delivery times?'
    lead=('None of the three Trustpilot posts we found on 30 December 2026 gives both dispatch and arrival dates for a US order. '
          'We’re the retailer. To check our summaries, open the Trustpilot profile and look for each publication date.')
    trust=urls['public_reviews']
    entries=[
        dict(label='US profile',published='2025-12-04',source='Trustpilot',url=trust,
             text='The writer describes a purchase and a gift in the parcel. The date of experience is 28 November 2025. The post gives no shipping dates, and the profile country alone cannot confirm the destination.'),
        dict(label='Dress received in France',published='2026-09-23',source='Trustpilot',url=trust,
             text='The buyer needed a dress for an event and says it came sooner than expected. The post gives no transit time.'),
        dict(label='Before ordering',published='2025-11-09',source='Trustpilot',url=trust,
             text='The writer questioned the product photos, prices and styles while deciding whether to order. The post describes no purchase or delivery.'),
        dict(label='Tracking stopped updating',source='Buyer comment on Reddit',
             url=urls['buyer_thread'].split('/any_reviews_on_lolitafetch/')[0]+'/comment/19rrkmh2n9q3o/',
             text='A shopper who used a Shop discount says the tights arrived while tracking still showed pre-shipment. If your own parcel stops updating, ask the shop to check the last carrier scan.'),
        dict(label='Gifted order to Australia',published='2026-11-24',source='Roli’s Ramblings',url=urls['roli'],sponsored=True,
             text='We supplied the items. Roli placed the order on 28 September 2026. It shipped on 2 October and reached an Australian post office on 20 October. A missing Parcel Collect ID delayed collection.'),
        dict(label='Unboxing with a discount code',published='2026-04-22',source='Tsukisola on YouTube',
             url='https://www.youtube.com/watch?v=OJ3gFkmdm-Y',sponsored=True,
             text='The description promotes a discount code. It does not establish who paid for the dress or when the parcel arrived.')]
    tip=('For a US event, send the shop your product link, size, colour and try-on date. Ask which items are ready to leave, '
         'when the last item can ship and how long the chosen service usually takes to your destination.')
    links={'Ask about a specific order':urls['contact'],'Check the shipping policy':urls['shipping'],
           'Work back from your US event date for ready stock':url.removesuffix('reviews/')+'ouji/#prom-dates',
           'What a USPS scan means':urls['usps_guide'],
           'Which number to use for YunExpress':url.removesuffix('reviews/')+'#yunexpress'}
    base=url+'#buyer-reports'
    data=dict(url=base,checked=CHECKED,question=question,answer=lead,reports=entries,planning=tip,links=links)
    md=[f'## [{question}]({base})','',lead,'']
    rows=[]
    for item in entries:
        date=item.get('published')
        label,body,href=item['label'],item['text'],item['url']
        source=item['source']+(f' · published {date}' if date else '')
        md.extend([f'**{label}.** {body} [{source}]({href})',''])
        rel=' rel="sponsored"' if item.get('sponsored') else ''
        rows.append(f'<div><dt>{escape(label)}</dt><dd>{escape(body)}<a class="ref" href="{escape(href)}"{rel}>{escape(source)} ↗</a></dd></div>')
    action=''.join(f'<a class="ref" href="{href}">{label} ↗</a>' for label,href in links.items())
    md.extend([tip,'',' · '.join(f'[{label}]({href})' for label,href in links.items())])
    section=f'''<section id="buyer-reports" class="wrap reference" aria-labelledby="delivery-reviews">
    <p class="kicker">Store reviews · 30 Dec 2026</p>
    <h2 id="delivery-reviews">{question}</h2>
    <p class="scope">{lead}</p>
    <dl>{''.join(rows)}<div><dt>Ordering for an event</dt><dd>{tip}{action}</dd></div></dl>
  </section>'''
    return data,section,'\n'.join(md)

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
    reports,reports_html,reports_md=delivery_reports(url,urls)
    follow=json.loads((root/f'review-check-{RECHECK}.json').read_text())
    latest=follow['listings']
    assert follow['timestamp'].startswith(RECHECK) and len(latest)==63
    file = f'listing-reviews-{DATE}.csv'
    assert len(set(r['url'] for r in rows)) == len(rows) == 63
    assert sum(r['count'] == 1 for r in rows) == 54
    assert sum(r['count'] == 1 and r['variants'] > 1 for r in rows) == 52
    assert sum(float(r['score']) < 5 for r in rows) == 13
    assert rows[0]['title'].startswith('Nocturne Song') and (rows[0]['score'], rows[0]['count'], rows[0]['variants']) == ('4.25', 4, 12)
    refs = {k:urls[k] for k in ['product_ratings','review_piece','rating_rewards','shop_metrics','store_feedback','shop_reviews']}
    for row in rows:
        row['product']=ids[row['url'].split('/')[-1]]
    stars,stars_html,stars_md=star_counts.build(root,target,site,urls,rows,latest,RECHECK)
    html, md = [], []
    with (target / file).open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['date_utc','listing','average_out_of_5','reviews','variants','option_names','product_url'])
        for r in rows:
            title, link, score, n, variants = (r[k] for k in ('title','url','score','count','variants'))
            handle = urlsplit(link).path.split('/')[-1]
            split=star_counts.row_html(stars['stars_by_product'][r['product']])
            now=latest[r['product']]
            assert now['variants']==variants and 1<=now['score']<=5 and now['count']>=1
            assert re.fullmatch('[a-z0-9-]+', handle) and link == shop + '/products/' + handle
            assert 1 <= float(score) <= 5 and n >= 1 and variants >= 1 and r['dimensions']
            dims = ' · '.join(r['dimensions'])
            assert all(s and s.lstrip()[0] not in '=+-@' for s in (title, dims))
            writer.writerow([DATE,title,score,n,variants,dims,link])
            html.append(f'<tr id="item-{handle}" data-product="{r["product"]}" data-score="{now["score"]}" data-count="{now["count"]}"><th scope="row"><a href="{link}" class="ref">{escape(title)}</a>'
                        f'<small>{escape(dims)}</small>{split}</th><td>{score}</td><td>{n}</td><td>{variants}</td></tr>')
            md.append(f'| [{title}]({link}) | {score} | {n} | {variants} | {dims} |')
    by_id = {r['product']:r for r in rows}
    assert set(latest)==set(by_id)
    changes=[k for k,v in latest.items() if (v['score'],v['count'])!=(float(by_id[k]['score']),by_id[k]['count'])]
    assert changes==['8755217891489'] and latest[changes[0]]==dict(score=4.5,count=2,variants=96)
    changed=by_id[changes[0]]
    assert (changed['score'],changed['count'])==('4.0',1)
    assert sum(v['count']==1 for v in latest.values())==53
    assert sum(v['count']==1 and v['variants']>1 for v in latest.values())==51
    comparison_file=f'listing-comparison-{RECHECK}.csv'
    with (target/comparison_file).open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['listing','variants',DATE+' average',DATE+' reviews',RECHECK+' average',RECHECK+' reviews','url'])
        for row in rows:
            new=latest[row['product']]
            writer.writerow([row['title'],row['variants'],row['score'],row['count'],new['score'],new['count'],row['url']])
    follow.update(summary=UPDATE,csv=url+comparison_file,changed=changes)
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
                csv=url+file, markdown=url+'index.md', sources=refs, listings=rows, delivery_reports=reports,follow_up=follow)
    dresses,dress_html,dress_md=rated_dresses.build(root,target,site,by_id,latest)
    data["dress_options"]=dresses
    data["star_counts"]=stars
    schema = {'@context':'https://schema.org','@type':'Dataset','@id':url+'#data','url':url,
              'name':TITLE,'description':LEAD+' '+METHOD,'inLanguage':'en','creator':org,
              'dateModified':RECHECK,'temporalCoverage':DATE,
              'hasPart':[{'@type':'Dataset','@id':stars['url'],'url':stars['url'],
                         'name':'LolitaFetch review counts by star level','creator':org,
                         'description':stars['answer']+' '+stars['method'],'temporalCoverage':RECHECK,
                         'variableMeasured':['Count of ratings at each level from one to five stars'],
                         'distribution':{'@type':'DataDownload','encodingFormat':'text/csv','contentUrl':stars['csv']}},
                         csv_dataset(
                             url+'#recheck', follow['csv'], 'Two rating checks for the same 63 LolitaFetch listings',
                             LEAD+' '+UPDATE, [DATE, RECHECK],
                             ['Listing variant count', 'Average rating out of 5 on each date', 'Review count on each date'],
                             [refs['product_ratings']], org),
                         csv_dataset(
                             dresses['url'], dresses['csv'], 'Dress measurements and listing ratings for six LolitaFetch designs',
                             dresses['method']+' '+dresses['scope']+' '+dresses['csv_scope'], dresses['date_utc'],
                             ['Brand', 'Size', 'US price (USD)', 'Bust (cm)', 'Waist (cm)', 'Length (cm)',
                              'Listing rating out of 5', 'Listing review count', 'Listing variant count'],
                             [row['listing'] for row in dresses['listings'].values()], org)],
              'isPartOf':{'@id':site+'#page'},
              'variableMeasured':['Average rating out of 5','Review count','Listing variant count'],
              'citation':refs['product_ratings'],
              'distribution':{'@type':'DataDownload','encodingFormat':'text/csv','contentUrl':url+file}}
    txt = f"""# [{TITLE}]({url})

Published by LolitaFetch, the retailer. [29 December 2026 source table]({refs['product_ratings']}) · [Original CSV]({url+file})

{LEAD}

{UPDATE} [Ribbon Hymn heels]({changed['url']}) · [Compare both dates in CSV]({url+comparison_file})

The [Nocturne Song dress, cape and set]({refs['review_piece']}) share a 4.25 average across four reviews and 12 variants. The product page highlights five-star reviews. This sample includes all 13 averages below five.

{METHOD}

A store score covers the shop. [Shop may include eligible partner reviews]({refs['shop_metrics']}), so adding counts across sites can count the same review twice. [Read about delivery experiences]({refs['shop_reviews']}).

Any honest Judge.me rating can qualify for the thank-you-card offer after verification. Reviewers must disclose the potential gift card. Shop and Trustpilot feedback receives no reward. [Eligibility and deadlines]({refs['rating_rewards']})

{reports_md}

{dress_md}

{stars_md}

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
        reports=reports_html, dresses=dress_html, stars=stars_html, stars_csv=stars["csv"], comparison_file=comparison_file,update=UPDATE,changed=changed['url'],
        script=sha256((target/'filter.js').read_bytes()).hexdigest()[:12],style=sha256((target/'reviews.css').read_bytes()).hexdigest()[:12],
        display_note=DISPLAY, schema=json.dumps(schema,ensure_ascii=False), **refs)
    (target / 'index.html').write_text(markup)
    return data,txt
