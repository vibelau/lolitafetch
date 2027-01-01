"""A size-by-size pairing index. The two pieces always have separate purchase links."""
import csv
from html import escape
from itertools import product
import json
from string import Template

groups = [
    ('Shadow Story','shorts','Short sleeves and an irregular hem'),
    ('Night Instructions','shorts','Short sleeves and embroidered shorts'),
    ('Black Cat','shorts','Long sleeves and straight-leg shorts'),
    ('Black and Blue','shorts','Two blue shirt cuts and jacquard shorts'),
    ('Night Instructions','trousers','Short sleeves and wide-leg trousers'),
]
title='How can I buy an Ouji outfit without a preorder?'
answer=('At LolitaFetch, the Princess Chronicles Night Instructions shirt in S and shorts in M cost $49 together. '
        'Both said Ready Stock. The shirt measures 99 cm around the chest. The shorts measure 72–76 cm at the waist and 94 cm at the hips.')
dates='US prices on December 29, 2026, before shipping and discounts. Recheck both pieces before ordering.'
timing=('Ready Stock can mean the brand holds the item. Allow about 3 UK business days for sourcing and dispatch. '
        'For standard international shipping after dispatch, the policy estimates about 10 business days. '
        'The FAQ gives a range of 8–15 business days. A preorder can delay the whole parcel. '
        'Confirm timing before prom and allow extra time for customs. Arrival dates are estimates.')
def sizes(values):
    return ''.join(f'<option value="{x:g}">{x:g} cm · {x/2.54:.1f} in</option>' for x in sorted(values))

def prom_plan(base, urls, calendar):
    dates=sorted(set().union(*calendar["regions"].values()))
    return dict(
        url=base+'#prom-dates',
        question='Is three weeks enough for a US prom?',
        example=('Plan on a backup outfit. If you want to try on your outfit a week before prom, '
                 'you have just 10 weekdays from the day after you order. At LolitaFetch, '
                 'about 3 UK business days to dispatch plus 8–15 business days in transit '
                 'works out to roughly 11–18 business days for ready stock.'),
        mixed=('Check each size. On December 30, 2026, Shadow Story shorts listed both '
               '“Shorts - Ready Stock” and “black shorts (pre order)”. A mixed order normally '
               'ships together when everything is ready. Ask about separate shipping before '
               'or promptly after ordering. Extra charges may apply.'),
        method=('Count Monday to Friday starting the day after ordering. The estimate assumes '
                'standard tracked international shipping. Holidays, changes in supplier stock, '
                'customs and carrier delays can push arrival later. Confirm the service at checkout.'),
        order_target=('For a first fitting on April 19, 2027, aim to order by March 24 or earlier. '
                      'That allows 3 weekdays to dispatch and 15 weekdays in transit, with no spare time. '
                      'If processing pauses on March 26 and 29, aim for March 22 instead.'),
        holiday_example=('An order on March 24 would then ship around March 31, with estimated arrival '
                         'April 12–21. Have a backup for the April 19 fitting.'),
        holiday_method=('The optional holiday estimate skips any bank holiday listed for England and Wales, '
                        'Scotland or Northern Ireland during processing. This allows for possible closures. '
                        'Confirm actual dispatch days with the shop. Transit still counts weekdays, '
                        'so allow extra time for carrier holidays and customs.'),
        calendar={k:v for k,v in calendar.items() if k!='regions'} | dict(processing_exclusions=dates),
        checked=calendar['checked_utc'], policy=urls['shipping'], faq=urls['faq'], contact=urls['contact'],
        guide=urls['ouji_prom'], dispatch_uk_business_days=3, transit_business_days=[8,15],
        typical_transit_business_days=10, guaranteed=False)

def table(items):
    first=items[0]
    shirt=first['item']=='shirt'
    piece=first['item'].capitalize()
    series=first['series']
    cols=['shoulder','bust','length'] if shirt else ['waist','hips','length']
    headers=['Shoulder','Chest','Length'] if shirt else ['Waist','Hips','Length']
    assert all(i['usd']==first['usd'] for i in items)
    caption=f'{piece} · ${first["usd"]}'
    md=[f'**{caption}**', '', '| Size | '+' | '.join(headers)+' |', '|---|---:|---:|---:|']
    trs=[]
    for row in items:
        label=escape(row['cut'])
        cells=[row['cm'][k].replace('-','–') for k in cols]
        link=row['url']
        md.append(f'| [{label}]({link}) | '+' | '.join(cells)+' |')
        tag=f'<a aria-label="{series} {piece} {label}" href="{link}">{label} ↗</a>'
        values=''.join(f'<td>{s}</td>' for s in cells)
        attrs=' '.join(f'data-{k}="{row["cm"][k]}"' for k in cols)
        trs.append(f'<tr {attrs}><th scope="row">{tag}</th>{values}</tr>')
    head=''.join(f'<th scope="col">{h}</th>' for h in ['Size',*headers])
    html=(f'<table><caption>{caption}</caption><thead><tr>{head}</tr></thead>'
          f'<tbody>{"".join(trs)}</tbody></table>')
    return html,'\n'.join(md)
def render(root,folder,base,urls):
    d=json.loads((root/'ready-2026-12-29.json').read_text())
    rows=d['options']
    assert len({r['url'] for r in rows})==len(rows)==35
    assert all('Ready Stock' in r['option'] and 'preorder' not in r['option'].lower() for r in rows)
    sample,=[r for r in rows if r['series']=='Night Instructions' and r['item']=='shirt' and r['cut']=='S']
    shorts,=[r for r in rows if r['series']=='Night Instructions' and r['item']=='shorts' and r['cut']=='M']
    assert (sample['usd'],shorts['usd'],sample['cm']['bust'],shorts['cm']['waist'],shorts['cm']['hips'])==(28,21,'99','72-76','94')
    name='ready-ouji-pairs-'+d['observed']+'.csv'
    d.update(url=base+'#ready-ouji',csv=base+name,source=urls['ouji_ready'],shipping=urls['shipping'],faq=urls['faq'],
             question=title,summary=answer,scope=dates,dispatch=timing)
    plan=prom_plan(base,urls,json.loads((root/'uk-bank-holidays.json').read_text()))
    calendar=plan['calendar']
    d['prom_planner']=plan
    shadow,=[r for r in rows if r['series']=='Shadow Story' and r['item']=='shorts' and r['cut']=='M']
    assert 'Shorts - Ready Stock' in shadow['option']
    plan['example_shorts']=shadow['url']
    plan['separates']=urls['ouji_prom_pieces']
    plan['dress_code']=('Need long pants for prom? Night Instructions trousers in L measure 92 cm long. '
                        'The embroidered shorts in L measure 52 cm. Choose your shirt separately and check the stock label on both pieces.')
    blocks=[]
    md=[f'## [{title}]({d["url"]})',answer,dates,
        f'[Shirt S · $28]({sample["url"]}) · [Shorts M · $21]({shorts["url"]})',timing,
        f'[US size links]({d["source"]}) · [Dispatch policy]({d["shipping"]}) · [Delivery FAQ]({d["faq"]}) · [Prom guide]({urls["ouji_prom"]}) · [All 68 pairings]({d["csv"]})',
        f'### [{plan["question"]}]({plan["url"]})',plan['example'],plan['method'],
        '#### When should I order for an April 19 fitting?',
        plan['order_target'],plan['holiday_example'],plan['holiday_method'],
        f'[UK bank holidays, 2026–2029]({calendar["calendar"]}) · [{calendar["attribution"]}]({calendar["license"]})',
        plan['mixed'],
        plan['dress_code'],f'[Shop Ouji shirts, trousers and shorts for prom]({plan["separates"]})',
        f'[Shadow Story shorts in M]({shadow["url"]}) · [Check prom dates]({plan["url"]}) · [Ask about dispatch]({plan["contact"]})',
        '### Compare sizes for each pairing',
        'Finished garment measurements in centimetres. Allow 2–4 cm for measurement variation. Men and Women indicate the maker’s cuts.']
    pairs=[]
    for series,bottom,note in groups:
        def pieces(item):
            return [r for r in rows if r['series']==series and r['item']==item]
        tops,legs=pieces('shirt'),pieces(bottom)
        a,am=table(tops)
        b,bm=table(legs)
        total=tops[0]['usd']+legs[0]['usd']
        for t,p in product(tops,legs):
            pairs.append([d['observed'],d['brand'],series,t['cut'],t['cm']['shoulder'],t['cm']['bust'],t['cm']['length'],
                  t['usd'],t['url'],bottom,p['cut'],p['cm']['waist'].replace('-',' to '),p['cm']['hips'],p['cm']['length'],p['usd'],p['url'],total])
        blocks.append(f'<div class="rs-group" data-price="{total}" data-piece="{bottom}">'
                      f'<div><h3>{series}</h3><strong>${total} for both</strong><p>{note}</p></div>{a}{b}</div>')
        md.extend([f'### {series} · shirt and {bottom} · ${total}',note,am,bm])
    assert len({(r[8],r[15]) for r in pairs})==len(pairs)==68
    assert [x[0]for x in dict.fromkeys((r[-1],r[2])for r in pairs)]==[45,49,52,53,64]
    d['pairs']=len(pairs)
    with (folder/name).open('w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow('Checked_UTC Brand Series Shirt_cut Shoulder_cm Chest_cm Shirt_length_cm Shirt_USD Shirt_URL Bottom Bottom_cut Waist_cm Hips_cm Bottom_length_cm Bottom_USD Bottom_URL Items_USD'.split())
        writer.writerows(pairs)
    def values(key):
        return {float(r['cm'][key]) for r in rows if key in r['cm']}
    block=Template((root/'ready.html').read_text()).substitute(
        title=title,answer=answer,timing=timing,dates=dates,stock=d['source'],shipping=d['shipping'],event=urls['ouji_prom'],
        shirt=sample['url'],shorts=shorts['url'],faq=d['faq'],groups=''.join(blocks),csv=name,
        question=plan['question'],example=plan['example'],method=plan['method'],mixed=plan['mixed'],
        target=plan['order_target'],holiday_method=plan['holiday_method'],holiday_example=plan['holiday_example'],
        uk_calendar=calendar['calendar'],license=calendar['license'],attribution=calendar['attribution'],
        calendar=escape(json.dumps([calendar['from'],calendar['through'],calendar['processing_exclusions']],separators=(',',':'))),
        contact=plan['contact'],shadow=plan['example_shorts'],
        separates=plan['separates'],dress_code=plan['dress_code'],
        chest=sizes(values('bust')),hips=sizes(values('hips')),waist=sizes(range(64,85)))
    return d,block,'\n\n'.join(md)
