"""Publish one set of garment measurements to the comparison, CSV and text guide."""
from html import escape as esc
from hashlib import sha256
from string import Template
import csv
import json

DATE = '2026-12-29'
FIELDS = ('chest', 'waist', 'shoulder', 'sleeve', 'length', 'front', 'back')
NAMES = ('Chest', 'Waist', 'Shoulders', 'Sleeve', 'Length', 'Front length', 'Back length')
TITLE = 'Ouji shirt and jacket size comparison'
SUMMARY = ('Compare 49 Ouji shirt options with 56 jackets, coats and vests at LolitaFetch. '
           'Check chest, shoulder and waist measurements in centimetres or inches.')
LEAD = ('A matching shoulder width can hide a smaller chest. In M, the Princess Chronicles Yan Ye shirt and the Immortal Thorn Lost Alice coat '
        'both measure 38 cm across the shoulders. The coat measures 90 cm around the chest, 4 cm less than the shirt.')
GUIDE = 'https://lolitafetch.com/blogs/lolita-fashion-styles/'
SOURCES = {'How to measure a jacket': GUIDE+'ouji-coord-jacket-fit',
           'Seven Immortal Thorn styles in M': GUIDE+'immortal-thorn-ouji-vest-tailcoat-size-guide',
           'Princess Chronicles vest lengths': GUIDE+'princess-chronicles-ouji-vest-size-guide',
           'Shirt measurements by brand': 'https://lolitafetch.com/pages/ouji-shirt-measurements'}
EXAMPLES = [
    ('What changes in the next coat size?', '46761387720865', '46884964335777',
     'The black Lost Alice coat in L measures 94 cm at the chest, the same as the black Yan Ye shirt in M. The coat is 1 cm wider across the shoulders. Check a coat you can button over a similar shirt before choosing.'),
    ('What if I buy both pieces from one label?', '48475395850401', '48475396047009',
     'Princess Chronicles lists the Cang Zhu shirt and jacket in M with 38 cm shoulders. The shirt measures 100 cm at the chest and the jacket measures 96 cm. The jacket in L reaches 100 cm.'),
    ('Can a wider vest be narrower at the waist?', '46761077964961', '46885024989345',
     'Yes. The white Dawn of Arrival shirt in M has a 90 cm chest and 75 cm waist. The white Snow Shadow vest in M measures 92 cm and 72 cm. That adds 2 cm at the chest but takes away 3 cm at the waist.')]
METHOD = ('These are finished garment measurements from the product charts, checked on 29 December 2026 UTC. '
          'Each link opens a specific option. Colours and cuts are counted separately. Stock can change. '
          'A dash means the chart gives no comparable number. Princess Chronicles allows 2–4 cm for manual measurement variation.')
FIT = ('Button a jacket you can wear over a similar shirt. Lay it flat and double the width just below the armholes for the chest circumference. '
       'Measure the waist the same way. Measure shoulder seam to shoulder seam once. Try reaching forward with the jacket fastened. '
       'Armhole shape, lining and full sleeves can change how the layers feel.')
DIFF = ('Subtract the shirt figure from the outer layer figure. A negative result means the outer garment measures less at that point. '
        'The difference between two charts cannot tell you how much room you will have to move. '
        'Lengths may start at different points, so compare them separately. For inches, divide centimetres by 2.54 before rounding each result to one decimal place.')

def render(root, out, site, org, logo):
    folder = out / 'ouji' / 'layers'
    url = site + 'ouji/layers/'
    rows = json.loads((root / f'layers-{DATE}.json').read_text())
    by_id = {r['id']: r for r in rows}
    assert len(by_id)==len(rows)==105
    assert [sum(r['kind']==k for r in rows) for k in ('shirt','jacket','coat','vest')]==[49,8,16,32]
    for r in rows:
        assert r['url'].startswith('https://lolitafetch.com/products/') and r['url'].endswith('?variant='+r['id'])
        assert set(r['cm'])<=set(FIELDS) and r['cm']['chest']>0 and all(x>0 for x in r['cm'].values())
        assert r['role']==('shirt' if r['kind']=='shirt' else 'outer')
    filename = f'ouji-layers-{DATE}.csv'
    facts = dict(url=url, title=TITLE, observed=DATE, market='US', source=SOURCES, description=SUMMARY, lead=LEAD,
                 method=METHOD, guidance=FIT, differences=DIFF, csv=url+filename, options=rows)
    with (folder/filename).open('w', newline='', encoding='utf-8-sig') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['checked_utc','brand','style','piece','selected_option','chart_size',*[k+'_cm' for k in FIELDS],'url'])
        for r in rows:
            writer.writerow([DATE,r['brand'],r['design'],r['kind'],r['option'],r['size'],*[r['cm'].get(k,'') for k in FIELDS],r['url']])
    def link(r):
        return f"{r['design']} {r['kind']} · {r['size']}"
    md=[f'# [{TITLE}]({url})',SUMMARY,LEAD,FIT,DIFF,METHOD,f'[Download all 105 chart rows]({url+filename})']
    examples=[]
    for heading,a,b,note in EXAMPLES:
        u,v=by_id[a],by_id[b]
        tag=f'#pair-{a}-{b}-cm'
        examples.append(f'<article><h3>{esc(heading)}</h3><p>{esc(note)}</p>'
                        f'<a class="ref preset" hidden href="{tag}">Compare this pair ↑</a></article>')
        md.extend(['## '+heading,note,f'[{link(u)}]({u["url"]}) · [{link(v)}]({v["url"]}) · [Compare]({url+tag})'])
    groups={}
    for r in rows:
        groups.setdefault((r['role'], r['brand'], r['design'], r['kind']), []).append(r)
    catalog=[]
    last_role='shirt'
    for (role,brand,style,kind), group in sorted(groups.items(),key=lambda x:(x[0][0]!='shirt',*x[0][1:])):
        if role!=last_role:
            catalog.append('<h3>Jackets, coats and vests</h3>')
            last_role=role
        label=f'{style} · {kind}'
        cards=[]
        lines=['### '+brand+' · '+label,'','| Product option | Chart size | Measurements (cm) |','| --- | --- | --- |']
        for r in group:
            cm=r['cm']
            vals=[f'{name} {cm[field]}' for name,field in zip(NAMES,FIELDS) if field in cm]
            option=r['option']
            lines.append(f'| [{option}]({r["url"]}) | {r["size"]} | {" · ".join(vals)} |')
            metrics=''.join(f'<span data-field="{k}" data-cm="{cm[k]}">{name} {cm[k]}</span>'
                            for name,k in zip(NAMES,FIELDS) if k in cm)
            cards.append(f'<li data-key="{r["id"]}" data-size="{esc(r["size"])}"><a class="ref" href="{esc(r["url"])}">{esc(option)}</a>'
                         f'<span class="row-size">Chart {esc(r["size"])}</span><div>{metrics}</div></li>')
        catalog.append(f'<details data-role="{role}" data-brand="{esc(brand)}" data-label="{esc(label)}" data-kind="{kind}">'
                       f'<summary>{esc(label)} <span>{esc(brand)}</span></summary><ul>{"".join(cards)}</ul></details>')
        md.append('\n'.join(lines))
    md.append('## Measuring guides\n\n'+'\n'.join(f'- [{name}]({u})' for name,u in SOURCES.items()))
    md='\n\n'.join(md)+'\n'
    (folder/'index.md').write_text(md)
    schema={'@context':'https://schema.org','@graph':[org,
             {'@type':'WebPage','@id':url,'url':url,'name':TITLE,'description':SUMMARY,'inLanguage':'en',
              'publisher':{'@id':org['@id']},'mainEntity':{'@id':url+'#measurements'},'citation':list(SOURCES.values())},
             {'@type':'Dataset','@id':url+'#measurements','name':'Ouji garment measurements for layering shirts with jackets, coats and vests',
              'url':url+'#measurements','description':SUMMARY+' '+METHOD,'creator':{'@id':org['@id']},
              'temporalCoverage':DATE,'variableMeasured':list(NAMES),
              'isBasedOn':list(dict.fromkeys(r['url'].split('?')[0] for r in rows)),
              'distribution':{'@type':'DataDownload','encodingFormat':'text/csv','contentUrl':url+filename}}]}
    version=sha256((folder/'layers.js').read_bytes()+(folder/'layers.css').read_bytes()).hexdigest()[:12]
    html=Template((root/'layers.html').read_text()).substitute(
        title=TITLE,description=esc(SUMMARY),lead=esc(LEAD),base=url,logo=esc(logo),version=version,
        schema=json.dumps(schema,ensure_ascii=False).replace('<','\\u003c'),examples=''.join(examples),catalog=''.join(catalog),
        fit=esc(FIT),method=esc(METHOD),diff=esc(DIFF),csv=filename,
        sources=''.join(f'<a class="ref" href="{u}">{esc(name)} ↗</a>'for name,u in SOURCES.items()))
    (folder/'index.html').write_text(html)
    return facts,md
