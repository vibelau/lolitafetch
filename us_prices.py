"""Apply one US price check to the original product selections, keeping earlier charts intact."""
import json
from datetime import datetime
from urllib.parse import urlsplit


def refresh(root, options):
    snapshot = json.loads((root / 'us-prices-2027-01-01.json').read_text())
    assert snapshot['market'] == 'US' and snapshot['currency'] == 'USD'
    times = []
    for item in options:
        vid = urlsplit(item['url']).query.removeprefix('variant=')
        check = snapshot['options'][vid]
        assert check['url'] == item['url']
        if 'option' in item:
            assert check['option'] == item['option']
        else:
            assert item['part'] in check['option'] and item['size'] in check['option']
        stamp = datetime.fromisoformat(check['checked_utc'])
        assert stamp.utcoffset().total_seconds() == 0 and stamp.date().isoformat() == snapshot['date']
        times.append(stamp)
        item.update(usd=check['usd'], price_checked_utc=check['checked_utc'])
    return min(times), max(times)
