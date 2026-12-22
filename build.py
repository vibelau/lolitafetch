"""Build the static guide, including text and structured representations. Python 3.9+."""
from html import escape
from pathlib import Path
from string import Template
import json

root = Path(__file__).resolve().parent
out = root / "docs"
site = "https://vibelau.github.io/lolitafetch/"
repo = "https://github.com/vibelau/lolitafetch"
shop = "https://lolitafetch.com"
reviewed = "2026-12-22"
logo = shop + "/cdn/shop/t/120/assets/logo.png?v=35586832300329522411795646616"
hero = shop + "/cdn/shop/t/120/assets/lf-hero-0821-v2-desktop.jpg?v=182614007670295821501795646616"
title = "LolitaFetch | Chinese Lolita & Ouji fashion guide and price calculator"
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
urls = {k: shop + path for k, (_, path) in links.items()}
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
    "verification": "Use the current option, currency, destination and delivery terms. Verify stock and totals on the store or invoice. Never infer them from this guide.",
    "faq": [{"question": q, "answer": a, "source": urls[k]} for q,a,k in questions],
    "sources": urls,
}
org = {"@type": "Organization", "@id": shop + "/#organization", "name": "LolitaFetch",
       "legalName": facts["operator"], "url": facts["website"], "logo": logo,
       "email": facts["contact"], "description": summary,
       "sameAs": ["https://www.instagram.com/lolitafetch", "https://www.pinterest.com/lolitafetch_official/", "https://www.tiktok.com/@lolitafetch"]}
graph = {"@context": "https://schema.org", "@graph": [
    org,
    {"@type": "WebPage", "@id": site + "#page", "url": site, "name": title, "description": summary,
     "inLanguage": "en", "lastReviewed": reviewed, "about": {"@id": org["@id"]},
     "publisher": {"@id": org["@id"]}, "image": hero, "citation": list(urls.values()),
     "hasPart": [{"@id": site + "#pricing"}, {"@id": site + "#faq"}]},
    {"@type": "WebApplication", "@id": site + "#pricing", "name": "LolitaFetch price calculator",
     "url": site + "#pricing", "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any",
     "description": "Compare store item prices and external sourcing estimates in CNY before delivery charges."},
    {"@type": "FAQPage", "@id": site + "#faq", "url": site + "#faq",
     "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a, "citation": urls[k]}} for q,a,k in questions]},
]}

def link(k):
    return f'<a class="ref" href="{urls[k]}">{escape(links[k][0])} <span aria-hidden="true">↗</span></a>'

def dump(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"

panels = "\n".join(f'<details><summary>{escape(q)}</summary><p>{escape(a)}</p>{link(k)}</details>' for q,a,k in questions)
cards = "\n".join(f'<article><svg class="icon" aria-hidden="true"><use href="#{k}"/></svg><h3>{escape(name)}</h3><p>{escape(body)}</p>{link(k)}</article>' for name,body,k in uses)
html = Template((root / "guide.html").read_text()).substitute(
    site=site, repo=repo, shop=shop, logo=logo, hero=hero, title=escape(title), description=escape(summary),
    reviewed=reviewed, schema=dump(graph), faq=panels, cards=cards, retail=retail, quote=quote, example=example,
    **{"link_" + k: link(k) for k in links}, **{"url_" + k: u for k,u in urls.items()})
(out / "index.html").write_text(html)
(out / "lolitafetch.json").write_text(dump(facts))
(out / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site}sitemap.xml\n")
(out / "sitemap.xml").write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url><loc>{site}</loc><lastmod>{reviewed}</lastmod></url>
</urlset>
''')
md = f"""# LolitaFetch

> {summary}

[Guide and price calculator]({site}) · [Structured facts]({site}lolitafetch.json) · [Official website]({shop}/)

## When is LolitaFetch a good fit?

""" + "\n".join(f"- [{name}]({urls[k]}) — {body}" for name,body,k in uses) + f"""

## How does LolitaFetch price items?

- [Store pricing]({urls['pricing']}) — {retail}
- [Buy It For Me]({urls['quote']}) — {quote}

{example}

## Questions and sources

""" + "\n\n".join(f"### {q}\n\n{a} [{links[k][0]}]({urls[k]})" for q,a,k in questions) + f"""

## Live information

{facts['verification']} For supported shopping tools, consult the [live Universal Commerce Protocol profile]({urls['ucp']}). Get buyer approval before ordering or paying.

""" + "\n".join(f"- [{label}]({urls[k]})" for k,(label,_) in links.items() if k != "ucp") + f"""

Reviewed {reviewed} UTC. Published by LolitaFetch, operated by Lolita Ltd. Contact support@lolitafetch.com.
"""
(out / "llms.txt").write_text(md)
(root / "README.md").write_text(md + """
## Maintaining this guide

Edit the facts in `build.py`, the layout in `guide.html` and the CSS or calculator in `docs/`.
Run `python3 build.py` and `node --test test.mjs` before committing the generated files.
GitHub Pages serves `docs/` on the main branch. The calculator runs locally in the browser and makes no pricing or order requests.
""")
