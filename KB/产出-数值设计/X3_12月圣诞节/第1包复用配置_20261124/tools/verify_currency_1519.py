"""Read-only source and reward/container reachability check for the 15:19 decision."""
import csv, io, json, re, subprocess
from collections import defaultdict, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'currency_1519'
WT = Path('D:/X3Worktrees/xmas-pkg1-reuse-20261124-b')
BASE = '1b3415b1552b8997d2ad58041912392db674f3f4'
REMOVED = {'ActvExchange': {'9812654','9812655','9812668','9812669'},
           'Reward': {'98600526','98600527'}}
M = json.loads((ROOT / 'clone_manifest.json').read_text(encoding='utf-8'))

def git(*args):
    return subprocess.check_output(['git', '-C', str(WT), *args])

paths = git('ls-files', 'gdconfig/tsv').decode().splitlines()
FILES = {Path(p).stem.split('__')[-1]: p for p in paths
         if p.endswith('.tsv') and '/i18n/' not in p}
cache = {}

def table(name, ref=None):
    key = name, ref
    if key not in cache:
        rel = FILES[name]
        raw = git('show', ref + ':' + rel) if ref else (WT / rel).read_bytes()
        reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), delimiter='\t')
        heads = [next(reader) for _ in range(6)]
        rows = {r[0]: r for r in reader if r and r[0].isdigit()}
        cache[key] = raw, heads, rows
    return cache[key]

def row(name, rid, ref=None):
    _, heads, rows = table(name, ref)
    return dict(zip(heads[5], rows[str(rid)]))

assert git('branch', '--show-current').decode().strip() == M['branch']
changed = set(git('diff', '--name-only', BASE).decode().splitlines())
assert changed == {FILES[n] for n in ['ActvExchange','Reward','ActvFlashSale']}, changed
for name, deleted in REMOVED.items():
    raw, heads, old = table(name, BASE)
    nowraw, newheads, now = table(name)
    assert heads == newheads and set(old) - set(now) == deleted and not set(now) - set(old)
    assert all(old[k] == now[k] for k in now), name
    motherraw = table(name, M['base'])[0]
    assert nowraw.startswith(motherraw), name

old = row('ActvFlashSale', '8233', BASE)
now = row('ActvFlashSale', '8233')
changes = {k:(old[k], now[k]) for k in old if old[k] != now[k]}
assert changes == {
    'StageThresholds': ('2|5|10', '10'),
    'StageRewardIds': ('98222310|98222311|98222312', '98222312'),
    '备注': (old['备注'], '26圣诞限时抢购；UTC2/10/18各2小时，每场每档限1；仅保留10份阶段奖；2/5份旧收藏箱移除，替代待定；总窗运营控制')
}, changes
_, _, fs_old = table('ActvFlashSale', BASE)
_, _, fs_now = table('ActvFlashSale')
assert fs_now.keys() == fs_old.keys()
assert all(fs_old[k] == fs_now[k] for k in fs_old if k != '8233')
assert row('Reward', '98600528') == row('Reward', '98600528', BASE)
assert row('ActvExchange','9812670') == row('ActvExchange','9812670',BASE)

# Conservative roots: every owned Reward group and every owned declared Item/Reward FK,
# plus custom recycle/expired-replacement groups. Do not walk ObtainID into historical events.
groups, items = set(), set()
roots = []
literal_hits = []
for name in M['tables']:
    _, heads, rows = table(name)
    old_ids = table(name, M['base'])[2]
    owned = set(rows) - set(old_ids)
    for rid in owned:
        r = rows[rid]
        values = dict(zip(heads[5], r))
        if name == 'Reward':
            groups.add(values['RewardID'])
        for j, value in enumerate(r):
            field = heads[5][j] if j < len(heads[5]) else ''
            ref = heads[2][j] if j < len(heads[2]) else ''
            nums = set(re.findall(r'\d+', value)) - {'0'}
            target = ref.split('.')[0] if ref else ''
            if target == 'Reward': groups.update(nums)
            if target == 'Item': items.update(nums)
            if field in ['ItemRecycle', 'ExpiredItemReplace']:
                for part in value.split('|'):
                    bits = part.split(',')
                    if len(bits) in [2,3]: groups.add(bits[-1])
            if re.search(r'(?<!\d)2300(?:1[0-9]|2[0-9])(?!\d)', value):
                literal_hits.append({'table':name,'id':rid,'field':field,'value':value})
        if name == 'ActvExchange' and values.get('ItemType') == '1':
            items.add(values['ChangeItem'])
        if name == 'Pack' and values.get('GuildGift'): groups.add(values['GuildGift'])

rewards = defaultdict(list)
for rid, r in table('Reward')[2].items():
    d = row('Reward', rid)
    rewards[d['RewardID']].append(d)
q = deque([('reward',g) for g in groups] + [('item',i) for i in items])
seen = set()
dynamic = []
while q:
    kind, key = q.popleft()
    if (kind,key) in seen: continue
    seen.add((kind,key))
    if kind == 'reward':
        for d in rewards.get(key, []):
            if d['ItemType'] == '1': q.append(('item',d['ItemID']))
            elif d['ItemType'] == '3': q.append(('reward',d['ItemID']))
            elif d['ItemType'] == '6':
                dynamic.append({'group':key,'row':d['ID'],'book':d.get('ExtParams2')})
    elif key in table('Item')[2]:
        d = row('Item', key)
        if d.get('UseEffect') in ['2','20']:
            for g in re.findall(r'\d+',d.get('UseParameter','')):q.append(('reward',g))

reached_items = {k for typ,k in seen if typ == 'item'}
old_items = reached_items & {str(i) for i in range(230010,230030)}
old_books = [d for d in dynamic if d['book'] == '1081002']
assert not literal_hits, literal_hits
assert not old_items and not old_books, (old_items,old_books)

# Grants and future endpoint remain intentionally unchanged by this package.
assert [row('Reward',i)['MinNum'] for i in ['98600493','98600529','98600530']] == ['150','2','10']
assert all(row('Reward',i)['ItemID'] == '9820070' for i in ['98600493','98600529','98600530'])
assert all(not row('ActvOnline',i).get('ItemRecycle') for i in ['10072148','10072151'])
result = {
    'base':BASE, 'branch':M['branch'], 'removed':{n:sorted(v)for n,v in REMOVED.items()},
    'flash_sale':{'id':'8233','stages':'10','rewards':'98222312','affected_aos':['10072150','10072160','10072161']},
    'coin':{'id':'9820070','granted_per_person':194,'consumer':'圣诞阶段3打飞艇','owner':'linkang','package':3,
            'package_date':'2026-12-16','activity_window':'2026-12-23~31','consumer_ao':None,'end_recycle':'随第3包AO补，本包不配'},
    'owned_legacy_literals':literal_hits,'reachable_legacy_items':sorted(old_items),
    'reachable_old_book_dynamic_endpoints':old_books,
    'traversal':{'reward_groups':sum(t=='reward'for t,k in seen),'items':sum(t=='item'for t,k in seen),
                 'boundary':'owned declared FK roots plus custom recycle/expired groups; Reward Type1/3/6 and Item UseEffect2/20; implicit numeric parameters not a whole-game proof'},
    'key_sku_unchanged':True,'black_shared_rows_unchanged':True,'only_three_tables_changed':True,
    'replacement':'6 removed output rows have no Christmas counterpart at their black source slots; leader decision pending',
    'runtime':'NOT_TESTED','igame':'NOT_QUERIED'
}
OUT.mkdir(exist_ok=True)
(OUT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
