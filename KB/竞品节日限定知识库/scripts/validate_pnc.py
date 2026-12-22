"""Verify boss module IDs separately from later skin chest/pity mappings."""
import csv
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/puzzles_and_chaos/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'PuzzlesAndChaos'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name):
    return {r['id']: r for r in rows(name)}


base, display, boss, treasure, items, skin, drops = (table(n) for n in ['ActivityBase', 'ActivityDisplay', 'AttackBoss', 'AttackBossTreasure', 'Item', 'MapSkinInfo', 'DropInfo'])
lang = json.loads((ROOT / 'lang/zh_cn.json').read_text(encoding='utf-8'))
assert base['490010301']['displayID'] == '4900103' and base['490010301']['configID'] == '4900103'
assert base['490010301']['hideActivity'] == '1' and boss['4']['configID'] == '4900103'
assert boss['4']['treasureId'] == '1003' and json.loads(treasure['1003']['drop'])[0]['id'] == 344401
rule = lang[display['4900103']['activityInstruction']]
assert all(s in rule for s in ['增加2点', '每日宝箱', '100粮食', '不消耗'])
old_item = 'item_Skin_hqSkin_monster_Dec24_9999d'
assert old_item in {r['id'] for r in json.loads(skin['1039']['unlockItem'])}
assert lang[items[old_item]['name']] == '圣诞小镇（永久）'
assert items['item_CitySkin_Permanent_Shop_Dec25']['value'] == '-1'
boxes = []
for box_id, group, weight in [('item_activiy_black_nomal_183_Dec25', 360063, 10), ('item_activity_black_2_183_Dec25', 360065, 200), ('item_activity_black_3_183_Dec25', 360066, 200)]:
    box = items[box_id]
    assert json.loads(box['drop'])[0]['id'] == group
    group_rows = [r for r in drops.values() if r['dropNo'] == str(group)]
    assert sum(int(r['rate']) for r in group_rows) == 1000
    matched = [r for r in group_rows if any(z['id'] == old_item for z in json.loads(r['reward']))]
    assert len(matched) == 1 and int(matched[0]['rate']) == weight and matched[0]['totalRate'] == '1000'
    boxes.append({'box': box_id, 'old_skin_drop': matched[0], 'times': box['times'], 'guarantee_drop_id': box['graranteesDropid']})
for box, expected in [('item_activity_black_2_183_Dec25', 'item_CitySkin_Permanent_Shop_Dec25'), ('item_activity_black_3_183_Dec25', 'item_activity_black_optional_183_Dec25')]:
    r = items[box]
    assert r['times'] == '50' and '50次' in lang[r['description']]
    assert json.loads(drops[r['graranteesDropid']]['reward'])[0]['id'] == expected
assert all(old_item != z['id'] for r in drops.values() if r['dropNo'] == '344401' for z in json.loads(r['reward']))
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['exit'] == 0 and r['http'] == 200 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.103.00 / 322 / V202610221121', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'activity': base['490010301'], 'boss_config': boss['4'], 'rule_zh': rule, 'boxes': boxes, 'pity_target_II': drops['360065001'], 'pity_target_III': drops['360066001']}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('pnc_choice_box.py'))],check=True)
assert json.loads((OUT/'choice_box_evidence.json').read_text(encoding='utf-8'))['result']=='PASS'
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'old_skin': '1039 / 圣诞小镇', 'old_skin_static_weights_per_1000': [10, 200, 200], 'pity_times': 50, 'pity_targets': ['风车渔港永久', '自选奖励'], 'additional_cases':['圣诞保底自选箱的十六项实际选择.md / choice_box_evidence.json'], 'limitations': ['chest origin/price unresolved', 'pity reset/sharing unverified', 'hidden activity static config; no live evidence', '2024 boss not linked to 2025 chests']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
