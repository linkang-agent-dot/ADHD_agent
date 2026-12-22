"""Fresh source and field checks for the WOS minimum sample; no execution of Lua."""
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent.parent
cache = Path('D:/gamelab_cache/wos/probe_20261116')
inspect = json.loads((cache / 'apk_inspection.json').read_text(encoding='utf-8'))
assert inspect['manifest']['versionName'] == '1.33.9'
assert inspect['manifest']['versionCode'] == 304
assert inspect['manifest']['package'] == 'com.gof.global'
assert (cache / 'base.apk').stat().st_size == 19396416
assert hashlib.sha256((cache / 'base.apk').read_bytes()).hexdigest() == inspect['sha256']
meta = json.loads((cache / 'package_tables_meta.json').read_text(encoding='utf-8'))
assert '1.33.9' in meta['source'] and 'patch_1.33.9_304_27' in meta['source']
with (cache / 'tables/activity_2300.f9a45b.csv').open(encoding='utf-8-sig', newline='') as f:
    reader = csv.DictReader(f)
    assert reader.fieldnames == ['group', 'name', 'value']
    enum = {(r['group'], r['name']): r['value'] for r in reader}
for key, value in {'HalloweenPumpkin': '2901001', 'HalloweenTrickOrTreat': '2902001',
                   'ThanksgivingFeast': '2908001', 'ThanksgivingCooking': '2907001'}.items():
    assert enum['ActivityId', key] == value
anchors = {
    'd0d0f88d95b8.lua': ['GConfig.place_base_config', 'slot1.jackpot_reward', 'GConfig.place_chest_reward', 'GConfig.place_rank_reward'],
    '7554a8d0f9b2.lua': ['math.floor(0.4 * slot1)', 'slot1.WorldCup2026Pumpkin'],
    '8bc0e27f8939.lua': ['slot2.knock_reward', 'slot2.knocked_reward'],
    '5a51b6e8c6eb.lua': ['slot2.Prediction', 'slot2.Building', 'slot2.Doing', 'slot2.Finished'],
    '29ed26953b7c.lua': ['slot1.request_time', 'slot1.show_give_person', 'slot1.show_give_alliance', 'ingredient_item_id']}
for file, expected in anchors.items():
    text = (cache / 'lua' / file).read_text(encoding='utf-8')
    for anchor in expected:
        assert anchor in text, (file, anchor)

sources = []
for receipt_file in sorted(cache.rglob('*.receipt.json')):
    receipt = json.loads(receipt_file.read_text(encoding='utf-8'))
    assert receipt['exit'] == 0 and receipt['http'] == 200
    assert not receipt['head']
    file = Path(receipt['output'])
    assert file.is_relative_to(cache)
    assert file.stat().st_size == receipt['bytes_downloaded']
    sources.append({'file': str(file), 'gamelab_url': 'https://gamelab.tap4fun.com' + receipt['project_or_file'],
                    'bytes': file.stat().st_size, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
                    'download_seconds': receipt['seconds'], 'downloaded_at': receipt['at_end']})
out = root / 'WOS'
out.mkdir(exist_ok=True)
(out / 'source_manifest.json').write_text(json.dumps({'version': '1.33.9 / patch_1.33.9_304_27', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
now = datetime.now().astimezone()
start = datetime.fromisoformat('2026-11-16T21:16:15+08:00')
report = {'at': now.isoformat(timespec='seconds'), 'result': 'PASS',
          'elapsed_minutes_since_small_test_order': round((now - start).total_seconds() / 60, 2),
          'apk_bytes': 19396416, 'apk_mib': round(19396416 / 1048576, 3),
          'apk_download_seconds': next(s['download_seconds'] for s in sources if s['file'].endswith('base.apk')),
          'downloaded_source_files': len(sources), 'downloaded_source_bytes': sum(s['bytes'] for s in sources),
          'checked_script_anchors': sum(map(len, anchors.values())), 'enum_ids_checked': 4,
          'version': inspect['manifest']['versionName'], 'version_code': inspect['manifest']['versionCode'],
          'limitations': ['base APK is not the full split install', 'no local decryption of encrypted game data',
                          'festival scripts are existing gamelab same-version extraction',
                          'limited cosmetic identity, live schedule, prices, odds, pity not obtained']}
(out / 'validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(report, ensure_ascii=False))
