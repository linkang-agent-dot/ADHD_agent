"""Verify the corrected snapshot chains, preserving superseded downloads as references."""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from kingshot_probe import BASE, load

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'Kingshot'
bp, gear, items, skin, pays, lang = [load(n) for n in ['thanksgiving_bp_reward', 'thanksgiving_bp_gear', 'item_config', 'skin_config', 'payment_config', 'lang']]
assert len(bp) == 63 and {r['reward_group'] for r in bp} == {1, 2, 3}
assert load('thanksgiving_bp_config')[0]['group'] == 1
assert bp[4]['level'] == 5 and bp[4]['rewards01'] == [302540, 1]
assert bp[14]['level'] == 15 and 302539 in bp[14]['rewards03'][::2]
assert bp[2]['level'] == 3 and bp[2]['rewards02'] == [306510, 1]
assert items['302540']['result_condition'] == [6000160, 259200]
assert items['302539']['result_condition'] == [6000160, 1209600]
assert skin['6000160']['skin_type'] == 1 and skin['6000160']['permanent_item'] == 302537
assert lang['skin_ui_04'] == '城镇'
assert items['302537']['result_condition'] == [6000160, -1]
assert all(302537 not in row[col][::2] for row in bp for col in ['rewards01', 'rewards02', 'rewards03'])
assert '永久' in lang['item_desc_306510'] and '地图表情' in lang['item_desc_306510']
assert gear['290900101']['type'] == 2 and gear['290900102']['type'] == 3
assert pays[str(gear['290900101']['payment_id'])]['price'] == 4.99
assert pays[str(gear['290900102']['payment_id'])]['price'] == 9.99
assert all(r['sustain_time'] == 3600 for r in load('thanksgiving_feast_config'))
assert '10' in lang['thanksgiving_heast_ui_18'] and '24小时' in lang['thanksgiving_heast_ui_19']
sources = []
for f in sorted(BASE.parent.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8'))
    p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end'], 'role': 'primary' if ('/deliverable/' in r['project_or_file']) else 'superseded_reference'})
manifest = {'version': '1.12.11 / 164 / 164_28 (2026-10-09)', 'sources': sources}
(OUT / 'source_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
evidence = {'bp_entries': [bp[i] for i in [2, 4, 14]], 'items': {k: items[k] for k in ['302537', '302539', '302540', '306510']}, 'skin': skin['6000160'], 'gear': gear, 'payment': {k: pays[k] for k in ['190499', '190999']}, 'feast': load('thanksgiving_feast_config')}
(OUT / 'probe_evidence.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('kingshot_halloween.py'))],check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'primary_files': sum(s['role'] == 'primary' for s in sources), 'additional_cases':['万圣排行的永久与三十天城镇皮肤.md / halloween_rank_evidence.json'], 'limitations': ['no live/server schedule', 'free/paid reward column mapping inferred, not runtime checked', 'currency/actual checkout unresolved', 'Thanksgiving6000160 permanent skin source unresolved', 'Halloween lower-tier mail delivery not verified']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
