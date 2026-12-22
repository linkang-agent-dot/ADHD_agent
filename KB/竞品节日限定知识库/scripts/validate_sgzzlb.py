"""Resolve anniversary recharge items via reward IDs to skin entity IDs."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/sgzzlb/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'Sgzzlb'


def read(name):
    return json.loads((ROOT / 'config_json' / name).read_text(encoding='utf-8-sig'))


acts = read('7a50b641_act_extra_hero_skin_encore.json')
six = read('975b39ef_六周年武将皮肤返场活动.json')
seven = read('d89dfd16_七周年武将皮肤返场活动.json')
reward = read('0f82f2a9_hero_skin_reward.json')
skins = read('20dbcb64_hero_skin.json')
sales = read('c837930e_hero_skin_sale.json')
assert acts['55003']['prop_cfg'] == '六周年武将皮肤返场活动' and acts['55004']['prop_cfg'] == '七周年武将皮肤返场活动'
assert len(six) == 4 and len(seven) == 5
chains = []
for item_id, reward_id, skin_id, title in [('80001', 101000, 1000, '单骑救主'), ('80002', 101001, 1001, '横槊赋诗'), ('80003', 101002, 1002, '火烧连营'), ('80004', 101003, 1003, '大贤良师'), ('80005', 101017, 1017, '出师表')]:
    r = seven[item_id]
    assert r['rch_item_id'] == int(item_id) and r['reward'] == [{'count': 1, 'id': reward_id, 'type': 'hero_skin'}]
    assert reward[str(reward_id)]['skin'] == skin_id and reward[str(reward_id)]['show_name'] == title
    assert skins[str(skin_id)]['show_name'] == title
    assert sales[item_id]['price'] == 328 and 'cn328.' in sales[item_id]['product_id']
    chains.append({'item': item_id, 'reward': reward_id, 'skin': skin_id, 'title': title, 'price_field': sales[item_id]['price'], 'product_id': sales[item_id]['product_id']})
assert acts['55003']['battlepass_skins'] == [1017] and acts['55004']['battlepass_skins'] == [1036]
assert skins['1036']['show_name'] == '虎啸当阳' and skins['1036']['get_way'] == 7
ways = {r['id']: r for r in read('367fd229_hero_skin_get_way.json')}
assert ways[7]['goto_get_skin'] == 'goto_battlepass_latest_skin'
assert read('0e0b4bc8_skin_market_encore_cfg.json') == {}
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '2085.1803 / 2085 / build1800 / script1914', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'anniversary_configs': acts, 'direct_sale_chains': chains, 'get_way_latest': ways[7], 'empty_market_encore_cfg': True}, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'six_anniversary_sale_count': 4, 'seven_anniversary_sale_count': 5, 'price_field_each': 328, 'latest_battlepass_skin': 1036, 'limitations': ['currency/checkout not verified independently', 'no live schedule or purchase-limit proof', 'battlepass price/tasks unresolved', 'empty one config does not negate other nonempty configs']}
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('sgzzlb_spring_marvel.py'))],check=True)
result['additional_cases']=['春节三类对局任务与十五天营造套装.md / spring_marvel_evidence.json']
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
