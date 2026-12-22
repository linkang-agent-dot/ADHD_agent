import json, random
from collections import defaultdict
from tsv import *
FISH={f['ID']:f for f in rows('ActvFishingGameFish__ActvFishingGameFish')}
LV=rows('ActvFishingGameLevel__ActvFishingGameLevel')
DROPS=defaultdict(list)
for d in rows('ActvFishingGameDrop__ActvFishingGameDrop'): DROPS[d['PoolID']].append((d['FishID'],int(d['Weight'])))
OR=rows('ActvFishingGameOrderRule__ActvFishingGameOrderRule')
TIER=[(int(r['OrderQuality']),int(r['RandomWeight'])) for r in OR if r['RuleKind']=='ORDER_QUALITY_WEIGHT']
FQW={int(r['OrderQuality']):[int(r['FishQuality%dWeight'%q]) for q in (1,2,3,4)] for r in OR if r['RuleKind']=='FISH_QUALITY_WEIGHT'}
def jcount(r): return sum(x['count'] for x in json.loads(r['RewardOutcomeJson']))
HIT_CUR={int(r['OrderQuality']):jcount(r) for r in OR if r['RuleKind']=='TARGET_HIT_REWARD'}
COMP_CUR=[jcount(r) for r in OR if r['RuleKind']=='TARGET_COMPLETE_REWARD'][0]
def level(farm,exp):
    c=[l for l in LV if l['FarmID']==farm and int(l['ExpThreshold'])<=exp]
    return max(c,key=lambda l:int(l['ExpThreshold']))
def unlocked(exp):
    s=set()
    for l in LV:
        if int(l['ExpThreshold'])<=exp: s|=set(x.strip() for x in l['NewlyUnlockedFishIDs'].split('|'))
    return s
def wpick(items,wf,rng):
    tot=sum(wf(x) for x in items); c=rng.randrange(tot)
    for x in items:
        c-=wf(x)
        if c<0: return x
def gen_targets(farm,exp,rng):
    tier=wpick(TIER,lambda t:t[1],rng)[0]; w=FQW[tier]
    un=unlocked(exp)
    fish=sorted([f for f in FISH.values() if f['FarmID']==farm and f['ID'] in un],key=lambda f:f['ID'])
    sel=[]
    for i in range(3):
        left=[f for f in fish if f['ID'] not in sel]
        if not left: break
        qs=[q for q in (1,2,3,4) if any(int(f['Quality'])==q for f in left)]
        if sum(w[q-1] for q in qs)>0: q=wpick(qs,lambda q:w[q-1],rng)
        else: q=qs[rng.randrange(len(qs))]
        cand=[f for f in left if int(f['Quality'])==q]
        sel.append(cand[rng.randrange(len(cand))]['ID'])
    return tier,sel
def run(n_bait, batch, bonus_bp, farm='21760001', start_exp=0, seed=1, hit_mode='cur', target_farm=None, claim_first=True, target_mult=False):
    """hit_mode cur: worktree (hit by fish quality, flat complete). draft: 11-09 draft by tier 2/5/10 + 62/120/240"""
    rng=random.Random(seed)
    exp=start_exp
    tier,targets=gen_targets(target_farm or '21760001',exp,rng)  # initial state uses DefaultFarmID
    hit=set(); caught=set()
    coin_point=0; coin_hit=0; coin_comp=0; bait_refund=0; rounds=0
    used=0
    while used<n_bait:
        b=min(batch,n_bait-used)
        pool=DROPS[level(farm,exp)['DropPoolID']]
        cat=[wpick(pool,lambda x:x[1],rng)[0] for _ in range(b)]
        pts=sum(int(FISH[f]['Point']) for f in cat)
        coin_point+=pts*(10000+bonus_bp)//10000
        new=[f for f in dict.fromkeys(cat) if f in targets and f not in hit]
        for f in new:
            if hit_mode=='cur': v=HIT_CUR[int(FISH[f]['Quality'])]
            else: v={1:2,2:5,3:10}[tier]
            coin_hit+=v
        comp=len(new)>0 and all((t in hit) or (t in new) for t in set(targets))
        hit|=set(new)
        if comp:
            coin_comp+= COMP_CUR if hit_mode=='cur' else {1:62,2:120,3:240}[tier]
            rounds+=1
            tier,targets=gen_targets(farm,exp,rng); hit=set()
        for f in cat:
            if f not in caught:
                caught.add(f)
                if claim_first: bait_refund+=int(FISH[f]['ActivationBaitCount'])  # = FirstRewardID bait count (verified equal)
        exp+=b; used+=b
    return dict(point=coin_point/n_bait, hit=coin_hit/n_bait, comp=coin_comp/n_bait, refund=bait_refund/n_bait, rounds=rounds, caught=len(caught), exp=exp)
