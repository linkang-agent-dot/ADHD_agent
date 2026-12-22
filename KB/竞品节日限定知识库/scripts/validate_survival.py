"""Verify pumpkin decoration identity and arena preview rewards; no live exclusivity claim."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path('D:/gamelab_cache/survival_war/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'SurvivalWar'
OUT.mkdir(exist_ok=True)
def table(name):
    return list(csv.DictReader((BASE / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='')))
lang = json.loads((BASE / 'lang/cn.json').read_text(encoding='utf-8'))
adorn = next(r for r in table('tb_adorn') if r['Id'] == '4005030')
assert lang[adorn['Name']] == '南瓜灯塔' and '万圣节' in lang[adorn['Desc']]
assert adorn['Item'] == '1145030' and adorn['MaxLevel'] == '7'
item = next(r for r in table('tb_item') if r['Id'] == adorn['Item'])
assert item['Type'] == '145' and item['ItemAutouse'] == '1'
levels = [r for r in table('tb_adorn_level') if r['AdornId'] == adorn['Id']]
assert [int(r['Level']) for r in levels] == list(range(1, 8))
rewards = {r['Id']: r for r in table('tb_reward')}
arena = [r for r in table('tb_second_arena_reward') if r['Type'] == '1']
chosen = []
for row, rank, reward, count in zip(arena[:5], ['1,1', '2,2', '3,3', '4,10', '11,20'], ['23613', '23614', '23615', '23616', '23617'], [8, 6, 5, 4, 2]):
    assert row['Round'] == rank and row['Reward'] == reward
    assert f'1145030,{count}' in rewards[reward]['RewardItem'].split(';')
    chosen.append({'arena': row, 'reward': rewards[reward], 'pumpkin_item_count': count})
assert all('1145030,' not in rewards[r['Reward']]['RewardItem'] for r in arena[5:])
code = (BASE / 'code/UIArenaStormRewardPreview.cs').read_text(encoding='utf-8')
assert 'if (_arenaType == 4)' in code and 'configType = 1;' in code
assert 'second_Arena_Reward.Type == configType' in code
assert 'second_Arena_Reward.Round, second_Arena_Reward.Reward' in code
assert 'GameModule.Tables.TBReward.GetRewardItems(result)' in code
assert "rank.Split(',')" in code
assert 'PeakSenior' in (BASE / 'code/ArenaType.cs').read_text(encoding='utf-8')
assert '个人排名奖励和联盟奖励通过邮件发送' in lang['second_arane_003']
assert not [r for r in table('tb_activity_shop') if r['ItemId'] == '1145030']
assert not [r for r in table('tb_gift') if r['RewardId'] in [c['reward']['Id'] for c in chosen]]
sources = []
for f in sorted(BASE.rglob('*.receipt.json')):
    r = json.loads(f.read_text(encoding='utf-8')); p = Path(r['output'])
    assert r['http'] == 200 and r['exit'] == 0 and p.stat().st_size == r['bytes_downloaded']
    sources.append({'file': str(p), 'gamelab_url': 'https://gamelab.tap4fun.com' + r['project_or_file'], 'bytes': p.stat().st_size, 'downloaded_at': r['at_end']})
limits = ['Holiday theme does not establish holiday-only or permanent exclusive availability',
          'No live arena schedule, mail grant, currency/price or acquisition cost verified',
          'Site decompiled C# not independently bound to assembly hash; used as supporting preview interpretation',
          'Adorn ItemExchange/Cost/StageCost runtime meaning and total upgrade consumption unresolved',
          'Other reward references exist; source of every pool not reconstructed']
proof = {'version': 'com.TXStudio.global 0.0.18/vc18 / YooAsset main261030142548', 'adorn': adorn, 'item': item, 'levels': levels, 'arena_preview': chosen,
         'property_names': {k: lang['property_' + k] for k in ['3040011', '3050011', '3060011']},
         'rule_key': 'second_arane_003', 'rule_text': lang['second_arane_003'], 'limits': limits}
(OUT / 'probe_evidence.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
(OUT / 'source_manifest.json').write_text(json.dumps({'version': proof['version'], 'sources': sources}, ensure_ascii=False, indent=2), encoding='utf-8')
result = {'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS_WITH_GAPS', 'source_files': len(sources), 'source_bytes': sum(r['bytes'] for r in sources), 'decoration': 4005030, 'item': 1145030, 'arena_preview_counts': [8, 6, 5, 4, 2], 'limitations': limits}
(OUT / 'validation.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
