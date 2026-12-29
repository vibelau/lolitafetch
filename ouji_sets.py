"""Render the dated size M study without a dependency on JavaScript or the store API."""
import csv
from html import escape
import json
from statistics import median

def render(root, folder, base):
    data=json.loads((root/'sets-2026-12-29.json').read_text())
    items=data['outfits']
    gaps=[sum(x['usd'] for x in row['options'])-row['usd'] for row in items]
    assert len(set(row['url'] for row in items))==len(items)==15
    assert sum(len(row['options']) for row in items)==43
    assert sum(g>0 for g in gaps)==14 and median(gaps)==4
    assert [row['name'] for row in items if row['brand'] is None]==['Scarlet Night']
    assert (data['size'],data['currency'],data['market'])==('M','USD','US')
    file='ouji-sets-'+data['observed']+'.csv'
    data.update(url=base+'#set-cost',csv=base+file)
    heading='How much of the set do you need?'
    intro='At LolitaFetch, 14 of 15 Ouji outfits cost less as a set. The median saving was $4. Already have a blouse and pants? The Legend of Dracula coat cost $77 on its own and $122 with the other two pieces.'
    limits='US prices for size M on December 29, 2026, before discounts and shipping. Prices and availability can change. Check the item and size on the store page.'
    md=[f"## [{heading}]({data['url']})",intro,limits,
        f"[How we compared the outfits]({data['source']}) · [Download the prices]({data['csv']})",
        '| Outfit in M | Included pieces and prices | Full set | All pieces separately |',
        '| --- | --- | ---: | ---: |']
    choices=[];panels=[]
    with (folder/file).open('w',newline='',encoding='utf-8') as f:
        dest=csv.writer(f,lineterminator='\n')
        dest.writerow(['observed','market','currency','size','brand','outfit','components_and_prices','set_price','separate_total','separate_minus_set','set_url'])
        for i,(row,gap) in enumerate(zip(items,gaps)):
            assert row['url'].startswith('https://lolitafetch.com/products/') and '?variant=' in row['url']
            assert all(type(x['usd'])==int and x['usd']>0 for x in [row,*row['options']])
            name=row['name']
            label=name+(' · '+row['brand'] if row['brand'] else '')
            cost=row['usd']
            price=cost+gap
            details=' / '.join(x['label']+' $'+str(x['usd']) for x in row['options'])
            dest.writerow([data['observed'],data['market'],data['currency'],data['size'],row['brand'],name,details,cost,price,gap,row['url']])
            md.append(f"| [{label}]({row['url']}) | {details} | ${cost} | ${price} |")
            choices.append(f'<option value="{i}">{escape(label)}</option>')
            fields=''.join(f'<label><input type="checkbox" hidden checked value="{x["usd"]}"><span>{escape(x["label"])}</span><b>${x["usd"]}</b></label>' for x in row['options'])
            note='<p class="note">The apron and belt come together.</p>' if name=='Nightblade' else ''
            panels.append(f"""<div class="set-panel" data-full="{cost}">
<h3>{escape(label)}</h3>
<div role="group" aria-label="Pieces you need from {escape(name)}">{fields}</div>{note}
<div class="set-prices"><span>Full set <b>${cost}</b></span><span class="set-selection">All pieces <b>${price}</b></span></div>
<p class="set-result" role="status" aria-atomic="true"></p>
<a class="ref" href="{escape(row['url'])}">View {escape(name)} in M ↗</a>
</div>""")
    html=f"""<section class="wrap" id="set-cost" aria-labelledby="set-heading">
<div><p class="kicker">15 Ouji outfits · US dollars</p><h2 id="set-heading">{heading}</h2>
<p>{intro}</p><p class="note">{limits}</p>
<p><a class="ref" href="{data['source']}">How we compared each outfit ↗</a></p>
<a class="ref" href="{file}" download>Download all 15 comparisons (CSV)</a></div>
<div class="set-box">
<div hidden id="set-tools"><label for="set-picker">Choose an outfit</label>
<select id="set-picker">{''.join(choices)}</select>
<p>Uncheck any pieces you already own.</p></div>
{''.join(panels)}
</div></section>"""
    return data,html,'\n\n'.join(md[:4])+'\n\n'+'\n'.join(md[4:])
