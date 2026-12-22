"""Extract Black Friday's live-branch reward budget, including one-time card/BP awards."""
import csv
import io
import json
from pathlib import Path
import subprocess
from collections import Counter

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
case = Path(__file__).resolve().parent / '续册开发_20261120'
ref = 'origin/master'
def git(*args): return subprocess.run(['git', '-C', str(work), *args], check=True, capture_output=True).stdout
def table(name):
    data = git('show', ref + ':gdconfig/tsv/' + name).decode('utf-8')
    stream = io.StringIO(data)
    reader = csv.reader(stream, delimiter='\t')
    header = [next(reader) for _ in range(6)][5]
    return [dict(zip(header, line.rstrip('\r\n').split('\t'))) for line in stream if line.strip()]
book = next(row for row in table('CardGallaryBook__CardGallaryBook.tsv') if row['Id'] == '1081002')
groups = [row for row in table('CardGallaryGroup__CardGallaryGroup.tsv') if int(row['Id']) in json.loads(book['GroupID'])]
cards = [row for row in table('CardGallary__CardGallary.tsv') if int(row['Id']) in {card for group in groups for card in json.loads(group['CardID'])}]
sets = {'pages': Counter(int(row['RewardsFirst']) for row in groups), 'book': Counter([int(book['Rewards'])]),
    'free_cards': Counter(int(row.get('FirstGotRewards') or 0) for row in cards),
    'bp_cards': Counter(int(row.get('BpFirstGotRewards') or 0) for row in cards)}
rewards = table('Reward__Reward.tsv')
all_gids = set().union(*(set(value) for value in sets.values())) - {0}
selected = [row for row in rewards if int(row['RewardID']) in all_gids]
ids = {int(row['ItemID']) for row in selected if row['ItemID'].strip() and row['ItemType'] == '1'}
item_rows = table('Item__Item.tsv')
items = {int(row['ID']): row for row in item_rows if int(row['ID']) in ids}
totals = {}
unexpanded = {}
for scope, gids in sets.items():
    total = Counter()
    unresolved = []
    for row in rewards:
        if int(row['RewardID']) in gids and int(row['RewardID']) != 0:
            fixed = row['ItemType'] == '1' and row['MaxNum'] == '' and row['DropType'] == '1' and row['DropPara'] == '10000'
            if scope in ['pages', 'book']: assert fixed, row
            if not fixed:
                unresolved.append({'row': row, 'references': gids[int(row['RewardID'])]})
                continue
            total[int(row['ItemID'])] += int(row['MinNum']) * gids[int(row['RewardID'])]
    totals[scope] = dict(total)
    if unresolved: unexpanded[scope] = unresolved
direct_totals = totals
by_gid = {}
for row in rewards: by_gid.setdefault(int(row['RewardID']), []).append(row)
visited = set()
def expand(gid, stack=()):
    value = Counter()
    if gid == 0: return value
    assert gid not in stack and gid in by_gid, (gid, stack)
    visited.add(gid)
    for row in by_gid[gid]:
        assert row['MaxNum'] == '' and row['DropType'] == '1' and row['DropPara'] == '10000', row
        number = int(row['MinNum'])
        if row['ItemType'] == '1': value[int(row['ItemID'])] += number
        elif row['ItemType'] == '3':
            for item, amount in expand(int(row['ItemID']), stack + (gid,)).items(): value[item] += amount * number
        else: raise AssertionError(('Unhandled type; do not assume', row))
    return value
totals = {}
for scope, references in sets.items():
    value = Counter()
    for gid, times in references.items():
        for item, amount in expand(gid).items(): value[item] += amount * times
    totals[scope] = dict(value)
selected = [row for row in rewards if int(row['RewardID']) in visited]
ids = set().union(*(set(values) for values in totals.values()))
items = {int(row['ID']): row for row in item_rows if int(row['ID']) in ids}
unexpanded = {}

audit = {}
for item_id, item in items.items():
    refs = [row for row in rewards if row['ItemID'] == str(item_id) and row['ItemType'] == '1']
    audit[item_id] = {'name': item.get('Name'), 'use_effect': item.get('UseEffect'),
        'reward_group_count': len({row['RewardID'] for row in refs}),
        'configured_fixed_quantity_sum_not_actual_grants': sum(int(row['MinNum'] or 0) for row in refs if row['DropType'] == '1' and not row['MaxNum'])}
result = {'master_sha': git('rev-parse', ref).decode().strip(), 'book': book, 'groups': groups,
    'cards': cards, 'rewards': selected, 'items': items, 'totals': totals, 'audit': audit,
    'unexpanded_one_time_rewards_not_in_budget': unexpanded, 'reward_reference_counts': sets,
    'direct_only_totals_before_nested_expansion': direct_totals}
target = case / 'master首轮全奖励与流通_现查.json'
target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print('master', result['master_sha'], 'cards', len(cards))
print(json.dumps({'totals': totals, 'audit': audit}, ensure_ascii=False, indent=2))
print('Item columns', list(next(iter(items.values()))))
print(target)
