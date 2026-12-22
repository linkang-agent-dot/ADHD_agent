"""Check dual-output packs and expose a redemption-preview/gift-content mismatch."""
import csv
import json
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/Z_Route/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'ZRoute'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name):
    return {r['id']: r for r in rows(name)}


mono, items, skin, redemption, gifts = (table(n) for n in ['ActivityMonopoly', 'Item', 'MapSkinInfo', 'ActivityRedemptionInfo', 'GiftBase'])
m = mono['9900101']
assert m['costItem'] == 'item_thanksgiving2026_monopoly_cost' and m['stageReward'] == '1'
pack = items['item_thanksgiving2026_monopoly_voucher_and_score']
assert json.loads(pack['reward']) == [{'count': 1, 'id': 'item_festival_exchangeCoin_5_huntBadge', 'type': 99}, {'count': 10, 'id': 'item_thanksgiving2026_monopoly_score', 'type': 99}]
assert json.loads(items[m['goldItem']]['reward'])[0]['count'] == 20
stages = [r for r in rows('ActivityMonopolyStageReward') if r['group'] == m['stageReward']]
assert [int(r['score']) for r in stages] == [500, 800, 2500, 2500, 2500, 2500]
assert not any(r['configID'] == m['id'] for r in rows('ActivityBase'))
unlock = json.loads(skin['1005']['unlockItem'])[0]['id']
assert unlock == 'item_cityskin_globe_christmas' and unlock in items
assert redemption['490050101']['skinID'] == '1005' and redemption['490050101']['giftID'] == '820000041'
gift = gifts['820000041']
assert gift['giftType'] == 'allianceChallenge' and all(r['id'] != unlock for r in json.loads(gift['item']))
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.40.05 / 340 / P1V202610282148', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'monopoly': m, 'dual_output_item': pack, 'stages': stages, 'castle_skin_identity': skin['1005'], 'redemption_preview': redemption['490050101'], 'actual_gift_fields': {k: gift[k] for k in ['id', 'giftType', 'giftName', 'actualPriceID', 'item']}, 'base_registration_found': False}, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS_WITH_GAPS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'dual_output': '1 voucher +10 score', 'stage_rows': 6, 'castle_identity': '1005', 'registration_found': False, 'redemption_gift_contains_skin': False, 'limitations': ['prototype not runtime-enabled proof', 'redemption preview conflicts with actual gift contents', 'price/skin placement unproven', 'score claim semantics unknown']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
