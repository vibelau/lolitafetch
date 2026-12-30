"""A separate range comparison. The 27-option price sample stays unchanged."""
import json
from html import escape

CHECKED='2026-12-30'

def render(root,base):
    data=json.loads((root/f'hello-princess-{CHECKED}.json').read_text())
    assert data['checked']==CHECKED
    data['url']=base+'#between-sizes'
    heading='3XL or 4XL when the bust measurements overlap?'
    intro=('Hello Princess Lolita gives the same dress measurements for Tajiya and Shaoyun Weiwei. '
           'A dress with a 125 cm bust and a 118 cm waist falls on the edge of both sizes. '
           'At 125 cm and 122 cm, only the 4XL chart covers both measurements.')
    how=('Fasten a dress that fits over your usual layers. Lay it flat without stretching it and double the widths '
         'at the bust and waist. Use the measurements of that dress here.')
    caution=('The charts give ranges without saying how much tension it takes to reach the upper end. '
             'If you are near an edge, ask for the relaxed measurements. Check the selected size in the full chart, '
             'as the product summary may show XL.')
    label='Hello Princess Lolita size chart and white blouse measurements'
    data.update(example=intro,method=how,limits=caution)
    text=[f"## [{heading}]({data['url']})",'',intro,'',how,'']
    parts=[]
    assert len({o['url'] for o in data['options']})==len(data['options'])==6
    for size in ('3XL','4XL'):
        choices=[o for o in data['options']if o['size']==size]
        assert [(o['dress'],o['colour'])for o in choices]==[('Tajiya','pink'),('Tajiya','blue'),('Shaoyun Weiwei','mint green')]
        dimensions,={(tuple(o['bust_cm']),tuple(o['waist_cm']))for o in choices}
        bust,waist=['–'.join(str(x)for x in pair)for pair in dimensions]
        title=f'{size} full sets'
        text.extend([f'### {title}', '',f'Garment bust {bust} cm · waist {waist} cm',''])
        links=[]
        for o in choices:
            name=o['dress']+' · '+o['colour']
            url=o['url']
            text.append(f'- [{name} · {size}]({url})')
            links.append(f'<a class="ref" href="{escape(url)}" aria-label="{name} · {size} full set">{name} ↗</a>')
        parts.append(f"""<div data-option="{size}">
        <dt>{title}<span class="range-info">Bust <span data-value="{bust}">{bust}</span> <span class="range-unit">cm</span><br>
        Waist <span data-value="{waist}">{waist}</span> <span class="range-unit">cm</span></span></dt>
        <dd>{''.join(links)}</dd></div>""")
        text.append('')
    note='Checked 30 December 2026. These sets are separate from the 27 prices in the CSV.'
    text.extend([caution,'',note,'',f"[{label}]({data['source']})",''])
    block=f"""<section class="wrap reference" id="between-sizes" aria-labelledby="ranges-heading">
      <h2 id="ranges-heading">{heading}</h2>
      <p>{intro}</p>
      <p id="range-help">{how}</p>
      <div id="range-fields" hidden>
        <div class="filters">
          <label>Dress bust (<span class="range-unit">cm</span>)<input id="range-bust" inputmode="decimal" autocomplete="off" aria-describedby="range-help"></label>
          <label>Dress waist (<span class="range-unit">cm</span>)<input id="range-waist" inputmode="decimal" autocomplete="off" aria-describedby="range-help"></label>
          <label>Units<select id="range-units"><option value="cm">cm</option><option value="in">inches</option></select></label>
          <button id="range-reset" type="button">Clear</button>
        </div>
        <p class="note">Only your browser sees these numbers. The check uses the displayed ranges, rounded to two decimals in inches.</p>
        <p id="range-result" role="status" aria-atomic="true"></p>
      </div>
      <dl>{''.join(parts)}</dl>
      <p>{caution}</p><p class="note">{note}</p>
      <a class="under" href="{data['source']}">{label} ↗</a>
    </section>"""
    return data,block,text
