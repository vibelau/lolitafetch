"""Dated US dress choices grouped by garment measurement, with direct size links."""
from pathlib import Path
from html import escape
import json

def render(shop, site):
    data = json.loads(Path(__file__).with_name('qi-fit-2026-12-30.json').read_text())
    checks = json.loads(Path(__file__).with_name('qi-prices-2027-01-01.json').read_text())
    assert set(checks) == {r['url'].split('?variant=')[1] for r in data['options']}
    data['measurements_recorded'] = data['observed']
    data['observed'] = '2027-01-01'
    data['checks_by_variant'] = checks
    for r in data['options']:
        price = checks[r['url'].split('?variant=')[1]]
        assert price['checked_utc'].startswith(data['observed']+'T')
        r['usd'] = price['usd']
    title = 'How do Qi Lolita dress sizes compare?'
    intro = ('Hanguliang lists two blue jumper skirts (JSKs) in M. Blue Porcelain Ode measures 80 cm long '
             'with an 84–102 cm bust. Peach Spring is 12 cm longer, with a narrower bust range of 86–96 cm.')
    caption = ('Each price is for the dress alone in the US store on 1 January 2027, before shipping. '
               'Compare the chart with a dress you own. A dash means the chart gives no waist measurement.')
    note = ('Twelve Flowers lists an L on the Woodland Fawn high-bust chart. The store offered only S and M for that cut. '
            'The tiered dress has its own size chart and measures length down the centre front.')
    credit = ('These are brand credits. The listings do not name an individual designer.')
    links = {'Hanguliang 韩菇凉': shop+'/pages/chinese-lolita-brands/han-gu-liang',
             'Shop Hanguliang': shop+'/collections/hanguliang-lolita',
             'Shop Fan Hua Xin': shop+'/collections/fan-hua-xin'}
    question = 'Which Qi Lolita dresses cost under $50?'
    answer = ('Two of the seven styles we checked at LolitaFetch on 1 January 2027 cost less than $50 before shipping. '
              'Twelve Flowers’ Woodland Fawn high-bust dress was $33 in S and M. '
              'Hanguliang’s Blue Porcelain Ode JSK was $49 in S, M and L.')
    data.update(budget_question=question, budget_answer=answer, title=title,url=site+'#qi-size',introduction=intro,caption=caption,note=note,credit=credit,brand_links=links)
    html = ['<section id="qi-size" class="wrap reference" aria-labelledby="qi-size-title">',
            '<p class="kicker">Seven dresses · Three labels</p>',
            f'<h2 id="qi-size-title">{title}</h2><p>{intro}</p>',
            f'<p><strong>{question}</strong> {answer}</p><p class="note">{caption}</p>',
            '<div id="qi-controls" hidden>',
            '<label>Brand<select id="qi-brand"><option value="">All brands</option>']
    for name in sorted({r['brand'] for r in data['options']}):
        html.append(f'<option>{escape(name)}</option>')
    html.extend(['</select></label><label>Size<select id="qi-select"><option>S</option><option selected>M</option><option>L</option>'
                 '<option value="">All sizes</option></select></label>'
                 '<label>Max USD<input type="number" min="0" step="0.01" inputmode="decimal" id="qi-usd" placeholder="Any"></label>'
                 '<label>Units<select id="qi-units"><option value="cm">cm</option>'
                 '<option value="in">inches</option></select></label>',
                 '<span role="status" id="qi-count"></span></div>',
                 '<p id="qi-cut" class="note" hidden>Looking for Woodland Fawn in L? Only the tiered dress had an L option.</p>'
                 '<table aria-label="Dress prices and garment measurements"><thead><tr>'
                 '<th scope="col">Dress and size</th><th scope="col">USD</th><th scope="col">Bust</th>'
                 '<th scope="col">Waist</th><th scope="col">Length</th></tr></thead><tbody>'])
    md = [f"## [{title}]({data['url']})", "", intro, "", f"**{question}** {answer}", "", caption, "",
          "| Label | Dress and size | USD | Bust | Waist | Length |",
          "| --- | --- | ---: | --- | --- | --- |"]
    for r in sorted(data['options'], key=lambda v:v['usd']):
        style = r['option'].split(' / ')[0].removesuffix(' - Ready Stock')
        if r['release']=='Woodland Fawn':
            style = 'High-bust dress' if 'High-Bust' in style else 'Tiered dress'
        name = r['release'] + ' · ' + style + ' · ' + r['size']
        basis = {'Front Centre Length':'centre front','Length Excluding Straps':'excluding straps'}.get(r['length_basis'],'')
        link = r['url']
        label = r['brand']
        price = '$'+str(r['usd'])
        html.append(f'<tr data-usd="{r["usd"]}" data-size="{r["size"]}" data-brand="{escape(label)}">'
                    f'<th scope="row"><small>{escape(label)}</small>'
                    f'<a class="ref" href="{link}">{escape(name)} ↗</a></th>'
                    f'<td data-label="Price">{price}</td>')
        cells = [label,f'[{name}]({link})',price]
        for key in ('bust','waist','length'):
            values = [r[key]] if key=='length' else r[key]
            cell = '–'.join(map(str,values)) + ' cm' if values else '—'
            field = f'<span data-cm="{",".join(map(str,values))}">{cell}</span>' if values else cell
            if key=='length' and basis:
                cell += ' '+basis
                field += f'<small>{basis}</small>'
            cells.append(cell)
            html.append(f'<td data-label="{key.title()}">{field}</td>')
        html.append('</tr>')
        md.append('| '+' | '.join(cells)+' |')
    html.extend(['</tbody></table>',f'<p class="note">{note}</p>',f'<p class="note">{credit}</p>',
                 '<div class="price-links">'+''.join(f'<a href="{u}" class="ref">{k} ↗</a>' for k,u in links.items())+'</div></section>'])
    md.extend(['',note,'',credit,'',' · '.join(f'[{k}]({u})' for k,u in links.items())])
    return data, ''.join(html), '\n'.join(md)
