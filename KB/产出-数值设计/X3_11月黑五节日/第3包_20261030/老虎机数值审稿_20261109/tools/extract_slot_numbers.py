# -*- coding: utf-8 -*-
"""从分支 tsv 抽星辰命运轮（老虎机）全部数值，输出 JSON（只读）。
用法: python extract_slot_numbers.py <tsv目录> <out.json>
列一律按英文表头名定位。"""
import json, sys, collections

TSV = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2]


def load(name, key='ID'):
    L = open(TSV + name + '.tsv', encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    hi = next(i for i, l in enumerate(L[:120]) if l.split('\t')[0] == key)
    h = L[hi].split('\t')
    rows = []
    for l in L[hi + 1:]:
        c = l.split('\t')
        if not c[0] or not c[0].strip().lstrip('-').isdigit():
            continue
        rows.append({h[i]: (c[i] if i < len(c) else '') for i in range(len(h)) if h[i]})
    return rows


text = {}
for l in open(TSV + 'i18n/Text__Text.tsv', encoding='utf-8'):
    c = l.rstrip('\r\n').split('\t')
    if len(c) > 3:
        for k in c[0].split('|'):
            text[k] = c[3]
item_rows = {r['ID']: r for r in load('Item__Item')}


def iname(i):
    return text.get(f'TXT_Item_Name_{i}') or (item_rows.get(str(i), {}).get('Name') or f'道具{i}')


reward = collections.defaultdict(list)
for r in load('Reward__Reward'):
    reward[r['RewardID']].append(r)


def rw(gid):
    out = []
    for r in reward.get(str(gid), []):
        out.append({'item': r['ItemID'], 'name': iname(r['ItemID']), 'type': r['ItemType'], 'min': r['MinNum'], 'max': r['MaxNum'],
                    'drop': r['DropType'], 'para': r['DropPara']})
    return out


D = {}
sm = [r for r in load('ActvSlotMachine__ActvSlotMachine') if r['ID'] == '103791'][0]
D['slot'] = sm
rows = [r for r in load('ActvSlotMachineReward__ActvSlotMachineReward') if r['Group'] == sm['RewardGroup']]
D['pool_rows'] = len(rows)
tot = sum(int(r['Weight']) for r in rows)
combo = collections.OrderedDict()
for r in rows:
    s = r['Symbols'].replace('|', ',').split(',')
    cnt = collections.Counter(s)
    k = 'diff' if len(cnt) == 3 else ('%s-%d' % (cnt.most_common(1)[0][0], cnt.most_common(1)[0][1]))
    e = combo.setdefault(k, {'weight': 0, 'rows': 0, 'reward': r['RewardID'], 'items': rw(r['RewardID']), 'score': None})
    e['weight'] += int(r['Weight'])
    e['rows'] += 1
    if e['reward'] != r['RewardID']:
        e.setdefault('reward_alt', set()).add(r['RewardID'])
for k, e in combo.items():
    e['prob'] = e['weight'] / tot
    if 'reward_alt' in e:
        e['reward_alt'] = sorted(e['reward_alt'])
D['pool_total_weight'] = tot
D['combos'] = combo
D['symbol_items'] = [{'item': i, 'name': iname(i)} for i in sm['SymbolItems'].replace('|', ',').split(',')] if sm.get('SymbolItems') else []
for box in ('3791003', '3791005'):
    it = item_rows[box]
    D['box_' + box] = {'name': iname(box), 'use': it.get('UseEffect'), 'param': it.get('UseParameter'), 'items': rw(it.get('UseParameter'))}
tasks = load('ActvTask__ActvTask')
D['stages'] = [{'id': t['ID'], 'type': t['TaskType'], 'count': t['Count'], 'p1': t['Parameter1'], 'reward': rw(t['Reward'])}
               for t in tasks if t['ContentID'] == '103791' or t['ID'].startswith('379101')]
D['cum_recharge'] = [{'id': t['ID'], 'type': t['TaskType'], 'count': t['Count'], 'p1': t['Parameter1'], 'reward': rw(t['Reward'])}
                     for t in tasks if t['ContentID'] == '3793']
D['daily'] = [dict(t, reward=rw(t['RewardID'])) for t in load('ActvSlotMachineDailyTask__ActvSlotMachineDailyTask')
              if t['ContentID'] == sm.get('DailyTaskContentID')]
D['exchange'] = [dict(r, give=iname(r['ChangeItem']), need=iname(r['NeedItem'])) for r in load('ActvExchange__ActvExchange')
                 if r['ContentID'] == '103791']
rank = [r for r in load('Rank__RankCfg') if r['ID'] == '103791']
D['rank'] = rank
rt = rank[0].get('RankType') if rank else None
D['rank_slots'] = [dict(r, reward=rw(r['RewardID'])) for r in load('Rank__RankRewardSlotCfg') if r['RankType'] == '103791']
bp = [r for r in load('ActvBattlePassScore__BattlePassScore') if r['ID'] == '3792']
D['bp'] = bp
if bp:
    g = bp[0].get('RewardGroup') or bp[0].get('Group')
    D['bp_levels'] = [dict(r, free=rw(r['FreeReward']), adv=rw(r['AdvanceReward']), sup=rw(r['SuperReward']))
                      for r in load('ActvBattlePassScore__BattlePassScoreReward') if r['Group'] in (g, '3792')]
packs = {r['ID']: r for r in load('Pack__Pack')}
prices = {}
try:
    for r in load('Pack__PackPrice'):
        prices[r['ID']] = r
except Exception:
    pass
pp = {}
for l in open(TSV + 'Pack__PackPrice.tsv', encoding='utf-8'):
    c = l.rstrip('\r\n').split('\t')
    if c[0].isdigit() and len(c) > 1 and c[1].isdigit():
        pp[c[0]] = int(c[1]) / 100


def pack(pid):
    p = packs.get(pid, {})
    return {'id': pid, 'usd': pp.get(p.get('Price')), 'buy': p.get('BuyCount'), 'reward': rw(p.get('Content')), 'name': p.get('Name')}
cp = [r for r in load('Pack__ChainPack') if r['ID'] == '3791']
D['chain'] = [pack(pid) for pid in cp[0]['PackList'].split('|')] if cp else []
D['flash'] = [pack(pid) for pid in ('211241', '211242', '211246', '211248')]
D['bp_packs'] = [pack(pid) for pid in ('3791201', '3791202')]
ao = {r['ID']: r for r in load('ActvOnline__ActvOnline')}
D['ao'] = {k: {kk: vv for kk, vv in ao[k].items() if vv} for k in ('103791', '103792', '103793', '103794', '103795') if k in ao}


def conv(o):
    if isinstance(o, set):
        return sorted(o)
    raise TypeError
json.dump(D, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=conv)
print('ok', OUT, 'combos', len(combo), 'stages', len(D['stages']), 'exchange', len(D['exchange']), 'bp_levels', len(D.get('bp_levels', [])),
      'cum', len(D['cum_recharge']), 'daily', len(D['daily']), 'chain', len(D['chain']), 'rank_slots', len(D['rank_slots']))
