"""Check Thanksgiving BP time-limited dress, permanent emoji and feast duration."""
import csv
import hashlib
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/lordrush/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'Lordrush'


def rows(name):
    with (ROOT / 'tables' / ('game_config_default_' + name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


def table(name):
    return {r['__key']: r for r in rows(name)}


bp, items, gear, pays = (table(n) for n in ['thanksgiving_bp_reward', 'item_config', 'thanksgiving_bp_gear', 'payment_config'])
lang = json.loads((ROOT / 'lang/game_languages_local_zh_cn.json').read_text(encoding='utf-8'))
assert json.loads(bp['5']['rewards01']) == [302540, 1] and bp['5']['level'] == '5'
assert json.loads(bp['3']['rewards02']) == [306510, 1] and bp['3']['level'] == '3'
assert 302539 in json.loads(bp['15']['rewards03'])[::2] and bp['15']['level'] == '15'
assert json.loads(items['302540']['result_condition']) == [6000160, 259200]
assert json.loads(items['302539']['result_condition']) == [6000160, 1209600]
assert '3天' in lang[items['302540']['desc']] and '14天' in lang[items['302539']['desc']]
assert '永久' in lang[items['306510']['desc']] and '地图表情' in lang[items['306510']['desc']]
assert gear['290900101']['type'] == '2' and gear['290900102']['type'] == '3'
assert pays[gear['290900101']['payment_id']]['price'] == '4.99'
assert pays[gear['290900102']['payment_id']]['price'] == '9.99'
assert len(bp) == 63 and {r['reward_group'] for r in bp.values()} == {'1', '2', '3'}
assert all(r['sustain_time'] == '3600' for r in rows('thanksgiving_feast_config'))
assert '排名前' in lang['thanksgiving_heast_ui_18'] and '1小时' in lang['thanksgiving_heast_ui_18']
assert '24小时' in lang['thanksgiving_heast_ui_19']
assert '绑定' in lang['thanksgiving_menu_ui_03'] and '最后1天' in lang['thanksgiving_menu_ui_03']
assert '6000160' not in table('skin_config')
skin_types=table('skin_type')
assert lang[skin_types['1']['name']]=='城镇'
assert all(r['use_type']=='19' and json.loads(r['use_way'])==[8,2] for r in [items['302539'],items['302540']])
item_define=ROOT/'code/ItemDefine.lst'
listing=item_define.read_text(encoding='utf-8')
assert '"ItemUseType"' in listing and 'KGC    19    table' in listing
skin_followup={'at':datetime.now().astimezone().isoformat(timespec='seconds'),'result':'UNRESOLVED',
    'target':'6000160 / 秋日绘本','items':[items['302539'],items['302540']],
    'skin_config_exact_key_absent':True,'generic_skin_type1_label':lang[skin_types['1']['name']],
    'inspected_item_define':{'file':str(item_define),'sha256':hashlib.sha256(item_define.read_bytes()).hexdigest()},
    'limits':['generic type1 town label is not evidence target6000160 has type1',
      'item use_type19/use_way8,2 retained; listing has table constants not expanded into a proven category mapping',
      'do not classify from castle_dress resource filename or borrow Kingshot same ID',
      'no new festival case; target remains time-limited dress with unresolved subclass']}
(OUT/'skin_type_followup.json').write_text(json.dumps(skin_followup,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.10.8 / 64', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'bp_entries': [bp[k] for k in ['3', '5', '15']], 'dress_items': [items[k] for k in ['302539', '302540', '306510']], 'paid_gears': list(gear.values()), 'payment_fields': [{k: pays[i][k] for k in ['__key', 'price', 'cents', 'google_payment']} for i in ['190499', '190999']], 'feast': rows('thanksgiving_feast_config')}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).with_name('lordrush_feast_gifts.py'))],check=True)
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'bp_levels_each_variant': 21, 'dress_days': [3, 14], 'emoji_permanent_text': True, 'price_fields': [4.99, 9.99], 'feast_seconds': 3600, 'feast_gift_evidence':'feast_gift_evidence.json', 'limitations': ['dress skin_config row absent', 'currency/paid unlock runtime unresolved', 'no server schedule', 'feast gifts selected static group only; currency/actual table spawn, receipts, stock reset and full value unresolved']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
