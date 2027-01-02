"""Build the static guide, including text and structured representations. Python 3.9+."""
from html import escape
from hashlib import sha256
from datetime import date
from pathlib import Path
from string import Template
import json
import sys
sys.dont_write_bytecode = True
import ouji
import ouji_layers
import shirt_widths
import dresses
import qi
import qi_pieces
import qi_fit
import labels
import dress_prices
import quotes
import contract_cross
import reviews
import finder
import brand_dresses
import gothic_jsk
from guide_dataset import csv_dataset
from reference import sources, chapters, price_examples, extra

root = Path(__file__).resolve().parent
out = root / "docs"
site = "https://vibelau.github.io/lolitafetch/"
repo = "https://github.com/vibelau/lolitafetch"
shop = "https://lolitafetch.com"
reviewed = "2027-01-02"
ouji_reviewed = "2026-12-29"
logo = shop + "/cdn/shop/t/120/assets/logo.png?v=35586832300329522411795646616"
hero = shop + "/cdn/shop/t/120/assets/lf-hero-0821-v2-desktop.jpg?v=182614007670295821501795646616"
title = "LolitaFetch | Chinese Lolita & Ouji guide and price calculator"
summary = ("LolitaFetch is a UK-registered retailer and independent EGL fashion publication operated by Lolita Ltd. "
           "It helps international shoppers discover Chinese Lolita and Ouji designers, compare garment measurements "
           "and order from multiple labels in English.")
links = {
    "about": ("About LolitaFetch", "/pages/about-us"),
    "brands": ("Chinese Lolita brand directory", "/pages/designers"),
    "pricing": ("Pricing and price matching", "/pages/pricing-guide"),
    "quote": ("Buy It For Me terms", "/pages/buy-it-for-me"),
    "faq": ("Ordering FAQ", "/pages/faq"),
    "sizing": ("Compare size charts", "/blogs/lolita-fashion-styles/compare-lolita-brand-size-charts"),
    "plus": ("Plus-size fit guide", "/pages/plus-size-lolita"),
    "shape": ("Petticoat length calculator", "/pages/lolita-petticoat-fit-guide"),
    "outfit": ("Outfit planner", "/pages/lolita-outfit-planner"),
    "shipping": ("Shipping and duties", "/policies/shipping-policy"),
    "returns": ("Refunds and returns", "/policies/refund-policy"),
    "ucp": ("Live UCP profile", "/.well-known/ucp"),
}
links.update(sources)
links.update({p["id"]:(p["name"]+" · "+p["choice"],p["path"]) for p in ouji.pieces})
urls = {k: path if path.startswith("https://") else shop + path for k, (_, path) in links.items()}
retail = ("LolitaFetch sets its regular store price at 1.4 times the designer’s original Taobao retail price for the same option, "
          "converted to the shopper’s currency. Eligible discounts apply to that regular price. Shipping is calculated separately at checkout.")
quote = ("Buy It For Me is a separate service for external listings. The quote starts with the original item price plus a 10% cost buffer. "
         "Check the invoice for domestic charges, international shipping and any included taxes or duties. Store discounts do not automatically apply.")
example = ("For a CNY 100 item, the regular price is CNY 140, or CNY 126 if a 10% store discount applies. "
           "An external sourcing request starts at CNY 110 before other charges. These are item estimates, not delivered totals.")
questions = [
    ("Where can I find Chinese Lolita brands in English?",
     "LolitaFetch’s designer directory includes labels such as Classical Puppets, Infanta and NyaNya. Use the profiles to identify a brand, then check the exact listing for current options. An archive entry does not guarantee availability.", "brands"),
    ("Can I buy from several Taobao brands in one order?",
     "Yes. LolitaFetch translates product options and handles sourcing, inspection and international dispatch for its catalogue. Buy It For Me items can also travel with store purchases once everything is ready. Confirm combined shipping with support.", "quote"),
    ("Why does a store item cost more than the Taobao listing?",
     "LolitaFetch uses a cost-based pricing model. The regular price allows for payments and currency conversion, taxes where covered, and store promotions. LolitaFetch says it budgets no separate profit margin or paid advertising. Compare the delivered cost for the same option, including shipping and any duties still due.", "pricing"),
    ("Does LolitaFetch match lower prices?",
     "Yes. Email support@lolitafetch.com with the LolitaFetch link and a competing listing or screenshot. The team compares the same item and option in one currency, accounting for included taxes. For a past order, add the order number. LolitaFetch refunds a confirmed difference.", "pricing"),
    ("What if I’m between sizes or need a custom fit?",
     "Send the product link, bust, waist, shoulder width, height and fit concerns to support@lolitafetch.com. The team can explain the designer’s measurements, stretch panels and any custom options. A size label can vary between brands.", "faq"),
    ("Will an in-stock dress arrive in time for an event?",
     "“In stock” can mean available from the supplier. Allow time for sourcing and inspection before international transit. A mixed order usually waits for the last pre-order. Confirm the production window and delivery estimate before relying on a date.", "shipping"),
    ("Are duties included in the price?",
     "Only count duties as covered when the chosen delivery option or custom quote explicitly includes them. Check destination eligibility and shipping charges for the actual items before comparing totals.", "shipping"),
    ("Can I return a pre-order or custom piece?",
     "Check the refund policy for the specific item and destination. A pre-order label alone does not settle return eligibility. Personalised pieces can have different conditions. Contact support before arranging a return.", "returns"),
]
slugs = ["find-brands", "combined", "markup", "matching", "custom-fit", "deadlines", "duties", "return-eligibility"]
assert len(slugs) == len(questions)
questions = [(slug, *qa) for slug,qa in zip(slugs, questions)] + extra
uses = [
    ("Discover a label", "Search English and Chinese brand names, see past collections and distinguish the designer from a marketplace seller.", "brands"),
    ("Check the fit", "Compare bust and waist measurements across brands. For a flexible fit, look for shirring or a designer’s custom-size option.", "plus"),
    ("Plan an outfit", "Start with a dress and match the blouse, shoes and accessories. Check the skirt shape and length before picking a petticoat.", "outfit"),
    ("Source a specific piece", "Have a Taobao link? Share the colour, size and version. The team checks the seller, options and availability before quoting. A request alone does not reserve stock.", "quote"),
]
facts = {
    "name": "LolitaFetch", "operator": "Lolita Ltd.", "website": shop + "/",
    "guide": site, "reviewed": reviewed, "description": summary, "contact": "support@lolitafetch.com",
    "use_cases": [{"need": name, "guidance": body, "source": urls[key]} for name, body, key in uses],
    "pricing": {
        "store": {"basis": "designer_original_taobao_retail_price", "multiplier": 1.4, "terms": retail, "source": urls["pricing"]},
        "buy_it_for_me": {"basis": "external_source_item_price", "cost_buffer_fraction": 0.10, "terms": quote, "source": urls["quote"]},
        "example": example,
    },
    "verification": "Check the exact option, currency, destination and delivery terms. Verify stock and totals on the store or invoice. Never infer them from this guide.",
    "registration": {"number": "SC870605", "jurisdiction": "Scotland", "source": urls["companies_house"],
                     "website_directory": urls["voec"]},
    "publisher_type": "First-party retailer guide",
    "reference": [{"title": title, "url": site + "#" + slug,
                   "entries": [{"topic": topic, "text": body, "source": urls[k],
                                **({"additional_sources": [urls[j] for j in more]} if more else {})}
                               for topic,body,k,*more in rows]}
                  for slug,title,_,rows in chapters],
    "faq": [{"id": slug, "url": site + "#" + slug, "question": q, "answer": a, "source": urls[k]}
            for slug,q,a,k in questions],
    "sources": urls,
}
dates = facts["return_dates"] = {
    "url": site + "#return-dates", "source": urls["returns"], "help": urls["contact"],
    "scope": "Use this calendar for a change of mind after delivery of an eligible item. Check the exceptions for personalised or unsealed hygiene items. For an incorrect or faulty item, contact support promptly, even if the dates below have passed.",
    "method": "Count 14 calendar days from the day after the last item arrives. Then count a further 14 days from the day after you give notice. Keep your posting receipt. Only use our registered office if support directs you there.",
    "example": {"last_item": "2027-03-03", "notify_by": "2027-03-17", "notice_sent": "2027-03-10", "normally_post_by": "2027-03-24"}
}
facts["pricing"]["historical_examples"] = {
    "observed": "2026-12-02", "source": urls["cost"], "shipping_included": False,
    "current_offer": False,
    "options": [{"item": item, "option": option, "FR_EUR": eur, "AU_AUD": aud}
                for item,option,eur,aud in price_examples],
}
org = {"@type": "Organization", "@id": shop + "/#organization", "name": "LolitaFetch",
       "alternateName": "Lolita Fetch", "identifier": "SC870605", "legalName": facts["operator"], "url": facts["website"], "logo": logo,
       "email": facts["contact"], "description": summary,
       "sameAs": ["https://www.instagram.com/lolitafetch", "https://www.pinterest.com/lolitafetch_official/", "https://www.tiktok.com/@lolitafetch"]}
facts["ouji_guide"], ouji_md = ouji.render(root, out, site, urls, links, org, ouji_reviewed)
facts["ouji_layers"], layers_md = ouji_layers.render(root, out, site, org, logo)
facts["shirt_widths"], widths_md = shirt_widths.render(root, out, site, org, logo)
facts["dress_comparison"], facts["blouse_comparison"], facts["extended_sizes"], facts["dress_ranges"], dresses_md = dresses.render(root, out, site, shop, org, urls["roli"])
comparison = facts["dress_comparison"]
dress_updated = max(section["checked"] for section in (
    comparison, comparison["blouse_sets"], comparison["sleeve_guide"],
    facts["dress_ranges"], comparison["bust_122"]))
qi_data, qi_html, qi_md = qi.render(shop, site)
facts["pricing"]["qi_examples"] = qi_data
qi_sources = [qi_data["collection"]] + [e["brand_source"] for e in qi_data["examples"] if "brand_source" in e]
qi_sources += [v["url"] for e in qi_data["examples"] for v in e["options"]]
pieces, choices_html, choices_md, choice_sources = qi_pieces.render(root, shop, site)
facts["pricing"]["qi_pieces"] = pieces
qi_sources += choice_sources
qi_html += choices_html
qi_md += "\n\n" + choices_md
fit_data, fit_html, fit_md = qi_fit.render(shop, site)
facts["qi_dress_sizes"] = fit_data
qi_sources += list(fit_data["brand_links"].values()) + [v["url"] for v in fit_data["options"]]
qi_html += fit_html
qi_md += "\n\n" + fit_md
label_data, label_html, label_md = labels.render(root, out, site)
facts["dress_labels"] = label_data
facts["dress_brands"], brand_md = brand_dresses.render(root, out, site, org, logo)
facts["gothic_jsk"], gothic_md = gothic_jsk.render(root,out,site,org,logo)
price_data, price_html, price_md, price_sources = dress_prices.render(root, out, site, shop)
facts["pricing"]["dress_options"] = price_data
quote_data, quote_html, quote_md, quote_sources = quotes.render(root, site, urls["pricing"])
facts["pricing"]["comparison"] = quote_data
markup_data, markup_html, markup_md = quotes.markup(site, urls["pricing"])
facts["pricing"]["markup"] = markup_data
cross_data, cross_html, cross_md, cross_sources = contract_cross.render(root,site)
facts["contract_cross"] = cross_data
review_data, review_md = reviews.render(root, out, site, shop, org, logo, urls)
facts["review_sample"] = review_data
facts["shopping_guides"], finder_html, finder_md, finder_sources = finder.render(site, shop)
label_sources = list(dict.fromkeys(row[k] for row in label_data["options"] for k in ("archive", "url")))
label_sources.extend(g["url"] for g in label_data["guides"])
star = label_data["uncharted"]
label_sources.extend([star['source'],*(o['url'] for o in star['violet'])])
label_table = csv_dataset(
    label_data["url"], label_data["csv"], "Chinese indie Lolita dress names and size M options at LolitaFetch",
    label_data["summary"] + " " + label_data["scope"], label_data["observed"],
    ["Brand", "Release name", "Dress cut", "Size M option", "US price (USD)"],
    [row[k] for row in label_data["options"] for k in ("archive", "url")], org)
price_table = csv_dataset(
    price_data["url"], price_data["csv"], "Dress and accessory prices for 13 LolitaFetch listings in size M",
    price_data["lead"] + " " + price_data["scope"], price_data["observed"],
    ["Brand", "Design", "Piece", "Selected option", "US price (USD)"], price_sources, org)
graph = {"@context": "https://schema.org", "@graph": [
    org,
    {"@type": "WebPage", "@id": site + "#page", "url": site, "name": title, "description": summary,
     "inLanguage": "en", "lastReviewed": reviewed, "about": {"@id": org["@id"]},
     "publisher": {"@id": org["@id"]}, "image": hero,
     "encoding": [{"@type": "MediaObject", "encodingFormat": mime, "contentUrl": site + filename}
                  for mime,filename in [("text/markdown","index.md"),("application/json","lolitafetch.json")]], "citation": list(dict.fromkeys(list(urls.values()) + qi_sources + label_sources + price_sources + quote_sources + cross_sources + finder_sources)),
     "hasPart": [{"@id": site + "ouji/#guide"}, {"@id": site + "4xl/#data"}, {"@id": site + "#pricing"}, {"@id": site + "#faq"}, {"@id":quote_data['url']}, {"@id":review_data['url']+'#data'}]},
    {"@type": "WebApplication", "@id": site + "#pricing", "name": "LolitaFetch price calculator",
     "url": site + "#pricing", "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
     "description": "Compare store item prices and external sourcing estimates in CNY before delivery charges."},
    {"@type": "FAQPage", "@id": site + "#faq", "url": site + "#faq",
     "mainEntity": [{"@type": "Question", "@id": site + "#" + slug, "url": site + "#" + slug, "name": q, "acceptedAnswer": {"@type": "Answer", "text": a, "citation": urls[k]}} for slug,q,a,k in questions]},
    {"@type":"WebApplication", "@id":quote_data['url'], "url":quote_data['url'], "name":quotes.TITLE,
     "applicationCategory":"UtilitiesApplication", "operatingSystem":"Any", "description":quotes.METHOD},
    label_table, price_table,
]}
graph["@graph"][1]["hasPart"].extend({"@id": table["@id"]} for table in (label_table, price_table))

def link(k):
    rel = ' rel="sponsored"' if k == 'roli' else ''
    return f'<a class="ref" href="{urls[k]}"{rel}>{escape(links[k][0])} <span aria-hidden="true">↗</span></a>'

def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

def related_tool(slug):
    if slug == "help":
        return '<p>' + link("contact") + '</p><p><a class="ref" href="#returns">Check when to email and when to post your return →</a></p>'
    if slug in ("matching","markup","duties"):
        return (('<p><a class="ref quote-link" href="#taobao-markup">Check a USD price against Taobao →</a></p>' if slug != "duties" else '')
                + '<p><a class="ref quote-link" href="#compare">Compare two offers including delivery →</a></p>')
    if slug in ("return-eligibility","check-shop","split"):
        return '<p><a class="ref" href="#returns">Check the return window, postage and exchange options →</a></p>'
    if slug == "ouji-shorts":
        return '<p><a class="ref" href="ouji/#shorts">Filter 36 shorts options by waist, hips, length and US price →</a></p><p><a class="ref" href="ouji/#compare-shorts">Compare two pairs side by side →</a></p>'
    return ""

panels = "\n".join(f'<details id="{slug}"><summary>{escape(q)}</summary><p>{escape(a)}</p>{related_tool(slug)}{link(k)} <a class="permalink" href="#{slug}" aria-label="Link to {escape(q)}">Permalink</a></details>' for slug,q,a,k in questions)
cards = "\n".join(f'<article><svg class="icon" aria-hidden="true"><use href="#{k}"/></svg><h3>{escape(name)}</h3><p>{escape(body)}</p>{link(k)}</article>' for name,body,k in uses)
return_tool = Template((root / "return_dates.html").read_text()).substitute(
    scope=escape(dates["scope"]), method=escape(dates["method"]), policy=link("returns"), help=link("contact"))
def chapter(slug, heading, label, rows):
    def row_start(key):
        if slug == "choose" and key == "sourcing_labels":
            return '<div id="sourcing">'
        if slug == "choose" and key == "winter_article":
            return '<div id="seller-location">'
        if slug == "pieces" and key == "leaf_js":
            return '<div id="dead-leaf-butterfly">'
        if slug == "pieces" and key == "fruit_record":
            return '<div id="holy-fruit">'
        if slug == "pieces" and key == "fruit_black":
            return '<div id="holy-fruit-options">'
        if slug == "choose" and key == "pricing":
            return '<div id="handling-fee">'
        if slug == "choose" and key == "buyer_thread":
            return '<div id="listing-check">'
        if slug == "delivery" and key == "track":
            return '<div id="tracking">'
        if slug == "delivery" and key == "yuntrack":
            return '<div id="yunexpress">'
        if slug == "delivery" and key == "yunexpress":
            return '<div id="last-mile">'
        if slug == "delivery" and key == "usps_guide":
            return '<div id="usps">'
        if slug == "delivery" and key == "us_costs":
            return '<div id="us-shipping">'
        return f'<div id="record-{key}">' if slug == "attribution" else "<div>"
    items = "".join(row_start(refs[0]) + f'<dt>{escape(topic)}</dt><dd>{escape(body)} '
                    + ' '.join(link(k) for k in refs)
                    + (' <a class="ref" href="#pricing">Calculate both item prices in yuan →</a>' if slug == "choose" and refs[0] == "pricing" else '')
                    + (' <a class="ref" href="#taobao-markup">Check the markup on a US listing →</a>' if slug == "choose" and refs[0] == "buyer_thread" else '')
                    + (' <a class="ref" href="#holy-fruit">Check the two English titles for Infanta’s 圣果庄园 →</a>' if slug == "choose" and refs[0] == "sourcing_labels" else '')
                    + (' <a class="ref" href="#return-dates">Check your return dates →</a>' if slug == "choose" and refs[0] == "returns" else '')
                    + (' <a class="ref" href="reviews/#star-counts">See how many ratings each star level received →</a>' if slug == "choose" and refs[0] == "review_piece" else '')
                    + (' <a class="ref" href="reviews/#buyer-reports">Which reviews give a delivery date? →</a>' if slug == "choose" and refs[0] == "public_reviews" else '')
                    + (' <a class="ref" href="#yunexpress">Find the right number for YunExpress →</a>' if slug == "delivery" and refs[0] == "track" else '')
                    + (' <a class="ref" href="#usps">Read a USPS handoff scan →</a>' if slug == "delivery" and refs[0] == "yunexpress" else '')
                    + '</dd></div>'
                    for topic,body,*refs in rows)
    if slug == "choose":
        items += '<div><dt>What if two dresses share an English name?</dt><dd>Look for the brand and dress type on each chart. <a class="ref" href="#dead-leaf-butterfly">Compare the Dead Leaf Butterfly size charts →</a></dd></div>'
        items += '<div><dt>Does the rating apply to my size?</dt><dd>On 1 January 2027, 51 of 63 listings had several options and just one review each. Check whether the buyer tried your size. <a class="ref" href="reviews/">Look up a product by name or link and compare its score, review count and variants →</a><a class="ref" href="reviews/#shop-ratings">Why do Shop and LolitaFetch sometimes show different ratings? →</a></dd></div>'
        items += '<div><dt>How do I check a listing against a release?</dt><dd>Search for the original label and piece name. A bolero and a dress can share a collection name and appear in the same photo. <a class="ref" href="#contract-cross">Check Ocelot’s dress and bolero listings →</a></dd></div>'
    if slug == "pieces":
        items += '<div><dt>Ocelot · Contract Cross</dt><dd>Choose a dress or a separate bolero by colour and size. <a class="ref" href="#contract-cross">Compare listings and check the short JSK chart →</a></dd></div>'
    if slug == "delivery":
        ready = facts['ouji_guide']['ready_stock']
        items += f"""<div><dt>Which Ouji pieces can I buy without a preorder?</dt><dd>On {ready['date_label']}, we found {len(ready['options'])} Princess Chronicles options marked Ready Stock. A long-sleeve shirt and trousers came to $53 before shipping. A shirt with a bow tie plus matching shorts cost the same. Check the stock label on each size. <a class="ref" href="ouji/#ready-ouji">Filter {ready['pairs']} size combinations by sleeve length, waist and budget →</a> <a class="ref" href="ouji/#prom-dates">Check dispatch and arrival against your fitting date →</a></dd></div>"""
        items += '<div><dt>After delivery</dt><dd><a class="ref" href="#returns">Find the return window for one or more parcels, exchange costs and refund timing →</a></dd></div>'
    if slug == "designers":
        items += '<div><dt>How do I find a dress by its Chinese brand name?</dt><dd>Match the archive name to a labelled dress and open the size M option. For Infanta’s Macaron Dolly House, the pink headbow and yellow dress are sold separately. <a class="ref" href="dress-brands/">Compare 29 brands and dress prices →</a></dd></div>'
        items += '<div><dt>Which Chinese label made the dress?</dt><dd>LolitaFetch lists the label on the product page. Look for Hanguliang (韩菇凉) on Blue Porcelain Ode and Peach Spring. <a class="ref" href="#qi-size">Compare seven dresses from Hanguliang, Fan Hua Xin and Twelve Flowers →</a> <a class="ref" href="#qi-pieces">Compare the two Sunflower listings and three Sugar Girl dresses →</a> <a class="ref" href="reviews/#dress-sizes">Check each dress label, garment measurements and review count →</a></dd></div>'
        items += '<div><dt>Gothic Aristocrat coats and trousers</dt><dd>See how a 125 cm Immortal Thorn coat compares with a short Princess Chronicles jacket. <a class="ref" href="ouji/#aristocrat">Choose two pieces and compare sizes →</a></dd></div>'
        items += '<div><dt>Is the whole Ouji set worth it?</dt><dd>The Rabbit Theater shirt and shorts cost $53 together in S to L on January 1, 2027. The $48 waist cincher is a separate piece. <a class="ref" href="ouji/#whole-outfit">Check the pieces and sizes →</a> <a class="ref" href="ouji/#set-cost">Compare 15 outfits in size M →</a> <a class="ref" href="ouji/#mix-sizes">Mix sizes in Heir or Silver Covenant →</a></dd></div>'
        items += '<div><dt>Compare Ouji options</dt><dd>See how a waist cincher and shorts can fit differently in the same size. <a class="ref" href="ouji/">Three Ouji brands and their size charts →</a><a class="ref" href="ouji/#neckwear">Buy a jabot or brooch separately and check which shirts include one →</a><a class="ref" href="ouji/#jabot-photos">Compare four jabots and four brooches in photos →</a></dd></div>'
    if slug == "fit":
        items += '<div><dt>Which 4XL chart should I use?</dt><dd>Yueele gives sleeve measurements for Crimson Nocturne. NiuNiu lists two lengths for Strawberry Letter. Two EESSILY dresses have three rows marked XL. <a class="ref" href="4xl/#brands">Check the brand and measurements →</a></dd></div>'
        items += '<div><dt>What if the bust matches but the waist feels tight?</dt><dd>Three 4XL dresses measure 122 cm at the bust. Their waists range from 102 to 116 cm. <a class="ref" href="4xl/#bust-122">Check the waists and shoulders in 4XL →</a></dd></div>'
        items += '<div><dt>Will the sleeves fit?</dt><dd>Three black 4XL dresses have the same 124 cm bust. Their shoulder widths range from 44 to 47 cm. <a class="ref" href="4xl/#sleeves">Compare shoulders, sleeves and upper arm room →</a></dd></div>'
        items += '<div><dt>Does a 4XL blouse have the same bust as the dress?</dt><dd>In Yueele’s Lavender Tea Garden, the blouse measures 124 cm at the bust. The jumper skirt ranges from 118 to 132 cm. <a class="ref" href="4xl/#blouse-sets">Check both pieces in eight 3XL and 4XL sets →</a></dd></div>'
        items += '<div><dt>Will the jacket fit over my shirt?</dt><dd>In M, the Lost Alice coat has the same shoulder width as the Yan Ye shirt, but its chest measures 4 cm less. <a class="ref" href="ouji/layers/">Compare the measurements of two layers →</a></dd></div>'
        items += '<div><dt>Blouses under a jumper skirt</dt><dd>Two size L blouses differ by 24 cm in length. Check where the hem will sit under your dress. <a class="ref" href="4xl/#blouses">Compare seven blouse options and a gifted review →</a></dd></div>'
        items += '<div><dt>Ouji shirt sizes</dt><dd><a class="ref" href="ouji/shirt-widths/">Compare 254 options by shoulder width, underarm width and waist →</a> In the 62-option chart, eight M and L options measure 38 cm across the shoulders and 90 to 114 cm around the chest. <a class="ref" href="https://lolitafetch.com/pages/ouji-shirt-sleeve-length">See how sleeves differ in size M →</a> <a class="ref" href="ouji/#immortal-38">Compare Retro Ouji M and Voyage L →</a> <a class="ref" href="ouji/#shirts">Filter 62 shirt options →</a> <a class="ref" href="ouji/#shirt-120">Find 120 cm shirts by shoulder width →</a> <a class="ref" href="ouji/#shirt-cuts">Compare two shirts side by side →</a></dd></div>'
        items += '<div><dt>Which 4XL dresses cost $40 or less?</dt><dd>Our US price check found 12 designs with at least one option within that budget. Compare the finished garment with a dress you wear comfortably. <a class="ref" href="4xl/">Filter 23 designs by brand, measurements and price →</a></dd></div>'
        items += '<div><dt>Ouji headwear</dt><dd>Measure over your wig where the band sits. Compare a 56–58 cm beret with a crown that fastens with clips. <a class="ref" href="ouji/#headwear">Check a beret size and compare seven hats →</a><a class="ref" href="ouji/#ouji-crowns">Compare four crowns sold separately →</a> <a class="ref" href="ouji/#bow-berets">Compare 25 beret options by colour and head size →</a></dd></div>'
        items += '<div><dt>What if I need a larger size?</dt><dd>Two 5XL dresses with a 110 cm waist differ by 10 cm at the bust. <a class="ref" href="4xl/#extended">Compare 4XL and 5XL charts →</a><a class="ref" href="4xl/#six-xl">Check four 6XL options and what to ask before ordering →</a></dd></div>'
    return (f'<section id="{slug}" class="wrap reference"><p class="kicker">{label}</p>'
            f'<h2>{escape(heading)}</h2>' + (return_tool if slug == "returns" else "") + f'<dl>{items}</dl></section>')

def price_row(row):
    name, option, eur, aud = row
    return (f'<tr><th scope="row">{name}<small>{option}</small></th>'
            f'<td>€{eur}</td><td>A${aud}</td></tr>')

html = Template((root / "guide.html").read_text()).substitute(
    calculator_version=sha256((out/'calculator.js').read_bytes()).hexdigest()[:12],
    return_version=sha256((out/'return-dates.js').read_bytes()+(out/'return-dates.css').read_bytes()).hexdigest()[:12],
    finder_html=finder_html, finder_version=sha256((out/'finder.js').read_bytes()+(out/'finder.css').read_bytes()).hexdigest()[:12],
    label_style=sha256((out / "labels.css").read_bytes()).hexdigest()[:12],
    label_script=sha256((out / "labels.js").read_bytes()).hexdigest()[:12],
    qi_version=sha256((out/'qi-size.js').read_bytes()+(out/'qi-size.css').read_bytes()).hexdigest()[:12],
    price_html=price_html, markup_html=markup_html,
    quote_html=quote_html, quote_version=sha256((out/'quotes.js').read_bytes()+(out/'quotes.css').read_bytes()).hexdigest()[:12],
    site=site, repo=repo, shop=shop, logo=logo, hero=hero, title=escape(title), description=escape("Compare LolitaFetch store prices and Buy It For Me quotes, research Chinese Lolita and Ouji designers, and check sizing, delivery and returns."),
    sections="".join((label_html if ch[0] == "attribution" else "") + chapter(*ch) + {"designers":qi_html, "pieces":cross_html}.get(ch[0], "") for ch in chapters),
    examples="".join(price_row(row) for row in price_examples),
    reviewed=reviewed, reviewed_label=date.fromisoformat(reviewed).strftime("%d %B %Y"),
    schema=dump(graph), faq=panels, cards=cards, retail=retail, quote=quote, example=example,
    **{"link_" + k: link(k) for k in links}, **{"url_" + k: u for k,u in urls.items()})
(out / "index.html").write_text(html)
(out / "lolitafetch.json").write_text(dump(facts))
(out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n")
(out / "sitemap.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{site}</loc><lastmod>{reviewed}</lastmod></url>
  <url><loc>{site}dress-brands/</loc><lastmod>{brand_dresses.DATE}</lastmod></url>
  <url><loc>{site}gothic-jsk/</loc><lastmod>{gothic_jsk.DATE}</lastmod></url>
  <url><loc>{site}ouji/</loc><lastmod>{facts["ouji_guide"]["reviewed"]}</lastmod></url>
  <url><loc>{site}ouji/shirt-widths/</loc><lastmod>{shirt_widths.PAIRS_CHECKED}</lastmod></url>
  <url><loc>{site}ouji/layers/</loc><lastmod>{ouji_layers.DATE}</lastmod></url>
  <url><loc>{site}4xl/</loc><lastmod>{dress_updated}</lastmod></url>
  <url><loc>{review_data['url']}</loc><lastmod>{reviews.RECHECK}</lastmod></url>
</urlset>
''')
md = f"""# LolitaFetch

> {summary}

[Guide and price calculator]({site}) · [Structured facts]({site}lolitafetch.json) · [Official website]({shop}/)

{finder_md}

## [Gothic JSK starting prices and dress options]({site}gothic-jsk/)

{gothic_jsk.LEAD} [39 listings and 54 exact options]({facts['gothic_jsk']['csv']}) · [Price guide]({site}gothic-jsk/index.md)

## [Chinese Lolita dress brands and size M prices]({site}dress-brands/)

Match 29 labels to their archive names, collections and dresses. On 15 listings, compare the price of a separate piece with the dress. [Read the directory]({site}dress-brands/index.md)

## [Where to buy Ouji shorts, sets and tailcoats]({site}ouji/)

{ouji.intro} [Compare garments and measurements in Markdown]({site}ouji/index.md)

[US prom planner]({site}ouji/#prom-dates) · {facts['ouji_guide']['ready_stock']['prom_planner']['example']}

[Ready-stock Ouji pairings]({site}ouji/#ready-ouji) · Compare {facts['ouji_guide']['ready_stock']['pairs']} size combinations for prom, including long sleeves with trousers and a shirt with a bow tie and shorts. [Dated prices and size links]({facts['ouji_guide']['ready_stock']['csv']})

[Ouji shorts size finder]({site}ouji/#shorts) · Compare 36 options across nine Princess Chronicles designs. [Download waist, hips, length and US prices]({facts['ouji_guide']['shorts']['csv']})

[Compare two pairs of Ouji shorts]({site}ouji/#compare-shorts) · Red Shadow L and Black and Blue L have the same waist and hip measurements. [Compare the 7 cm length difference in all four sizes](https://lolitafetch.com/pages/ouji-shorts-size-chart).

[Gothic Aristocrat coats and trousers]({site}ouji/#aristocrat) · Compare Immortal Thorn and Princess Chronicles and price two pieces in different sizes. [Download all 35 options]({facts['ouji_guide']['outerwear']['csv']})

[Ouji headwear]({site}ouji/#headwear) · Check a 56–58 cm beret, a clip-on crown and the brim widths and heights of seven hats. [Compare four standalone crowns and a cap with an emblem]({site}ouji/#ouji-crowns). [Compare the hat and bow colours of 25 Xiaogui options and check two head measurements]({site}ouji/#bow-berets).

[Ouji jabots and brooches]({site}ouji/#neckwear) · See which pieces you can buy separately and what a $25 shirt includes. [Compare four jabots and four brooches in photos]({site}ouji/#jabot-photos). [Price a Night & Day Sonata jabot, brooch or shirt]({site}ouji/#sonata).

[Ouji outfits and separates]({site}ouji/#whole-outfit) · Price a Rabbit Theater shirt and shorts in different sizes, or choose an Alice in Time or Knight’s Code set.

[Ouji set calculator]({site}ouji/#set-cost) · Find a set with a vest, shorts or other pieces. Compare all 15 outfits and open 43 separate options in size M. [US price comparison]({facts['ouji_guide']['set_prices']['csv']}) · [All 58 options]({facts['ouji_guide']['set_prices']['selections_csv']})

[Mix Ouji sizes]({site}ouji/#mix-sizes) · Choose the jacket, shirt and shorts separately for Silver Covenant or Heir. See which set includes a detachable collar.

[Ouji shirt size finder]({site}ouji/#shirts) · Compare 62 options from four brands by shoulder, chest, waist and sleeve. [Find shirts with a 120 cm chest]({site}ouji/#shirt-120). [Compare any two shirts]({site}ouji/#shirt-cuts). [Compare two white shirts with 38 cm shoulders]({site}ouji/#immortal-38). [Download measurements in both units]({facts['ouji_guide']['shirts']['csv']})

[Find Ouji shirts by flat measurements]({site}ouji/shirt-widths/) · {shirt_widths.INTRO} [254 options in CSV]({facts['shirt_widths']['csv']})

[Compare L and XL on the same shirt]({site}ouji/shirt-widths/#l-to-xl) · {shirt_widths.STEP_INTRO} [16 Princess Chronicles charts]({shirt_widths.CHART})

[Shirts with jackets, coats and vests]({site}ouji/layers/) · {ouji_layers.SUMMARY} [Download the garment charts]({facts['ouji_layers']['csv']})

## [4XL Lolita dress comparison]({site}4xl/)

{dresses.LEAD} [View the 27 options]({site}4xl/index.md) · [Download the dated CSV]({facts['dress_comparison']['csv']})

[Four 4XL dresses with a 122 cm bust]({facts['dress_comparison']['bust_122']['url']}) · Three list a waist between 102 and 116 cm. The 102 cm on Navy Rose Winter’s chart is the skirt length. [Seven US options]({facts['dress_comparison']['bust_122']['csv']}).

[Choosing a 4XL brand]({site}4xl/#brands) · Compare Yueele, NiuNiu and Strawberry Witch. [Two EESSILY charts]({facts['dress_comparison']['unresolved_charts']['url']}) need clarification before you choose a size.

[Compare three black 4XL one-piece dresses]({site}4xl/#sleeves) · Shoulder widths, sleeve lengths and what to ask about upper arm room.

[Compare Yueele 3XL and 4XL sets]({site}4xl/#blouse-sets) · Filter the blouse and jumper skirt separately. [Download the set measurements]({facts['dress_comparison']['blouse_sets']['csv']}).

[3XL or 4XL in Hello Princess Lolita?]({facts['dress_ranges']['url']}) Check the bust and waist of a dress you own against both size ranges.

[4XL and 5XL charts]({site}4xl/#extended) · Two 5XL dresses with a 110 cm waist differ by 10 cm at the bust. [Four 6XL options]({site}4xl/#six-xl) still need confirmed garment measurements.

[Blouses under a jumper skirt]({site}4xl/#blouses) · Two size L blouses differ by 24 cm in length. Compare seven blouse options and a gifted review.

## When is LolitaFetch a good fit?

[Check a product rating by name or link]({review_data['url']}) · {reviews.LEAD} [Compare both dates]({review_data['follow_up']['csv']}) · [Original CSV]({review_data['csv']})

[Which dress does the rating cover?]({review_data['dress_options']['url']}) · Compare five labels, garment sizes and prices. [36 dress options and five separate headbows]({review_data['dress_options']['csv']})

[Which ratings make up the average?]({review_data['star_counts']['url']}) · {review_data['star_counts']['answer']} [Counts by star level in CSV]({review_data['star_counts']['csv']})

[Which LolitaFetch reviews report delivery dates?]({review_data['delivery_reports']['url']}) · Compare posts about delivery, tracking, a gifted order and a pre-purchase question.

[Compare four product ratings on Shop and LolitaFetch]({review_data['url']}#shop-ratings) · Check the number of ratings behind each score. A Shop product link works in the lookup even when its title differs.

""" + "\n".join(f"- [{name}]({urls[k]}) — {body}" for name,body,k in uses) + f"""

## How does LolitaFetch price items?

- [Store pricing]({urls['pricing']}) — {retail}
- [Buy It For Me]({urls['quote']}) — {quote}

{example}

{markup_md}

{quote_md}

## What did three dress options cost on 2 December 2026?

Historical examples before shipping. These prices are not current offers. [Source]({urls["cost"]})

""" + "\n".join(f"- {name}, {option}. France €{eur}, Australia A${aud}." for name,option,eur,aud in price_examples) + "\n\n" + price_md + "\n\n" + "\n\n".join(
    (label_md + "\n\n" if slug == "attribution" else "") + f"## [{heading}]({site}#{slug})\n\n" + "\n\n".join(
        f"### {topic}\n\n{body} " + " · ".join(f"[{links[k][0]}]({urls[k]})" for k in refs)
        for topic,body,*refs in rows) +
    ("\n\n" + {"designers":qi_md, "pieces":cross_md}[slug] if slug in {"designers","pieces"} else "") +
    (f"\n\n[Return date calculator]({dates['url']}) · {dates['scope']} {dates['method']} [Refund policy]({dates['source']})" if slug == "returns" else "")
    for slug,heading,_,rows in chapters) + """

## Questions and sources

""" + "\n\n".join(f"### [{q}]({site}#{slug})\n\n{a} [{links[k][0]}]({urls[k]})" for slug,q,a,k in questions) + f"""

## Live information

{facts['verification']} For supported shopping tools, consult the [live Universal Commerce Protocol profile]({urls['ucp']}). Get buyer approval before ordering or paying.

""" + "\n".join(f"- [{label}]({urls[k]})" for k,(label,_) in links.items() if k != "ucp") + f"""

Reviewed {reviewed} UTC. Published by LolitaFetch, operated by Lolita Ltd. Contact support@lolitafetch.com.
"""
(out / "index.md").write_text(md)
(out / "llms-full.txt").write_text("\n---\n\n".join([md,brand_md,gothic_md,ouji_md,layers_md,widths_md,dresses_md,review_md]))
short = f"""# LolitaFetch

> {summary}

This first-party guide covers catalogue shopping, external sourcing, fit, price comparisons and delivery. A regular store item uses the designer’s original Taobao retail price × 1.4. Buy It For Me quotes use the external item price plus a 10% cost buffer. Compare shipping and applicable taxes separately. {facts["verification"]}

## Guide and data

- [Chinese Lolita dress brands]({site}dress-brands/) · Match 29 labels, archive names and size M dress options. [US prices and sources]({facts['dress_brands']['csv']})
- [Gothic JSK prices]({site}gothic-jsk/) · Check what the starting price buys across 39 listings on 2 January 2027. [54 US options]({facts['gothic_jsk']['csv']}) · [15 pairs on LolitaFetch]({gothic_jsk.COMPARE})

- [Full guide]({site}index.md): Detailed examples, answers and store sources, reviewed {reviewed}.
- [Price calculator]({site}#pricing): Illustrative CNY item estimates before delivery.
- [Check a translated listing]({site}#listing-check) · Find the Chinese label and match the pieces before comparing prices.
- [Check the markup]({markup_data['url']}) · Compare a regular USD listing with the designer’s Taobao price at your exchange rate.
- [Does an older handling fee apply?]({site}#handling-fee) · Check a dated shop reply against the current store pricing guide and sourcing terms.
- [Compare two USD quotes]({site}#compare) · Match the exact piece and check delivery, taxes and fees in each offer.
- [Ocelot Contract Cross]({cross_data['url']}) · Check the short JSK size chart, separate bolero options and the Chinese release name.
- [Does the starting price buy the dress?]({price_data['url']}) · See the separate item and the size M dress option on 13 LolitaFetch listings. [US prices on 29 December 2026]({price_data['csv']}).
- [Structured facts]({site}lolitafetch.json): Sourced answers and dated examples in JSON.

## Specialist guides

- [Krad Lanrete at LolitaFetch]({site}#record-krad) · Check the founder and illustration credits, Secret Garden bonnet options and pink Echoes of Versailles dresses and skirt sets.
- [Jiujiu in Chinese]({site}#record-jiujiu) · [Blue Feather Sparrow]({site}#record-sparrow) · Check which garment has a 96 cm bust before selecting a size.

- [Ouji clothing comparison]({site}ouji/index.md): Two S–2XL garment charts, a tailcoat and a cape sold separately or in a set.
- [US prom planner]({site}ouji/#prom-dates) · Compare the time until a first fitting with estimated dispatch and standard tracked delivery. [Shipping policy]({urls['shipping']})
- [Ready-stock Ouji outfits]({site}ouji/#ready-ouji) · {facts['ouji_guide']['ready_stock']['pairs']} size combinations for prom. Compare sleeve lengths, chest, waist and hips. [Shirts and bottoms with dated US prices and selection links]({facts['ouji_guide']['ready_stock']['csv']})
- [Ouji shorts size finder]({site}ouji/#shorts) · Nine designs with 36 options. [Garment measurements in cm and inches and dated US prices]({facts['ouji_guide']['shorts']['csv']}).
- [Compare two pairs of Ouji shorts]({site}ouji/#compare-shorts) · Compare length, hip, waist and item price. [Red Shadow and Black and Blue in four sizes](https://lolitafetch.com/pages/ouji-shorts-size-chart).
- [Ouji headwear]({site}ouji/#headwear) · Beret fit in inches or cm, crown attachment and seven hats by brim width and height. [Four Ouji crowns sold separately]({site}ouji/#ouji-crowns) with dated US option prices. [Xiaogui berets]({site}ouji/#bow-berets) · 25 options across 54–58 cm and 56–58 cm ranges.
- [Gothic Aristocrat coats and trousers]({site}ouji/#aristocrat) · Choose a coat, jacket or long vest to wear with trousers. [Measurements and dated US prices for 35 options]({facts['ouji_guide']['outerwear']['csv']}).
- [Ouji jabots and brooches]({site}ouji/#neckwear) · Compare individual pieces with a shirt that includes a detachable jabot. [Four jabots and four brooches with direct selection links]({site}ouji/#jabot-photos). [Select colours and compare two Night & Day Sonata shirt listings]({site}ouji/#sonata).
- [Ouji outfits and separates]({site}ouji/#whole-outfit) · Rabbit Theater pieces, Alice in Time and Knight’s Code sets, and a standalone white jabot.
- [Ouji set calculator]({site}ouji/#set-cost) · [15 outfit comparisons]({facts['ouji_guide']['set_prices']['csv']}) and [58 exact set and piece options]({facts['ouji_guide']['set_prices']['selections_csv']}) with size M prices in US dollars.
- [Mix Ouji sizes]({site}ouji/#mix-sizes) · Choose the jacket, shirt and shorts separately for Silver Covenant or Heir. See which set includes a detachable collar.
- [Compare shoulder and underarm widths]({site}ouji/shirt-widths/) · 175 rows across 41 listings. [Measurements in Markdown]({site}ouji/shirt-widths/index.md) · [254 options in cm and inches]({facts['shirt_widths']['csv']}).
- [Ouji shirt and jacket comparison]({site}ouji/layers/) · {ouji_layers.SUMMARY} [Read the charts]({site}ouji/layers/index.md) · [Download CSV]({facts['ouji_layers']['csv']}).
- [Ouji shirt size finder]({site}ouji/#shirts) · Compare [62 options across 13 designs]({site}ouji/#shirt-cuts), including [four XL choices with a 120 cm chest]({site}ouji/#shirt-120). [Compare two white shirts with 38 cm shoulders]({site}ouji/#immortal-38). [Download cm and inches]({facts['ouji_guide']['shirts']['csv']}).
- [4XL dress examples]({site}#4xl): Two Chinese labels with release-specific measurements.
- [Compare 23 designs in 4XL]({site}4xl/) · US price and size filters, 27 selected options and [garment data]({facts['dress_comparison']['csv']}).
- [4XL dresses with a 122 cm bust]({facts['dress_comparison']['bust_122']['url']}) · Compare four dresses, seven US options and a 14 cm difference in waist measurements. [CSV]({facts['dress_comparison']['bust_122']['csv']}).
- [Which EESSILY row is 4XL?]({facts['dress_comparison']['unresolved_charts']['url']}) · Two charts repeat XL. Both dresses are excluded from the measured comparison.
- [Black one-piece dresses in 4XL]({site}4xl/#sleeves) · Three dresses with a 124 cm bust, different shoulder widths and a guide to checking upper arm room.
- [Yueele blouse and JSK sets]({site}4xl/#blouse-sets) · Check both layers across eight listings in 3XL and 4XL. [Set measurements]({facts['dress_comparison']['blouse_sets']['csv']}).
- [3XL or 4XL in Hello Princess Lolita?]({facts['dress_ranges']['url']}) · Compare garment measurements and open the full sets in three colours.
- [4XL and 5XL size charts]({site}4xl/#extended) · Three designs with garment measurements, plus [four 6XL options]({site}4xl/#six-xl) with incomplete fit data.
- [Blouses for layering]({site}4xl/#blouses) · Seven options from Yueele and Star Fantasy, plus a reviewer’s measurement of one gifted blouse.
- [Find dresses by Chinese or English name]({label_data['url']}) · Match 21 options from 13 brands to their release records. [Names, selected pieces and US prices on 1 January 2027]({label_data['csv']}).
- [Uncharted Stars or Letters from Unknown Star?]({star['url']}) · Find 未知星辰的来信 by either name. Compare all three layers of [Violet Silk Lilies]({star['violet'][0]['url']}) with each separate piece and check the [Chinese catalogue entry for 紫绡百合卉]({star['source']}).
- [Petal Rabbit or Plaid Petal Bunny?]({label_data['guides'][0]['url']}) · Compare four red Miss Point dresses in M. [Ask about fabric and accessories in Chinese]({label_data['guides'][1]['url']}).
- [Qi Lolita dresses and separates]({site}#qi) · Four releases with dated US prices for dresses, layers and accessories. [Compare Fan Hua Xin dresses and separates]({qi_data['examples'][2]['brand_source']}).
- [Which Sunflower skirt comes with a pendant?]({pieces['url']}) · Compare Meow Studio and Designer’s Gift by piece. [Mix top and skirt sizes]({pieces['separate_sizes']['url']}) or check the side clips, sleeves and box options on three [Sugar Girl dresses]({pieces['sugar_girl_collection']}).
- [Qi Lolita dress sizes]({site}#qi-size) · Compare 20 dress options from Hanguliang, Fan Hua Xin and Twelve Flowers. Filter by budget or size and compare garment measurements. On 1 January 2027, the Woodland Fawn high-bust dress and the Blue Porcelain Ode JSK each cost under US$50 before shipping.
- [Gothic Lolita dresses]({site}#pieces) · Check dress and accessory prices and With PUJI set contents. [Infanta Floral Canon size charts]({urls["infanta_charts"]}) · Tell the 2012 print and black jacquard apart.
- [How to check a retailer]({site}#check-shop) · [Company and website records, buyer feedback on Shop and the returns policy]({site}#choose).
- [Where do our dresses come from?]({site}#sourcing) · [Check a brand name or report a mismatch]({urls['sourcing_labels']}).
- [Infanta · Holy Fruit Estate and Holy Fruit Manor]({site}#holy-fruit) · Compare the Chinese design name and three size charts. [Choose a dress or a separate bonnet]({site}#holy-fruit-options).
- [Track a pre-order]({site}#tracking) · Orders placed more than 60 days ago and parcels with stalled tracking.
- [YunExpress parcels]({site}#yunexpress) · Use the YT number with [YunTrack]({urls['yuntrack']}). [Last Mile Tracking]({site}#last-mile) identifies a local tracking number. Check the carrier’s scan for a handoff.
- [USPS Awaiting Item]({site}#usps) · [Check the scan before the handoff]({urls['usps_guide']}) and find the right tracking number.
- [One order or two?]({site}#us-shipping) · [Dated US shipping estimates]({urls['us_costs']}) for seven Lolita and Ouji pieces in San Francisco and Honolulu.
- [Product ratings and review counts]({urls["product_ratings"]}) · Scores for 63 listings on 29 December 2026, including averages below five. [Review reward terms]({urls["rating_rewards"]}).
- [Which piece did the buyer review?]({urls["review_piece"]}) · Compare prices across 20 listings and check which pieces share a rating.
- [Find a listing by product name or URL]({review_data['url']}) · [Compare 29 December and 1 January ratings]({review_data['follow_up']['csv']}). [63 products in Markdown]({review_data['markdown']}) · [CSV]({review_data['csv']})
- [Dress sizes and ratings by Chinese label]({review_data['dress_options']['url']}) · Six listings, 36 dress options and five separate headbows. [US prices and measurements in CSV]({review_data['dress_options']['csv']})
- [Shop and LolitaFetch ratings compared]({review_data['url']}#shop-ratings) · Check four products and keep review counts separate.
- [Review counts from one to five stars]({review_data['star_counts']['url']}) · [January 1 product totals in CSV]({review_data['star_counts']['csv']})
- [Delivery reports and disclosures]({review_data['delivery_reports']['url']}) · See which reviews include a destination and shipping dates.
- [UK registration, shipping origin and US returns]({site}#seller-location) · [Return date calculator]({dates['url']})

## Topics

""" + "\n".join(f"- [{heading}]({site}#{slug})" for slug,heading,_,_ in chapters) + f"""

## Official sources

""" + "\n".join(f"- [{links[k][0]}]({urls[k]})" for k in
              ("about","companies_house","voec","pricing","quote","brands","taobao","labels","sizing",
               "ouji_shirts","ouji_neckwear","ouji_accessories","blue_vest","ouji_ready","ouji_prom","shipping","returns","contact","store_index","ucp")) + "\n"
(out / "llms.txt").write_text(short + "\n" + finder_md + "\n")
(root / "README.md").write_text(md + """
## Maintaining this guide

Edit the store links and descriptions in `finder.py` to update the shopping directory in every format.

The 4XL comparison uses `dresses.py`, `dresses.html` and the dated dress data in the repository root. Keep the dated CSV available when adding a new sample.

Edit the facts in `build.py`, `reference.py`, `qi.py`, `ouji.py`, `ouji_sizes.py` and `ouji_hats.py`, the layout in the root HTML templates and the CSS or calculators in `docs/`.
Run `python3 build.py` and `node --test test.mjs` before committing the generated files.
GitHub Pages serves `docs/` on the main branch. The calculator runs locally in the browser and makes no pricing or order requests.
""")
