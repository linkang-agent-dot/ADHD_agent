"""Sensitivity model from audited configuration, NOT observed player completion.

Exact chapter membership; seeded per-player IID draws approximate the shared
server shuffle bag. Exchange caps are achievable only if all required currencies
are earned. The daily 2-blue/1-purple lane is a separate, unverified assumption.
"""
from pathlib import Path
import json, random, statistics, collections
ROOT=Path(__file__).resolve().parent
d=json.loads((ROOT/'配置审计_冻结版本.json').read_text(encoding='utf-8'))
CARDS={int(c['Id']):c for c in d['cards']}
BY_STAR={s:[i for i,c in CARDS.items() if int(c['Star'])==s] for s in (3,4,5,6)}
GROUPS=[set(json.loads(g['CardID'])) for g in d['groups']]
RECYCLE={int(c['Id']):int(c['Recycle']) for c in d['cards']}
N=3000

def run(seed, daily=False, gem=False, bp=False, cash=False, policy='greedy'):
    rng=random.Random(seed); got=set(); stars=0; earned=0; gem_spent=0; usd=19.99 if bp else 0
    claimed=set(); black_red=False; star_red=0; bp_red=0; selects=0; buys=collections.Counter(); curve=[]; full_day=None
    def take(cid):
        nonlocal stars,earned
        if cid in got:stars+=RECYCLE[cid];earned+=RECYCLE[cid]
        else:got.add(cid)
    def draw(s):take(rng.choice(BY_STAR[s]))
    def pool(weights):
        z=rng.random();a=0
        for s,p in weights:
            a+=p
            if z<a:return draw(s)
    def chest(col,n=1):
        for _ in range(n):
            if col=='blue':draw(3)
            elif col=='purple':pool([(3,.8),(4,.2)]);draw(4)
            elif col=='orange':
                for _ in range(2):pool([(3,.7),(4,.22),(5,.08)])
                draw(5)
            else:
                for _ in range(2):pool([(3,.6),(4,.25),(5,.1),(6,.05)])
                draw(6)
    def miss(s):return any(i not in got for i in BY_STAR[s])
    def chapter_rewards():
        nonlocal selects,black_red
        for j,g in enumerate(GROUPS):
            if j not in claimed and g<=got:
                claimed.add(j)
                if j<4:selects+=1
        if bp and 11233009 in got and not black_red:
            black_red=True;chest('red')
    def spend_selects():
        nonlocal selects
        # Hold generic selection until the last day, then maximize missing high stars.
        while selects and len(got)<54:
            candidates=[i for i in CARDS if i not in got]
            cid=max(candidates,key=lambda i:(int(CARDS[i]['Star']),sum(k in got for k in GROUPS[next(j for j,g in enumerate(GROUPS) if i in g)])))
            got.add(cid);selects-=1;chapter_rewards()
    for day in range(1,22):
        # Deterministic integer exchange schedule; exact total = blue62/purple22.
        if day<=7:
            chest('blue',30*day//7-30*(day-1)//7)
            chest('purple',10*day//7-10*(day-1)//7)
        if day in (1,6,11,16):chest('blue',8);chest('purple',3)
        if daily:chest('blue',2);chest('purple',1)
        if cash and len(got)<54:
            chest('blue',31);chest('purple',12);chest('orange',3);usd+=2.99 if bp else 4.99
        if gem and len(got)<54:
            for color,s,limit,price in [('orange',5,1,1000 if bp else 2000),('purple',4,2,200 if bp else 400),('blue',3,2,40 if bp else 80)]:
                for _ in range(limit):
                    if miss(s):chest(color);gem_spent+=price
            if bp and miss(6) and bp_red<3:chest('red');bp_red+=1;gem_spent+=5000
        chapter_rewards()
        # Display separate strategies. Greedy spends spare stars on purple early;
        # save holds for red and selection; neither is a claim about user behavior.
        if miss(6) and star_red<2 and stars>=200:
            stars-=200;star_red+=1;buys['red']+=1;chest('red')
        if policy=='greedy':
            if miss(5) and stars>=120:stars-=120;buys['orange']+=1;chest('orange')
            for _ in range(3):
                if miss(4) and stars>=30:stars-=30;buys['purple']+=1;chest('purple')
        if stars>=300 and (miss(5) or miss(6)):
            stars-=300;buys['select']+=1;selects+=1
        chapter_rewards()
        if day==21:spend_selects()
        curve.append(len(got))
        if len(got)==54 and full_day is None:full_day=day
    return {'curve':curve,'diamonds':gem_spent,'usd':usd,'stars_earned':earned,'star_buys':dict(buys),'complete_day':full_day,'chapters':len(claimed)}

scenarios=[
 ('仅已配置兑换·免费',dict()),
 ('仅已配置兑换·免费·攒星',dict(policy='save')),
 ('仅已配置兑换·花钻',dict(gem=True)),
 ('仅已配置兑换·鉴赏证+花钻',dict(gem=True,bp=True)),
 ('仅已配置兑换·鉴赏证+每日全购+花钻',dict(gem=True,bp=True,cash=True)),
 ('额外假设每日蓝2紫1·免费',dict(daily=True)),
 ('额外假设每日蓝2紫1·免费·攒星',dict(daily=True,policy='save')),
]
result={}
for name,args in scenarios:
    runs=[run(2026103000+i,**args) for i in range(N)]
    result[name]={'assumptions':args,'n':N,'median_by_day':[statistics.median(x['curve'][j] for x in runs) for j in range(21)],
      'completion_rate':sum(x['curve'][-1]==54 for x in runs)/N,
      'diamonds_median':statistics.median(x['diamonds'] for x in runs),'usd_median':statistics.median(x['usd'] for x in runs),
      'stars_earned_mean':statistics.mean(x['stars_earned'] for x in runs),
      'chapters_median':statistics.median(x['chapters'] for x in runs),
      'star_buys_mean':{k:statistics.mean(x['star_buys'].get(k,0) for x in runs) for k in ('purple','orange','red','select')}}
out={'source_ref':d['source_ref'],'seed_base':2026103000,'model':'per-player IID approximation, exact chapter cards, hold selection until D21',
 'not_player_data':True,'days':21,'cash_price_fixed':'2.99 with privilege; old v4 incorrectly used 4.99',
 'free_cap_blue':62,'free_cap_purple':22,'daily_2blue_1purple_verified':False,'result':result}
(ROOT/'玩家路径_条件模拟.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
for name,x in result.items():print(name,'D7/14/21',[x['median_by_day'][i] for i in (6,13,20)],'full',round(x['completion_rate']*100,2),'gem',x['diamonds_median'],'USD',x['usd_median'])
