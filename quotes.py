"""Use the same dated USD sample in the comparison, plain text and offline reference."""
from html import escape
import json

TITLE = 'Which shop costs less after delivery?'
METHOD = ('Compare the same design, colour, size and pieces for the same US destination. '
          'Start with each discounted item price in USD. Add delivery and any taxes, duties or fees still due. '
          'Count each charge once. Check dispatch dates separately, especially for pre-orders.')
POLICY = ('For a price match, LolitaFetch reviews the item and option in the same currency, allowing for included taxes. '
          'Keep both product links or a screenshot of the other offer. A lower delivered total alone does not confirm a refund.')
SCOPE = 'LolitaFetch US item prices checked on 29 December 2026 at 22:34 UTC, before delivery. Check the selected option for today’s price.'

def render(root, site, policy):
    rows = json.loads((root / 'quote-options-2026-12-29-2234.json').read_text())
    assert len(rows) == len({r['url'] for r in rows}) == len({r['key'] for r in rows}) == 7
    data = dict(url=site+'#compare', name=TITLE, method=METHOD, policy=POLICY, policy_source=policy,
                market='US', currency='USD', observed='2026-12-29', observed_utc='2026-12-29T22:34Z',
                current_offer=False, scope=SCOPE, examples=rows)
    md = [f"## [{TITLE}]({data['url']})", METHOD, SCOPE]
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
    <div id="pick-quote" hidden>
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
