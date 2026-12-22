"""Verify Santa reward joins and the Christmas skin's ticket price in Last Z."""
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/lastz/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'LastZ'


def table(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as handle:
        return {r['id']: r for r in csv.DictReader(handle)}


meta = json.loads((ROOT / 'package_tables_meta.json').read_text(encoding='utf-8'))
assert '1.250.728' in meta['source'] and '2408' in meta['source']
lang = json.loads((ROOT / 'lang/zh_CN.json').read_text(encoding='utf-8'))
panel, cfg, reward, upgrades = (table(n) for n in ('activity_panel.csv', 'activity_santa_stage_config.csv', 'activity_santa_reward.csv', 'activity_santa_upgrade.csv'))
goods, skins, shops = (table(n) for n in ('goods.csv', 'aps_new_heros_skin.csv', 'aps_new_heros_skin_shop.csv'))
assert lang[panel['498000']['name']] == '圣诞训练营'
assert cfg['1']['activity_id'] == '498000' and cfg['1']['reward_group'] == '101'
assert '10 分钟' in lang[panel['498000']['story']] and '快速扫荡' in lang[panel['498000']['story']]
assert reward['1']['distance'] == '200' and reward['1']['reward_token'] == '241631;90' and reward['1']['reward_other'] == '241644;1'
assert reward['10']['distance'] == '2000' and reward['10']['reward_token'] == '241631;270' and reward['10']['reward_other'] == '241644;10'
assert len(reward) == 31 and reward['31']['level'] == '30'
assert len(upgrades) == 20 and upgrades['20']['power_consume'] == '1010'
assert skins['2705']['shop_id'] == '1001001' and skins['2705']['unlock_para'] == '222301'
assert lang[skins['2705']['skin_name']] == '劳拉的圣诞节'
assert goods['222301']['para1'] == '2705' and '节日限定着装' in lang[goods['222301']['description']]
assert shops['1001001']['goods'] == '222301' and shops['1001001']['type_para'] == '2705'
assert shops['1001001']['price_type'] == '2' and shops['1001001']['price_type_para'] == '600;420'
assert lang[goods['222303']['name']] == '礼品券'
manager = (ROOT / 'lua/HeroSkinShopManager.lua').read_text(encoding='utf-8')
template = (ROOT / 'lua/HeroSkinShopTemplate.lua').read_text(encoding='utf-8')
assert 'def.ShopCostType = {Gold = 1, Ticket = 2}' in manager and 'def.ticketId = 222303' in manager
assert 'self.price = pricestr[2] or 0' in template and 'self.originprice = pricestr[1] or 0' in template
animal_rows = table('activity_santa_animals.csv')
assert {a['goods_id'] for a in animal_rows.values()} == {'241633', '241634', '241635', '241636'}
assert all(a['goods_id'] in goods and goods[a['goods_id']]['name'] in lang for a in animal_rows.values())

sources = []
for receipt_file in sorted(ROOT.rglob('*.receipt.json')):
    receipt = json.loads(receipt_file.read_text(encoding='utf-8'))
    assert receipt['exit'] == 0 and receipt['http'] == 200
    file = Path(receipt['output'])
    assert file.is_relative_to(ROOT) and file.stat().st_size == receipt['bytes_downloaded']
    sources.append({'file': str(file), 'gamelab_url': 'https://gamelab.tap4fun.com' + receipt['project_or_file'],
                    'bytes': file.stat().st_size, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
                    'downloaded_at': receipt['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.250.728 / hot datatable 2408', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('lastz_halloween.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('lastz_christmas_shop.py'))], check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS',
          'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources),
          'activity_id': '498000', 'santa_reward_rows': 31, 'upgrade_levels': 20, 'animal_helpers': len(animal_rows),
          'skin_id': '2705', 'skin_unlock_goods': '222301', 'shop_id': '1001001',
          'currency_goods': '222303 / 礼品券', 'original_cost': 600, 'configured_cost': 420,
          'additional_cases': ['万圣节增补.md / halloween_validation.json', '圣诞分服着装与两种礼券渠道.md / christmas_shop_evidence.json'],
          'limitations': ['no live schedule or server switch proof', 'no USD conversion for ticket price',
                          'helper acquisition and reward-box contents not obtained', 'training reward is not linked to skin drop']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
