"""Check two seasonal exchange chains and distinguish BP item categories."""
import csv
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/Top-Force/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'TopForce'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name):
    return {r['ID']: r for r in rows(name)}


acts, rich, shops, goods, items, skins, bp, bpr, groups, heads, products = (table(n) for n in [
    'ActivityConf', 'ActivityRichManTemplateConf', 'ActivityExchangeShopTemplateConf', 'ShopGoodsConf',
    'ItemConf', 'SkinConf', 'ActivityBattlePassTemplateConf', 'ActivityBattlePassRewardConf',
    'PackageGroupConf', 'PackageHeadConf', 'PackageProductConf'])
chains = []
for template, activity, shop, currency, item, skin, battle, reward, plate, emoji, frame in [
    ('1', '100101', '601', 1339, '641007', '1006', '19', '118001', 643007, 650006, 642016),
    ('2', '100201', '602', 1340, '641008', '1007', '20', '119001', 643008, 650007, 642017)]:
    assert acts[activity]['TemplateID'] == template
    exchange_act = rich[template]['ExchangeActivityID']
    assert acts[exchange_act]['TemplateID'] == template and shops[template]['ShopID'] == shop
    assert shops[template]['ItemID'] == str(currency)
    g = goods[shop + '001']
    assert json.loads(g['Condition']) == {'Typ': 1, 'Id': currency, 'Val': 999}
    assert json.loads(g['Reward']) == {'Typ': 1, 'Id': int(item), 'Val': 1} and g['Limit'] == '1'
    assert items[item]['SkinID'] == skin and json.loads(skins[skin]['UnlockPara']) == [int(item)]
    assert '永久' in items[item]['Name__CN'] and skins[skin]['IfShow'] == 'False'
    assert len([r for r in rows('ActivityRichManGridConf') if r['Group'] == template]) == 26
    assert bp[battle]['BattlePassRewardID'] == battle and bpr[reward]['Level'] == '1'
    for field, item_id, keyword in [('FreeReward', plate, '铭牌'), ('PayReward', emoji, '地图表情'), ('PayReward2', frame, '头像框')]:
        assert any(r.get('Id') == item_id for r in json.loads(bpr[reward][field]))
        assert keyword in items[str(item_id)]['Desc__CN']
    chains.append({'activity': activity, 'shop': shop, 'cost': f'{currency} x999', 'permanent_skin_item': item, 'skin': skin, 'bp_first_level': reward})
for group, price in [('7901', '4.99'), ('7902', '19.99')]:
    product_id = heads[groups[group]['PackageID']]['PackageProductID']
    assert products[product_id]['Price'] == price
assert all(k not in groups and k not in heads and k not in products for k in ['8001', '8002'])
secondary = []
for shop, currency, item, skin in [('601', 1339, '644006', '4004'), ('602', 1340, '645001', '5002')]:
    row = goods[shop + '002']
    assert json.loads(row['Condition']) == {'Typ': 1, 'Id': currency, 'Val': 499}
    assert json.loads(row['Reward']) == {'Typ': 1, 'Id': int(item), 'Val': 1} and row['Limit'] == '1'
    assert items[item]['SkinID'] == skin and json.loads(skins[skin]['UnlockPara']) == [int(item)]
    secondary.append({'shop_good': row, 'item': items[item], 'skin': skins[skin]})
assert items['645001']['Name__CN'] == '冰山熔化（永久）'
assert '迁城特效' in items['645001']['Desc__CN'] and '+1.5%' in items['645001']['Desc__CN']
assert skins['5002']['IfShow'] == 'True' and skins['4004']['IfShow'] == 'False'
assert not items['644006']['Name__CN'] and not items['644006']['Desc__CN']
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8'))
    p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '3.5.1 / 100002 / ria_release', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'chains': chains, 'bp': [bpr['118001'], bpr['119001']], 'skin_visibility': {k: skins[k]['IfShow'] for k in ['1006', '1007']}, 'halloween_products': [products['7901'], products['7902']], 'christmas_products_absent': ['8001', '8002']}, ensure_ascii=False, indent=2), encoding='utf-8')
proof_path = OUT / 'probe_evidence.json'
proof = json.loads(proof_path.read_text(encoding='utf-8'))
proof['secondary_499_exchange'] = secondary
proof['secondary_limits'] = ['645001 permanent teleport effect identified by item description; live visibility unknown despite IfShow true', '644006 item/skin chain established but name/type/duration unresolved; no inference from icon/model or BattlePassType3']
proof_path.write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('topforce_thanksgiving.py'))],check=True)
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('topforce_paint_reader.py'))],check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'seasonal_shop_chains': 2, 'board_cells_each': 26, 'skin_cost_each': 999, 'bp_first_level_lanes_checked': 6, 'price_fields': [4.99, 19.99], 'additional_cases': ['感恩节登录涂装与付费表情.md / thanksgiving_evidence.json'], 'limitations': ['currency not established', 'skin IfShow false; live visibility unknown', 'Christmas package IDs absent', 'server schedule not obtained']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
