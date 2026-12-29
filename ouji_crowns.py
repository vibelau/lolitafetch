"""Alternatives sold individually, checked against US variant pages on the stated UTC date."""
from html import escape
from pathlib import Path
import json

HEADING = "Which Ouji crown can I buy separately?"
ANSWER = ("LolitaFetch sells four Princess Chronicles crowns on their own. "
          "Both pointed black crowns were $17 when we checked. Hunting Rabbit 2.0 was listed as Ready Stock "
          "and Floating Phantom as Pre-Order. The outfits in the photos are sold separately.")
GROUPS = [
    ("Four standalone crowns", 0, 4,
     "Clips hold the red Hare Hunter in place. The maker lists size M without a head measurement. White Moonlight is the small white crown."),
    ("A crown on a cap", 4, 7,
     "The $12 Chuxin Yemo option buys a black visor cap with a crown emblem. The wheel and wings are other emblem choices for that cap."),
    ("Two black berets and a flat hat", 7, 10,
     "For a 57 cm measurement over a wig, the $13 Secret Morning News beret lists 56–58 cm. "
     "The Kekejiang beret and the Yan Ye flat hat give no head circumference. The 57.5 cm measurement applies only to the seven hats in the table above.")
]
NOTE = ("US item prices exclude shipping and tax. Each link selects the option we checked. "
        "“Unspecified” means the option gave no dispatch label. Confirm the current label and shipping date before ordering for an event.")

def render(base):
    date = '2026-12-29'
    rows = json.loads(Path(__file__).with_name(f'ouji_headwear_{date}.json').read_text())
    url = base+'#ouji-crowns'
    assert len(rows) == len({row['url'] for row in rows}) == 10
    data = dict(url=url, checked_utc=date, heading=HEADING, answer=ANSWER, note=NOTE, groups=[])
    md = [f"## [{HEADING}]({url})", "", ANSWER, "", f"US options checked {date} UTC", ""]
    blocks = []
    for heading,lo,hi,detail in GROUPS:
        items = rows[lo:hi]
        data["groups"].append(dict(heading=heading, detail=detail, items=items))
        md.extend([f"### {heading}", "", detail, ""])
        anchors = []
        for r in items:
            status = r["label"] or "Unspecified"
            title = f"{r['name']} · {r['style']}"
            price = f"${r['usd']} · {status}"
            label = f"{title} · {price}"
            anchors.append(f'<a class="ref" href="{escape(r["url"])}"><span>{escape(title)}</span> <small>{price}</small></a>')
            md.append(f'- [{label}]({r["url"]})')
        blocks.append(f'<div><dt>{heading}</dt><dd>{detail}{"".join(anchors)}</dd></div>')
        md.append("")
    md.append(NOTE)
    html = f"""<section class="wrap reference" id="ouji-crowns" aria-labelledby="crown-heading">
<p class="kicker">US options · <time datetime="{date}">{date}</time> UTC</p>
<h2 id="crown-heading">{HEADING}</h2><p>{ANSWER}</p>
<dl>{"".join(blocks)}</dl><p class="note">{NOTE}</p></section>"""
    return data,[x["url"] for x in rows],html,"\n".join(md)
