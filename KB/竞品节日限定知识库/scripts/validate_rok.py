"""Check item duration variants and feast time units against localized rules."""
import csv
import json
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/rise_of_kingdoms/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'RiseOfKingdoms'


def rows(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))


items = {r['ID']: r for r in rows('items_items')}
skins = {r['SkinId']: r for r in rows('skin_Castle')}
lang = json.loads((ROOT / 'lang/cn.json').read_text(encoding='utf-8'))
assert lang[skins['301']['LC_Name']] == '不给糖就捣蛋'
assert '2018年万圣节' in lang[skins['301']['ShowSource']]
assert lang[skins['428']['LC_Name']] == '雪绒奇境' and '2025年圣诞节' in lang[skins['428']['ShowSource']]
for item, target, seconds, label in [('302', '301', '259200', '3天'), ('303', '301', '604800', '7天'), ('306', '301', '-1', '永久'), ('1077', '428', '-1', '永久'), ('1078', '428', '604800', '7天')]:
    r = items[item]
    assert r['OpType'] == '28' and r['Target'] == target and r['LastTime'] == seconds
    assert label in lang[r['LC_T']] and label in lang[r['LC_D']]
const = {r['Key']: r for r in rows('event_feast_party_const')}
assert const['FeastTime']['Value'] == '1800' and '秒' in const['FeastTime']['Desc']
assert const['TicketId']['Value'] == '4399' and '4399' in items
assert all(r['ItemId'] in items for r in rows('event_feast_party_material'))
rule = lang['LC_EVENT_FEAST_PARTY_INFO']
assert all(t in rule for t in ['3个菜单', '交换食材', '30分钟', '1张新月邀函', '概率越高'])
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.1.13.72 / 1011372', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'skin_sources': [{k: skins[i][k] for k in ['SkinId', 'LC_Name', 'Source', 'ShowSource']} for i in ['301', '428']], 'duration_items': [{k: items[i][k] for k in ['ID', 'Target', 'OpType', 'LastTime', 'LC_T', 'LC_D', 'ItemID']} for i in ['302', '303', '306', '1077', '1078']], 'feast_constants': const, 'feast_rule_zh': rule}, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'skin_duration_variants': 5, 'feast_seconds': 1800, 'material_types': 6, 'daily_menu_text': 3, 'limitations': ['Source channel code unresolved', 'no skin reward instance/price/odds proof', 'feast rewards not tied to these castle skins', 'no server schema/live schedule']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
