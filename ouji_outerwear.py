"""Generate the dated comparison. Both the picker and text readers use the same rows."""
from html import escape
import csv
import json

DATE = '2026-12-29'
HEADING = 'Coats and trousers for a Gothic Aristocrat look'
LEAD = ('At LolitaFetch, start with Immortal Thorn for a long black coat or Princess Chronicles for a shorter Ouji jacket, a long vest or tailored trousers. '
        'For a long silhouette, the Murky Portrait coat and Red and Black 2 trousers in M came to $119 together. You supply the shirt.')
PAIR = ('Princess Chronicles sells the Sorcerer’s Law jacket and ankle-length trousers separately. In S, each piece was $43, or $86 together. '
        'The jacket was available in M, but the matching trousers were not. The M jacket with Red and Black 2 trousers in M came to $72.')
FIT = ('Compare a coat you can button over your shirt. In M, Immortal Murky Portrait measures 125 cm long and 88 cm around the chest. '
       'Sea of Hope is 27 cm shorter and gives you 4 cm more at the chest. For trousers, measure the waist, hips and full length of a pair you like.')
NOTE = ('US prices before shipping on 29 December 2026. Each link selects one piece. Prices and available sizes can change. '
        'Measurements refer to the garments. Princess Chronicles allows 2–4 cm for measurement variation on these charts. '
        'Men’s cuts follow the labels in the size charts. Check both pieces before ordering.')
DIMS = ['chest','waist','hips','shoulder','sleeve','length','front','back']
NAMES = {'front':'Front length','back':'Back length','shoulder':'Shoulders'}

def render(root, folder, base):
    rows = json.loads((root / f'outerwear-{DATE}.json').read_text())
    file = f'outerwear-{DATE}.csv'
    data = dict(url=base+'#aristocrat',observed=DATE,market='US',currency='USD',current_offer=False,
                shipping_included=False,lead=LEAD,example=PAIR,fit=FIT,note=NOTE,csv=base+file,options=rows)
    assert len(rows)==len({r['variant'] for r in rows})==35
    groups = {}
    with (folder/file).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['checked','market','label','style','garment','size','chart_size','selected_option','usd_before_shipping',
                    *[k+'_cm' for k in DIMS],'url'])
        for r in rows:
            assert r['url'].endswith('?variant='+r['variant']) and r['url'].startswith('https://lolitafetch.com/products/')
            assert set(r['cm'])<=set(DIMS)
            groups.setdefault((r['kind'],r['brand'],r['style'],r['garment']),[]).append(r)
            w.writerow([DATE,'US',r['brand'],r['style'],r['garment'],r['size'],r['cut'],r['option'],r['usd'],
                        *[r['cm'].get(k,'') for k in DIMS],r['url']])
    md = [f'## [{HEADING}]({data["url"]})',LEAD,PAIR,FIT,NOTE,f'[Download the measurements and US prices]({data["csv"]})']
    long,short = [next(r for r in rows if r['style']==name and r['size']==size) for name,size in
                  [('Immortal Murky Portrait','L'),('Sea of Hope','M')]]
    assert long['cm']['chest']==short['cm']['chest']=='92'
    assert int(long['cm']['length'])-int(short['cm']['length'])==28
    question='Which coat is longer at the same chest measurement?'
    answer=('Immortal Murky Portrait in L and Sea of Hope in M both measure 92 cm at the chest. '
            'The swallowtail coat is 126 cm long. Sea of Hope measures 98 cm and comes with detachable side capes. '
            'Its shoulders are 1 cm wider, but its sleeves are 3 cm shorter.')
    chart='https://lolitafetch.com/pages/immortal-thorn-ouji-coats'
    link='Compare all four sizes and the Lost Alice tailcoat'
    data['coat_comparison']=dict(url=chart,question=question,answer=answer,variants=[long['variant'],short['variant']])
    md.extend(['### '+question,answer,f'[{link}]({chart})'])
    coat=dict(profile='https://lolitafetch.com/pages/chinese-lolita-brands/pc-princess-chronicles',
              selection='https://lolitafetch.com/products/princess-chronicles-breakwave-wool-blend-gothic-ouji-overcoat?variant=48475636301985',
              basis='Finished coat, men’s cut',size='3XL',chest_cm=122,waist_cm=104,shoulder_cm=53,length_cm=137)
    data['separate_coat_example']=coat
    coat_title='How does Breakwave change from 2XL to 3XL?'
    coat_note=('Princess Chronicles lists both overcoats in its men’s cut. Shoulder width increases from 48.5 to 53 cm and chest circumference from 116 to 122 cm. '
               'The 3XL coat measures 104 cm around the waist and 137 cm long. For comparison, take a coat that fits over your usual layers. Button it, lay it flat and double the width just below the armholes to find its chest circumference.')
    md.extend(['### '+coat_title,coat_note,f"[Breakwave coat · 3XL]({coat['selection']}) · [Princess Chronicles fit notes]({coat['profile']})"])
    charts=[]
    for (kind,brand,style,garment),sizes in groups.items():
        label = f'{style} · {garment}'
        assert len({r['size'] for r in sizes})==len(sizes)
        block = []
        table = [f'### {brand} · {label}', '', '| Selected size | USD | Garment measurements in cm |','| --- | ---: | --- |']
        for r in sizes:
            size,price,cm = r['cut'],'$'+str(r['usd']),r['cm']
            facts = [f'{NAMES.get(k,k.capitalize())} {cm[k].replace("-","–")}' for k in DIMS if k in cm]
            text = ' · '.join(facts)
            table.append(f'| [{size}]({r["url"]}) | {price} | {text} |')
            name=escape(f'{size} · {price} · {brand}, {label}')
            measures = ''.join(f'<span>{escape(t)}</span>' for t in facts)
            block.append(f'<li data-size="{r["size"]}" data-price="{r["usd"]}">'
                         f'<a class="ref" href="{r["url"]}" aria-label="{name}">{size} · {price} ↗</a>'
                         f'<div class="layer-facts">{measures}</div></li>')
        md.append('\n'.join(table))
        charts.append(f'<div data-kind="{kind}" data-brand="{brand}" data-style="{escape(label)}">'
                      f'<h3>{escape(label)}</h3><p>{brand}</p><ul role="list">{"".join(block)}</ul></div>')
    def control(title,kind,style):
        variant = next(r['variant'] for r in rows if r['style']==style and r['size']=='M')
        return f'''<div class="layer-panel" data-picker="{kind}" data-start="{variant}">
          <label>{title}<select data-style-select aria-label="{title}"></select></label>
          <label>Size<select data-size-select aria-label="{title} size"></select></label>
          <div class="layer-choice"><p class="layer-brand"></p><div class="layer-facts"></div><a class="ref"></a></div>
          </div>'''
    html=f'''<section id="aristocrat" class="wrap" aria-labelledby="layer-heading">
      <p class="kicker">Ouji separates</p>
      <h2 id="layer-heading">{HEADING}</h2>
      <p>{LEAD}</p>
      <div id="layer-tool" hidden>
        <div class="layer-row">
          {control('Coat, jacket or vest','outerwear','Immortal Murky Portrait')}
          {control('Trousers','trousers','Red and Black 2')}
        </div>
        <div class="layer-sum"><span>Two pieces · US price before shipping · 29 Dec 2026</span>
          <output aria-live="polite" aria-atomic="true"></output></div>
      </div>
      <div class="layer-advice"><div><h3>Does $43 buy both pieces?</h3><p>{PAIR}</p></div>
      <div><h3>How much room is there over a shirt?</h3><p>{FIT}</p></div></div>
      <div id="same-chest-coats"><h3>{question}</h3><p>{answer}</p>
      <a class="ref layer-download" href="{chart}">{link} ↗</a></div>
      <p class="layer-note">{NOTE}</p>
      <details id="coat-charts"><summary>All 35 options with measurements in cm</summary>
        <div class="layer-list">{"".join(charts)}</div></details>
      <a class="ref layer-download" href="{file}" download>Download the measurements and US prices (CSV) ↓</a>
      <div id="breakwave">
        <h3>{coat_title}</h3>
        <p>{coat_note}</p>
        <a class="ref layer-download" href="{coat['selection']}">Breakwave coat · 3XL ↗</a> &nbsp;
        <a class="ref layer-download" href="{coat['profile']}">Princess Chronicles fit notes ↗</a>
      </div>
    </section>'''
    return data,html,'\n\n'.join(md)
