"""Verify Halloween currency, actual shop rewards and hero identity."""
import json
from datetime import datetime
from pathlib import Path
from lasthuman_probe import BASE, language, rows, table

OUT = Path(__file__).resolve().parent.parent / 'LastHuman'
lang, panels, shop, goods, skins = language(), table('activity_panel'), table('shop'), table('goods'), table('heros_skin')
assert panels['499001']['para1'] == '241620' and panels['499004']['para1'] == '241621'
assert lang[goods['241621']['name']] == '万圣币'
assert '回收' in lang[goods['241621']['description']]
expected = {'400070': ('241140', '12000', '1'), '400071': ('222317', '1000', '1'), '400072': ('242503', '1000', '1'), '400073': ('244036', '500', '1'), '400074': ('243118', '480', '1'), '400078': ('243118', '600', '20')}
for key, (item, price, limit) in expected.items():
    row = shop[key]
    assert row['activity_id'] == '499004' and row['currency'] == '2;241621'
    assert row['goods'] == item and row['currency_num'] == price and row['cycle_times'] == limit
assert len([r for r in rows('shop') if r['activity_id'] == '499004']) == 18
assert goods['222317']['para1'] == '1605' and skins['1605']['unlock_para'] == '222317'
assert skins['1605']['hero_id'] == '21001'
assert '斯嘉丽' in lang[goods['222317']['description']]
assert '永久' in lang[goods['241140']['name']] and '避难所皮肤' in lang[goods['241140']['description']]
assert '头像框' in lang[goods['244036']['description']]
assert '10020' not in table('decoration')
assert '击杀掉落' in lang['494134'] and '幸运数字' in lang['494142']
sources = []
for f in sorted(BASE.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '2.50.15 / 372 / datatable252', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
evidence = {'panels': {k: panels[k] for k in ['499001', '499003', '499004']}, 'shop': {k: shop[k] for k in expected}, 'goods': {k: goods[k] for k in ['241621', '241140', '222317', '242503', '244036', '243118']}, 'hero_skin': skins['1605'], 'rules': {k: lang[k] for k in ['494134', '494142', '494145']}}
(OUT / 'probe_evidence.json').write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources), 'shop_rows': 18, 'limitations': ['no live schedule or odds', 'castle entity10020 absent', 'gift cash cost and skin exclusivity unknown', 'some Christmas LC references mismatched']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
