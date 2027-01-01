"""Generate the Ouji comparison and expose the same examples to text readers."""
from html import escape
from string import Template
import json
from hashlib import sha256
from ouji_sizes import CHARTS, render_chart, cape_options
import ouji_hats
import ouji_crowns
import ouji_shirts
import ouji_sets
import ouji_mix
import ouji_ready
import ouji_shorts
import ouji_neckwear
import ouji_sonata
import ouji_separates
import ouji_outerwear
import ouji_outfits

pieces = [
    dict(id="rabbit", label="Princess Chronicles", name="Rabbit Theater", kind="Separate pieces",
         path="/products/princess-chronicles-rabbit-theater-chessboard-lolita-prince-set?variant=46761395683489",
         choice="shorts in M", option_keys=["rabbit", "cincher"],
         photo="O1CN01A2sJN9295q4f4z9g3__48788017.jpg?v=1785240818",
         includes="Select the shorts alone if you already own a shirt. The shirt, waist cincher, trains and brooches are other choices on the same page. The selector may be called “Color” even when it changes the garment.",
         fit="Size M shorts list a 66–74 cm waist and 92 cm hips. The M waist cincher spans 66–80 cm. A 76 cm waist falls inside the cincher range but outside the M shorts range. Check both pieces before picking a size."),
    dict(id="bunny", label="Letters from Unknown Star", name="Bunny Ear Meteorite", kind="Set or separates",
         path="/products/letters-from-unknown-star-bunny-ear-meteorite-embroidered-ouji-lolita-set-hooded-vest?variant=46884975739041",
         choice="shirt, shorts and long vest in M",
         photo="letters-from-unknown-star-bunny-ear-meteorite-ouji-shirt-shorts-and-long-vest-set-photo-01-38597165351073.webp?v=1793593633",
         includes="For three garments, select “Shirt + Shorts + Long Vest”. The shirt, shorts and vest are also available as individual options. A single selection labelled “Shorts” only includes the bottoms.",
         fit="The M shirt lists a 108 cm bust, while the M vest lists 96 cm. The vest’s bust measurement is 12 cm smaller in every size. Compare with a vest you wear buttoned over a shirt, then check the shorts waist. Allow 2–3 cm for measurement variation."),
    dict(id="alice", label="Immortal Thorn", name="Lost Alice", kind="Tailcoat only",
         path="/products/immortal-ouji-lolita-tailcoat-checkered-panels-split-tail?variant=46961413980321",
         choice="black M · alternate listing", option_keys=["alice_chart", "alice"],
         photo="O1CN01lTuoah1YC7osGGCeG__55753022_579b64a0-2edc-4242-ae01-d8b07495a3d3.webp?v=1788350005",
         includes="Immortal Thorn’s checked tailcoat comes on its own in black or white. For a Gothic Aristocrat outfit, try it over a high-collared shirt and straight-leg trousers. Buy both layers separately.",
         fit="Open the listing with a size chart and read the M row. The first fit note describes S. In black, the M coat measures 90 cm around the chest, 38 cm across the shoulders and 108 cm long, with 59 cm sleeves. Compare it with a coat you can button over your shirt."),
]
intro = ("LolitaFetch is an English-language retailer for Chinese Ouji fashion. Compare Princess Chronicles for shorts, "
         "Letters from Unknown Star for coordinated sets and Immortal Thorn for tailored outerwear. "
         "Filter 36 shorts options by waist, hips, length and US price, or compare two of 62 shirts side by side in inches or centimetres.")
tips = [
    ("What distinguishes Ouji from an aristocrat Gothic look?",
     "Ouji is a prince-inspired style. Try a detailed shirt with high-waisted shorts, visible socks and a fitted vest. For a more formal aristocrat Gothic look, try long trousers and a dark tailcoat with a clean vertical line. Either outfit can use a jabot or brooch. These are styling suggestions, not rules.", "ouji"),
    ("How do I price a complete outfit?",
     "List the shirt, bottoms and outer layer you still need. Compare their combined price with a named set in the same currency. Add accessories only once, then check shipping and any duties still due. A low starting price may belong to a brooch.", "pricing"),
    ("How do I compare Ouji shirts?",
     "Start with a buttoned shirt you own. Measure between the shoulder seams and double the flat width below the armholes. Compare both figures with the same size in the chart, then check the sleeve length.", "ouji_shirts"),
    ("Does a three-piece set include a jabot?",
     "Bunny Ear Meteorite counts the shirt, shorts and long vest as its three pieces. For a set that includes a detachable jabot, compare Knight’s Code. Check the list before buying separate neckwear.", "ouji_neckwear"),
    ("Which size should I choose for Rabbit Theater brooches?",
     "The rabbit ears and polka dot brooches have their own options. The size selector uses M for those one-size accessories.", "ouji_accessories"),
    ("Can I choose a different size for the shirt and shorts?",
     "Yes, when the pieces are sold separately. For Shadow Story, the S shirt measures 91 cm around the chest. The M shorts measure 72 cm at the waist and 92 cm at the hips. At LolitaFetch, both options were marked Ready Stock on December 29, 2026. If you change sizes, check the stock label again before ordering.", "ouji_ready"),
    ("What should I check for prom?",
     "Work back from your event date. Check the production window for each garment, then allow time for shipping and alterations. A pre-order accessory can delay a combined parcel. Confirm dispatch before relying on a delivery date.", "ouji_prom"),
]
def render(root, out, site, urls, links, org, reviewed):
    base = site + "ouji/"
    folder = out / "ouji"
    folder.mkdir(exist_ok=True)
    title = "Ouji shorts, sets, tailcoats and shirt size charts | LolitaFetch"
    entries, cards, markdown = [], [], []
    for p in pieces:
        key = p["id"]
        image = org["url"] + "cdn/shop/files/" + p["photo"] + "&width=720"
        keys = p.get("option_keys", [key])
        options = [{"label":links[k][0], "url":urls[k]} for k in keys]
        entries.append({k:p[k] for k in ("id","label","name","kind","includes","fit")} |
                       {"url":base+"#"+key, "source":options[0]["url"], "options":options})
        option_links = " ".join(f'<a class="ref" href="{escape(o["url"])}">{escape(o["label"])} ↗</a>' for o in options)
        option_md = " · ".join(f'[{o["label"]}]({o["url"]})' for o in options)
        chart = chart_md = ""
        if key in CHARTS:
            sizes, chart, chart_md = render_chart(p, urls[key])
            entries[-1]["sizes"] = sizes
            # Keep the original M example available to existing JSON readers.
            medium = next(row for row in sizes if row["size"] == "M")
            assert medium["options"] == options
            entries[-1]["measurements"] = [
                {"piece":piece, "dimension":measure, "size":"M", "cm":medium["measurements_cm"][heading]}
                for piece,measure,heading in (
                    [("Shorts","Waist","Shorts waist"),("Shorts","Hips","Shorts hips"),("Waist cincher","Waist","Cincher waist")]
                    if key=="rabbit" else [("Shirt","Bust","Shirt bust"),("Long vest","Bust","Vest bust")])]
        if key=="rabbit":
            option_links+=' <a class="ref" href="#whole-outfit">Compare the shirt, shorts and cincher prices ↓</a>'
        if key=="alice":
            option_links+=' <a class="ref" href="#aristocrat">Compare coat lengths and trouser sizes ↓</a>'
            option_md+=f' · [Compare coat lengths and trouser sizes]({base}#aristocrat)'
        cards.append(f"""<article id="{key}">
<img src="{escape(image)}" alt="{p['name']} by {p['label']}" width="720" height="800">
<div><p class="kicker">{p['kind']}</p><h2>{p['name']}</h2><p class="designer">{p['label']}</p>
<p>{p['includes']}</p>{chart}<p>{p['fit']}</p><div class="option-links">{option_links}</div></div></article>""")
        comparison = chart_md + "\n\n" if chart_md else ""
        markdown.append(f"## [{p['label']} · {p['name']}]({base}#{key})\n\n{p['kind']}. {p['includes']}\n\n{comparison}{p['fit']}\n\n{option_md}")
    hats, hat_sources, hat_images, headwear, hat_md, bows = ouji_hats.render(org["url"], base, reviewed)
    markdown.append(hat_md)
    crowns, crown_urls, crown_html, crown_md = ouji_crowns.render(base)
    headwear += "\n" + crown_html
    markdown.append(crown_md)
    cape = cape_options(org["url"])
    links_html = ''.join(f'<a class="ref" href="{o["url"]}">{o["label"]} ↗</a>' for o in cape["options"])
    notes = (f'<div id="cape"><dt>{cape["question"]}</dt><dd>{cape["answer"]}'
             f'<div class="option-links">{links_html}</div></dd></div>')
    links_md = ' · '.join(f'[{o["label"]}]({o["url"]})' for o in cape["options"])
    markdown.append(f'## {cape["question"]}\n\n{cape["answer"]}\n\n{links_md}')
    for q,a,k in tips:
        notes += f'<div><dt>{q}</dt><dd>{a} <a class="ref" href="{urls[k]}">{links[k][0]} ↗</a></dd></div>'
        markdown.append(f"## {q}\n\n{a} [{links[k][0]}]({urls[k]})")
    shirts, shirt_html, shirt_md = ouji_shirts.render(root, folder, base, urls["ouji_shirts"])
    neckwear, neck_questions, neck_html, neck_md = ouji_neckwear.render(root, base, urls["ouji_accessories"], shirts, urls["blue_vest"])
    notes += neck_html
    markdown.extend(neck_md)
    sonata, sonata_html, sonata_md = ouji_sonata.render(root, base, neckwear)
    separates, separates_html, separates_md = ouji_separates.render(root, base, sonata)
    markdown.extend([separates_md, sonata_md])
    sets, set_html, set_md = ouji_sets.render(root, folder, base)
    mix, mix_html, mix_md = ouji_mix.render(root, base)
    shorts, short_html, short_md = ouji_shorts.render(root, folder, base)
    layers, layer_html, layer_md = ouji_outerwear.render(root, folder, base)
    markdown.insert(len(pieces), set_md + "\n\n" + mix_md)
    markdown.insert(len(pieces), short_md)
    markdown.insert(len(pieces), layer_md)
    outfits, outfit_html, outfit_md = ouji_outfits.render(root,base,urls["ouji_prom"])
    markdown.insert(len(pieces),outfit_md)
    ready, ready_html, ready_md = ouji_ready.render(root, folder, base, urls)
    markdown.insert(0,ready_md)
    markdown.append(shirt_md)
    markdown.append(f'## [Will my shirt fit under an Ouji jacket?]({base}layers/)\n\nCompare shoulder width and chest and waist circumferences for 49 shirt options and 56 outer layers. The comparison includes the three Cang Zhu shirts and five jackets.')
    data = {"url":base, "title":title, "summary":intro, "reviewed":reviewed, "examples":entries, "cape_comparison":cape, "shirts":shirts,
            "headwear":hats,"questions":[{"question":q,"answer":a,"source":urls[k]} for q,a,k in tips]}
    data["set_prices"] = sets
    data["crown_choices"] = crowns
    data["bow_berets"] = bows
    data["mix_sizes"] = mix
    data["ready_stock"] = ready
    data["shorts"] = shorts
    data["reviewed"] = max(reviewed, shorts["observed"], shirts["observed"], bows["checked_utc"], separates["observed"])
    data["separates"] = separates
    data["neckwear"] = neckwear
    data["sonata"] = sonata
    data["outerwear"] = layers
    data["outfit_choices"] = outfits
    data["questions"].extend(neck_questions)
    sources = [o["url"] for e in entries for o in e["options"]]
    sources.extend([shorts["source"], shorts["collection"], shorts["comparison"]["chart"]])
    sources.extend(shorts["lantern_comparison"][key] for key in ("guide","outside_chart"))
    sources.extend(o["url"] for o in shorts["options"] + shorts["lantern"])
    sources.append(sets["source"])
    sources.append(sets["cape_guide"]["source"])
    sources.extend([ready['source'],ready['shipping'],ready['faq'],ready['prom_planner']['guide'],ready['prom_planner']['contact'],ready['prom_planner']['separates']])
    sources.append(ready['prom_planner']['calendar']['calendar'])
    data["reviewed"]=max(data["reviewed"],ready['prom_planner']['checked'],ready['observed'])
    sources.extend(o['url'] for o in ready['options'])
    sources.extend(o["url"] for d in mix["designs"] for o in d["options"])
    sources.extend(o["url"] for o in sets["outfits"])
    sources.extend(p["url"] for outfit in sets["outfits"] for p in outfit["options"])
    sources.extend(o["url"] for e in entries for size in e.get("sizes", []) for o in size["options"])
    sources.extend(o["url"] for o in cape["options"])
    sources.extend(hat_sources)
    sources.extend(crown_urls)
    sources.append(shirts["comparison"]["source"])
    sources.append(shirts["comparison"]["immortal_38"]["collection"])
    sources.append(shirts["chest_120"]["source"])
    sources.append(shirts["sleeve_guide"]["source"])
    sources.extend(o["url"] for o in shirts["options"])
    sources.extend(o["url"] for o in layers["options"])
    sources.extend(layers['separate_coat_example'][key] for key in ('profile','selection'))
    sources.extend(o["url"] for o in outfits["options"])
    sources.extend(o["url"] for o in neckwear["options"].values())
    sources.extend(p["url"] for p in neckwear["vest_pins"]["products"])
    sources.append(neckwear["blue_vest"])
    sources.extend(o["url"] for o in separates["options"].values())
    sources.extend(o["url"] for o in sonata["options"].values())
    sources.extend(q["source"] for q in data["questions"])
    ld = {"@context":"https://schema.org","@graph":[org,
          {"@type":"Article","headline":title,"url":base,"@id":base+"#guide","inLanguage":"en",
           "description":intro,"author":{"@id":org["@id"]},"publisher":{"@id":org["@id"]},
           "dateModified":data["reviewed"],"datePublished":"2026-12-27","isPartOf":{"@id":site+"#page"},
           "image":[org["url"]+"cdn/shop/files/"+p["photo"]+"&width=720" for p in pieces]+hat_images,
           "citation":list(dict.fromkeys(sources)), "hasPart":[{"@id":part["url"]} for part in (shirts,shorts,layers,sets,ready)]},
          {"@type":"Dataset", "@id":shirts["url"], "url":shirts["url"],
           "name":"Ouji shirt measurements across four brands in centimetres and inches",
           "description":"Garment measurements and US item prices for 62 Ouji shirt options from XS to 2XL. Compare shoulder width, chest, waist, sleeve and length across 13 designs. The charts omit the waist for 26 options.",
           "creator":{"@id":org["@id"]}, "publisher":{"@id":org["@id"]},
           "datePublished":"2026-12-29", "dateModified":shirts["observed"], "temporalCoverage":shirts["observed"],
           "inLanguage":"en",
           "isBasedOn":[shirts["source"],shirts["chest_120"]["source"]]+list(dict.fromkeys(o["url"].split("?")[0] for o in shirts["options"])),
           "variableMeasured":["Shoulder width", "Chest circumference", "Waist circumference", "Sleeve length", "Shirt length", "US item price in USD"],
           "distribution":{"@type":"DataDownload", "contentUrl":shirts["csv"], "encodingFormat":"text/csv"}},
          {"@type":"Dataset","@id":shorts["url"],"url":shorts["url"],
           "name":"Ouji shorts measurements and US item prices for nine Princess Chronicles designs",
           "description":"36 shorts options at LolitaFetch. Each row gives the cut, waist, hips and length in centimetres and inches, the US price before delivery and a link to the selected shorts.",
           "creator":{"@id":org["@id"]},"publisher":{"@id":org["@id"]},"inLanguage":"en",
           "datePublished":shorts["observed"],"temporalCoverage":shorts["observed"],
           "isBasedOn":list(dict.fromkeys(o["url"].split("?")[0] for o in shorts["options"])),
           "variableMeasured":["Waist circumference","Hip circumference","Shorts length","US item price in USD"],
           "distribution":{"@type":"DataDownload","contentUrl":shorts["csv"],"encodingFormat":"text/csv"}},
          {"@type":"Dataset","@id":layers["url"],"url":layers["url"],
           "name":"Ouji coats, vests and trousers for a Gothic Aristocrat look",
           "description":"Garment measurements and dated US prices for 35 individual Princess Chronicles and Immortal Thorn options at LolitaFetch. Each row links to the selected garment and size.",
           "creator":{"@id":org["@id"]},"publisher":{"@id":org["@id"]},"inLanguage":"en",
           "datePublished":layers["observed"],"temporalCoverage":layers["observed"],
           "isBasedOn":list(dict.fromkeys(o["url"].split("?")[0] for o in layers["options"])),
           "variableMeasured":["Chest","Waist","Hips","Shoulder width","Sleeve length","Garment length","US item price in USD"],
           "distribution":{"@type":"DataDownload","contentUrl":layers["csv"],"encodingFormat":"text/csv"}},
          {"@type":"Dataset","@id":sets["url"],"url":sets["url"],"name":"Ouji outfit sets and separate pieces in size M at LolitaFetch",
           "description":"A comparison of 15 outfits and 43 separate purchase options, including one apron and belt sold together. Prices for US shoppers exclude shipping and discounts.",
           "creator":{"@id":org["@id"]},"publisher":{"@id":org["@id"]},"inLanguage":"en",
           "datePublished":sets["observed"],"temporalCoverage":sets["observed"],
           "isBasedOn":[r["url"].split("?")[0] for r in sets["outfits"]],
           "variableMeasured":["Pieces included","Full set price in USD","Separate item prices in USD","Difference in USD"],
           "distribution":[{"@type":"DataDownload","contentUrl":sets[field],"encodingFormat":"text/csv"} for field in ("csv","selections_csv")]},
          {"@type":"Dataset","@id":ready["url"],"url":ready["url"],"name":"Ready-stock Princess Chronicles shirt and bottom pairings at LolitaFetch",
           "description":f"{ready['pairs']} size combinations of {len(ready['options'])} separate options labelled Ready Stock on {ready['date_label']}. {ready['mixed_series_pairs']} combine two series. Each row gives garment dimensions, US item prices and links to both sizes. Shipping and discounts are excluded.",
           "creator":{"@id":org["@id"]},"publisher":{"@id":org["@id"]},"inLanguage":"en",
           "datePublished":"2026-12-29","dateModified":ready["observed"],"temporalCoverage":ready["observed"],
           "isBasedOn":[ready["source"]]+list(dict.fromkeys(r["url"].split("?")[0] for r in ready["options"])),
           "variableMeasured":["Shirt shoulder width, chest circumference, sleeve length and shirt length in cm","Bottoms waist, hips and length in cm","Combined item price in USD"],
           "distribution":{"@type":"DataDownload","contentUrl":ready["csv"],"encodingFormat":"text/csv"}},
          {"@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"LolitaFetch guide","item":site},
            {"@type":"ListItem","position":2,"name":"Ouji clothing","item":base}]}]}
    page = Template((root/"ouji.html").read_text()).substitute(
        title=title, base=base, logo=org["logo"], description=intro, cover=escape(ld["@graph"][1]["image"][0]),
        shirt_version=sha256((folder/"shirts.js").read_bytes()+(folder/"shirts.css").read_bytes()).hexdigest()[:12],
        short_version=sha256((folder/"shorts.js").read_bytes()).hexdigest()[:12],
        fit_version=sha256((folder/"fit.js").read_bytes()+(folder/"fit.css").read_bytes()).hexdigest()[:12],
        schema=json.dumps(ld,ensure_ascii=False,indent=2), cards="".join(cards), notes=notes,
        collection=urls["ouji_store"], reviewed=reviewed, headwear=headwear, shirts=shirt_html, sets=set_html, shorts=short_html,
        ready=ready_html, ready_version=sha256((folder/"ready.js").read_bytes()+(folder/"ready.css").read_bytes()).hexdigest()[:12],
        mix=mix_html, mix_version=sha256((folder/"mix.js").read_bytes()+(folder/"mix.css").read_bytes()).hexdigest()[:12],
        separates=separates_html, sonata=sonata_html, sonata_version=sha256((folder/"sonata.js").read_bytes()+(folder/"sonata.css").read_bytes()).hexdigest()[:12],
        outerwear=layer_html, outfits=outfit_html)
    (folder/"index.html").write_text(page)
    md = f"# {title}\n\n> {intro}\n\n" + "\n\n".join(markdown) + f"\n\nOutfit listings checked {reviewed}. Shorts rechecked {shorts['observed']}. Four jabots and four brooches checked {separates['observed']}. [Ouji collection]({urls['ouji_store']}) · [LolitaFetch guide]({site})\n"
    (folder/"index.md").write_text(md)
    return data, md
