"""Build a dated, reproducible US garment comparison from verified public options."""
import csv
from hashlib import sha256
import extended
import dress_waists
from guide_dataset import csv_dataset
import princess
import yueele_sets
import json
from html import escape as esc
from string import Template

DATE = '2026-12-29'
TITLE = '4XL Lolita dresses by brand, fit and price'
SUMMARY = ('Compare 23 Lolita dress designs from Yueele, NiuNiu and Strawberry Witch by garment measurements, cut and US price. Includes exact 4XL options and a CSV.')
LEAD = ('At LolitaFetch, 12 of the 23 designs we checked had a 4XL option at $40 or less before shipping. '
        'Compare Yueele, NiuNiu and Strawberry Witch by bust, waist and sleeve measurements.')
EXAMPLE = 'These three one-piece dresses measure 124 cm at the bust. Their waists differ by up to 16 cm.'
NIUNIU = 'https://lolitafetch.com/collections/niuniu'
FIT_LINK = 'Compare NiuNiu dresses in 3XL and 4XL'
SIZE_CHANGE = ('From 3XL to 4XL, Cross Ribbon gains 6 cm at the waist and Easter Vintage gains 8 cm. '
               'The chart links to each size, including both lengths of Strawberry Letter.')
PRICE_CHECK = ('At 22:05 UTC on 29 December 2026, the 4XL Sweet Dream Bunny with a plain hem was $39 before shipping. '
               'The table, price filter and CSV retain the earlier $40 observation.')
HELP = ('Fasten a dress that fits, lay it flat and double the widths at the bust and waist. Use those garment measurements here. '
        'For a jumper skirt (JSK), compare one you wear over a blouse. For a one-piece dress (OP), check the shoulder seams too.')
NOTES = {
    'Yueele': ('Start here for sleeve lengths. The brand’s Crimson Nocturne has 62 cm sleeves and 47 cm shoulders. '
               'Black Ribbon has 63 cm sleeves, 44 cm shoulders and 12 cm more room at the waist.', 'Crimson Nocturne'),
    'NiuNiu': ('For two lengths with the same bust and waist, compare Strawberry Letter. The 105 cm version was $43 and the 120 cm version was $46. '
               'Both list a 126 cm bust and a 122 cm waist.', 'Strawberry Letter'),
    'Strawberry Witch': ('On Nelly 2.0, 120 cm at the bust and 105 cm at the waist describe the finished black long-sleeve dress. '
                         'The shoulders measure 42 cm across.', 'Nelly 2.0'),
}
METHOD = [
    'LolitaFetch sells these dresses. On 29 December 2026 we checked all 27 linked 4XL options in our size guide against the selected product pages and our US catalogue. The sample covers 20 one-piece dresses and three jumper skirts. Colours, lengths and trims count separately as options. Each design counts once, even when its options cost different amounts.',
    'These figures come from published garment charts. We did not measure physical samples. Bust and waist are circumferences. Shoulder is the width across the back. The CSV keeps the maker’s length label because skirt length and dress length can start at different points. Blank fields mean the chart gave no figure. Check the listing for measurement variation and leave room for movement.',
    'Prices are dated US item prices before shipping. At our first check, Cross Ribbon and the short Strawberry Letter were each $44. Both were $43 at the later check. We use the later values and include both observations in the CSV. Prices, availability and dispatch estimates can change.',
]
def uncertain_sizes(shop, url):
    """Keep unresolved product labels separate from the filter and all measurement exports."""
    question = 'Which row is 4XL on these EESSILY dresses?'
    observation = ('On 1 January 2027, the size selectors for Name of the Wild and Old Book Pages offered XL, 3XL and 4XL. '
                   'The last three rows in each chart all said XL. We could not verify a 4XL measurement for either dress, '
                   'so both are outside the 23-design comparison.')
    advice = ('Send the shop the dress name, colour and size before ordering. '
              'For example, “For Name of the Wild in navy, size 4XL, what are the finished bust and waist circumferences in centimetres?”')
    links = {
        'Name of the Wild · OP chart': shop + '/products/eessily-name-of-the-wild-classic-long-sleeve-op-dress',
        'Old Book Pages · JSK chart': shop + '/products/eessily-old-book-pages-adjustable-high-waist-resort-jsk-dress',
        'Ask LolitaFetch about a size': shop + '/pages/contact',
    }
    data = dict(url=url+'#eessily', checked='2027-01-01', brand='EESSILY', question=question, observation=observation,
                advice=advice, links=links, chart_labels=['XL','XL','XL'], selector_labels=['XL','3XL','4XL'],
                included_in_measurements=False)
    anchors = ''.join(f'<a class="ref" href="{dest}">{label} ↗</a>' for label,dest in links.items())
    html = (f'<div id="eessily"><dt>EESSILY<small>Confirm the size</small></dt>'
            f'<dd><strong>{question}</strong><p>{observation}</p><p>{advice}</p>{anchors}</dd></div>')
    md = ['### '+question,'',observation,'',advice,'',' · '.join(f'[{label}]({dest})' for label,dest in links.items()),'']
    return data,html,md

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

def blouse_examples(root,url,review):
    rows=json.loads((root/f'tops-{DATE}.json').read_text())
    assert len({r['url'] for r in rows})==len(rows)==7
    lead=('In size L, Yueele’s Summer Layering measures 63 cm long and Star Fantasy’s Summer Quartet measures 39 cm. '
          'To check whether a blouse will tuck in, compare the length with a top you wear under the same jumper skirt.')
    limits=('We checked these white options on 29 December 2026. Bust is the garment circumference. '
            'Star Fantasy gives a range and leaves shoulder width unspecified. Ask how the maker measured the upper limit before relying on it.')
    review_note=('LolitaFetch gave Roli items to review. The post reports a 125 cm bust on one Summer Layering blouse, '
                 'compared with 124 cm on the chart. The blouse did not button fully. Our current 4XL row lists 124 cm. '
                 'The white options here illustrate the size charts. We haven’t confirmed the colour or size label of the reviewed piece.')
    data=dict(url=url+'#blouses',checked=DATE,measurement_unit='cm',comparison=lead,scope=limits,options=rows,
              review=dict(url=review,relationship='Gifted items',observed_by='Roli',note=review_note))
    md=[f"## [Which blouse will tuck into a JSK?]({data['url']})",'',lead,'',limits,'']
    tables=[]
    for brand in ('Yueele','Star Fantasy'):
        items=[r for r in rows if r['brand']==brand]
        title=brand+' · '+items[0]['name']
        md.extend([f'### {title} · white','','| Size | Bust (cm) | Shoulder (cm) | Sleeve (cm) | Length (cm) |','|---|---:|---:|---:|---:|'])
        trs=[]
        for item in items:
            size=item['size']
            dest=item['url']
            dims=[item[k] or '—' for k in ('bust','shoulder','sleeve','length')]
            md.append(f'| [{size}]({dest}) | '+' | '.join(dims)+' |')
            values=''.join(f'<td data-label="{k}" data-cm="{v}">{v}</td>' for k,v in zip(('Bust','Shoulder','Sleeve','Length'),dims))
            trs.append(f'<tr><th scope="row"><a class="ref" aria-label="{size} · {title}, white" href="{dest}">{size} <span aria-hidden="true">↗</span></a></th>{values}</tr>')
        md.append('')
        tables.append(f'''<table><caption>{title}<small>White · <span class="blouse-unit">cm</span></small></caption>
          <thead><tr><th scope="col">Size</th><th scope="col">Bust</th><th scope="col">Shoulder</th><th scope="col">Sleeve</th><th scope="col">Length</th></tr></thead>
          <tbody>{''.join(trs)}</tbody></table>''')
    label='Roli’s gifted review · 24 November 2026'
    md.extend(['### What did a reviewer measure?', '',review_note, '',f'[{label}]({review})',''])
    block=f'''<section class="wrap reference" id="blouses" aria-labelledby="blouse-title">
    <h2 id="blouse-title">Which blouse will tuck into a JSK?</h2>
    <p>{lead}</p><p class="note">{limits}</p>
    <button id="blouse-switch" type="button" hidden>Show blouse charts in inches</button>
    <div class="blouse-charts">{''.join(tables)}</div>
    <h3>What did a reviewer measure?</h3><p>{review_note}</p>
    <a class="ref" rel="sponsored" href="{review}">{label} ↗</a>
    </section>'''
    return data,block,md

def shoulder_guide(rows,url,shop):
    question='Which of these three black 4XL dresses has the widest shoulders?'
    lead=('Yueele’s Gothic one-piece dress Crimson Nocturne measures 47 cm across the shoulders. '
          'All three dresses have a 124 cm bust, but Black Ribbon has the longest confirmed sleeves at 63 cm.')
    ask=('Choose a long-sleeved dress that lets you bend your elbow comfortably. Lay a sleeve flat and double its width at the fullest part of the upper arm. '
         'Ask the shop for the finished sleeve circumference at that same point in your chosen size. A cuff measurement tells you how wide the sleeve opening is.')
    note=('On 30 December 2026 we checked 75 size charts across 69 listings in our plus-size OP collection. '
          'Only the jacket in the Eternal Echo set listed an upper sleeve circumference. In 2XL the jacket measures 41 cm at the bicep. '
          'The 37 cm on the dress chart measures the sleeve opening. The dress’s upper arm fit is still unknown.')
    example=shop+'/products/forest-wardrobe-classical-lolita-dress-and-coat-suit?variant=48140630917281'
    collection=shop+'/collections/plus-size-lolita-op-dresses'
    selected=[]
    links=[]
    data=dict(url=url+'#sleeves',checked='2026-12-30',question=question,answer=lead,options=selected,
              fit_check=ask,chart_review=note,collection=collection,example=example)
    md=['',f"## [{question}]({data['url']})",'',lead,'']
    for name,shoulder,sleeve in [('Crimson Nocturne',47,62),('Cross Ribbon',45,None),('Black Ribbon',44,63)]:
        r,=[x for x in rows if x['design']==name]
        assert r['cut']=='OP' and r['shoulder_cm']==shoulder and r['sleeve_cm']==sleeve and r['bust_cm']==[124,124]
        selected.append(dict(design=name,url=r['url'],shoulder_cm=shoulder,sleeve_cm=sleeve,upper_arm_cm=None))
        label=r['brand']+' '+name+' · 4XL'
        size=f'{shoulder} cm shoulders, '+(f'{sleeve} cm sleeves' if sleeve else 'long sleeves with no length listed')
        links.append(f'<li><a class="under" href="{r["url"]}">{label}</a> · {size}</li>')
        md.append(f'- [{label}]({r["url"]}) · {size}')
    subtitle='How do I check upper arm room?'
    label='Eternal Echo · 2XL dress and jacket charts'
    block=f'''<section class="wrap reference" id="sleeves" aria-labelledby="shoulder-title">
    <h2 id="shoulder-title">{question}</h2><p>{lead}</p>
    <ul>{''.join(links)}</ul>
    <h3>{subtitle}</h3><p>{ask}</p><p class="note">{note}</p>
    <a class="ref" href="{example}">{label} ↗</a>
    <a class="ref" href="{collection}">Plus-size one-piece dresses ↗</a></section>'''
    md.extend(['','### '+subtitle,'',ask,'',note,'',f'[{label}]({example}) · [Plus-size one-piece dresses]({collection})',''])
    return data,block,md

def render(root,out,site,shop,org,review):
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
    md.extend(['','## Compare a dress you own','',HELP,'',f'[{FIT_LINK}]({NIUNIU}). {SIZE_CHANGE}','',PRICE_CHECK,'',
               'All measurements in cm. A dash means the chart gives no figure.','',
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
    fit_note='Midsummer Star uses body measurements. Both navy 4XL cuts with silver foil list a body bust of 110–115 cm and waist of 90–95 cm. Compare these with your own measurements. The filter above compares finished dresses only.'
    fit_links={
        'Midsummer Star OP · 4XL':'https://lolitafetch.com/products/strawberry-witch-midsummer-star-silver-foil-lolita-op-dress?variant=46885304303777',
        'Midsummer Star JSK · 4XL':'https://lolitafetch.com/products/strawberry-witch-midsummer-star-silver-foil-lolita-jsk-dress?variant=46885235327137',
        'Strawberry Witch · 草莓巫女':'https://lolitafetch.com/pages/chinese-lolita-brands/cao-mei-wu-nu-yang-zhuang-yuan-chuang-she-ji',
    }
    notes=[]
    waists,waist_html,waist_md=dress_waists.render(root,folder,url)
    md.extend(['',*waist_md])
    sleeve_data,sleeve_html,sleeve_md=shoulder_guide(rows,url,shop)
    md.extend(sleeve_md)
    md.extend(['','## Which brand should I check first?',''])
    for brand,(text,name) in NOTES.items():
        subset=[r for r in rows if r['brand']==brand]
        focus=next(r for r in subset if r['design']==name)
        count=len({r['design'] for r in subset})
        bounds=sorted(set(r['usd'] for r in subset))
        price_range='–'.join('$'+str(n) for n in [bounds[0],*([bounds[-1]] if len(bounds)>1 else [])])
        summary=f'{count} design'+('s' if count>1 else '')+' · '+price_range
        link=name+(' · short' if name=='Strawberry Letter' else '')+' · 4XL'
        extra=''
        if brand=='Strawberry Witch':
            extra=f'<p id="strawberry-witch">{fit_note}</p>'+''.join(f'<a class="ref" href="{dest}">{label} ↗</a>' for label,dest in fit_links.items())
        notes.append(f'<div><dt>{brand}<small>{summary}</small></dt><dd>{text} <a class="ref" href="{focus["url"]}">{link} ↗</a>{extra}</dd></div>')
        md.extend([f'### {brand} · {summary}', '',f'{text} [{link}]({focus["url"]})',''])
        if extra:
            md.extend([fit_note.replace('The filter above','The table'),'', ' · '.join(f'[{label}]({dest})' for label,dest in fit_links.items()),''])
    uncertain,warning,warning_md=uncertain_sizes(shop,url)
    notes.append(warning)
    md.extend(warning_md)
    ranges,range_html,range_md=princess.render(root,url)
    sets,set_html,set_md,chart,versions=yueele_sets.render(root,folder,url,org)
    graph['@graph'].append(chart)
    graph['@graph'].append(csv_dataset(
        waists['url'], waists['csv'], 'Waist measurements for four 4XL Lolita dresses with a 122 cm bust',
        waists['answer'] + ' ' + waists['waist_check'] + ' ' + waists['scope'], waists['checked'],
        ['Design', 'Option', 'Garment bust (cm)', 'Garment waist (cm)', 'Shoulder width (cm)',
         'Sleeve length (cm)', 'Skirt length (cm)', 'US price (USD)'],
        [opt['url'] for design in waists['designs'] for opt in design['options']], org))
    md.extend(set_md)
    md.extend(range_md)
    sizes,extended_html,extended_md=extended.render(root,url,DATE)
    md.extend(extended_md)
    blouses,blouse_html,blouse_md=blouse_examples(root,url,review)
    md.extend(blouse_md)
    md.extend(['## How we checked','',*[''+p+'\n' for p in METHOD],f'[Original 4XL guide]({guide}) · [Download CSV]({url+csvfile})',''])
    text='\n'.join(md)
    page=Template((root/'dresses.html').read_text()).substitute(
        base=url,title=TITLE,logo=org['logo'],date=DATE,summary=SUMMARY,lead=LEAD,example=EXAMPLE,help=HELP,csvfile=csvfile,
        niuniu=NIUNIU,fit_link=FIT_LINK,size_change=SIZE_CHANGE,price_check=PRICE_CHECK,
        sleeves=sleeve_html,fit_js=sha256((folder/'filter.js').read_bytes()).hexdigest()[:12],
        fit_css=sha256((folder/'dresses.css').read_bytes()).hexdigest()[:12],
        schema=json.dumps(graph,ensure_ascii=False,indent=2),plot=''.join(plot),storeguide=guide,rows='\n'.join(rendered),
        brands=''.join(f'<option>{b}</option>' for b in NOTES),count='23 designs · 27 options',notes=''.join(notes),
        method=''.join(f'<p>{p}</p>' for p in METHOD),blouses=blouse_html,extended=extended_html,ranges=range_html,
        waists=waist_html,blouse_sets=set_html,pair_js=versions[0],pair_css=versions[1])
    (folder/'index.html').write_text(page)
    (folder/'index.md').write_text(text)
    return dict(url=url,checked=DATE,csv=url+csvfile,market='US',currency='USD',size='4XL',designs=23,
                options=27,scope=METHOD[0],measurement=METHOD[1],pricing=METHOD[2],blouse_sets=sets,sleeve_guide=sleeve_data,bust_122=waists,
                unresolved_charts=uncertain,
                separate_body_chart=dict(brand='Strawberry Witch',design='Midsummer Star',size='4XL',bust_cm=[110,115],
                                         waist_cm=[90,95],measurement_basis='recommended body range',links=fit_links)),blouses,sizes,ranges,text
