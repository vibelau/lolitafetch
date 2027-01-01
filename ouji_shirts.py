"""Build an accessible, static shirt table. Keep filter values in centimetres."""
import csv
import json
from html import escape
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urlsplit
from string import Template

DATE = '2026-12-30'
WIDE_SOURCE = 'https://lolitafetch.com/pages/ouji-shirts-120-cm-chest'
SLEEVE_SOURCE = 'https://lolitafetch.com/pages/ouji-shirt-sleeve-length'
SLEEVE_NOTE = ('Fairy Tale Book and Scarlet Oath in M both measure 38 cm across the shoulders and 94 cm around the chest. '
               'The sleeves measure 65 cm on Fairy Tale Book and 80 cm on Scarlet Oath.')
WIDE_TITLE = 'Which XL shirts measure 120 cm around the chest?'
WIDE_NOTE = ('A shirt that measures 60 cm across under the arms has a 120 cm (47.2 in) chest. '
             'Dream Void Mirror XL has 48 cm (18.9 in) shoulders and comes with a bow tie. '
             'The Crimson contrast shirt and both greens of Limited Flowering Time have 46 cm (18.1 in) shoulders. '
             'For a shorter shirt, both greens measure 68 cm in length, 3 cm less than the other two designs.')
TITLE = 'Which Ouji shirts have the shoulders and chest I need?'
INTRO = ('Eight Ouji shirt options at LolitaFetch measure 38 cm (15.0 in) across the shoulders. '
         'The M Dawn of Arrival has a 90 cm chest and 22 cm sleeves. '
         'The L Eternal Treasure Voyage has a 114 cm chest and 67 cm sleeves. '
         'The chest measurements differ by 24 cm at the same shoulder width.')
HOW = ('Button a shirt that fits you and lay it flat. Measure across the back between the shoulder seams. '
       'Double the width under the arms for the chest and at the narrowest point for the waist. '
       'Measure one sleeve from the shoulder seam to the cuff. Compare garment measurements here.')
LIMITS = ('These 62 options cover 13 designs from four brands. “Men” identifies a separate cut in the supplier chart. '
          'On Dream Void Mirror and Crimson, choose XL for the XL (Men) chart row. '
          'Some Princess Chronicles charts allow 2–4 cm of variation. '
          'Setting a minimum waist excludes the 26 options with no waist measurement, including all four with a 120 cm chest.')
PRICES = ('US item prices on 30 December 2026, before shipping and discounts. The chart and calculator use the earlier prices. '
          'The white Night & Day Sonata shirt in S and L on the accessories listing was $64 at 10:17 UTC and $65 at 11:47 UTC. '
          'Check your chosen size for the latest price.')
THORN_FILTER = 'https://lolitafetch.com/collections/ouji-shirts-blouses?filter.p.vendor=Immortal+Thorn'
SHOULDERS = 'Which white Immortal Thorn shirts have 38 cm shoulders?'
SHOULDER_NOTE = ('Retro Ouji in M and Eternal Treasure Voyage in L both measure 38 cm across the shoulders. '
                 'Voyage has a 114 cm chest and a 108 cm waist. Retro Ouji measures 92 cm and 78 cm respectively. '
                 'Voyage gives you 22 cm more at the chest and 30 cm more at the waist. '
                 'If you see only white S and L for Voyage, open the charted listing below. Check Size and fit on the page you order from.')
PAIR_SOURCE = 'https://lolitafetch.com/blogs/lolita-fashion-styles/ouji-shirt-size-guide'
XL_PROFILE = 'https://lolitafetch.com/pages/chinese-lolita-brands/immortal-thorn'
XL_TITLE = 'Which Immortal Thorn XL shirt gives me more room?'
XL_NOTE = ('For more room at the chest, choose the white Eternal Treasure Voyage chiffon blouse. '
           'Its chart lists a 118 cm chest and 112 cm waist, compared with 100 cm and 86 cm for the white Retro Ouji blouse. '
           'For more room across the shoulders, Retro Ouji measures 40 cm, one centimetre wider. '
           'The example at the top of each listing shows XS or S. Open Size and fit and check the XL row.')
PAIR_NOTE = ('Across four Princess Chronicles shirts in size L, the men’s cut measures 3.5–6 cm wider at the shoulders '
             'and 2–6 cm more around the chest. On the red Black Dragon shirt, both L cuts cost $25 at our check. '
             'The men’s L adds 10 cm at the waist and 6 cm in length, but only 2 cm at the chest.')
NECK = ('The Dawn of Arrival includes a detachable jabot. The white Night & Day Sonata shirt is sold separately from its jabot. '
        'Moonnight Return leaves the bow tie out. Confirm the piece and size again if you switch languages or change an option.')
FIELDS = ('shoulder','bust','waist','sleeve','length')
NAMES = ('Shoulder','Chest','Waist','Sleeve','Length')

def inches(cm):
    return str((Decimal(str(cm)) / Decimal('2.54')).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))

def render(root, folder, base, guide):
    rows = json.loads((root / 'shirts-2026-12-29.json').read_text())
    assert len({r['url'] for r in rows}) == len(rows) == 30
    assert len({r['style'] for r in rows}) == 7 and len({r['brand'] for r in rows}) == 4
    rows.extend(json.loads((root / 'shirt-cuts-2026-12-29.json').read_text())['extra'])
    update=json.loads((root / f'shirt-cuts-{DATE}.json').read_text())
    assert update['checked']==DATE and update['market']=='US'
    assert {r['url'].split('variant=')[1] for r in rows} == set(update['existing_usd'])
    for r in rows:
        r['usd']=update['existing_usd'][r['url'].split('variant=')[1]]
    rows.extend(update['extra'])
    rows.sort(key=lambda r:(r['cm']['shoulder'],r['cm']['bust']))
    assert len({r['url'] for r in rows})==len(rows)==62 and len({r['style']for r in rows})==13
    assert [r['cm']['bust'] for r in rows if r['cm']['shoulder']==38]==[90,92,94,94,96,100,110,114]
    assert sum(r['cm']['waist'] is None for r in rows)==26
    assert all(type(r['usd']) is int and r['usd']>0 for r in rows)
    file = f'shirt-cuts-{DATE}.csv'
    pairs=[]
    by_cut={(r['style'],r['colour'],r['size']):r for r in rows}
    for (style,colour,size),r in by_cut.items():
        other=by_cut.get((style,colour,size+' (Men)'))
        if other:
            pairs.append(dict(style=style,colour=colour,size=size,a=r['url'],b=other['url']))
    assert len(pairs)==10 and len(by_cut)==len(rows)
    wide = [by_cut['Dream Void Mirror','With bow tie','XL (Men)'],
            by_cut['Floral Intoxication','Crimson contrast','XL (Men)'],
            by_cut['Limited Flowering Time','Green','XL'],
            by_cut['Limited Flowering Time','Light green','XL']]
    assert len([r for r in rows if r['cm']['bust'] >= 120]) == len(wide)
    assert [[r['cm'][k] for k in FIELDS] for r in wide] == [
        [48,120,None,26,71],[46,120,None,27,71],[46,120,None,26,68],[46,120,None,26,68]]
    group = dict(url=base+'#shirt-120',source=WIDE_SOURCE,title=WIDE_TITLE,answer=WIDE_NOTE,
                 options=[r['url'] for r in wide])
    pairs.sort(key=lambda p:(p['style'],p['colour'],p['size']=='L'))
    pair_data=dict(url=base+'#shirt-cuts',source=PAIR_SOURCE,example=PAIR_NOTE,pairs=pairs)
    retro=by_cut['Retro Ouji','White','XL']
    voyage=by_cut['Eternal Treasure Voyage','White','XL']
    assert [r['brand'] for r in (retro,voyage)]==['Immortal Thorn']*2
    assert [[r['cm'][x] for x in FIELDS[:3]] for r in (retro,voyage)]==[[40,100,86],[39,118,112]]
    xl=dict(url=base+'#immortal-xl',title=XL_TITLE,answer=XL_NOTE,profile=XL_PROFILE,
            a=retro['url'],b=voyage['url'])
    pair_data['immortal_xl']=xl
    a, b = by_cut['Retro Ouji','White','M'], by_cut['Eternal Treasure Voyage','White','L']
    assert [[r['cm'][k] for k in FIELDS] for r in (a,b)] == [[38,92,78,65,61],[38,114,108,67,59]]
    shoulder = dict(url=base+'#immortal-38',title=SHOULDERS,answer=SHOULDER_NOTE,
                    collection=THORN_FILTER,a=a['url'],b=b['url'])
    pair_data['immortal_38']=shoulder
    data = dict(url=base+'#shirts',observed=DATE,source=guide,csv=base+file,title=TITLE,
                introduction=INTRO,choosing=HOW,notes=LIMITS,pricing=PRICES,comparison=pair_data,
                chest_120=group,sleeve_guide=dict(source=SLEEVE_SOURCE,answer=SLEEVE_NOTE),neckwear=NECK,options=rows)
    body = []
    md = [f'## [{TITLE}]({data["url"]})', '', INTRO, '', HOW, '', LIMITS, '', NECK, '',
          f'[Compare your own shirt with 254 options by shoulder, flat chest and waist]({base}shirt-widths/)', '',
          SLEEVE_NOTE+' '+f'[Compare eight size M shirts by sleeve length]({SLEEVE_SOURCE})', '',
          f'### [{WIDE_TITLE}]({group["url"]})','',WIDE_NOTE,'',
          f'[Compare the XL and L sizes]({WIDE_SOURCE})','',
          f"### All {len(rows)} shirt options",'',
          f'Checked {DATE}. [Download both units]({base+file}) · [Store guide and accessories]({guide})', '',
          'Garment measurements in cm / inches. An em dash means the chart gives no value. '+PRICES, '',
          '| Shirt and cut | Shoulder | Chest | Waist | Sleeve | Length | USD |',
          '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    with (folder/file).open('w',encoding='utf-8',newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['checked','brand','shirt','colour','size_cut',
                      *[label.lower()+'_'+unit for label in NAMES for unit in ('cm','in')],'usd','option_url'])
        for r in rows:
            url = r['url']
            parsed = urlsplit(url)
            assert parsed.netloc=='lolitafetch.com' and parsed.path.startswith('/products/') and parsed.scheme=='https'
            assert parsed.query.startswith('variant=') and parsed.query[8:].isdigit()
            cm = r['cm']
            assert set(cm)==set(FIELDS)
            brand,style,colour,size = [r[k] for k in ('brand','style','colour','size')]
            label = ' · '.join(filter(None,[style,colour,size]))
            cells, md_cells, numbers = [], [], []
            for key,name in zip(FIELDS,NAMES):
                val = cm[key]
                assert (val is None and key=='waist') or (type(val) in (int,float) and 0<val<200)
                metric, imperial = ('','') if val is None else (str(val), inches(val))
                numbers.extend([metric, imperial])
                md_cells.append(metric+' / '+imperial if metric else '—')
                cells.append(f'<td data-cm="{metric}" data-in="{imperial}"><span aria-hidden="true">{name}</span>'
                             f'<b>{metric or "—"}</b></td>')
            usd=r['usd']
            out.writerow([DATE,brand,style,colour,size,*numbers,usd,url])
            md.append('| ['+brand+' · '+label+']('+url+') | '+' | '.join(md_cells)+f' | ${usd} |')
            body.append(f'<tr data-label="{escape(brand)}" data-shirt="{escape(label)}" data-usd="{usd}"><th scope="row"><a href="{url}">'
                        f'<small>{escape(brand)} · ${usd}</small><span>{escape(label)}&nbsp;↗</span></a></th>'+''.join(cells)+'</tr>')
    md.extend(['',f"### [How do the two shirt cuts compare?]({pair_data['url']})",'',PAIR_NOTE,'',
               f'[Read the size M guide]({PAIR_SOURCE}). Compare the following pairs in the same size. The second link opens the men’s cut.',''])
    examples=[]
    for p in pairs:
        label=' · '.join(filter(None,[p['style'],p['colour'],p['size']]))
        a,b=p['a'],p['b']
        md.append(f"- {label} · [Women]({a}) · [Men]({b})")
        selected=' selected' if label=='Black Dragon · Red · L' else ''
        examples.append(f'<option value="{a.split("=")[-1]},{b.split("=")[-1]}"{selected}>{escape(label)}</option>')
    md.extend(['',f"### [{XL_TITLE}]({xl['url']})",'',XL_NOTE,'',
               f"[Retro Ouji XL]({xl['a']}) · [Eternal Treasure Voyage XL]({xl['b']}) · [Immortal Thorn size notes]({XL_PROFILE})"])
    md.extend(['',f"### [{SHOULDERS}]({shoulder['url']})",'',SHOULDER_NOTE,'',
               f"[White Retro Ouji M]({shoulder['a']}) · [White Voyage L]({shoulder['b']}) · [All Immortal Thorn shirts]({THORN_FILTER})"])
    main_a=by_cut['Black Dragon','Red','L']
    main_b=by_cut['Black Dragon','Red','L (Men)']
    assert main_a['usd']==main_b['usd']==25
    default_rows=''
    for field,label in zip(FIELDS,NAMES):
        a,b=main_a['cm'][field],main_b['cm'][field]
        default_rows+=f'<tr><th scope="row">{label}</th><td>{a}</td><td>{b}</td><td>{b-a:+g}</td></tr>'
    view = Template((root/'shirts.html').read_text()).substitute(
        sleeve_source=SLEEVE_SOURCE, sleeve_note=escape(SLEEVE_NOTE),
        wide_title=WIDE_TITLE, wide_note=escape(WIDE_NOTE), wide_source=WIDE_SOURCE,
        wide_a=wide[1]['url'], wide_b=wide[0]['url'], count=len(rows),
        title=TITLE, intro=INTRO, how=HOW, notes=escape(LIMITS), neck=escape(NECK), file=file, guide=guide,
        headings=''.join(f'<th scope="col">{name}</th>' for name in NAMES), body='\n'.join(body),
        prices=PRICES, pair_note=PAIR_NOTE, pair_source=PAIR_SOURCE, pair_choices=''.join(examples), comparison=default_rows,
        shoulder_title=SHOULDERS, shoulder_text=SHOULDER_NOTE, shoulder_url=THORN_FILTER,
        shoulder_a=shoulder['a'], shoulder_b=shoulder['b'],
        link_a=main_a['url'],link_b=main_b['url'],xl_title=XL_TITLE,xl_note=escape(XL_NOTE),
        xl_a=xl['a'],xl_b=xl['b'],xl_profile=XL_PROFILE)
    return data, view, '\n'.join(md)
