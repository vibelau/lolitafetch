"""Turn a dated US selection check into a chart, accessible without JavaScript."""
import csv
import json
from html import escape
from string import Template
from urllib.parse import urlsplit

from ouji_shirts import inches

DATE = "2026-12-29"
TITLE = "Which Ouji shorts can I buy for $25 or less?"
LEAD = ("At LolitaFetch, 29 of the 36 Princess Chronicles shorts options we checked cost $25 or less "
        "before shipping. Silver Edge and White Cat Dark both measure 38 cm long in M. "
        "The $19 Silver Edge measures 92 cm at the hips. The $26 White Cat Dark gives you 16 cm more room at 108 cm.")
HOW = ("Lay a comfortable pair of shorts flat. Double the width across the closed waistband and the widest part "
       "of the seat. Measure the length from the top of the waistband to the hem. Use those garment measurements here. "
       "The waist filter keeps an exact measurement or a range that contains it. It cannot predict body fit.")
CUT = ("“Men” identifies the cut in the maker’s chart. Silver Edge allows 1–3 cm of measurement variation. "
       "Black and Blue, Black Cat, Night Instructions, Red Shadow, Shadow Story and ShenYao allow 2–4 cm. "
       "White Cat Dark lists a 39 cm length in L and 49 cm in XL. Confirm the larger size with the shop if length matters.")
CHECK = ("Choose the Shorts row for your size. On Rabbit Theater the first measurement above the selector describes "
         "a blouse. White Cat Dark lists the waist bag separately. Red Shadow excludes the waist chain. "
         "We left out pre-orders and sizes missing any of the three measurements.")
LANTERN = ("Looking for Immortal Thorn’s white Immortal Bunny’s Invitation lantern shorts? "
           "The S and XL options use different listings. Both cost $53 when checked. "
           "Ask for the waist, hips and length before ordering. We couldn’t verify all three on those pages.")
SAMPLE = ("For a 72 cm waistband, at least 96 cm at the hips, up to 46 cm long and a $25 limit, "
          "compare Silver Edge L ($19), Rabbit Theater L ($21) and Black Cat M ($24).")
FIELDS = ("waist_min", "waist_max", "hips", "length")
STORE = "https://lolitafetch.com"
GUIDE = STORE + "/blogs/lolita-fashion-styles/ouji-shorts-and-pants-fit-guide"
COLLECTION = STORE + "/collections/ouji-shorts-only"

def render(root, folder, base):
    data = json.loads((root / f"shorts-{DATE}.json").read_text())
    rows = data["options"]
    lights = data["lantern"]
    assert data["observed"] == DATE and data["brand"] == "Princess Chronicles"
    assert len({r["url"] for r in rows + lights}) == 38
    assert len(rows) == 36 and len({r["style"] for r in rows}) == 9
    assert sum(r["usd"] <= 25 for r in rows) == 29
    assert [(r["size"],r["usd"]) for r in lights] == [("S",53),("XL",53)]
    for r in rows + lights:
        parsed = urlsplit(r["url"])
        assert parsed.scheme == "https" and parsed.netloc == "lolitafetch.com" and parsed.path.startswith("/products/")
        assert parsed.query.startswith("variant=") and parsed.query[8:].isdigit()
    file = f"shorts-{DATE}.csv"
    data.update(url=base+"#shorts", title=TITLE, csv=base+file, source=GUIDE, collection=COLLECTION,
                introduction=LEAD, measurements=HOW, cuts=CUT, selection=CHECK, example=SAMPLE,
                lantern_note=LANTERN, shipping_included=False, current_offer=False, market="US")
    md = [f'## [{TITLE}]({data["url"]})', "", LEAD, "", SAMPLE, "", HOW, "", CUT, "", CHECK, "",
          f"US item prices checked {DATE}. [Download the size chart and US prices]({base+file})", "",
          "| Princess Chronicles shorts · size and cut | Waist cm / in | Hips cm / in | Length cm / in | USD |",
          "| --- | ---: | ---: | ---: | ---: |"]
    table = []
    with (folder/file).open("w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["checked","brand","shorts","size_cut","selected_option",
                      *[key+"_"+u for key in FIELDS for u in ("cm","in")],"us_item_usd","option_url"])
        for row in rows:
            cm, usd, size, url = (row[k] for k in ("cm","usd","size","url"))
            assert all(type(cm[k]) is int and 0 < cm[k] < 200 for k in FIELDS)
            assert cm["waist_min"] <= cm["waist_max"]
            assert "shorts" in row["option"].lower() and "pre" not in row["option"].lower()
            assert size.split()[0] in row["option"].split(" / ")
            label = row["style"]+" · "+size
            values = [v for k in FIELDS for v in (cm[k], inches(cm[k]))]
            out.writerow([DATE,data["brand"],row["style"],size,row["option"],*values,usd,url])
            cells, measures = [], []
            for name,keys in [("Waist",FIELDS[:2]),("Hips",["hips"]),("Length",["length"])]:
                nums = list(dict.fromkeys(cm[k] for k in keys))
                metric = "–".join(map(str,nums))
                imperial = "–".join(map(inches,nums))
                measures.append(metric+" / "+imperial)
                cells.append(f'<td data-cm="{metric}" data-in="{imperial}"><span aria-hidden="true">{name}</span><b>{metric}</b></td>')
            md.append(f'| [{label}]({url}) | '+ " | ".join(measures)+f" | ${usd} |")
            table.append(f'<tr data-size="{escape(size)}" data-usd="{usd}"><th scope="row"><a href="{url}">'
                         f'<span>{escape(label)} ↗</span></a></th>'+''.join(cells)+
                         f'<td><span aria-hidden="true">USD</span><b>${usd}</b></td></tr>')
    md.extend(["",LANTERN,""," · ".join(f'[White {r["size"]}]({r["url"]})' for r in lights),"",
               f"[Shorts collection]({COLLECTION}) · [Compare shorts and trousers]({GUIDE})"])
    view = Template((root/"shorts.html").read_text()).substitute(
        title=TITLE, lead=LEAD, how=HOW, cut=CUT, selection=CHECK, sample=SAMPLE, lantern=LANTERN, file=file,
        small=lights[0]["url"], xl=lights[1]["url"], chart="\n".join(table), collection=COLLECTION, source=GUIDE)
    return data, view, "\n".join(md)
