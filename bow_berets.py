"""One comparison for visible links, plain text and the structured guide."""
import json
from html import escape
from pathlib import Path

DATE = "2026-12-30"
GROUPS = {"black":"Black", "blue":"Blue & navy", "red":"Red & wine", "pink":"Pink",
          "white":"White, cream & beige", "earth":"Camel & coffee", "all":"All colours"}
HEADING = "Which bow beret fits a 55 cm head?"
ANSWER = ("At 55 cm, try the Xiaogui Lace Beret (54–58 cm). At 57 cm, the Lace Beret, "
          "Xiaogui Sweet Bow M and Princess Chronicles Secret Morning News all list a range that includes your measurement.")
NOTES = [
    "The lace trim follows the band. You can move or remove the bow. The pink hat with a pink bow can look magenta.",
    "Choose the hat colour first. The milk white hat comes with black, dark blue, dark red or pink bows."
]
HOW = ("Measure just above the eyebrows and ears. If you wear a wig, measure again with it on. "
       "For a hat you can wear both ways, check that both numbers fall in its range.")
PRICES = "Each Xiaogui option was US$9 for one beret on 30 December 2026. Check the current price and shipping at checkout."

def render(base, princess, crown):
    styles = json.loads(Path(__file__).with_name(f"bow-berets-{DATE}.json").read_text())
    assert [len(s["options"]) for s in styles] == [11,14]
    assert [s["head_cm"] for s in styles] == [[54,58],[56,58]]
    assert all(s["usd"] == 9 and s["brand"] == "Xiaogui" for s in styles)
    url = base + "#bow-berets"
    assert princess['circumference_cm']==[56,58] and crown['circumference_cm'] is None
    black = next(o["url"] for o in princess["options"] if o["label"]=="Black")
    red = crown["options"][0]["url"]
    data = dict(url=url, checked_utc=DATE, heading=HEADING, answer=ANSWER,
                method=HOW, price_note=PRICES, styles=styles, secret_morning_news_black=black, hare_hunter_red=red)
    sources, columns = [], []
    md = [f"## [{HEADING}]({url})", "", ANSWER, "", HOW, "", PRICES, ""]
    for i, style in enumerate(styles):
        style["detail"] = NOTES[i]
        heading = f'Xiaogui · {style["name"]}'
        size = "–".join(map(str,style["head_cm"])) + " cm"
        md.extend([f"### {heading} · {size}", "", NOTES[i], "",
                   "| Hat colour | Bow colour | Shop the option |", "| --- | --- | --- |"])
        links = []
        for item in style["options"]:
            hat, bow, group = item["hat"], item["bow"], item["group"]
            href, photo = item["url"], item["photo"]
            assert group in GROUPS and group != "all" and href not in sources
            assert href.startswith("https://lolitafetch.com/products/") and photo.startswith("https://cdn.shopify.com/")
            sources.append(href)
            md.append(f"| {hat} | {bow} | [{style['name']} · {size}]({href}) |")
            description = f'{style["name"]}, {hat.lower()} hat, {bow.lower()} bow, {size}'
            links.append(f"""<a class="bow-option" data-hat="{group}" href="{escape(href)}" aria-label="{escape(description)}">
<img loading="lazy" decoding="async" src="{escape(photo)}&amp;width=320" width="320" height="320" alt="">
<span><strong>{escape(hat)} hat</strong><small>{escape(bow)} bow ↗</small></span></a>""")
        md.append("")
        columns.append(f"""<div class="bow-style" data-min="{style['head_cm'][0]}" data-max="{style['head_cm'][1]}">
<h4>{heading}</h4><p class="bow-range">{size} <span class="band-match"></span></p>
<p>{NOTES[i]}</p><div class="bow-options">{''.join(links)}</div></div>""")
    filters = ''.join(f'<option value="{key}">{escape(label)}</option>' for key,label in GROUPS.items())
    md.extend([f"[Secret Morning News · black · 56–58 cm]({black}) · [Hare Hunter · red clip-on crown · preorder]({red})",
               "The crown fastens with clips. The beret measurements do not apply to it.", ""])
    html = f"""<div id="bow-berets">
<h3>{HEADING}</h3><p>{ANSWER}</p>
<p id="head-note">{HOW}</p>
<div id="band-check" hidden>
<div class="bow-measures">
<div><label for="head-measure">Head circumference</label>
<div class="measure-field"><input id="head-measure" type="text" inputmode="decimal" autocomplete="off" maxlength="8" placeholder="e.g. 55" aria-describedby="head-note">
<select id="head-unit" aria-label="Head measurement unit"><option value="cm">cm</option><option value="in">inches</option></select></div></div>
<div><label for="wig-measure">With wig (optional)</label>
<div class="measure-field"><input id="wig-measure" type="text" inputmode="decimal" autocomplete="off" maxlength="8" placeholder="e.g. 57" aria-describedby="head-note">
<select id="wig-unit" aria-label="Wig measurement unit"><option value="cm">cm</option><option value="in">inches</option></select></div></div>
</div>
<output for="head-measure head-unit wig-measure wig-unit" id="head-result" aria-live="polite"></output>
</div>
<div class="bow-toolbar" hidden><label for="hat-colour">Hat colour</label>
<select id="hat-colour">{filters}</select><span id="bow-count" role="status"></span></div>
<div class="bow-grid">{''.join(columns)}</div><p class="note">{PRICES}</p>
<div class="option-links"><a class="ref" href="{escape(black)}">Secret Morning News · black · 56–58 cm ↗</a>
<a class="ref" href="{escape(red)}">Hare Hunter · red clip-on crown · preorder ↗</a></div>
<p class="note">The crown fastens with clips. The beret measurements do not apply to it.</p></div>"""
    return data, sources, html, "\n".join(md)
