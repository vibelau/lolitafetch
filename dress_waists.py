"""A dated same-bust comparison, kept separate from the original 23-design filter."""
import csv
import json
from html import escape
from urllib.parse import urlsplit,parse_qs

DATE='2027-01-01'
TITLE='Which 4XL dress with a 122 cm bust has the most room at the waist?'
ANSWER=('Yueele’s Flower and Bird Spring has the largest listed waist at 116 cm. '
        'Sage Lavender measures 112 cm and Strawberry Chantilly measures 102 cm. '
        'That’s a 14 cm difference between the largest and smallest waists, even though all three dresses have a 122 cm bust.')
CHECK=('Navy Rose Winter also has a 122 cm bust. The 102 cm on its chart is the skirt length. '
       'If you need a particular waist size, ask for the finished waist circumference in 4XL before ordering.')
NOTE=('Compare the measurements with a dress you can fasten comfortably. If you’re choosing between Flower and Bird Spring '
      'and Sage Lavender, check the shoulder seams too. Flower and Bird Spring gives you 4 cm more at the waist and 2 cm less across the shoulders.')
SCOPE=('LolitaFetch checked these seven US options on 1 January 2027 UTC. Prices exclude shipping. '
       'The measurements describe the garments. A dash means the chart leaves that measurement out. '
       'This comparison is separate from the 23-design filter.')
HEADS=['Bust','Waist','Shoulder','Sleeve']
def fields(chart):
    return [chart['bust'],chart.get('waist'),chart.get('shoulder',chart.get('shoulder_width')),chart.get('sleeve_length')]

def render(root,folder,url):
    source='bust-122-'+DATE
    entries=json.loads((root/(source+'.json')).read_text())
    assert [r['name'] for r in entries]==['Strawberry Chantilly','Sage Lavender','Flower and Bird Spring','Navy Rose Winter']
    assert [fields(r['chart_cm']) for r in entries]==[['122','102','44–45',None],['122','112','42','61'],
                                                     ['122','116','40','68'],['122',None,'42','55']]
    assert entries[3]['chart_cm']['skirt_length']=='102' and entries[0]['brand'] is None
    assert all(r['brand']=='Yueele' for r in entries[1:])
    csvfile=source+'.csv'
    data=dict(url=url+'#bust-122',question=TITLE,answer=ANSWER,checked=DATE,market='US',currency='USD',
              size='4XL',scope=SCOPE,waist_check=CHECK,shoulder_check=NOTE,csv=url+csvfile,designs=entries)
    md=[f"## [{TITLE}]({data['url']})",'',ANSWER,'',CHECK,'',NOTE,'',SCOPE,'',
        '| 4XL dress and option | Bust (cm) | Waist (cm) | Shoulder (cm) | Sleeve (cm) | USD |',
        '| --- | ---: | ---: | ---: | ---: | ---: |']
    html=[];seen=set()
    with (folder/csvfile).open('w',encoding='utf-8',newline='') as stream:
        out=csv.writer(stream,lineterminator='\n')
        out.writerow(['checked_utc','design','brand','size','option','garment_bust_cm','waist_cm','shoulder_cm',
                      'sleeve_length_cm','skirt_length_cm','us_price_usd','selected_url'])
        for r in entries:
            name=r['name'];brand=r['brand'];chart=r['chart_cm']
            values=fields(chart)
            title=(brand+' · ' if brand else '')+name
            cells=''.join(f'<td data-label="{key}" data-cm="{v or "—"}">{v or "—"}</td>' for key,v in zip(HEADS,values))
            items=[]
            for option in r['options']:
                label=option['option'];dest=option['url'];usd=option['usd']
                base=urlsplit(dest)
                assert base.scheme=='https' and base.netloc=='lolitafetch.com' and base.path.startswith('/products/')
                assert dest.split('?')[0]==r['listing'] and parse_qs(base.query)['variant'][0].isdigit()
                assert dest not in seen and option['checked_utc'][:10]==DATE and usd>0
                seen.add(dest)
                out.writerow([option['checked_utc'],name,brand,'4XL',label,*values,chart.get('skirt_length'),usd,dest])
                vals=' | '.join(v or '—' for v in values)
                md.append(f'| [{title} · {label}]({dest}) | {vals} | ${usd} |')
                items.append(f'<a class="ref" href="{escape(dest)}" aria-label="{escape(title)}, 4XL, {escape(label)}, ${usd}">{escape(label)} · ${usd} ↗</a>')
            html.append(f'<tr><th scope="row">{escape(name)}<small>{escape(brand or "Brand unspecified")}</small></th>{cells}<td class="waist-options">{"".join(items)}</td></tr>')
    assert len(seen)==7
    md.extend(['',f"[Download the seven 4XL options]({url+csvfile})",''])
    headings=''.join(f'<th scope="col">{h}</th>'for h in HEADS)
    block=f'''<section class="wrap reference" id="bust-122" aria-labelledby="waist-title">
    <h2 id="waist-title">{TITLE}</h2>
    <p>{ANSWER}</p><p>{CHECK}</p>
    <button hidden type="button" id="waist-switch">Show 4XL charts in inches</button>
    <table><caption>4XL one-piece dresses · <span class="waist-unit">cm</span> · USD</caption>
    <thead><tr><th scope="col">Dress</th>{headings}<th scope="col">Choose a 4XL option</th></tr></thead>
    <tbody>{''.join(html)}</tbody></table>
    <p>{NOTE}</p><p class="note">{SCOPE}</p>
    <a class="ref" href="{csvfile}" download>Download all seven 4XL options (CSV) ↓</a></section>'''
    return data,block,md
