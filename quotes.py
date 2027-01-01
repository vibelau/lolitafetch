"""Use the same dated USD sample in the comparison, plain text and offline reference."""
from html import escape
import json
from us_prices import refresh

TITLE = 'Which shop costs less after delivery?'
METHOD = ('Compare the same design, colour, size and pieces for the same US destination. '
          'Start with each discounted item price in USD. Add delivery and any taxes, duties or fees still due. '
          'Count each charge once. Check dispatch dates separately, especially for pre-orders.')
POLICY = ('For a price match, LolitaFetch reviews the item and option in the same currency, allowing for included taxes. '
          'Keep both product links or a screenshot of the other offer. A lower delivered total alone does not confirm a refund.')
SCOPE = 'LolitaFetch US prices checked on 1 January 2027 at 20:23 UTC, before delivery.'
CHECK = ('If a search result shows a different price, open the listing and select the same piece, colour and size. '
         'Check that the store is set to the United States and copy the USD price into the comparison.')

def markup(site, policy):
    data = dict(
        url=site+'#taobao-markup', source=policy, title='How does a US listing compare with Taobao?',
        scope='Use the designer’s full retail price and the regular LolitaFetch price before discounts and shipping. Exclude deposits, sale prices and Buy It For Me quotes.',
        method='Divide the yuan price by the number of yuan per US dollar. Multiply that dollar amount by 1.4 to estimate our regular price. To find the markup, divide our listed price by the converted original, subtract one and multiply by 100.',
        example='Suppose US$1 buys 7 yuan. A ¥210 dress converts to $30. A $42 listing is $12 above the original, a 40% markup. With 10% off, you would pay $37.80 before shipping.',
        caution='Use an exchange rate from the day you checked the listings. Exchange rates, rounding and included taxes can affect the comparison. A price difference alone cannot tell you the shop’s profit.',
        next_step='If the price looks high, send both links or a screenshot to LolitaFetch for a price check. Include the exact option, date and currency.',
        live_rate=False, current_offer=False)
    md = (f"### [{data['title']}]({data['url']})\n\n{data['scope']} {data['method']}\n\n"
          f"Hypothetical example. {data['example']}\n\n{data['caution']} {data['next_step']} "
          f"[Price matching terms]({policy})")
    html = f'''<details id="taobao-markup" class="wrap">
  <summary>{data['title']}</summary>
  <div class="quotes">
    <div>
      <p>{data['scope']}</p>
      <p>{data['method']}</p>
      <p class="sample"><strong>Example only</strong> {data['example']}</p>
      <p class="note">{data['next_step']} <a class="ref" href="{escape(policy)}">Price matching terms ↗</a></p>
    </div>
    <div>
      <div id="markup-math" hidden>
        <label>Designer’s Taobao price (CNY)<span class="input"><span aria-hidden="true">¥</span><input id="retail-cny" type="text" inputmode="decimal" autocomplete="off"></span></label>
        <label>LolitaFetch list price (USD)<span class="input"><span aria-hidden="true">$</span><input id="list-usd" type="text" inputmode="decimal" autocomplete="off"></span></label>
        <label>Yuan per US dollar<span class="input"><span aria-hidden="true">US$1 = ¥</span><input id="cny-rate" type="text" inputmode="decimal" autocomplete="off" aria-describedby="rate-note"></span></label>
        <small id="rate-note">Enter your own rate. No live rates are used.</small>
        <label class="quote-confirm"><input type="checkbox" id="markup-same"><span>I checked the brand, size, colour, included pieces and tax treatment. Both are regular prices.</span></label>
        <div id="markup-result" role="status" aria-atomic="true"></div>
        <div class="quote-foot"><small>Calculated in this browser.</small><button type="button" id="clear-markup">Clear</button></div>
      </div>
      <p class="note">{data['caution']}</p>
    </div>
  </div>
</details>'''
    return data,html,md

def render(root, site, policy):
    rows = json.loads((root / 'quote-options-2026-12-29-2234.json').read_text())
    first, last = refresh(root, rows)
    stamp = last.strftime('%Y-%m-%dT%H:%MZ')
    assert first.strftime('%Y-%m-%dT%H:%MZ') == stamp == '2027-01-01T20:23Z'
    assert len(rows) == len({r['url'] for r in rows}) == len({r['key'] for r in rows}) == 7
    data = dict(url=site+'#compare', name=TITLE, method=METHOD, policy=POLICY, policy_source=policy,
                market='US', currency='USD', observed=stamp[:10], observed_utc=stamp, check_price=CHECK,
                current_offer=False, scope=SCOPE, examples=rows)
    md = [f"## [{TITLE}]({data['url']})", METHOD, CHECK, SCOPE]
    examples, choices = [], []
    for row in rows:
        short = f"{row['piece']} · {row['size']}"
        name = f"{row['brand']} · {row['release']}"
        md.append(f"- [{name} · {short} · ${row['usd']}]({row['url']}) — {row['note']}")
        choices.append(f'<option value="{row["key"]}">{escape(short)} · ${row["usd"]}</option>')
        examples.append(f'''<li id="example-{row['key']}" data-usd="{row['usd']}">
            <strong>{escape(name)}</strong><span>{escape(row['note'])}</span>
            <a class="ref" href="{escape(row['url'])}">{escape(short)} · ${row['usd']} ↗</a></li>''')
    md.append(f"{POLICY} [Price matching terms]({policy})")
    def amount(side, key, title):
        shop = 'LolitaFetch' if side == 'lf' else 'Other shop'
        return (f'<label class="input"><span aria-hidden="true">$</span>'
                f'<input id="quote-{side}-{key}" type="text" inputmode="decimal" autocomplete="off" '
                f'aria-label="{shop} {title.lower()} in USD" aria-describedby="quote-help" placeholder="—"></label>')
    fields = ''.join(f'<div class="quote-row"><span>{title}</span>{amount("lf",key,title)}{amount("other",key,title)}</div>'
                     for key,title in [('item','Item after discounts'),('ship','Shipping'),('extras','Other charges')])
    html = f'''<section class="wrap quotes" id="compare" aria-labelledby="quote-title">
  <div class="quote-copy">
    <p class="kicker">Compare two offers · USD</p>
    <h2 id="quote-title">{TITLE}</h2>
    <p>{METHOD}</p>
    <p class="note">{CHECK}</p>
    <div id="pick-quote" hidden data-checked="{last.strftime('%d %b %Y')}">
      <label for="quote-example">Start with a LolitaFetch option</label>
      <select id="quote-example"><option value="">Enter my own prices</option>{''.join(choices)}</select>
      <small>Changing the option clears both quotes.</small>
      <div id="quote-choice" aria-live="polite"></div>
    </div>
    <details class="quote-examples"><summary>Check all seven examples</summary>
      <p class="note">{SCOPE}</p><ul>{''.join(examples)}</ul>
    </details>
  </div>
  <div>
    <div id="quote-math" hidden>
      <div class="quote-row quote-head"><span>Cost</span><strong>LolitaFetch</strong><strong>Other shop</strong></div>
      {fields}
      <p class="note" id="quote-help">Other charges include tax, duties and fees still due. Use 0 for free or included costs. Leave unknown amounts blank.</p>
      <div class="quote-row quote-totals"><span>Total</span><strong id="quote-lf-total">—</strong><strong id="quote-other-total">—</strong></div>
      <label class="quote-confirm"><input type="checkbox" id="quote-same"><span>Both quotes cover the same item, options and destination.</span></label>
      <p id="quote-verdict" role="status" aria-atomic="true"></p>
      <div class="quote-foot"><small>Calculated in this browser.</small><button type="button" id="clear-quotes">Clear both</button></div>
    </div>
    <p class="note">{POLICY} <a href="{escape(policy)}" class="ref">Price matching terms ↗</a></p>
  </div>
</section>'''
    return data,html,'\n\n'.join(md),[row['url'] for row in rows]
