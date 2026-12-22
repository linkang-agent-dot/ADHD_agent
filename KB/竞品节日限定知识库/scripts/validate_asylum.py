"""Validate the board -> item -> daily goal chain and keep server gaps explicit."""
import csv
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/last_asylum/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'LastAsylum'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def table(name):
    return {r['id']: r for r in rows(name)}


base, display, mono, item, skin = (table(n) for n in ['activitybase', 'activitydisplay', 'monopolybase', 'item', 'mapskininfo'])
assert '1.0.108' in json.loads((ROOT / 'package_tables_meta.json').read_text(encoding='utf-8'))['source']
for i in range(1, 6):
    assert base[f'82005010{i}']['displayID'] == f'820050{i}'
    assert base[f'82005010{i}']['openingBaseLv'] == '6'
assert display['8200501']['name'] == '假面舞会'
assert mono['820050101']['totalCells'] == '26'
assert mono['820050101']['tokenItemId'] == 'halloween_raffle_ticket'
assert len(rows('monopolycell')) == 26
levels = rows('monopolycelllevel')
assert len(levels) == 76 and set(Counter(r['cellIndex'] for r in levels).values()) == {4}
assert [json.loads(r['reward'])['1']['count'] for r in levels if r['cellIndex'] == '2'] == [12, 20, 28, 40]
shell = json.loads(item['halloween_market_money_shell']['reward'])
assert shell['1']['id'] == 'halloween_market_money' and shell['1']['count'] == 1
assert shell['2']['id'] == '820050108_101' and shell['2']['count'] == 5
tasks = [r for r in rows('activitydailyscoretask') if r['activityId'] == mono['820050101']['dailyActId']]
assert len(tasks) == 7 and [int(r['score']) for r in tasks] == [1000, 1600] + [5000] * 5
assert all(r['scoreType'] == '101' for r in tasks)
drop = [r for r in rows('dropinfo') if r['dropNo'] == '501008']
assert [int(r['rate']) for r in drop] == [3400, 3300, 3300]
assert sum(int(r['rate']) for r in drop) == 10000
assert all(r['totalRate'] == '10000' for r in drop)
assert '34%' in item['halloween_lucky_box2']['description']
unlock_city = json.loads(skin['1021']['unlockItem'])['1']['id']
unlock_atmosphere = json.loads(skin['2009']['unlockItem'])['1']['id']
assert unlock_city == 'item_halloween_permanent' and item[unlock_city]['typeSub'] == 'hqSkin'
assert unlock_atmosphere == 'item_atmosphereSkin_halloween_permanent' and item[unlock_atmosphere]['typeSub'] == 'atmosphereSkin'
assert base['820050103']['shopID'] == '9036'
assert '9036' not in table('shopbase') and rows('shoppage') == []
assert '每日最多领取5次' in item['halloween_party']['description']

sources = []
for receipt in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(receipt.read_text(encoding='utf-8'))
    assert r['http'] == 200 and r['exit'] == 0
    path = Path(r['output'])
    assert path.is_relative_to(ROOT) and path.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(path), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'],
                    'bytes': path.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.0.108 / 108 + first-start hot update', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('asylum_easter.py'))],check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS',
          'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources),
          'board_cells': 26, 'reward_cells': 19, 'levels_per_reward_cell': 4, 'daily_tasks': 7,
          'static_box_weights': [3400, 3300, 3300], 'skin_ids': ['1021', '2009'],
          'additional_cases': ['复活节逐日礼包与不重复大奖.md / easter_evidence.json'],
          'limitations': ['shop 9036 contents absent', 'skin placement unresolved', 'no server live schedule or price proof']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
