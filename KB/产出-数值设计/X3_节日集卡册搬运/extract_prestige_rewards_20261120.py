"""Read current first-round rewards and their item definitions; do not change configuration."""
import csv
import json
from pathlib import Path

work = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
root = Path(__file__).resolve().parent / '续册开发_20261120'
def rows(name):
    path = work / 'gdconfig/tsv' / name
    with path.open(encoding='utf-8', newline='') as stream:
        reader = csv.reader(stream, delimiter='\t')
        header = [next(reader) for _ in range(6)][5]
        for line in stream:
            values = line.rstrip('\r\n').split('\t')
            if values and values[0].strip(): yield dict(zip(header, values))

book = next(row for row in rows('CardGallaryBook__CardGallaryBook.tsv') if row['Id'] == '1081002')
groups = [row for row in rows('CardGallaryGroup__CardGallaryGroup.tsv') if int(row['Id']) in json.loads(book['GroupID'])]
gids = {int(book['Rewards'])} | {int(row['RewardsFirst']) for row in groups}
reward_rows = rows('Reward__Reward.tsv')
sample = next(reward_rows)
print('Reward columns:', list(sample))
gid_key = next((key for key in sample if key.lower() in ['rewardid', 'gid', 'groupid']), None)
assert gid_key, 'Inspect actual Reward schema before choosing its group column.'
rewards = [row for row in reward_rows if row[gid_key].strip() and int(row[gid_key]) in gids]
if sample[gid_key].strip() and int(sample[gid_key]) in gids: rewards.insert(0, sample)
print('Book:', {key: book[key] for key in ['Id', 'Rewards', 'GroupID', 'OpenReq']})
print('Groups:', [{key: row[key] for key in ['Id', 'RewardsFirst', 'RewardsFollow']} for row in groups])
print('Rewards:', json.dumps(rewards, ensure_ascii=False))
item_key = next((key for key in sample if key.lower() in ['itemid', 'assetid']), None)
assert item_key, 'Inspect the actual item reference column.'
item_ids = {int(row[item_key]) for row in rewards if row[item_key].strip()}
items = [row for row in rows('Item__Item.tsv') if int(row['ID'] if 'ID' in row else row['Id']) in item_ids]
selected_items = [{key: value for key, value in row.items() if key.lower() in ['id', 'name', 'itemname', 'itemtype', 'useeffect', 'useargs', 'args', 'maxnum', 'displaykey', 'dkicon']} for row in items]
result = {'book': book, 'groups': groups, 'reward_group_column': gid_key, 'reward_item_column': item_key,
    'rewards': rewards, 'items': selected_items, 'source': str(work)}
target = root / '首轮奖励现查.json'
target.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print('Items:', json.dumps(selected_items, ensure_ascii=False))
print(target)
