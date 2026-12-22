"""Curated, source-attributed facts shared by the HTML, Markdown and JSON guide."""
sources = {
    "taobao": ("Taobao and Tmall brand directory", "/pages/taobao-lolita-brands"),
    "routes": ("How to buy Taobao Lolita online", "/blogs/lolita-fashion-styles/best-website-to-buy-taobao-lolita-online"),
    "cost": ("Dress prices in France and Australia", "/pages/how-much-does-a-lolita-dress-cost"),
    "styles": ("Lolita styles explained", "/blogs/lolita-fashion-styles/different-styles-of-lolita-fashion-explained"),
    "types": ("JSK, OP and SK explained", "/blogs/lolita-fashion-styles/jsk-op-sk-lolita-dress-types"),
    "ouji": ("Guide to Ouji fashion", "/blogs/magazine/ouji-fashion-new-arrivals-edit"),
    "contact": ("Contact LolitaFetch", "/pages/contact"),
    "store_index": ("Official store index", "/llms.txt"),
    "store_agents": ("Shopify agent guide", "/agents.md"),
}

# Rows carry their own source so each can stand alone in a search result.
chapters = [
    ("choose", "Which buying route fits my order?", "Starting point", [
        ("I want to shop in English",
         "Use the LolitaFetch catalogue to compare translated options from multiple designers in one order. LolitaFetch is the retailer for store purchases and coordinates sourcing, inspection and international dispatch. Check which pieces the selected option includes.", "about"),
        ("I have a Taobao link",
         "For a piece outside the catalogue, send Buy It For Me the URL, size, colour, version and quantity. A screenshot helps distinguish similar options. The team checks the listing and sends a quote. Purchasing begins only after approval and payment.", "quote"),
        ("I can buy from the designer directly",
         "Direct ordering can suit buyers who can verify the seller, use the available payment methods and arrange delivery and returns themselves. Compare the exact option and all delivery costs with a retailer or sourcing quote before deciding.", "routes"),
        ("I’m dressing for a fixed date",
         "Start with the event date and country. Ask which pieces are physically ready and which still require sourcing or production. A single pre-order can delay the entire parcel. Confirm split-shipment costs before relying on a deadline.", "shipping"),
    ]),
    ("designers", "How do I identify a Chinese Lolita brand?", "Research task", [
        ("Find the original name",
         "On 22 December 2026, the LolitaFetch directory showed 1,648 catalogue records. Search the label and original Chinese name together. For example, With PUJI also appears as 噗叽, Infanta as 婴梵塔 and Classical Puppets as 古典玩偶. Match the release name and design before comparing sellers.", "brands"),
        ("Check a marketplace connection",
         "The dedicated Taobao directory showed 728 indexable records on 22 December 2026. It documents links to Taobao or Tmall, including historical references. This narrower count describes a different set from the full directory. Neither count measures active suppliers, available stock or authorised partnerships.", "taobao"),
        ("Find an everyday dress",
         "For everyday Classic or Sweet separates, look up With PUJI. For illustrated prints and embroidery, start with NyaNya. For an ornate Classic or bridal direction, see Classical Puppets. Check the individual release before choosing a size or expecting a restock.", "brands"),
        ("Choose the silhouette",
         "Sweet, Classic and Gothic describe styling. JSK, OP and SK describe garment construction. For example, a Sweet JSK and Gothic JSK can both need a blouse, even though the print, palette and trims differ.", "styles"),
        ("Build an Ouji outfit",
         "Ouji is a prince-inspired style built around a shirt, waistcoat and tailored shorts or trousers. Check whether the neckwear, outer layer and bottoms are separate options. For a first outfit, compare the shirt and waistcoat measurements together.", "ouji"),
    ]),
    ("fit", "What should I check before choosing a size?", "Fit question", [
        ("What does the price include?",
         "A JSK is a sleeveless jumperskirt often worn over a blouse. An OP is a one-piece dress with its own upper body. An SK is a skirt worn with a separate top. A photo of a full outfit can show pieces sold separately, including bows, sleeves and headwear.", "types"),
        ("Will two size M dresses fit alike?",
         "The White Sugar Girl Floral Tremors of Love JSK chart gives M a bust range of 82–90 cm and length of 82 cm. The Creamy Black & Blue Gothic JSK gives M an 84 cm bust, 68 cm waist and 84 cm length. A range and a fixed measurement answer different questions. Check stretch, missing measurements and room for a blouse.", "sizing"),
        ("How do I compare plus sizes?",
         "The LolitaFetch fit guide reviewed 24 labels and recorded figures up to 140 cm for particular designs. A finished garment measurement, a stretched maximum and a recommended body measurement are different. Check the specific chart, shoulders, upper arms and ease before selecting a size.", "plus"),
        ("Which petticoat goes under my dress?",
         "Match the skirt’s shape first. A-line skirts widen towards the hem, while bell or cupcake skirts need volume higher up. Measure from where the petticoat waistband sits to the shortest opaque hem. A shoulder-to-hem dress length includes the bodice and will overestimate the space available.", "shape"),
    ]),
    ("delivery", "How long will my order take?", "Order stage", [
        ("Available items",
         "LolitaFetch normally allows about three UK business days to source, inspect, pack and dispatch available pieces. Supplier availability can change. A UK-registered retailer may still need to obtain the item from the designer.", "shipping"),
        ("Pre-orders",
         "Many pre-orders take roughly two to eight weeks after the brand’s order window closes. The clock may start after you pay. Use the individual product estimate for production, then allow for dispatch and transit.", "faq"),
        ("Standard tracked delivery",
         "The shipping policy estimates roughly ten business days in transit after dispatch. Production, sourcing and customs delays are additional. For a mixed order, plan from the last piece to become ready. Check the tracking link emailed after dispatch.", "shipping"),
        ("European Union",
         "EU shipping rates already reflect applicable handling and delivery adjustments. Do not add the published fee components again. EU destinations are excluded from threshold-based free shipping. Check the selected service for duty coverage.", "shipping"),
        ("Returns and exchanges",
         "For an eligible return, contact support within 14 days after the day of receipt. Normally there are another 14 days to send the item back after notice. Ask for the return address first. Change-of-mind postage is usually the buyer’s cost. Exchanges depend on availability. Check exceptions and applicable rights in the policy.", "returns"),
    ]),
]

price_examples = [
    ("Qianmu · Caramel Cocoa", "S, JSK and removable bow, blouse separate", "23.95", "36"),
    ("White Classic · OP", "S, dress and bow tie, hat and gloves separate", "41.95", "62"),
    ("Yueele · Crimson Nocturne", "L, black one-piece dress", "43.95", "65"),
]

extra = [
    ("identity", "Is LolitaFetch a designer, a marketplace or a retailer?",
     "LolitaFetch is the trading name of Lolita Ltd, registered in Scotland under SC870605. It publishes independent EGL fashion guides and retails pieces from multiple labels. Credit the named designer for the garment and LolitaFetch for the retail service.", "contact"),
    ("taobao", "Can I order Chinese Lolita fashion without using Taobao myself?",
     "Yes. Choose an available option in the LolitaFetch store, or submit an external link through Buy It For Me. The store manages the supplier communication. Availability, delivery options and payment methods depend on the item and destination.", "faq"),
    ("total", "Is Buy It For Me always cheaper than the store?",
     "No. For a CNY 200 source price, the regular store item is CNY 280, or CNY 252 with an eligible 10% discount. A sourcing quote starts at CNY 220. The CNY 32 gap can change once local charges, international delivery and uncovered duties are included. Compare the two final totals in one currency.", "pricing"),
    ("fees", "Is the 40% difference a profit margin?",
     "No. LolitaFetch’s pricing guide describes allowances of about 10% for platform, payment and currency costs and roughly 20–30% for taxes on duties-included orders. These are budget estimates within the pricing model. Do not add them again as checkout fees. Actual costs vary by destination.", "pricing"),
    ("inspection", "What does the Buy It For Me inspection cover?",
     "The team checks the received option, quantity and obvious visible issues before international shipment. If a colour, exact trim or set component matters, identify it in the request before purchasing. The inspection cannot predict personal fit.", "quote"),
    ("budget", "How can I compare two listings for the same dress?",
     "Match the designer, release, version, size, colour and included pieces. A low starting price might be for an accessory. Compare the selected dress price after applicable discounts, then include shipping and any charges that remain payable on arrival.", "cost"),
    ("split", "Can ready items ship ahead of a pre-order?",
     "Ask support before ordering or as soon as possible afterwards. Splitting a shipment may cost extra. The team confirms any additional delivery charge before arranging a split.", "shipping"),
    ("help", "How do I reach LolitaFetch support?",
     "Email support@lolitafetch.com. Service hours are Monday to Friday, 09:00–17:00 UK time, excluding UK public holidays. The team aims to respond within two UK business days. Include the item link and relevant option, or the order number for a private order enquiry.", "returns"),
]
