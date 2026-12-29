"""Build an accessible, static shirt table. Keep filter values in centimetres."""
import csv
import json
from html import escape
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import urlsplit
from string import Template

DATE = '2026-12-29'
TITLE = 'Which Ouji shirts have the shoulders and chest I need?'
INTRO = ('Six Ouji shirts at LolitaFetch measure 38 cm (15.0 in) across the shoulders. '
         'The M Dawn of Arrival has a 90 cm chest and 22 cm sleeves. '
         'The L Eternal Treasure Voyage has a 114 cm chest and 67 cm sleeves. '
         'The chest measurements differ by 24 cm at the same shoulder width.')
HOW = ('Button a shirt that fits you and lay it flat. Measure across the back between the shoulder seams. '
       'Double the width under the arms for the chest and at the narrowest point for the waist. '
       'Measure one sleeve from the shoulder seam to the cuff. Compare garment measurements here.')
LIMITS = ('The 30 options cover seven designs from four brands. “Men” identifies a separate cut in the supplier chart. '
          'Princess Chronicles allows 2–4 cm of variation on these shirts. '
          'Night & Day Sonata lists only S and L for the shirt and gives no shirt waist. '
          'Its two rows drop out if you choose a minimum waist.')
NECK = ('The Dawn of Arrival includes a detachable jabot. The white Night & Day Sonata shirt is sold separately from its jabot. '
        'Moonnight Return leaves the bow tie out. Confirm the piece and size again if you switch languages or change an option.')
FIELDS = ('shoulder','bust','waist','sleeve','length')
NAMES = ('Shoulder','Chest','Waist','Sleeve','Length')

def inches(cm):
    return str((Decimal(str(cm)) / Decimal('2.54')).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))

def render(root, folder, base, guide):
    rows = json.loads((root / f'shirts-{DATE}.json').read_text())
    assert len({r['url'] for r in rows}) == len(rows) == 30
    assert len({r['style'] for r in rows}) == 7 and len({r['brand'] for r in rows}) == 4
    assert [r['cm']['bust'] for r in rows if r['cm']['shoulder']==38]==[90,92,94,94,110,114]
    assert [r['style'] for r in rows if r['cm']['waist'] is None]==['Night & Day Sonata']*2
    file = f'shirts-{DATE}.csv'
    data = dict(url=base+'#shirts',observed=DATE,source=guide,csv=base+file,title=TITLE,
                introduction=INTRO,choosing=HOW,notes=LIMITS,neckwear=NECK,options=rows)
    body = []
    md = [f'## [{TITLE}]({data["url"]})', '', INTRO, '', HOW, '', LIMITS, '', NECK, '',
          f'Checked {DATE}. [Download both units]({base+file}) · [Store guide and accessories]({guide})', '',
          'Garment measurements in cm / inches. An em dash means the chart gives no value.', '',
          '| Shirt, colour and cut | Shoulder | Chest | Waist | Sleeve | Length |',
          '| --- | ---: | ---: | ---: | ---: | ---: |']
    with (folder/file).open('w',encoding='utf-8',newline='') as f:
        out = csv.writer(f, lineterminator='\n')
        out.writerow(['checked','brand','shirt','colour','size_cut',
                      *[label.lower()+'_'+unit for label in NAMES for unit in ('cm','in')],'option_url'])
        for r in rows:
            url = r['url']
            parsed = urlsplit(url)
            assert parsed.netloc=='lolitafetch.com' and parsed.path.startswith('/products/') and parsed.scheme=='https'
            assert parsed.query.startswith('variant=') and parsed.query[8:].isdigit()
            cm = r['cm']
            assert set(cm)==set(FIELDS)
            brand,style,colour,size = [r[k] for k in ('brand','style','colour','size')]
            label = f'{style} · {colour} · {size}'
            cells, md_cells, numbers = [], [], []
            for key,name in zip(FIELDS,NAMES):
                val = cm[key]
                assert (val is None and key=='waist') or (type(val) in (int,float) and 0<val<200)
                metric, imperial = ('','') if val is None else (str(val), inches(val))
                numbers.extend([metric, imperial])
                md_cells.append(metric+' / '+imperial if metric else '—')
                cells.append(f'<td data-cm="{metric}" data-in="{imperial}"><span aria-hidden="true">{name}</span>'
                             f'<b>{metric or "—"}</b></td>')
            out.writerow([DATE,brand,style,colour,size,*numbers,url])
            md.append('| ['+brand+' · '+label+']('+url+') | '+' | '.join(md_cells)+' |')
            body.append(f'<tr data-label="{escape(brand)}"><th scope="row"><a href="{url}">'
                        f'<small>{escape(brand)}</small><span>{escape(label)} ↗</span></a></th>'+''.join(cells)+'</tr>')
    view = Template((root/'shirts.html').read_text()).substitute(
        title=TITLE, intro=INTRO, how=HOW, notes=escape(LIMITS), neck=escape(NECK), file=file, guide=guide,
        headings=''.join(f'<th scope="col">{name}</th>' for name in NAMES), body='\n'.join(body))
    return data, view, '\n'.join(md)
