"""Recheck calendar length and separate old/new UI variants from original tables."""
import json
import sys
from pathlib import Path
from pns_probe import rows

boxes = {r['id']: r for r in rows('christmasbox')}
acts = {r['id']: r for r in rows('christmasboxact')}
rewards = rows('christmasboxreward')
result = []
for bid in ['1', '2', '3', '11', '12', '13', '14', '25', '26']:
    box = boxes[bid]
    act = acts[box['actId']]
    rr = sorted([r for r in rewards if r['boxId'] == bid], key=lambda r: int(r['day']))
    ds = [int(r['day']) for r in rr]
    result.append({'boxId': bid, 'name': box['name'], 'actId': box['actId'],
                   'windowId': act['windowId'], 'giftId': box['giftId'], 'row_count': len(rr),
                   'days': ds, 'continuous_days': ds == list(range(1, max(ds)+1)),
                   'first_reward': rr[0], 'last_reward': rr[-1],
                   'rules': act['activityDesTip']})
out = Path(r'D:\gamelab_cache\ui_review_20261117\calendar_variant_recheck.json')
out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
sys.stdout.reconfigure(encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
