"""Read-only, fixed-ref Black Friday recycling inventory; writes evidence only."""
from pathlib import Path
import collections
import csv
import datetime
import io
import json
import os
import subprocess

OUT = Path(__file__).resolve().parent
WT = Path(r'C:\x3p-wt-bf-four-items-20261104')
ENV = {**os.environ, 'GIT_OPTIONAL_LOCKS': '0'}

def git(*args):
    return subprocess.check_output(['git', '-C', str(WT), *args], env=ENV)

REF = '82fa53e7a13fa47a05e708de0998131263ef8d6d'

def table(name, required, ref=REF):
    raw = git('show', ref + ':gdconfig/tsv/' + name + '.tsv')
    rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t'))
    hi = next(i for i, r in enumerate(rows) if r and r[0] == 'ID' and required in r)
    return [dict(zip(rows[hi], r)) for r in rows[hi+1:] if r and r[0].isdigit()]

ao = table('ActvOnline__ActvOnline', 'ItemRecycle')
schedule = table('ActvOnline__ActvGroupSchedule', 'MainActvID')
groups = table('ActvOnline__ActvGroup', 'MainEntranceName')
bf_groups = {r['ID'] for r in groups if '黑五' in r['MainEntranceName']}
scope = {r['ID'] for r in ao if r['GroupId'] in bf_groups or '黑五' in str(r)}
roots = sorted(scope, key=int)
while True:
    more = {r['ActvID'] for r in schedule if r['IsOn'] == '1' and r['MainActvID'] in scope} - scope
    if not more:
        break
    scope |= more

items = {r['ID']: r for r in table('Item__Item', 'Name')}
rewards = collections.defaultdict(list)
for r in table('Reward__Reward', 'RewardID'):
    rewards[r['RewardID']].append(r)
exchange = table('ActvExchange__ActvExchange', 'NeedItem')
rows = []
for a in ao:
    if a['ID'] not in scope or not a['ItemRecycle']:
        continue
    for pair in a['ItemRecycle'].split('|'):
        item, reward = pair.split(',')
        it = items[item]
        if item in {'1243', '1202', '230015'}:
            kind = '兑换道具'
        elif item in {'1242', '1057', '1058'}:
            kind = '抽奖/探索消耗道具'
        else:
            kind = '折扣购买券，归属待人工定'
        uses = [r['ID'] for r in exchange if r['NeedItem'] == item]
        payout = rewards[reward]
        gem = [r for r in payout if r['ItemType'] == '1' and r['ItemID'] == '1002']
        rows.append({
            'AO': a['ID'], '活动名': a['ActvName'], 'ContentID': a['ContentID'],
            'ItemID': item, '道具名': it['Name'], '用途': it['Desc'], '分类': kind,
            'ItemRecycle': pair, 'Reward组': reward,
            '奖励': ';'.join('Item%s×%s%s' % (r['ItemID'], r['MinNum'], ('~'+r['MaxNum']) if r['MaxNum'] else '') for r in payout),
            '兑换货架示例': '|'.join(uses[:5]),
            '兑换道具仍回收钻石': bool(gem and kind == '兑换道具'),
            '本单处理': '改为1243,82062012，11001×1' if a['ID'] == '101357' and item == '1243' else '只列不改',
        })

reuse = {}
for ref in ['origin/dev', 'origin/dev_festival', 'origin/dev_festival_11', 'origin/qa']:
    reuse[ref] = {
        'commit': git('rev-parse', ref).decode().strip(),
        'reward': [r for r in table('Reward__Reward', 'RewardID', ref) if r['RewardID'] == '82062012'],
    }
assert len(rewards['82062012']) == 1
r = rewards['82062012'][0]
assert (r['ItemType'], r['ItemID'], r['MinNum'], r['MaxNum'], r['DropType'], r['DropPara']) == ('1','11001','1','','1','10000')
assert items['11001']['Name'] == '1分钟通用加速' and items['11001']['UseParameter'] == '60'
report = {
    'at': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'target_ref_sha': REF,
    'scope': {'groups': sorted(bf_groups, key=int), 'roots': roots, 'AO_count': len(scope), 'AO_ids': sorted(scope, key=int), 'rule': '黑五入口组+AO黑五关键词+启用的GroupSchedule后继闭包'},
    'recycle_AO_count': len({r['AO'] for r in rows}), 'recycle_pairs': len(rows),
    'rows': rows, 'exchange_currency_gem_rows': [r for r in rows if r['兑换道具仍回收钻石']],
    'reuse_reward_in_four_refs': reuse,
    'unmodified_scope': '只改AO101357；其它所列条目只读，不修改共享Reward、其他AO或iGame；未合入的老虎机/海妖MR不冒充目标分支内容。',
}
(OUT/'黑五回收分类清单.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
with (OUT/'黑五回收分类清单.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(rows)
print(json.dumps({'target': REF, 'scope_AOs': len(scope), 'recycle_AOs': report['recycle_AO_count'], 'pairs': len(rows), 'exchange_currency_still_gems': [(r['AO'],r['ItemID'],r['奖励'],r['本单处理']) for r in rows if r['兑换道具仍回收钻石']]}, ensure_ascii=False, indent=2))
