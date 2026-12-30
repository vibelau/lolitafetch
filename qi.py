"""US storefront examples. Keep the observation date separate from the guide's review date."""
from datetime import date
from html import escape

observed = '2026-12-29'
heading = "Which Qi Lolita prices include a dress?"
orchid_id = "48321871839393"
orchid_prices = [("07:02:06", 117), ("07:08:08", 116)]
intro = ("On three of these four listings, the lowest price was for an accessory or a jacket. "
         "For Fan Hua Xin’s Orchid Garden, $51 bought the apron. The size M dress alone was "
         f"${orchid_prices[0][1]} at {orchid_prices[0][0][:5]} UTC and "
         f"${orchid_prices[1][1]} at {orchid_prices[1][0][:5]} UTC on the same day.")
credit = ("LolitaFetch is the retailer. Each listing names the brand behind the collection "
          "but gives no individual designer’s name.")
note = ("Both Harvest Wishes sets included the red jumper skirt (JSK) and the cropped jacket. "
        "Only the $80 option was marked for preorder. Ask about dispatch dates before choosing either set.")

# Each tuple records the exact item name used in this guide, its scope, observed USD and Shopify ID.
releases = [
    ("Twelve Flowers", "Woodland Fawn",
     "woodland-fawn-floral-hanfu-lolita-dress-and-separates", [
        ("High-bust dress", "dress", 33, "49106461687969"),
        ("Tiered dress", "dress", 60, "49106462015649"),
        ("Fawn collar", "extra", 23, "49106462212257"),
        ("Fawn headpiece", "extra", 23, "49106462245025"),
    ]),
    ("Hanguliang", "Flower Rain",
     "lady-han-flower-rain-chinese-jsk-dress", [
        ("Pink JSK", "dress", 98, "45843553648801"),
        ("Pink JSK + wrist cuffs", "set", 122, "45843554042017"),
    ]),
    ("Fan Hua Xin", "Harvest Wishes",
     "fan-hua-xin-harvest-wishes-red-qi-lolita-jsk-jacket", [
        ("Red JSK", "dress", 51, "48321873412257"),
        ("JSK + jacket", "set", 88, "48321873215649"),
        ("Jacket only", "extra", 37, "48321873313953"),
        ("JSK + jacket, preorder", "preorder", 80, "48321873117345"),
    ]),
    ("Fan Hua Xin", "Orchid Garden",
     "fan-hua-xin-orchid-garden-qi-lolita-outfit-options", [
        ("Dress + apron", "set", 167, "48321871741089"),
        ("Dress", "dress", orchid_prices[-1][1], orchid_id),
        ("Apron only", "extra", 51, "48321871937697"),
    ]),
]


def render(shop, site):
    category = shop + "/collections/qi-lolita"
    source = shop + "/pages/chinese-lolita-brands/han-gu-liang"
    caption = ("US storefront prices in dollars on " + date.fromisoformat(observed).strftime("%d %B %Y")
               + ", before shipping. Links open size M. Check the current price and size before ordering.")
    data = dict(title=heading, url=site+"#qi", observed=observed, currency="USD", market="US",
                shipping_included=False, current_offer=False, selection_size="M", seller="LolitaFetch",
                introduction=intro, credit=credit, note=note, collection=category, examples=[])
    html = ['<section id="qi" class="wrap reference" aria-labelledby="qi-title">',
            '<p class="kicker">Three labels · US prices</p>',
            f'<h2 id="qi-title">{heading}</h2><p>{intro}</p><p class="scope">{caption}</p><dl>']
    md = [f"## [{heading}]({data['url']})", "", intro, "", caption, ""]
    for label, name, handle, options in releases:
        record = dict(brand=label, release=name, options=[])
        brand = label
        md_brand = label
        if label == "Hanguliang":
            brand = f'<a href="{source}" class="ref">Hanguliang <span lang="zh-Hans">韩菇凉</span></a>'
            md_brand = f"[Hanguliang 韩菇凉]({source})"
            record.update(original_name="韩菇凉", brand_source=source)
        if label == "Fan Hua Xin":
            url = shop + "/collections/fan-hua-xin"
            brand = f'<a href="{url}" class="ref">{label} dresses and separates</a>'
            md_brand = f"[{label} dresses and separates]({url})"
            record.update(brand_source=url)
        html.append(f'<div><dt>{name}<small>{brand}</small></dt>')
        md.extend([f"### {name} · {md_brand}", ""])
        for dress, title in [(True, "Dress alone"), (False, "Sets and separates")]:
            html.append(f'<dd><strong>{title}</strong>')
            group = []
            for item, scope, usd, variant in options:
                if (scope == "dress") != dress:
                    continue
                url = f"{shop}/products/{handle}?variant={variant}"
                entry = dict(item=item, scope=scope, usd=usd, url=url)
                if variant == orchid_id:
                    entry["price_checks"] = [dict(at_utc=f"{observed}T{time}Z", usd=value)
                                             for time, value in orchid_prices]
                record["options"].append(entry)
                text = f"{item} · ${usd}"
                accessible = escape(f"{text}, {name} by {label}, size M")
                html.append(f'<a class="ref" aria-label="{accessible}" href="{url}">{escape(text)}</a>')
                group.append(f"[{text}]({url})")
            html.append('</dd>')
            md.append("- " + title + " — " + ", ".join(group))
        data["examples"].append(record)
        html.append('</div>')
        md.append("")
    html.extend([f'</dl><p>{note}</p><p class="scope">{credit}</p>',
                 f'<a class="ref" href="{category}">Browse Qi Lolita dresses ↗</a></section>'])
    md.extend([note, "", credit, "", f"[Browse Qi Lolita dresses]({category})"])
    return data, "".join(html), "\n".join(md)
