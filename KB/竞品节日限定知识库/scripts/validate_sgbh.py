"""Check Spring word-collection rewards and separate limited homepage exchange."""
import csv
import json
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/sgbh_official/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'SanGuoBingHe'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name):
    return {r['id']: r for r in rows(name)}


gods, settings, drops, items, pages, stores = (table(n) for n in ['CfgSpringFestivalFission', 'CfgSpringFestivalFissionSettings', 'CfgDropgroup', 'CfgItem', 'CfgHomePageFashion', 'CfgHomePageFashionStore'])
setting = {r['name']: r for r in settings.values()}
assert len(gods) == 5 and {r['groupId'] for r in gods.values()} == {'431001'}
assert all(len(r['collectItem'].split(';')) == 4 for r in gods.values())
assert len({i for r in gods.values() for i in r['collectItem'].split(';')}) == 20
assert setting['finalBonus']['value'] == '6330101'
assert setting['sendWordRewardCountLimit']['value'] == '10' and setting['purchaseLimit']['value'] == '5'
assert drops['6330101']['id2'] == '19949023' and drops['6330101']['count2'] == '666'
assert '新春集市' in items['19949023']['desc_zh']
assert any(drops['6330102'].get('id' + str(i)) == '10907003' for i in range(1, 101))
assert '2秒' in items['10907003']['desc_zh']
assert stores['1']['currency'] == '11150002' and stores['1']['currencyNum'] == '1|400,2|800,3|1200'
assert items['11150002']['name_zh'] == '霸主令' and '鸿图盛饰' in items['11150002']['desc_zh']
chains = []
for drop_id, item_id, page_id, title in [('6601101', '10908000', '10201', '凤仪旋华'), ('6601102', '10908001', '10202', '方天裂地'), ('6601103', '10908002', '10203', '画戟惊鸿')]:
    assert drops[drop_id]['id1'] == item_id and drops[drop_id]['count1'] == '1'
    assert items[item_id]['param1'].split('|')[0] == page_id
    assert pages[page_id]['name_zh'] == title and pages[page_id]['group'] == '102'
    chains.append({'drop': drop_id, 'item': item_id, 'page': page_id, 'title': title})
assert stores['1']['closeTime'] == stores['2']['openTime']
assert pages['10202']['unlock'] == '1,4' and pages['10203']['unlock'] == '2,5'
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '2.1.7.0 / 10700 / resource2.1.7.0.20', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'spring_gods': list(gods.values()), 'spring_settings': list(settings.values()), 'homepage_chains': chains, 'stores': list(stores.values()), 'unlock_records': rows('CfgHomePageFashionUnlock')}, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'spring_gods': 5, 'word_types': 20, 'gift_reward_limit_field': 10, 'homepage_tiers': 3, 'currency_id': '11150002', 'currency_amount_fields': [400, 800, 1200], 'limitations': ['homepage not proven a Spring reward', 'unlock AND/OR and cumulative spend unresolved', 'no live fix.json/schedule', 'timestamps not proof of current account availability']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
