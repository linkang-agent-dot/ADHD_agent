"""Verify Halloween social collection, top-up reward and rank-duration chains."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from police_probe import BASE, rows, table, language

OUT = Path(__file__).resolve().parent.parent / 'PoliceChief'
lang, activity, items, skins = language(), table('activity'), table('item'), table('setting_skin')
config = rows('activity_collection_config')[0]
assert config['activity_id'] == '10135' and config['req_times'] == '3'
assert len(rows('activity_collection_props')) == 18
assert all(sum(r['group'] == str(g) for r in rows('activity_collection_props')) == 3 for g in range(1, 7))
assert all(r['reward'].split('|')[0] == '22806001;160' for r in rows('activity_collection_group'))
assert 'Pumpkin Chase' in lang[items['22806001']['desc']]
charge = [r for r in rows('activity_accumulate_charge') if r['activity_id'] == '10137']
assert [int(r['charge_points']) for r in charge] == [2500, 7500, 12500, 20000, 30000]
assert charge[-1]['id'] == '15' and '23502010;1' in charge[-1]['reward'].split('|')
assert items['23502010']['para1'] == '20009' and items['23502010']['para2'] == '-1'
assert skins['20009']['unlock_item'] == '23502010'
assert 'March Skin' in lang[items['23502010']['desc']] and 'permanently' in lang[items['23502010']['desc']]
best = [r for r in rows('activity_best_chief') if r['activity_id'] == '10134'][0]
assert best['settle_rank_reward'] == '101348'
ranks = [r for r in rows('rank_reward') if r['rank_group'] == '101348']
assert len(ranks) == 7 and ranks[4]['rank_max'] == '25'
assert all(r['reward'].split('|')[0] == '23506001;1' for r in ranks[:5])
assert ranks[5]['rank_min'] == '26' and ranks[5]['rank_max'] == '50' and ranks[5]['reward'].startswith('23506002;1|')
assert ranks[6]['rank_min'] == '51' and ranks[6]['rank_max'] == '100' and ranks[6]['reward'].startswith('23506003;1|')
for key, duration in [('23506001', '-1'), ('23506002', '604800'), ('23506003', '259200')]:
    assert items[key]['para1'] == '60002' and items[key]['para2'] == duration
    assert key in skins['60002']['unlock_item'].split('|')
assert '7 days' in lang[items['23506002']['desc']] and '3 days' in lang[items['23506003']['desc']]
sources = []
for f in sorted(BASE.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '0.1.158 / 1158', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
evidence = {'collection': config, 'collection_group': rows('activity_collection_group'), 'topup': charge, 'rank_config': best, 'rank_rewards': ranks, 'items': {i: items[i] for i in ['23502010', '23506001', '23506002', '23506003']}, 'skins': {i: skins[i] for i in ['20009', '60002']}}
(OUT / 'probe_evidence.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources), 'collection_groups': 6, 'topup_points': 30000, 'rank_duration_days': ['permanent', 7, 3], 'limitations': ['English names retained; Chinese CDN modules missing', 'no runtime schedule or grants', 'topup points cash conversion unknown', 'skin condition1204 unresolved']}
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('police_exterior_conditions.py'))],check=True)
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('police_charge_client.py'))],check=True)
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('police_pumpkin_rank.py'))],check=True)
result['additional_cases']=['万圣追捕榜前十永久城装与三十天体验.md / pumpkin_rank_evidence.json']
result['exterior_condition_static']='PASS'
result['limitations']=[x for x in result['limitations'] if x!='skin condition1204 unresolved']
result['limitations'].append('condition1204/list bypass reconstructed from LuaJIT; runtime gates/equip not verified')
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
