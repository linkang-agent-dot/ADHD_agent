import collections
import csv
import json
import subprocess
import sys
from decimal import Decimal as D
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


OUT = Path(__file__).parent
DESIGN = Path(sys.argv[1])
REPO = sys.argv[2]
REF = 'origin/master'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def tsv(name):
    raw = subprocess.check_output(['git', '-C', REPO, 'show', f'{REF}:gdconfig/tsv/{name}.tsv'])
    return list(csv.reader(raw.decode('utf-8-sig').splitlines(), delimiter='\t'))


def dec(num):
    return D(str(num))


def vector(s):
    r = json.loads(s)
    return {str(k).split('_', 1)[-1]: int(v) for k, v in r.items()}


prices = {**read(DESIGN/'sources/per_bait/官方完整道具价值摘录.json'),
          **read(DESIGN/'sources/per_bait/整活动价值复核.json')['valuations']}
excluded = {str(i) for i in range(9201070, 9201124)}


def value(items):
    total = D(0)
    for item, qty in items.items():
        unit = prices.get(item, {}).get('gems')
        if qty > 0 and item not in excluded and isinstance(unit, (int, float)):
            total += dec(unit)*qty/500
    return total


bp = tsv('ActvBattlePassScore__BattlePassScoreReward')
hdr = next(r for r in bp[:6] if 'FreeReward' in r)
bp_atoms = [(track, row[hdr.index(track)]) for row in bp[5:] if row[hdr.index('Group')]=='9230'
            for track in ('FreeReward', 'AdvanceReward', 'SuperReward')]
assert len(bp_atoms)==60
rank_slots = [r for r in tsv('Rank__RankRewardSlotCfg')[5:] if len(r)>=5 and r[1]=='2087']
assert len(rank_slots)==8
group_ids = set(g for _,g in bp_atoms) | {r[4] for r in rank_slots}

rewards = collections.defaultdict(collections.Counter)
for row in tsv('Reward__Reward')[5:]:
    if len(row)<9 or row[1] not in group_ids:
        continue
    assert row[2]=='1' and row[8]=='10000', row[:9]
    rewards[row[1]][row[3]] += int(row[5])
assert set(rewards) == group_ids


def bp_split(events):
    explicit_list = [vector(r['reward']) for r in events]
    target = collections.Counter()
    for items in explicit_list:
        target.update(items)
    if not target:
        return D(0), D(0), 'no_claim', D(0)
    # A purchased super pass can double the free track. Use that shape only
    # for reconciliation and value one free copy. Do not infer a free track
    # from the absence of the corresponding purchased IAP in the order table.
    atoms=[]
    for ix,(track,gid) in enumerate(bp_atoms):
        base=rewards[gid]
        for mult in ((1,2) if track=='FreeReward' else (1,)):
            payload={k:v*mult for k,v in base.items()}
            if all(target[k]>=v for k,v in payload.items()):
                atoms.append((ix, payload, value(base) if track=='FreeReward' else D(0)))
    if not atoms:
        return D(0), None, 'unresolved', value(target)
    columns = list(target)
    a = np.array([[item.get(k, 0) for ix,item,usd in atoms] for k in columns], dtype='float64')
    b = np.array([target[k] for k in columns], dtype='float64')
    objective = np.array([float(usd) for ix,item,usd in atoms])
    one_per_level_track=np.array([[int(ix==j) for ix,item,usd in atoms] for j in sorted({ix for ix,item,usd in atoms})])
    constraint = [LinearConstraint(a, b, b), LinearConstraint(one_per_level_track, 0, 1)]
    opts = dict(integrality=np.ones(len(atoms)), bounds=Bounds(np.zeros(len(atoms)),np.ones(len(atoms)),
                ), constraints=constraint, options={'time_limit': 1.0})
    lo, hi = milp(objective, **opts), milp(-objective, **opts)
    if not(lo.success and hi.success):
        return D(0), None, 'unresolved', value(target)

    def ret(x):
        choices=np.rint(x).astype(int)
        assert np.all(a@choices==b)
        assert np.all(one_per_level_track@choices<=1)
        return sum((usd for take,(_,_,usd) in zip(choices,atoms) if take), D(0))

    minimum, maximum = ret(lo.x), ret(hi.x)
    return minimum, maximum, 'exact' if minimum==maximum else 'range', value(target)


def fmt(m):
    return f'{m:,.2f}'


score = read(OUT/'score_actual82.json')[:20]
telemetry = read(OUT/'score_telemetry.json')
assert len(score)==len(telemetry)==20
assert all(score[i]['score']==t['latest_ordered']==t['latest_max'] and t['rnk']==i+1 for i,t in enumerate(telemetry))
groups = read(OUT/'start_groups.json')
assert len(groups)==82 and len({r['activity_id'] for r in groups})==1
orders, ledger, claims = [read(OUT/(x+'.json')) for x in ('orders','reward_ledger','claims')]
assert len({r['event_id'] for r in claims})==len(claims)
rows=[]
for idx, player in enumerate(score, 1):
    buys=[x for x in orders if x['rnk']==idx]
    act=[x for x in claims if x['rnk']==idx]
    assets=[x for x in ledger if x['rnk']==idx]
    spends=sum((dec(x['spend']) for x in buys), D(0))
    bags=collections.defaultdict(collections.Counter)
    for x in assets:
        item=x['asset_id'].split('_')[-1]
        reason, typ=x['reason_id'],x['change_type']
        if reason=='FishingGame' and typ=='1':
            if not x['purchase_match']:
                bags['fishing'][item]+=x['qty']
        if reason=='FishingGame' and typ=='2' and item=='9201070':
            bags['bait_used'][item]+=x['qty']
        if reason=='activity_reward' and typ=='1' and item=='9201077':
            bags['coin_supply'][item]+=x['qty']
        if reason=='activity_exchange':
            bags['shop' if typ=='1' else 'coin_redeemed'][item]+=x['qty']
        if reason=='Mail' and typ=='1':
            bags['rank'][item]+=x['qty']
    for x in act:
        if x['cfg']=='10072111':
            bags['puzzle'].update(vector(x['reward']))
    assert bags['fishing']['9201077']==player['score']
    mail=bags['rank']
    slot=next(s for s in rank_slots if int(s[2])<=idx<=int(s[3]))
    assert all(0<n<=rewards[slot[4]][k] for k,n in mail.items()), (idx, mail, rewards[slot[4]])
    rank_match='未见领取' if not mail else ('奖档吻合' if mail==rewards[slot[4]] else '部分到账')
    free, free_max, bp_flag, bp_total=bp_split([x for x in act if x['cfg']=='10072107'])
    component={k:value(bags[k]) for k in ('fishing','shop','puzzle','rank')}
    known=sum(component.values(), D(0))+free
    coin_flow=player['score']+bags['coin_supply']['9201077']-bags['coin_redeemed']['9201077']
    assert coin_flow>=0
    unpriced={}
    for k in ('fishing','shop','puzzle','rank'):
        unpriced[k]={aid:n for aid,n in bags[k].items() if value({aid:n})==0 and aid not in excluded and n>0}
    count_cards=sum(bags[k]['180112'] for k in ('fishing','shop','puzzle','rank'))
    row=dict(rank=idx,uid=player['user_id'],server=player['server_id'],score=player['score'],
             spend=str(spends),orders=sum(int(x['orders']) for x in buys),reward_usd=str(known),
             roi=str(known/spends) if spends else None,component={k:str(v) for k,v in component.items()},
             bp_free=str(free),bp_free_max=str(free_max) if free_max is not None else None,
             bp_total=str(bp_total),bp_status=bp_flag,rank_reward_check=rank_match,
             atlas_legendary=bags['fishing']['52003'],cards=count_cards,amina=bags['shop']['1249'],
             unpriced=unpriced,used_bait=bags['bait_used']['9201070'],rebait=bags['fishing']['9201070'],
             coin_used=bags['coin_redeemed']['9201077'],coin_flow=coin_flow)
    rows.append(row)

(OUT/'top20.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print('TOTAL', len(rows), fmt(sum(dec(x['spend']) for x in rows)),fmt(sum(dec(x['reward_usd']) for x in rows)),collections.Counter(x['bp_status'] for x in rows),collections.Counter(x['rank_reward_check'] for x in rows))
for x in rows:
    print(x['rank'],x['server'],x['uid'],x['score'],fmt(dec(x['spend'])),fmt(dec(x['reward_usd'])),fmt(dec(x['roi'])) if x['roi'] else '—',x['atlas_legendary'],x['cards'],x['amina'],x['bp_status'],x['bp_free'],x['bp_total'],x['rank_reward_check'])
