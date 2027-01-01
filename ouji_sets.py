"""Publish one verified full set and clearly distinguished alternative selections for each design."""
import csv
from collections import Counter
from datetime import datetime
from html import escape
import json
from statistics import median
from urllib.parse import urlsplit

FILTERS = {
    'Shorts': {'Shorts','Suspender Shorts'},
    'Trousers': {'Pants','Trousers','Black-red pants'},
    'Vest': {'Vest','Long Vest'},
    'Coat or jacket': {'Coat','Jacket'},
    'Apron': {'Apron','Apron + Belt'},
    'Belt or waist cincher': {'Belt','Apron + Belt','Waist Cincher'},
    'Detachable collar': {'Detachable Collar'},
    'Shawl': {'Shawl'},
    'Sash': {'Sash'},
    'Leg garter': {'Leg Garter'}
}
NOTES = {
    'Nightblade': 'Four pieces. The apron and belt come together even when you buy the separates.',
    'Night Blade': 'Three pieces from Designer’s Gift. The apron is a separate option.',
    'The Legend of Dracula': 'The vest effect is built into the coat. The set contains three garments.',
    'Angelic Covenant': 'Both ways cost the same. To choose different sizes, open the top and shorts separately.',
    'Fairy Tale Book': 'Both ways cost the same. Choose the collar separately if you already own the shirt and shorts.'
}

def selection_url(row, part):
    url=urlsplit(part['url'])
    assert url.scheme=='https' and url.netloc=='lolitafetch.com' and url.path.startswith('/products/')
    assert url.path==urlsplit(row['url']).path and url.query.startswith('variant=') and url.query[8:].isdigit() and not url.fragment
    assert type(part['usd'])==int and part['usd']>0
    return part['url']

def render(root, folder, base):
    data=json.loads((root/'sets-2026-12-29-1905.json').read_text())
    when=datetime.strptime(data['as_of_utc'],'%Y-%m-%d %H:%M:%S UTC')
    assert when.date().isoformat()==data['observed']
    items=data['outfits']
    gaps=[sum(x['usd'] for x in row['options'])-row['usd'] for row in items]
    assert len(items)==15 and len({selection_url(r,p) for r in items for p in [r,*r['options']]})==58
    assert sum(len(row['options']) for row in items)==43
    assert sum(g>0 for g in gaps)==13 and median(gaps)==4
    assert {r['name']:g for r,g in zip(items,gaps) if g<=0}=={'Angelic Covenant':0,'Fairy Tale Book':0}
    assert [row['name'] for row in items if row['brand'] is None]==['Scarlet Night']
    assert (data['size'],data['currency'],data['market'])==('M','USD','US')
    file='ouji-sets-'+when.strftime('%Y-%m-%d-%H%M')+'.csv'
    pieces='ouji-pieces-'+when.strftime('%Y-%m-%d-%H%M')+'.csv'
    data.update(url=base+'#set-cost',csv=base+file,selections_csv=base+pieces)
    heading='What comes in each Ouji set?'
    fit='https://lolitafetch.com/pages/ouji-set-size-chart'
    capes='https://lolitafetch.com/pages/ouji-cape-and-shorts-sets'
    cape_note='Royal Glory and Vampire Youth both measure 94 cm around the chest in M. Their shorts are 72 cm and 49 cm long, respectively.'
    link='Compare three Ouji sets with capes and shorts'
    data['cape_guide']=dict(source=capes,answer=cape_note)
    intro=('At the time of our price check, the Bunny Ear Meteorite shirt, shorts and long vest '
           'were $95 as a set at LolitaFetch. The shirt and shorts alone came to $65.')
    summary=('Of 15 outfits, 13 cost less as a set. The median saving across all 15 was $4. '
             'Angelic Covenant cost $82 either way. Fairy Tale Book cost $91 either way.')
    limits=('Size M · US item prices checked '+when.strftime('%B %d, %Y at %H:%M UTC')+
            ', before shipping and discounts. Check the selected piece, size and current price on the store page.')
    data.update(summary=summary,scope=limits)
    md=[f"## [{heading}]({data['url']})",intro,summary,limits+f'\n\n[{link}]({capes}). {cape_note}',
        f"[Compare shirt, vest and shorts measurements by set size]({fit}) · [Earlier comparison and method]({data['source']}) · [Outfit totals]({data['csv']}) · [All 58 options]({data['selections_csv']})",
        '| Outfit in M | Included pieces and prices | Full set | All pieces separately |',
        '| --- | --- | ---: | ---: |']
    choices=[];panels=[];index=[];tags=Counter()
    with (folder/file).open('w',newline='',encoding='utf-8') as f, (folder/pieces).open('w',newline='',encoding='utf-8') as g:
        dest=csv.writer(f,lineterminator='\n')
        direct=csv.writer(g,lineterminator='\n')
        dest.writerow(['observed','market','currency','size','brand','outfit','components_and_prices','set_price','separate_total','separate_minus_set','set_url'])
        direct.writerow(['checked_utc','market','currency','size','brand','outfit','purchase','selected_option','usd','url'])
        for i,(row,gap) in enumerate(zip(items,gaps)):
            name=row['name']
            label=name+(' · '+row['brand'] if row['brand'] else '')
            cost=row['usd']
            price=cost+gap
            parts=row['options']
            names={p['label'] for p in parts}
            matches=[str(j) for j,values in enumerate(FILTERS.values()) if values & names]
            tags.update(matches)
            assert Counter(row['option'].lower().removeprefix('3-piece set ').split(' + '))==Counter(x.lower() for p in parts for x in p['label'].split(' + '))
            assert all(x['option'].removesuffix(' Only').casefold()==x['label'].casefold() for x in parts)
            details=' / '.join(x['label']+' $'+str(x['usd']) for x in parts)
            dest.writerow([data['observed'],data['market'],data['currency'],data['size'],row['brand'],name,details,cost,price,gap,row['url']])
            for p in [row,*parts]:
                direct.writerow([data['as_of_utc'],'US','USD','M',row['brand'],name,'Set' if p is row else 'Separate option',p['option'],p['usd'],p['url']])
            md.append(f"| [{label}]({row['url']}) | {details} | ${cost} | ${price} |")
            links=' · '.join(f'[{p["option"]} (${p["usd"]})]({p["url"]})' for p in parts)
            index.append(f"**{label}** · {links}"+(' '+NOTES[name] if name in NOTES else ''))
            default=' selected' if name=='Bunny Ear Meteorite' else ''
            choices.append(f'<option value="{i}" data-groups="{" ".join(matches)}"{default}>{escape(name)}</option>')
            fields=''.join(
                f'<span class="set-item"><label><input type="checkbox" hidden checked value="{p["usd"]}">'
                f'<span>{escape(p["label"])}</span><b>${p["usd"]}</b></label>'
                f'<a class="ref" href="{p["url"]}" aria-label="View {escape(p["option"])} in M from {escape(name)}">View ↗</a></span>'
                for p in parts)
            note=f'<p class="note">{escape(NOTES[name])}</p>' if name in NOTES else ''
            panels.append(f"""<div class="set-panel" data-full="{cost}">
<h3>{escape(label)}</h3>
<div role="group" aria-label="Pieces you need from {escape(name)}">{fields}</div>{note}
<div class="set-prices"><span>Full set <b>${cost}</b></span><span class="set-selection">All pieces <b>${price}</b></span></div>
<p class="set-result" role="status" aria-atomic="true"></p>
<a class="ref set-full" href="{escape(row['url'])}">View the {escape(name)} set in M ↗</a>
</div>""")
    assert len(tags)==len(FILTERS)
    filters=''.join(f'<option value="{i}">{title} ({tags[str(i)]})</option>' for i,title in enumerate(FILTERS))
    html=f"""<section class="wrap" id="set-cost" aria-labelledby="set-heading">
<div><p class="kicker">15 Ouji outfits · US dollars</p><h2 id="set-heading">{heading}</h2>
<p>{intro}</p><p class="note">{limits}</p>
<p><a class="ref" href="{capes}">{link} ↗</a> {cape_note}</p>
<p>Need a different size on top? <a class="ref" href="#mix-sizes">Choose each size for Heir or Silver Covenant ↓</a></p>
<p><a class="ref" href="{fit}">Compare three full sets and see how to mix sizes in Contract Magic ↗</a></p></div>
<div class="set-box">
<div hidden id="set-tools"><label for="set-piece">Set must include</label>
<select id="set-piece"><option value="">Any piece (15)</option>{filters}</select>
<label for="set-picker">Choose an outfit</label>
<select id="set-picker">{''.join(choices)}</select>
<p class="note">Uncheck pieces you own. Use each link to open that piece in M.</p></div>
{''.join(panels)}
</div>
<div class="set-downloads"><p>{summary}</p>
<a class="ref" href="{data['source']}">Earlier comparison and method ↗</a>
<a class="ref" href="{file}" download>Download 15 outfit totals (CSV)</a>
<a class="ref" href="{pieces}" download>Download all 58 store options (CSV)</a></div></section>"""
    return data,html,'\n\n'.join(md[:5])+'\n\n'+'\n'.join(md[5:])+'\n\n### Individual options in M\n\n'+'\n\n'.join(index)
