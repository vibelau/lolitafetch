"""One headwear comparison shared by the public HTML, text guide and JSON."""
from html import escape

LABEL = "Princess Chronicles"
HEADING = "Ouji berets, crowns and hat sizes"
INTRO = ("LolitaFetch sells the Secret Morning News beret and the Hare Hunter crown separately. "
         "For the beret, measure around your head where the band will sit, over your wig if you plan to wear one. "
         "For the crown, check where you can anchor the clips.")
EXAMPLE = "At 22.5 inches (57.15 cm) you are within the beret range. At 23 inches (58.42 cm) you are above it."
NOTE = ("All seven hats list a head circumference of 57.5 cm. This is a single measurement with no stated stretch range. "
        "Measure height from the brim to the top. Floating Phantom 2.0 and Crimson Ash Zero are both 5 cm high. "
        "The brim on Floating Phantom 2.0 is 3.5 cm wider.")
BERET = ("Secret Morning News beret", "secret-morning-news-bow-detail-lolita-beret",
         [("Black","46761125806241"), ("Matcha","46761125839009"), ("Coffee","46761125871777")])
CROWN = ("Hare Hunter crown", "hare-hunter-vintage-red-velvet-and-alloy-ouji-crown",
         [("Vintage Red · M","46761270116513")])
# Keep each dimension attached to its individual product and selected option.
HATS = [
    ("Crimson Ash Zero","crimson-ash-zero-handmade-gothic-ouji-hat",[("Flat hat","48475398078625")],4,5),
    ("Black and Blue","black-and-blue-handmade-gothic-ouji-hat",[("Black","46761336570017")],4.6,5.8),
    ("Crest of Glory","crest-of-glory-vintage-ouji-flat-hat",[("Flat hat","48475398668449")],4.6,5.8),
    ("Red · bow flat hat","red-handmade-bow-flat-hat",
     [("Bordeaux Red","46761386213537"),("Caramel Brown","46761386246305"),
      ("Night Black","46761386279073"),("Emerald Green","46761386311841")],4.6,5.8),
    ("Doll · White Moonlight","doll-white-moonlight-handmade-white-jacquard-ouji-hat",[("White · M","46761232236705")],5.5,12),
    ("Doll · Black PU","doll-handmade-black-pu-ouji-hat",[("Black · M","46761312387233")],5.5,12),
    ("Floating Phantom 2.0","floating-phantom-2-0-handmade-gothic-flat-hat",[("Black","46761436283041")],7.5,5),
]

def render(shop, base, date):
    def item(name, slug, variants):
        path = shop+"products/princess-chronicles-"+slug+"?variant="
        return dict(name=name, options=[dict(label=k,url=path+v) for k,v in variants])

    def choices(row):
        return '<div class="option-links">'+''.join(
            f'<a class="ref" href="{o["url"]}" aria-label="{row["name"]}, {o["label"]}">{o["label"]}</a>'
            for o in row['options'])+'</div>'

    def text_links(row):
        return " · ".join(f'[{o["label"]}]({o["url"]})' for o in row['options'])

    beret, crown = item(*BERET), item(*CROWN)
    beret.update(circumference_cm=[56,58], note="The maker lists 56–58 cm. Choose one colour to buy the beret on its own.")
    crown.update(circumference_cm=None, attachment="Internal clips",
                 note="Clips inside the crown secure it to your hair or wig. The M label has no published head circumference. Vintage Red was a preorder when we checked.")
    hats = [dict(**item(name,slug,options), circumference_cm=57.5, brim_cm=width, crown_height_cm=height)
            for name,slug,options,width,height in HATS]
    for hat in hats:
        if len(hat['options']) > 1:
            hat['note'] = "Choose the bow and ribbon colour. The hat stays black."
    related = [dict(label="How to measure with a wig",url=shop+"blogs/lolita-fashion-styles/lolita-beret-size-guide"),
               dict(label="More Ouji hats and crowns",url=shop+"collections/ouji-hats-crowns")]
    link = base+"#headwear"
    data = dict(url=link, brand=LABEL, checked=date, heading=HEADING, introduction=INTRO, example=EXAMPLE,
                beret=beret, crown=crown, hats=hats, comparison=NOTE, related=related)
    images = []
    cards = []
    md = [f"## [{HEADING}]({link})", "", INTRO, "", f"{LABEL} · {date}", ""]
    for row,original,version in [(beret,BERET,1793394750),(crown,CROWN,1793394845)]:
        src = shop+"cdn/shop/files/princess-chronicles-"+original[1]+f"-view-01.webp?v={version}&width=480"
        images.append(src)
        cards.append(f"""<div class="headpiece"><img loading="lazy" width="480" height="480" src="{escape(src)}" alt="{row['name']} by {LABEL}">
<div><h3>{row['name']}</h3><p>{row['note']}</p>{choices(row)}</div></div>""")
        md.extend([f"### {row['name']}", "",row["note"],"",text_links(row),""])
    md.extend([EXAMPLE,"","### Seven hats with the same listed circumference","",NOTE,"",
               "| Hat and option | Brim (cm) | Height (cm) |","| --- | ---: | ---: |"])
    table = []
    for row in hats:
        w,h = row['brim_cm'],row['crown_height_cm']
        detail = f'<small>{row["note"]}</small>' if 'note' in row else ''
        table.append(f'<tr><th scope="row">{row["name"]}{detail}{choices(row)}</th><td>{w}</td><td>{h}</td></tr>')
        label = row["name"] + (" · "+row["note"] if "note" in row else "")
        md.append(f'| {label} · {text_links(row)} | {w} | {h} |')
    md.extend([""," · ".join(f'[{o["label"]}]({o["url"]})' for o in related)])
    more = "".join(f'<a class="ref" href="{o["url"]}">{o["label"]} ↗</a>' for o in related)
    html = f"""<section id="headwear" class="wrap" aria-labelledby="hat-heading">
<p class="kicker">{LABEL} · <time datetime="{date}">{date}</time></p>
<h2 id="hat-heading">{HEADING}</h2><p>{INTRO}</p>
<div class="headpieces">{''.join(cards)}</div>
<div id="band-check" hidden>
<div><label for="head-measure">Your head circumference</label>
<div class="measure-field"><input id="head-measure" type="text" inputmode="decimal" autocomplete="off" maxlength="8" placeholder="e.g. 57" aria-describedby="head-note">
<select id="head-unit" aria-label="Measurement unit"><option value="cm">cm</option><option value="in">inches</option></select></div></div>
<output for="head-measure head-unit" id="head-result" aria-live="polite"></output>
</div>
<p id="head-note" class="note">{EXAMPLE}</p><div class="option-links">{more}</div>
<div class="hat-specs"><div><h3>Seven hats with the same listed circumference</h3><p>{NOTE}</p></div>
<table><caption>Princess Chronicles · measurements in cm</caption>
<thead><tr><th scope="col">Hat and option</th><th scope="col">Brim</th><th scope="col">Height</th></tr></thead>
<tbody>{''.join(table)}</tbody></table></div></section>"""
    sources = [o["url"] for row in (beret,crown,*hats) for o in row["options"]]
    return data, sources+[o['url'] for o in related], images, html, "\n".join(md)
