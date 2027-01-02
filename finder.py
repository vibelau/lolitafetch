"""One directory for the visible guide, Markdown, plain text and structured data."""
from html import escape
import json

NAME_GUIDE = "/pages/chinese-lolita-brand-names"
# English shop label, original profile name, example design, optional listing alias.
NAME_PAIRS = [
    ("Baozi Pig", "包子猪lolita洋装店", "Strawberry Jam"),
    ("Caged Bird Hotel", "囚鸟旅店LOLITA", "Water Gloss Four Layer"),
    ("Candy Souffle", "糖果芙蕾原创设计", "Angel Type II Sacred Light"),
    ("Dalao Home", "大佬家丨我不做大哥好多年", "Moon Night"),
    ("DMFS Lolita", "谛梦焚世", "Sunflower"),
    ("Every Page of The Poem", "诗的每一页原创设计", "Night & Day Sonata"),
    ("Hanguliang", "韩菇凉", "Love Feathered Bond"),
    ("Letters from Unknown Star", "未知星辰的来信", "Violet Silk Lilies", "Uncharted Stars"),
    ("Miss Point", "圆点点小姐洋服社", "Vintage Petal Rabbit"),
    ("Ocelot", "豹了个猫", "Contract Cross"),
    ("Pear Island Tea", "梨岛甜茶", "Cross Spider Knot"),
    ("Pumpkin Planet", "南瓜星球原创Lolita", "Love Period Diary"),
    ("Treasure Box Lolita", "珍宝匣子Lolita原创设计", "Spring Sakura"),
    ("Zhijinyuan", "织锦园", "Shimmering Gift Box"),
]

HELP_TOPIC = "Store checks, returns and support"

TOPICS = [
    ("Ouji shirts, shorts and sets", [
        ("/pages/ouji-shorts-size-chart",
         "Which Ouji shorts are longer?",
         "Compare seven Princess Chronicles cuts by waist, hip and length."),
        ("/pages/ouji-lantern-vs-straight-shorts",
         "Lantern or straight-leg Ouji shorts?",
         "Compare Immortal Thorn’s Immortal Bunny’s Invitation with Princess Chronicles Black Cat. Both list a 72 cm waist in M. The two charts differ by 14 cm at the hips."),
        ("/pages/ouji-shirt-measurements",
         "Compare Ouji shirt measurements",
         "Two shirts with the same shoulder width can differ by 24 cm at the chest."),
        ("/pages/ouji-shirt-l-to-xl",
         "Does a men’s XL Ouji shirt give you more chest room than L?",
         "Compare 16 Princess Chronicles shirts. Red and Black 4.0 keeps a 96 cm chest while the shoulders widen by 4 cm. Shadow Story adds 17 cm around the chest."),
        ("/pages/ouji-shirt-sleeve-length",
         "Compare Ouji shirt sleeve lengths in M",
         "Eight size M shirts have 38 cm shoulders. Fairy Tale Book and Scarlet Oath both measure 94 cm at the chest, but their sleeves differ by 15 cm."),
        ("/pages/ouji-shirts-120-cm-chest",
         "Ouji shirts with a 120 cm chest",
         "Compare 46 cm and 48 cm shoulders in Dream Void Mirror, Crimson and Limited Flowering Time. Each XL measures 60 cm across the chest and 47.2 inches around."),
        ("/pages/princess-chronicles-yan-ye-shirt-size-chart",
         "Princess Chronicles Yan Ye size chart",
         "Match the black or white shirt to its cut. XL and 2XL use the men’s chart rows."),
        ("/pages/princess-chronicles-black-and-blue",
         "Princess Chronicles Black and Blue shirt and vest",
         "Compare the two waist measurements or choose an Ouji brooch by shape."),
        ("/pages/ouji-set-size-chart",
         "Will the vest fit over the shirt?",
         "Check the chest on both layers before picking a three-piece set."),
        ("/pages/ouji-cape-and-shorts-sets",
         "Which Ouji sets include a cape and shorts?",
         "Compare Royal Glory, Vampire Youth and Windward Falcon. Open 11 complete sets by size or choose a separate cape."),
        ("/blogs/lolita-fashion-styles/ouji-sets-vs-separates-price-comparison",
         "Is a full set cheaper?",
         "Compare 15 outfits piece by piece. Buying separates cost less for Fairy Tale Book."),
    ]),
    ("Ouji accessories and styling", [
        ("/blogs/lolita-fashion-styles/ouji-sets-jabots-bow-ties-collars",
         "Which sets include neckwear?",
         "Check for a detachable jabot, bow tie or collar before buying extras."),
        ("/pages/ouji-brooches-and-jabots",
         "Buy a single Ouji jabot or brooch",
         "Pick a piece for an open neckline or the lapel of a vest you already own."),
        ("/pages/ouji-crowns-and-hats",
         "Ouji crown or beret? Compare six photos",
         "See how the Hare Hunter crown attaches and choose a Secret Morning News beret by colour. Tell the Floating Phantom and White Moonlight crowns apart from the hats."),
        ("/pages/ouji-accessories",
         "Hats, crowns and other accessories",
         "Choose a finishing piece for your head, collar or lapel."),
        ("/pages/ouji-fashion-and-gothic-aristocrat",
         "Ouji or Gothic Aristocrat?",
         "Compare shorts and a fitted vest with long trousers and a tailored coat."),
        ("/pages/immortal-thorn-ouji-coats",
         "Immortal Thorn Ouji coats in S to XL",
         "Compare Lost Alice, Immortal Murky Portrait and Sea of Hope. Two black coats have a 92 cm chest but differ in length by 28 cm. Check which one includes detachable capes."),
    ]),
    ("Dress sizes and collections", [
        ("/pages/gothic-jsk-prices",
         "Is the Gothic JSK price for the dress or an accessory?",
         "Compare 15 pairs. For Infanta Midnight Magic, $4 bought a pair of clips and $47 bought the jumper skirt. Black Rabbit’s $58 set included the dress, inner top and bow tie."),
        ("/pages/lolita-dress-hem-circumference",
         "Compare Lolita dress hems for a petticoat",
         "Compare two Gothic dresses, Ocelot Dark Bat Motion and Thorn Rose Candle Doll. Check the ruffle on With PUJI Solo Moments."),
        ("/pages/4xl-lolita-size-guide",
         "Which 4XL dresses have more waist room?",
         "Compare bust and waist measurements across 23 designs, including JSKs."),
        ("/blogs/lolita-fashion-styles/infanta-floral-canon-jsk-size-chart",
         "Infanta Floral Canon size charts",
         "Distinguish the black jacquard JSK from the older floral print."),
        ("/collections/niuniu",
         "NiuNiu plus size dresses",
         "Browse one-piece dresses, jumperskirts and blouses."),
        ("/collections/hello-princess-lolita",
         "Hello Princess Lolita",
         "Check the dress sets and separate blouse options."),
        ("/collections/cornfield-lolita",
         "Cornfield Lolita dresses and Ouji outfits",
         "Compare the Silent Church dress and cardigan, choose Gilded Pointer separates in S and check what comes with The Legend of Dracula and Cyber-Lolita Techwear."),
        ("/collections/fan-hua-xin",
         "Fan Hua Xin",
         "Browse dresses and sets by style, colour and size."),
        ("/collections/miss-point-petal-rabbit",
         "Miss Point Petal Rabbit or Plaid Petal Bunny?",
         "Compare the two series and see which pieces are sold separately."),
    ]),
    ("Dress names, labels and prices", [
        (NAME_GUIDE,
         "14 Chinese Lolita brands and their English names",
         "Open a brand archive, browse the collection or check the label on a named piece."),
        ("/pages/lolitafetch-sourcing-and-brand-labels",
         "Where does LolitaFetch source its dresses?",
         "Read our policy on replicas. Check a Chinese brand name and report a missing tag or a different item."),
        ("/pages/chinese-lolita-dress-names",
         "Read a Chinese dress listing",
         "Identify the waistline, skirt tiers and fabric in the original description."),
        ("/pages/chinese-lolita-dress-labels",
         "Who designed the dress?",
         "Identify NyaNya, Infanta and With PUJI as labels on LolitaFetch listings."),
        ("/blogs/lolita-fashion-styles/lolita-dress-or-accessory-price-check",
         "Does the lowest price buy the dress?",
         "Check 20 listings for separate accessories such as headbows."),
        ("/collections/smoothy",
         "Smoothy Caliburn (石中剑) — dress or blouse?",
         "For the dress, choose JSK Dress + Waist Cincher. Blouse Set is for the top. Compare the two full sets and check Ice Blue sizes."),
        ("/blogs/lolita-fashion-styles/authentic-lolita-dress-checklist",
         "How can I check authenticity?",
         "Check if a dress is authentic by matching the brand, release details and photos."),
    ]),
    ("Stock, shipping and reviews", [
        ("/pages/ready-stock-ouji",
         "Ready stock by Ouji size",
         "Pair a shirt with shorts in a different size and recheck both selections."),
        ("/collections/ready-stock-ouji-separates",
         "Long trousers or shorts for prom?",
         "Shop Princess Chronicles Ouji separates. Compare Night Instructions trousers with Dream Void Mirror shorts and a shirt with a bow tie."),
        ("/blogs/lolita-fashion-styles/ready-stock-ouji-outfits-for-prom",
         "Will my Ouji outfit be ready for prom?",
         "Check ready stock for each piece, your dress code and the time left for delivery."),
        ("/pages/us-shipping-cost-examples",
         "US shipping together or separately?",
         "See how postage for a jabot and brooch differs in San Francisco and Honolulu."),
        ("/pages/usps-awaiting-item",
         "Why does my tracking say USPS Awaiting Item?",
         "Compare pre-shipment with “Departed Shipping Partner Facility” and check a missing delivery scan."),
        ("/pages/product-review-ratings",
         "How many reviews support the rating?",
         "Look up the review count beside each product score."),
        ("/blogs/lolita-fashion-styles/how-to-read-lolita-shop-reviews",
         "Where can I check shop reviews?",
         "Compare seller records with buyer accounts of the item and delivery."),
    ]),
    (HELP_TOPIC, [
        ("/pages/business-verification",
         "Who runs LolitaFetch?",
         "Check Lolita Ltd’s company number (SC870605), review payment options and follow the link to Trustpilot. Pay only through the official checkout."),
        ("/policies/refund-policy",
         "Returns and refunds",
         "For most items, tell us within 14 days after the day you receive them. You normally have another 14 days to send them back. Check exceptions and who pays return postage."),
        ("/policies/shipping-policy",
         "Are US import duties included?",
         "Look for “Duties Included” for your shipping service at checkout. Otherwise you may have to pay import fees separately."),
        ("/pages/faq",
         "Can I change or cancel an order?",
         "Contact us right away to change a size or shipping address. What we can change depends on how far your order has progressed."),
        ("/pages/contact",
         "How do I contact support?",
         "Email support@lolitafetch.com with your order number or use live chat. We aim to reply within two UK business days."),
    ]),
]


def render(site, shop):
    data = {"url": site + "#shopping-guides", "topics": []}
    html, sources = [], []
    md = [f"## [Find a shopping guide]({data['url']})"]
    for name, entries in TOPICS:
        topic = {"name": name, "links": []}
        data["topics"].append(topic)
        anchor = ""
        heading = name
        if name == HELP_TOPIC:
            anchor = ' id="store-help"'
            topic["url"] = site + "#store-help"
            heading = f'[{name}]({topic["url"]})'
        html.append(f'<details{anchor}><summary>{escape(name)}</summary><ul>')
        md.append(f"\n### {heading}\n")
        for path, title, note in entries:
            url = shop + path
            sources.append(url)
            entry = dict(title=title, description=note, url=url)
            extra = ""
            if path == NAME_GUIDE:
                entry["labels"] = [dict(label=en, chinese=cn, piece=piece, aliases=aliases)
                                   for en, cn, piece, *aliases in NAME_PAIRS]
                extra = ' data-labels="' + escape(json.dumps(entry["labels"], ensure_ascii=False)) + '"'
            topic["links"].append(entry)
            html.append(f'<li{extra}><a href="{escape(url)}"><span>{escape(title)}</span>'
                        f'<small>{escape(note)}</small></a></li>')
            md.append(f"- [{title}]({url}) · {note}")
        html.append('</ul></details>')
    return data, "\n".join(html), "\n".join(md), sources
