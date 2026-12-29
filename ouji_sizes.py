"""Source-linked garment charts. The last columns identify the actual Shopify variants."""
from html import escape

# Size, shorts waist, shorts hips, cincher waist, shorts ID, cincher ID.
RABBIT = [
    ("S", "62–70", "88", "62–76", "46761395388577", "46761395257505"),
    ("M", "66–74", "92", "66–80", "46761395683489", "46761395552417"),
    ("L", "70–78", "96", "70–84", "46761395978401", "46761395847329"),
    ("XL", "74–82", "100", "74–88", "46761396273313", "46761396142241"),
    ("2XL", "78–86", "104", "78–92", "46761396568225", "46761396437153"),
]

# Size, shirt bust, long vest bust, shorts waist, complete set ID.
BUNNY = [
    ("S", "104", "92", "65–72", "46884975706273"),
    ("M", "108", "96", "69–76", "46884975739041"),
    ("L", "112", "100", "73–80", "46884975771809"),
    ("XL", "116", "104", "77–84", "46884975804577"),
    ("2XL", "120", "108", "81–88", "46884976230561"),
]

CHARTS = {
    "rabbit": (RABBIT, ["Size", "Shorts waist", "Shorts hips", "Cincher waist"],
               [(1, "shorts"), (3, "waist cincher")],
               "Choose a waist range to open the shorts or cincher in that size."),
    "bunny": (BUNNY, ["Size", "Shirt bust", "Vest bust", "Shorts waist"],
              [(0, "shirt, shorts and long vest")],
              "Choose a size to open all three pieces together."),
}


def render_chart(piece, listing):
    rows, headers, linked_columns, hint = CHARTS[piece["id"]]
    base = listing.split("?")[0]
    caption = piece["name"] + " · garment measurements in cm"
    html = [f'<table class="size-options"><caption>{caption}<span>{hint}</span></caption>',
            '<thead><tr>' + ''.join(f'<th scope="col">{v}</th>' for v in headers) + '</tr></thead><tbody>']
    md = [caption + ". " + hint, "", "| " + " | ".join(headers) + " |", "| --- | --- | --- | --- |"]
    data = []
    for size, x, y, z, *ids in rows:
        cells = [size, x, y, z]
        markdown = cells.copy()
        opts = []
        measures = dict(zip(headers[1:], cells[1:]))
        assert len(ids) == len(linked_columns)
        for (col, item), vid in zip(linked_columns, ids):
            url = base + "?variant=" + vid
            label = f'{piece["name"]} · {item} in {size}'
            opts.append(dict(label=label, url=url))
            accessible = label if col == 0 else f'{label}, waist {cells[col]} cm'
            markdown[col] = f'[{cells[col]}]({url})'
            cells[col] = f'<a class="ref" href="{url}" aria-label="{escape(accessible)}">{cells[col]}</a>'
        data.append(dict(size=size, measurements_cm=measures, options=opts))
        md.append("| " + " | ".join(markdown) + " |")
        html.append(f'<tr><th scope="row">{cells[0]}</th>' + ''.join(f'<td>{v}</td>' for v in cells[1:]) + '</tr>')
    html.append('</tbody></table>')
    return data, ''.join(html), '\n'.join(md)


def cape_options(shop):
    base = shop + "products/cornfield-lolita-cyber-ouji-lolita-set-star-moon-embroidery?variant="
    options = [("Set · S", "46961374036129"), ("Set · M", "46961374134433"),
               ("Set · L", "46961374232737"), ("Cape only · One Size", "46961374331041")]
    return dict(question="Does One Size include the full outfit?",
                answer="For Cornfield Lolita’s Cyber-Lolita Techwear, One Size buys the cape alone. "
                       "The S, M and L sets each include the cape, top and shorts. "
                       "Look for all three pieces in the selected option.",
                options=[dict(label=label, url=base+vid) for label, vid in options])
