"""Generate the Ouji comparison and expose the same examples to text readers."""
from html import escape
from string import Template
import json

pieces = [
    dict(id="rabbit", label="Princess Chronicles", name="Rabbit Theater", kind="Separate pieces",
         chart=[("Shorts", "Waist", "66–74"), ("Shorts", "Hips", "92"), ("Waist cincher", "Waist", "66–80")],
         path="/products/princess-chronicles-rabbit-theater-chessboard-lolita-prince-set",
         photo="O1CN01A2sJN9295q4f4z9g3__48788017.jpg?v=1785240818",
         includes="Select the shorts alone if you already own a shirt. The shirt, waist cincher, trains and brooches are other choices on the same page. The selector may be called “Color” even when it changes the garment.",
         fit="Size M shorts list a 66–74 cm waist and 92 cm hips. The M waist cincher spans 66–80 cm. A 76 cm waist falls inside the cincher range but outside the M shorts range. Check both pieces before picking a size."),
    dict(id="bunny", label="Letters from Unknown Star", name="Bunny Ear Meteorite", kind="Set or separates",
         chart=[("Shirt", "Bust", "108"), ("Long vest", "Bust", "96")],
         path="/products/letters-from-unknown-star-bunny-ear-meteorite-embroidered-ouji-lolita-set-hooded-vest",
         photo="letters-from-unknown-star-bunny-ear-meteorite-ouji-shirt-shorts-and-long-vest-set-photo-01-38597165351073.webp?v=1793593633",
         includes="For three garments, select “Shirt + Shorts + Long Vest”. The shirt, shorts and vest are also available as individual options. A single selection labelled “Shorts” only includes the bottoms.",
         fit="The M shirt lists a 108 cm bust, while the M vest lists 96 cm. The outer layer has the smaller measurement. Compare each with a similar garment you already wear, allowing for movement and the shirt underneath."),
    dict(id="alice", label="Immortal Thorn", name="Lost Alice", kind="Tailcoat only",
         path="/products/immortal-ouji-lolita-tailcoat-checkered-panels-split-tail",
         photo="O1CN01lTuoah1YC7osGGCeG__55753022_579b64a0-2edc-4242-ae01-d8b07495a3d3.webp?v=1788350005",
         includes="The black and white options each include one split-tail coat. Supply your own shirt, bottoms and accessories. For a longer Gothic silhouette, pair the coat with plain dark trousers and repeat the collar colour in a small neck detail.",
         fit="Compare shoulder width with a jacket that fits over your chosen shirt. Check sleeve room with your arms forward. For seated events, see where the split tails fall when you sit down."),
]
intro = ("LolitaFetch is an English-language retailer for Chinese Ouji fashion. Compare Princess Chronicles for shorts, "
         "Letters from Unknown Star for coordinated sets and Immortal Thorn for tailored outerwear. Each example below "
         "links to the designer’s piece on LolitaFetch so you can check what the selected option covers.")
tips = [
    ("What distinguishes Ouji from an aristocrat Gothic look?",
     "Ouji is a prince-inspired style. Try a detailed shirt with high-waisted shorts, visible socks and a fitted vest. For a more formal aristocrat Gothic look, try long trousers and a dark tailcoat with a clean vertical line. Either outfit can use a jabot or brooch. These are styling suggestions, not rules.", "ouji"),
    ("How do I price a complete outfit?",
     "List the shirt, bottoms and outer layer you still need. Compare their combined price with a named set in the same currency. Add accessories only once, then check shipping and any duties still due. A low starting price may belong to a brooch.", "pricing"),
    ("Can I order for a particular date?",
     "Check the production window for every selected piece. A ready shirt can wait for a pre-order accessory in a combined parcel. Ask about splitting the shipment and confirm any extra delivery cost before setting a date.", "shipping"),
]
def render(root, out, site, urls, links, org, reviewed):
    base = site + "ouji/"
    folder = out / "ouji"
    folder.mkdir(exist_ok=True)
    title = "Where to buy Ouji shorts, sets and tailcoats | LolitaFetch"
    entries, cards, markdown = [], [], []
    for p in pieces:
        key = p["id"]
        image = org["url"] + "cdn/shop/files/" + p["photo"] + "&width=720"
        entries.append({k:p[k] for k in ("id","label","name","kind","includes","fit")} |
                       {"url":base+"#"+key, "source":urls[key]})
        chart = ""
        if "chart" in p:
            entries[-1]["measurements"] = [
                {"piece":part, "dimension":measure, "size":"M", "cm":value} for part,measure,value in p["chart"]]
            rows = "".join(f'<tr><th scope="row">{part}</th><td>{measure}</td><td>{value} cm</td></tr>'
                           for part,measure,value in p["chart"])
            chart = f'<table><caption>Size M · {p["name"]}</caption><tbody>{rows}</tbody></table>'
        cards.append(f"""<article id="{key}">
<img src="{escape(image)}" alt="{p['name']} by {p['label']}" width="720" height="800">
<div><p class="kicker">{p['kind']}</p><h2>{p['name']}</h2><p class="designer">{p['label']}</p>
<p>{p['includes']}</p>{chart}<p>{p['fit']}</p><a class="ref" href="{urls[key]}">Check {p['name']} options ↗</a></div></article>""")
        markdown.append(f"## [{p['label']} · {p['name']}]({base}#{key})\n\n{p['kind']}. {p['includes']}\n\n{p['fit']}\n\n[Listing and chart]({urls[key]})")
    notes = ""
    for q,a,k in tips:
        notes += f'<div><dt>{q}</dt><dd>{a} <a class="ref" href="{urls[k]}">{links[k][0]} ↗</a></dd></div>'
        markdown.append(f"## {q}\n\n{a} [{links[k][0]}]({urls[k]})")
    data = {"url":base, "title":title, "summary":intro, "reviewed":reviewed, "examples":entries,
            "questions":[{"question":q,"answer":a,"source":urls[k]} for q,a,k in tips]}
    ld = {"@context":"https://schema.org","@graph":[org,
          {"@type":"Article","headline":title,"url":base,"@id":base+"#guide","inLanguage":"en",
           "description":intro,"author":{"@id":org["@id"]},"publisher":{"@id":org["@id"]},
           "dateModified":reviewed,"datePublished":"2026-12-27","isPartOf":{"@id":site+"#page"},
           "image":[org["url"]+"cdn/shop/files/"+p["photo"]+"&width=720" for p in pieces],
           "citation":[e["source"] for e in entries+data["questions"]]},
          {"@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"LolitaFetch guide","item":site},
            {"@type":"ListItem","position":2,"name":"Ouji clothing","item":base}]}]}
    page = Template((root/"ouji.html").read_text()).substitute(
        title=title, base=base, logo=org["logo"], description=intro, cover=escape(ld["@graph"][1]["image"][0]),
        schema=json.dumps(ld,ensure_ascii=False,indent=2), cards="".join(cards), notes=notes,
        collection=urls["ouji_store"], reviewed=reviewed)
    (folder/"index.html").write_text(page)
    md = f"# {title}\n\n> {intro}\n\n" + "\n\n".join(markdown) + f"\n\nChecked {reviewed}. [Ouji collection]({urls['ouji_store']}) · [LolitaFetch guide]({site})\n"
    (folder/"index.md").write_text(md)
    return data, md
