"""Check array-valued reward slots, themed skin sales and temporary transformation."""
import csv
import json
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/TopHeroes/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'TopHeroes'


def table(name):
    with (ROOT / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as h:
        return {r['id']: r for r in csv.DictReader(h)}


acts, rewards, exchanges, goods, hero, interact = (table(n) for n in ['activity', 'reward', 'exchange', 'goods', 'hero_skin', 'interactive_goods'])
lang = json.loads((ROOT / 'lang/zh_cn.json').read_text(encoding='utf-8'))
assert hero['1001902']['skin_goods'] == '50192'
assert '圣诞' in lang[goods['50192']['name']] and '2个时装币' in lang[goods['50192']['desc']]
assert '通用英雄皮肤兑换道具' in lang[goods['312']['desc']]
for key, slot, price in [('407266601', '1', '2.99'), ('408090004', '2', '9.99')]:
    assert exchanges[key]['dollar'] == price and exchanges[key]['limit'] == '1'
    r = rewards[exchanges[key]['reward']]
    assert r['type_' + slot]=='2'
    assert json.loads(r['reward_' + slot]) == [50192] and json.loads(r['num_' + slot]) == [1]
assert acts['6968']['faq'] == 'activity_faq_3997' and '610212058' in acts['6968']['form_list'].split('|')
assert '5分钟' in lang['activity_faq_3997'] and '50格' in lang['activity_faq_3997']
for key, slot, item in [('3', '1', '610262001'), ('4', '2', '610262002')]:
    assert interact[key]['goods_id'] == item and interact[key]['time'] == '300' and interact[key]['distance_limit'] == '50'
    assert json.loads(rewards['610212058']['reward_' + slot]) == [int(item)]
    assert json.loads(rewards['610212058']['num_' + slot]) == [2]
assert '4小时' in lang[goods['610262003']['desc']]
assert acts['2144']['faq'] == 'activity_faq_2144' and '10个' in lang['activity_faq_2144'] and '5级' in lang['activity_faq_2144']
sources = []
for f in sorted(ROOT.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['exit'] == 0 and r['http'] == 200 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.126.10 / 3214 / table1.0.42574', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'probe_evidence.json').write_text(json.dumps({'hero_skin': hero['1001902'], 'sale_fields': [{k: exchanges[i][k] for k in ['id', 'dollar', 'pay_id', 'condition', 'reward', 'limit', 'time_para1', 'time_para2', 'server_list']} for i in ['407266601', '408090004']], 'transform_activity': {k: acts['6968'][k] for k in ['id', 'faq', 'form_list', 'take_effect_time']}, 'transform_reward': rewards['610212058'], 'interactive_fields': [{k: interact[i][k] for k in ['id', 'goods_id', 'time', 'distance_limit']} for i in ['3', '4']]}, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'themed_skin_goods': '50192', 'sale_dollar_fields': [2.99, 9.99], 'temporary_transform_seconds': 300, 'distance_limit': 50, 'immunity_hours_text': 4, 'limitations': ['sale conditions differ; not a common discount', 'skin duration unresolved', 'party timing placeholders unresolved', 'no live runtime or SDK price evidence']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
