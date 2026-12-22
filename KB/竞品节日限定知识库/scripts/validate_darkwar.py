"""Check Dark War Halloween preview/decoration chains from source, not rendered prose."""
import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path('D:/gamelab_cache/dark_war_survival/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'DarkWar'


def table(name):
    with (ROOT / 'tables' / name).open(encoding='utf-8-sig', newline='') as handle:
        return {r['id']: r for r in csv.DictReader(handle)}


meta = json.loads((ROOT / 'package_tables_meta.json').read_text(encoding='utf-8'))
assert all(v in meta['source'] for v in ('1.250.670', '1631', '1627', '1758'))
lang = json.loads((ROOT / 'lang/ChineseSimplified.json').read_text(encoding='utf-8'))
panel, normal, challenge, goods, decor = (table(f) for f in ('activity_panel.csv', 'halloween_progression_normal.csv', 'halloween_progression_challenge.csv', 'goods.csv', 'decoration.csv'))
levels, buildings = table('halloween_level.csv'), table('halloween_building.csv')
assert lang[panel['345100']['name']] == '南瓜突袭'
story = re.sub(r'<[^>]+>', '', lang[panel['345100']['story']])
assert '每天解锁3个' in story and '15关' in story and '全部5枚封印' in story
assert len(challenge) == 15
assert set(r['group'] for r in challenge.values()) == {'1', '2', '3', '4', '5'}
assert len(normal) == 11 and normal['999']['levelnum'] == '10'
assert [351110, 1] in json.loads(normal['10']['reward_show'])
assert normal['10']['levelid'] == '110'
assert goods['351110']['para1'] == '30055' and '7天' in lang[goods['351110']['name']]
assert decor['30055']['para_gain'] == '351110;604800'
assert '南瓜突袭' in lang[decor['30055']['gain_desc']]
assert '351109' in panel['345100']['para3'].split(';') and lang[goods['351109']['name']] == '魔心南瓜'
assert all(r['levelid'] in levels for r in list(normal.values()) + list(challenge.values()))
assert len(levels) == 27 and len(buildings) == 160
assert lang[goods['241655']['name']] == '南瓜克星子弹'
assert '南瓜入侵' in lang[goods['241655']['description']]
assert '战令经验' in lang[panel['345002']['story']]
gift_rule = re.sub(r'<[^>]+>', '', lang[panel['620001']['story']])
assert '每4小时' in gift_rule and '最多可储存10个' in gift_rule and '20个抽奖券' in gift_rule
lottery_rule = re.sub(r'<[^>]+>', '', lang[panel['620002']['story']])
assert '1-10号' in lottery_rule and '重复幸运数字仅可获得一次奖励' in lottery_rule

sources = []
for receipt_file in sorted(ROOT.rglob('*.receipt.json')):
    item = json.loads(receipt_file.read_text(encoding='utf-8'))
    assert item['exit'] == 0 and item['http'] == 200
    file = Path(item['output'])
    assert file.is_relative_to(ROOT) and file.stat().st_size == item['bytes_downloaded']
    sources.append({'file': str(file), 'gamelab_url': 'https://gamelab.tap4fun.com' + item['project_or_file'],
                    'bytes': file.stat().st_size, 'sha256': hashlib.sha256(file.read_bytes()).hexdigest(),
                    'downloaded_at': item['at_end']})
(OUT / 'source_manifest.json').write_text(json.dumps({'version': '1.250.670 / datatable 1627 / lua 1758', 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('darkwar_christmas.py'))], check=True)
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('darkwar_halloween_reader.py'))], check=True)
christmas_result = json.loads((OUT / 'christmas_validation.json').read_text(encoding='utf-8'))
subprocess.run([sys.executable, '-X', 'utf8', str(Path(__file__).with_name('darkwar_source_trace.py'))], check=True)
trace_result = json.loads((OUT / 'source_trace_evidence.json').read_text(encoding='utf-8'))
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': christmas_result['result'],
          'source_files': len(sources), 'source_bytes': sum(s['bytes'] for s in sources),
          'activity_id': '345100', 'normal_numbered_levels': 10, 'extra_normal_row': '999',
          'challenge_levels': 15, 'unlock_per_day': 3, 'collect_seals': 5,
          'preview_decoration_goods': '351110 / 30055 / 7 days', 'wonder_goods': '351109 / 魔心南瓜',
          'additional_cases': ['圣诞联盟协作与来源分歧.md / christmas_validation.json', 'source_trace_evidence.json / source_trace_manifest.json'],
          'loader_trace': {'scope': '5.4 default path only; no effective runtime-source claim',
                           'parser_reference_instructions': trace_result['parser_crosscheck']['matching_instructions']},
          'limitations': ['reward_show is preview, not server receipt', 'no live schedule or AB proof',
                          'lucky-number range is not a probability', 'some language/para mappings unresolved'] + christmas_result['gaps']}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
