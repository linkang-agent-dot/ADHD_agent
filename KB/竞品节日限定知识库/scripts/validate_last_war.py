"""Verify Last War Thanksgiving joins directly from downloaded source files."""
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/last_war/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'LastWar'


def table(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as handle:
        return {r['id']: r for r in csv.DictReader(handle)}


meta = json.loads((ROOT / 'package_tables_meta.json').read_text(encoding='utf-8'))
assert '1.0.368' in meta['source'] and '1905' in meta['source']
act, cfg, lottery = table('activity.csv'), table('activity_thanksgiving.csv'), table('activity_thanksgiving_lottery.csv')
reward, goods, pay, bp, convert = (table(n) for n in ('reward.csv', 'goods.csv', 'exchange.csv', 'battlepass_v2.csv', 'activity_convert.csv'))
lang = json.loads((ROOT / 'lang/zh_CN.json').read_text(encoding='utf-8'))
assert act['99108']['tableInfoType'] == '1'
assert act['99110']['tableInfoType'] == '1'
assert cfg['1']['merge_cost_item'] == '654102;20' and cfg['1']['merge_gain_item'] == '654101;1'
assert cfg['1']['owner_give_item'] == '654103;2' and cfg['1']['other_give_item'] == '654103;1'
assert lottery['1']['big_reward'].split(';')[0] == '279250005'
assert reward['279250005']['item'].split('|')[0] == '610176' and reward['279250005']['num'].split('|')[0] == '1'
assert goods['610176']['name'] == 'item_name610176'
assert '永久' in lang['item_name610176'] and '+50' in lang['item_desc610176']
assert act['99109']['para_3'] == '750602'
assert pay['750602']['dollar'] == '4.99'
assert pay['750602']['product_id_google'] == 'prod_5' and pay['750602']['product_id_ios'] == 'prodios_5'
assert pay['750602']['buy_times'] == '1'
levels = sorted([r for r in bp.values() if r['type'] == act['99109']['tableInfoType']], key=lambda r: int(r['level']))
assert [int(r['level']) for r in levels] == list(range(21))
assert levels[-1]['levelTotalExp'] == '7000'
converts = [r for r in convert.values() if r['type'] == act['99111']['tableInfoType']]
assert act['99111']['tableInfoType'] == '21' and len(converts) == 10
assert all(r['reward'] in reward for r in converts)
assert all(r['free_reward'] in reward and r['pay_reward'] in reward for r in levels[1:])
windows = {}
for aid in ('99108', '99109', '99110', '99111', '99112'):
    start = datetime.strptime(act[aid]['para1'], '%Y-%m-%d-%H-%M-%S')
    end = datetime.strptime(act[aid]['para2'], '%Y-%m-%d-%H-%M-%S')
    windows[aid] = round(((end - start).total_seconds() + 1) / 86400, 6)
assert windows == {'99108': 7, '99109': 7, '99110': 8, '99111': 8, '99112': 7}

sources = []
for receipt_file in sorted(ROOT.rglob('*.receipt.json')):
    item = json.loads(receipt_file.read_text(encoding='utf-8'))
    assert item['exit'] == 0 and item['http'] == 200
    file = Path(item['output'])
    assert file.is_relative_to(ROOT) and file.stat().st_size == item['bytes_downloaded']
    sources.append({'file': str(file), 'gamelab_url': 'https://gamelab.tap4fun.com' + item['project_or_file'],
                    'bytes': file.stat().st_size, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
                    'downloaded_at': item['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.0.368 / 1905 / table_40092', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('last_war_christmas.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('last_war_cycle.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('last_war_easter_choice.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('last_war_easter_drift.py'))], check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS',
          'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources),
          'activity_ids': ['99108', '99109', '99110', '99111', '99112'], 'window_days': windows,
          'bp_price_usd_config': 4.99, 'bp_levels': 20, 'bp_total_exp': 7000,
          'convert_rows': len(converts), 'permanent_frame': '610176 / 感恩之星 / jackpot 279250005',
          'additional_cases': ['2025圣诞拆解.md / christmas_validation.json', '2025圣诞礼物列车.md / cycle_validation.json', '2026复活节七种基地特效与钻石自选.md / easter_choice_evidence.json'],
          'limitations': ['package historical configuration, no live-state proof',
                          'lottery rule text and configured window disagree', 'jackpot probability and pity not obtained',
                          'unknown item 707601 and cross-holiday item 653052 preserved as gaps',
                          'gift-train Lua patch not independently bound; server probability and guarantee4 unknown']}
result['additional_cases'].append('2025彩蛋漂流记奖杯进度与爱心小兔表情.md / easter_drift_evidence.json')
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
