"""Dated, flat garment-width comparisons. The selector and charts share a single data source."""
from collections import defaultdict
import csv, json, re
from decimal import Decimal, ROUND_HALF_UP
from hashlib import sha256
from html import escape as esc
from string import Template
from urllib.parse import urlsplit

DATE='2027-01-01'
PAIRS_CHECKED='2027-01-02'
CHART='https://lolitafetch.com/pages/ouji-shirt-l-to-xl'
STEP_INTRO=('Moving from L to men’s XL adds 4 cm across the shoulders of Red and Black 4.0. '
            'The chest stays at 96 cm. On Shadow Story, the chest increases from 99 to 116 cm. '
            'That is 8.5 cm more across the front when laid flat.')
STEP_SCOPE=('We checked the same shirt option in both sizes for 36 pairs across 27 listings on 2 January 2027 (UTC). '
            '“XL (Men)” in a chart appears as XL in the store. Changes use the original centimetres before rounding.')
TITLE='Ouji shirt finder by shoulder and flat chest width'
DESCRIPTION='Compare Ouji shirts in cm or inches using a shirt you own. Check shoulder width, flat chest, sleeve and waist, then open the exact option at LolitaFetch.'
INTRO=('At LolitaFetch, a shirt measuring 48 cm across the shoulders and 60 cm under the arms matches two charts. '
       'Look for Dream Void Mirror in men’s XL or the Scarlet Night red top in 4XL.')
HOW=('Button a shirt you like and lay it flat. Measure straight across the back from one shoulder seam to the other. '
     'Then measure across the front just below the armholes. Enter that width once. We divide the chart’s full chest circumference by two.')
LIMITS=('We checked 254 shirt and blouse options across 41 LolitaFetch listings on 1 January 2027 (UTC). '
        'Each row groups options with the same listing, chart size and measurements. Measurements come from the garment charts. '
        'We did not measure samples. Check the cut, measurement allowance and current availability on the product page.')
NOTES=('The waist column gives the full garment circumference. A dash means the chart leaves a measurement out. '
       'A minimum waist excludes shirts with no waist measurement. '
       '“Men” follows the garment chart, even when the selector shows only XL or 2XL. '
       '“Independent Designer” is a store label. We could not identify a more specific name for Scarlet Night.')
PAIRS=[
    ('narrow','Which short sleeves measure 22 cm?',
     'In M, The Dawn of Arrival and Voyager’s Daily both have 38 cm shoulders and 22 cm sleeves. '
     'The Dawn of Arrival measures 45 cm across the chest when flat. Voyager’s Daily gives you 3 cm more, or 6 cm more around.',
     ['46761077964961','48597104328865']),
    ('sleeves','How much can the sleeve length change?',
     'Fairy Tale Book and Scarlet Oath in M both measure 38 cm across the shoulders and 47 cm under the arms. '
     'The sleeves measure 65 cm and 80 cm respectively. Both charts list a 22 cm cuff.',
     ['48527240724641','48528033022113']),
    ('waists','Which white blouse leaves more room at the waist?',
     'Immortal Thorn lists 39 cm shoulders, a 96 cm chest and 66 cm sleeves for both. '
     'Retro Ouji L has an 82 cm waist. Immortal Paperless Promise M has a 72 cm waist and a long back tail. '
     'The charts list lengths of 62 cm and 118 cm respectively.',
     ['46885019189409','46885025808545']),
    ('wide','Can an XL and a 4XL have the same widths?',
     'Both shirts have a 120 cm chest and 48 cm shoulders. Dream Void Mirror has a 26 cm sleeve. '
     'Scarlet Night gives no sleeve length. Choose Red Top for the blouse alone. The 97 cm waist in the 4XL row belongs to the trousers.',
     ['48475396931745','47949541965985'])]
def inch(cm):
    return str((Decimal(str(cm))/Decimal('2.54')).quantize(Decimal('0.01'),rounding=ROUND_HALF_UP))
def size_steps(items):
    matches=defaultdict(dict)
    for x in items:
        if x['size'] not in ('L','XL','XL (Men)'):continue
        option=tuple(v for v in x['option'].split(' / ') if v not in ('L','XL'))
        entry=matches[x['product'],option]
        size=x['size'].split()[0]
        assert size not in entry
        entry[size]=x
    options=[]
    pairs=[]
    for entry in matches.values():
        if set(entry)!={'L','XL'}:continue
        a,b=entry['L'],entry['XL']
        assert a['product']==b['product'] and a['name']==b['name'] and label(a)==label(b)
        title=esc(a['name']+' · '+label(a))
        start=' selected' if a['name']=='Red and Black 4.0' else ''
        options.append(f'<option value="{a["variant"]}" data-xl="{b["variant"]}"{start}>{title}</option>')
        pairs.append([a['variant'],b['variant']])
    assert len(pairs)==36 and sum(' selected>'in opt for opt in options)==1
    return dict(url=CHART,checked_utc=PAIRS_CHECKED,pairs=pairs),''.join(options)

def measures(x):
    c=x['cm']
    return [c['shoulder'],c['chest']/2,c['chest'],c['sleeve'],c['waist']]
def label(x):
    piece,=[s for s in x['option'].split(' / ') if not re.fullmatch('XS|S|M|L|[234]?XL',s)]
    piece=re.sub('(?: -)? Ready Stock$','',piece)
    piece=piece.replace('Red (please refer to the actual item for color accuracy)','Red')
    return piece
def render(root, out, site, org, logo):
    target=out/'ouji/shirt-widths'
    target.mkdir(exist_ok=True,parents=True)
    url=site+'ouji/shirt-widths/'
    data=json.loads((root/f'widths-{DATE}.json').read_text())
    extra=json.loads((root/f'widths-immortal-{DATE}.json').read_text())
    assert extra['checked_utc']==DATE and extra['market']==data['market'] and len(extra['items'])==8
    data['items'].extend(extra['items'])
    order=['XS','S','M','L','XL','2XL','3XL','4XL','M (Men)','L (Men)','XL (Men)','2XL (Men)']
    items=sorted(data['items'],key=lambda x:(x['name'].lower(),x['product'],order.index(x['size']),x['option']))
    lookup={r['variant']:r for r in items}
    assert len(lookup)==len(items)==254 and data['checked_utc']==DATE and data['market']=='US'
    links={r['url']for r in items}
    assert len(links)==254 and len({u.split('?')[0]for u in links})==len({r['product']for r in items})==41
    groups=defaultdict(list)
    rows=[]
    csvfile=f'shirt-widths-{DATE}-v2.csv'
    with (target/csvfile).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['date_utc','listing_label','design','chart_size','option',*[k+'_'+u for k in ('shoulder','flat_chest','full_chest','sleeve','full_waist')for u in ('cm','in')],'option_url'])
        for x in items:
            p=urlsplit(x['url'])
            assert p.scheme=='https' and p.netloc=='lolitafetch.com' and re.fullmatch('/products/[a-z0-9-]+',p.path)
            assert x['variant'].isdigit() and p.query=='variant='+x['variant'] and not p.fragment
            fields=[x[k]for k in ('brand','name','size','option')]
            assert all(t.strip()and t.strip()[0]not in '=+-@' for t in fields)
            values=measures(x)
            assert all(type(v)in(int,float) and 0<v<200 for v in values[:3])
            cols=[s for v in values for s in (('','') if v is None else (f'{v:g}',inch(v)))]
            w.writerow([DATE,*fields,*cols,x['url']])
            groups[x['product'],x['size']].append(x)
    assert len(groups)==175
    paired=[]
    example_md=[]
    for anchor,question,answer,keys in PAIRS:
        options=[lookup[k]for k in keys]
        names=[o['name']+' · '+o['size']for o in options]
        references=dict(zip(names,[o['url']for o in options]))
        paired.append(f'<article id="{anchor}"><h3>{question}</h3><p>{answer}</p>'+''.join(
            f'<a class="ref" href="{dest}">{esc(name)} ↗</a>'for name,dest in references.items())+'</article>')
        example_md.extend([f'### {question}',answer,' · '.join(f'[{name}]({dest})'for name,dest in references.items())])
    assert [measures(lookup[k])[:4]for _,_,_,keys in PAIRS for k in keys]==[[38,45,90,22],[38,48,96,22],[38,47,94,65],[38,47,94,80],[39,48,96,66],[39,48,96,66],[48,60,120,26],[48,60,120,None]]
    assert [lookup[k]['cm']['waist'] for k in PAIRS[2][3]]==[82,72]
    steps,options=size_steps(items)
    md=[f'# [{TITLE}]({url})',INTRO,HOW,LIMITS,NOTES,
        f'## [What changes from L to XL?]({url}#l-to-xl)',STEP_INTRO,STEP_SCOPE,
        f'[See 16 Princess Chronicles shirt charts]({CHART})',*example_md,
        f'[Download all {len(items)} options in cm and inches]({url+csvfile})','## Garment charts in centimetres',
        '| Label and design | Size | Shoulder | Flat chest | Full chest | Sleeve | Full waist | Buy separately |\n|---|---|---:|---:|---:|---:|---:|---|']
    table=[]
    labels=['Shoulder','Flat chest','Full chest','Sleeve','Full waist']
    for (_,size),group in groups.items():
        x=group[0]
        assert all(v['cm']==x['cm']and v['name']==x['name'] and v['brand']==x['brand'] for v in group)
        assert len({label(v) for v in group})==len(group)
        values=measures(x)
        tag=x['brand']+' · '+x['name']
        opts=' · '.join(f'[{label(v)}]({v["url"]})' for v in group)
        nums=['—'if v is None else f'{v:g}'for v in values]
        md.append('| '+' | '.join([tag,size,*nums,opts])+' |')
        links=''.join(f'<a class="ref" href="{v["url"]}" aria-label="{esc(x["name"]+", "+size+", "+label(v))}">{esc(label(v))} ↗</a>' for v in group)
        cells=''.join(f'<td data-cm="{num if val is not None else ""}"><span aria-hidden="true">{heading}</span><b>{num}</b><small></small></td>'
                      for val,num,heading in zip(values,nums,labels))
        rows.append(f'<tr><th scope="row"><small>{esc(x["brand"])}</small>{esc(x["name"])} <strong>{size}</strong></th>{cells}<td class="shop">{links}</td></tr>')
    txt='\n\n'.join(md[:-len(rows)])+'\n'+'\n'.join(md[-len(rows):])+'\n'
    (target/'index.md').write_text(txt)
    data.update(url=url,csv=url+csvfile,title=TITLE,method=HOW,scope=LIMITS,notes=NOTES,rows=len(groups),intro=INTRO,size_steps=steps,
                examples=[dict(id=k,title=t,answer=a,variants=keys)for k,t,a,keys in PAIRS])
    schema={'@context':'https://schema.org','@type':'Dataset','@id':url+'#data','url':url,
            'name':TITLE,'description':HOW+' '+LIMITS,'inLanguage':'en','creator':org,
            'dateModified':PAIRS_CHECKED,'temporalCoverage':DATE,'isPartOf':{'@id':site+'ouji/#guide'},
            'variableMeasured':['Garment shoulder width','Half chest circumference','Chest circumference','Sleeve length','Waist circumference'],
            'distribution':{'@type':'DataDownload','contentUrl':url+csvfile,'encodingFormat':'text/csv'}}
    version=sha256((target/'widths.js').read_bytes()+(target/'widths.css').read_bytes()).hexdigest()[:12]
    html=Template((root/'widths.html').read_text()).substitute(base=url,title=TITLE,description=DESCRIPTION,
        intro=INTRO,logo=esc(logo),how=HOW,notes=NOTES,limits=LIMITS,examples=''.join(paired),rows='\n'.join(rows),
        file=csvfile,version=version,schema=json.dumps(schema,ensure_ascii=False),options=len(items),count=len(groups),
        step_intro=STEP_INTRO,step_scope=STEP_SCOPE,step_options=options,step_url=CHART)
    (target/'index.html').write_text(html)
    return data,txt
