"""One set of merchant counts per listing, matched to the January 1 comparison."""
from decimal import Decimal, ROUND_HALF_UP
from html import escape
import csv, json

LEVELS='54321'
TITLE='What’s behind the average?'
METHOD=('We used the counts for each star level in the Judge.me data on our product pages. '
        'For each listing, we checked the total and weighted average against both Shopify and the product page’s structured data. '
        'Variant counts include sold-out options. We excluded Shop totals because reviews can appear on both sites.')
CHECK=('Infanta’s Poodle listing has one five-star rating and one four-star rating. '
       'That gives 4.5 across ten options, including a headbow. The counts alone cannot tell you which piece either buyer received.')
ADVICE=('Look up the label and release, then compare a dress you own with the garment chart. '
        'Our Poodle directory gives 2010 and Lolibrary lists 2025. Ask which release the shop is selling. '
        'For a change of mind, confirm the return address and who pays postage before ordering.')

def line(s):
    return ' · '.join(f'{s[k]} × {k} star'+('s' if k!='1' else '') for k in LEVELS if s[k])

def row_html(s):
    keys=''.join(k for k in LEVELS if s[k])
    return f'<small class="star-split" data-levels="{keys}">1 Jan · {line(s)}</small>'

def build(root, target, site, urls, rows, latest, day):
    raw=json.loads((root/f'star-counts-{day}.json').read_text())
    data=raw['stars_by_product']
    assert raw['date_utc']==day=='2027-01-01'
    assert set(data)==set(latest)=={row['product'] for row in rows} and len(data)==63
    totals={k:sum(s[k] for s in data.values()) for k in LEVELS}
    size=sum(totals.values())
    mixed=sum(sum(v>0 for v in s.values())>1 for s in data.values())
    assert data['8624595108001']==dict(zip(LEVELS,[1,1,0,0,0]))
    assert latest['8624595108001']['variants']==10
    base=site+'reviews/'
    filename=f'star-counts-{day}.csv'
    links={'Poodle size M':urls['poodle_m'],'Compare the release records':site+'#record-poodle_store',
           'Return policy':urls['returns'],'Check your return dates':site+'#return-dates'}
    intro=(f'On 1 January 2027, the 63 listings in our sample had {size} ratings. '
           f'Only {mixed} listings had ratings at more than one star level. '
           'Product pages highlight five-star reviews. We include all 13 listings that averaged below five.')
    source=base+'#star-counts'
    summary=dict(**raw,url=source,csv=base+filename,totals=totals,ratings=size,mixed_listings=mixed,question=TITLE,
                 answer=intro,method=METHOD,example=CHECK,advice=ADVICE,links=links)
    md=[f'## [{TITLE}]({source})','',intro,'',METHOD,'',CHECK,'',ADVICE,'',
        ' · '.join(f'[{label}]({url})'for label,url in links.items()),'',
        f'[Download star counts for all 63 listings]({base+filename})','',
        '| Listing | 5 stars | 4 stars | 3 stars | 2 stars | 1 star |','|---|---:|---:|---:|---:|---:|',
        '| All sampled ratings | '+' | '.join(map(str,totals.values()))+' |']
    with (target/filename).open('w',encoding='utf-8',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['date_utc','listing','5_stars','4_stars','3_stars','2_stars','1_star','count','average_out_of_5','listing_url'])
        for row in rows:
            pid=row['product']
            s=data[pid]
            assert sorted(s,reverse=True)==list(LEVELS) and all(type(v)is int and v>=0 for v in s.values())
            n=sum(s.values())
            assert n==latest[pid]['count']>0
            mean=(sum(Decimal(k)*s[k] for k in LEVELS)/n).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)
            assert mean==Decimal(str(latest[pid]['score']))
            counts=[s[k] for k in LEVELS]
            label,url=row['title'],row['url']
            assert label.strip()[0] not in '=+-@'
            out.writerow([day,label,*counts,n,mean,url])
            md.append(f'| [{label}]({url}) | '+' | '.join(map(str,counts))+' |')
    cells=''.join(f'<div><dt>{k} star{"s" if k!="1" else ""}</dt><dd>{n}</dd></div>' for k,n in totals.items())
    refs=''.join(f'<a class="ref" href="{escape(url)}">{label} ↗</a>'for label,url in links.items())
    html=f"""<section id="star-counts" aria-labelledby="stars-heading">
  <div><h3 id="stars-heading">{TITLE}</h3><p>{intro}</p></div>
  <dl aria-label="Number of ratings at each star level">{cells}</dl>
  <details class="dress-method"><summary>How to check a dress before ordering</summary>
    <p>{CHECK}</p><p>{ADVICE}</p><div class="star-links">{refs}</div></details>
  <details class="dress-method"><summary>How we counted the ratings</summary><p>{METHOD}</p></details>
</section>"""
    return summary,html,'\n'.join(md)
