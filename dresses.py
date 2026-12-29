"""Build a dated, reproducible US garment comparison from verified public options."""
import csv
import json
from html import escape as esc
from string import Template

DATE = '2026-12-29'
TITLE = '4XL Lolita dresses by brand, fit and price'
SUMMARY = ('Compare 23 Lolita dress designs from Yueele, NiuNiu and Strawberry Witch by garment measurements, cut and US price. Includes exact 4XL options and a CSV.')
LEAD = ('At LolitaFetch, 12 of the 23 designs we checked had a 4XL option at $40 or less before shipping. '
        'Compare Yueele, NiuNiu and Strawberry Witch by bust, waist and sleeve measurements.')
EXAMPLE = 'These three one-piece dresses measure 124 cm at the bust. Their waists differ by up to 16 cm.'
HELP = ('Fasten a dress that fits, lay it flat and double the widths at the bust and waist. Use those garment measurements here. '
        'For a jumper skirt (JSK), compare one you wear over a blouse. For a one-piece dress (OP), check the shoulder seams too.')
NOTES = {
    'Yueele': ('Start here for sleeve lengths. The brand’s Crimson Nocturne has 62 cm sleeves and 47 cm shoulders. '
               'Black Ribbon has 63 cm sleeves, 44 cm shoulders and 12 cm more room at the waist.', 'Crimson Nocturne'),
    'NiuNiu': ('For two lengths with the same bust and waist, compare Strawberry Letter. The 105 cm version was $43 and the 120 cm version was $46. '
               'Both list a 126 cm bust and a 122 cm waist.', 'Strawberry Letter'),
    'Strawberry Witch': ('We checked one option, the black long-sleeved Nelly 2.0. Its chart lists a 120 cm bust, 105 cm waist and 42 cm shoulders. '
                         'Check the measurement type on other designs before comparing them.', 'Nelly 2.0'),
}
METHOD = [
    'LolitaFetch sells these dresses. On 29 December 2026 we checked all 27 linked 4XL options in our size guide against the selected product pages and our US catalogue. The sample covers 20 one-piece dresses and three jumper skirts. Colours, lengths and trims count separately as options. Each design counts once, even when its options cost different amounts.',
    'These figures come from published garment charts. We did not measure physical samples. Bust and waist are circumferences. Shoulder is the width across the back. The CSV keeps the maker’s length label because skirt length and dress length can start at different points. Blank fields mean the chart gave no figure. Check the listing for measurement variation and leave room for movement.',
    'Prices are dated US item prices before shipping. At our first check, Cross Ribbon and the short Strawberry Letter were each $44. Both were $43 at the later check. We use the later values and include both observations in the CSV. Prices, availability and dispatch estimates can change.',
]
def dist(pair):
    a,b = pair if isinstance(pair,list) else (pair,pair)
    return '—' if a is None else str(a) if a==b else f'{a}–{b}'

def download(folder,rows):
    name=f'4xl-dresses-{DATE}.csv'
    with (folder/name).open('w',newline='',encoding='utf-8') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['date','brand','design','size','cut','option','bust_min_cm','bust_max_cm','waist_min_cm','waist_max_cm',
                      'shoulder_cm','sleeve_cm','length_field','length_min_cm','length_max_cm','us_price_usd','previous_usd',
                      'previous_time_utc','recheck_time_utc','url'])
        for item in rows:
            h=item.get('price_history')
            out.writerow([DATE,item['brand'],item['design'],'4XL',item['cut'],item['option'],*item['bust_cm'],*item['waist_cm'],
                          item['shoulder_cm'],item['sleeve_cm'],item['length_field'],*item['length_cm'],item['usd'],
                          h[0]['usd'] if h else '',h[0]['observed_at'] if h else '',h[1]['observed_at'] if h else '',item['url']])
    return name

def render(root,out,site,shop,org):
    rows=json.loads((root/f'dresses-{DATE}.json').read_text())
    folder=out/'4xl'
    folder.mkdir(exist_ok=True)
    url=site+'4xl/'
    guide=shop+'/pages/4xl-lolita-size-guide'
    csvfile=download(folder,rows)
    assert len({r['url'] for r in rows})==len(rows)==27
    assert len({r['design'] for r in rows})==23
    assert len({r['design'] for r in rows if r['usd']<=40})==12
    assert len({r['design'] for r in rows if r['cut']=='JSK'})==3
    assert sorted(rows,key=lambda r:r['usd'])==rows
    ids=[r['url'].rsplit('=',1)[1] for r in rows]
    assert len(set(ids))==len(ids) and all(s.isdigit() for s in ids)
    graph={'@context':'https://schema.org','@graph':[org,
        {'@type':'Dataset','@id':url+'#data','url':url,'name':TITLE,'description':SUMMARY+' '+METHOD[0],
         'creator':{'@id':org['@id']},'publisher':{'@id':org['@id']},'datePublished':DATE,
         'temporalCoverage':DATE,'inLanguage':'en','isPartOf':{'@id':site+'#page'},'isBasedOn':[guide]+[r['url'] for r in rows],
         'variableMeasured':['Dress design','Brand','Cut','4XL bust circumference (cm)','4XL waist circumference (cm)',
                             'Shoulder width (cm)','Sleeve length (cm)','Published length (cm)','US item price (USD)'],
         'measurementTechnique':'Transcription of the selected 4XL garment charts and US prices for dated retail variants.',
         'distribution':{'@type':'DataDownload','contentUrl':url+csvfile,'encodingFormat':'text/csv'}},
        {'@type':'BreadcrumbList','itemListElement':[
            {'@type':'ListItem','position':1,'name':'LolitaFetch guide','item':site},
            {'@type':'ListItem','position':2,'name':'4XL dresses','item':url}]}]}
    md=[f'# [{TITLE}]({url})', '', DATE+' · LolitaFetch · US prices', '',LEAD,'',EXAMPLE,'']
    plot=[]
    for name,waist in [('Cross Ribbon',108),('Crimson Nocturne',112),('Black Ribbon',124)]:
        item,=[r for r in rows if r['design']==name]
        assert item['bust_cm']==[124,124] and item['waist_cm']==[waist,waist]
        plot.append(f'<a href="{item["url"]}" aria-label="{name}, 4XL waist {waist} cm"><span>{name} ↗</span>'
                    f'<i aria-hidden="true" style="--position:{100*(waist-104)/24:.4f}%"></i><b>{waist} cm</b></a>')
        md.append(f'- [{name}]({item["url"]}) · {waist} cm waist')
    md.extend(['','## Compare a dress you own','',HELP,'','All measurements in cm. A dash means the chart gives no figure.','',
               '| Brand | Design and 4XL option | Cut | Bust | Waist | Shoulder | Sleeve | USD |','| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |'])
    rendered=[]
    for r,vid in zip(rows,ids):
        price='$'+str(r['usd'])
        values=[r[k] for k in ('bust_cm','waist_cm','shoulder_cm','sleeve_cm')]
        dimensions=[dist(v) for v in values]
        option=esc(r['option'])
        cells=''.join(f'<td data-label="{key}" data-cm="{s}">{s}</td>' for key,s in zip(('Bust','Waist','Shoulder','Sleeve'),dimensions))
        rendered.append(f"""<tr id="d-{vid}" data-brand="{r['brand']}" data-cut="{r['cut']}" data-usd="{r['usd']}" data-design="{r['design']}">
<th scope="row"><small>{r['brand']} · {r['cut']}</small><a class="ref" href="{r['url']}">{r['design']} ↗<span>{option} · 4XL</span></a></th>
{cells}<td class="amount">{price}</td></tr>""")
        md.append('| '+' | '.join([r['brand'],f"[{r['design']} · {r['option']}]({r['url']})",r['cut'],*dimensions,price])+' |')
    notes=[]
    md.extend(['','## Which brand should I check first?',''])
    for brand,(text,name) in NOTES.items():
        subset=[r for r in rows if r['brand']==brand]
        focus=next(r for r in subset if r['design']==name)
        count=len({r['design'] for r in subset})
        bounds=sorted(set(r['usd'] for r in subset))
        price_range='–'.join('$'+str(n) for n in [bounds[0],*([bounds[-1]] if len(bounds)>1 else [])])
        summary=f'{count} design'+('s' if count>1 else '')+' · '+price_range
        link=name+(' · short' if name=='Strawberry Letter' else '')+' · 4XL'
        notes.append(f'<div><dt>{brand}<small>{summary}</small></dt><dd>{text} <a class="ref" href="{focus["url"]}">{link} ↗</a></dd></div>')
        md.extend([f'### {brand} · {summary}', '',f'{text} [{link}]({focus["url"]})',''])
    md.extend(['## How we checked','',*[''+p+'\n' for p in METHOD],f'[Original 4XL guide]({guide}) · [Download CSV]({url+csvfile})',''])
    text='\n'.join(md)
    page=Template((root/'dresses.html').read_text()).substitute(
        base=url,title=TITLE,logo=org['logo'],date=DATE,summary=SUMMARY,lead=LEAD,example=EXAMPLE,help=HELP,csvfile=csvfile,
        schema=json.dumps(graph,ensure_ascii=False,indent=2),plot=''.join(plot),storeguide=guide,rows='\n'.join(rendered),
        brands=''.join(f'<option>{b}</option>' for b in NOTES),count='23 designs · 27 options',notes=''.join(notes),
        method=''.join(f'<p>{p}</p>' for p in METHOD))
    (folder/'index.html').write_text(page)
    (folder/'index.md').write_text(text)
    return dict(url=url,checked=DATE,csv=url+csvfile,market='US',currency='USD',size='4XL',designs=23,
                options=27,scope=METHOD[0],measurement=METHOD[1],pricing=METHOD[2]),text
