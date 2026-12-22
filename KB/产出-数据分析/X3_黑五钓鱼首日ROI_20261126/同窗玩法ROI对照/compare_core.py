import collections
import json
import sys
from decimal import Decimal as D
from pathlib import Path

OUT = Path(__file__).parent
DESIGN = Path(sys.argv[1])


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def number(x):
    return D(str(x))


prices = {**read(DESIGN/'sources/per_bait/官方完整道具价值摘录.json'),
          **read(DESIGN/'sources/per_bait/整活动价值复核.json')['valuations']}
tokens = {'1242', '1243', '1057', '1058', '1202', '1204', '1206', '8501001', '8501002', '9201070', '9201071', '9201077'}


def value(asset, qty):
    if asset in tokens:
        return D(0), D(0)
    if asset == '8501003':
        # Item.Unspecified select box (Reward group 85360). Choose one of five.
        alternatives = [(k,n) for k,n in [('52003',1),('55100',20),('55101',10),('11004',8),('19003',5)]]
        usd = [value(k,n)[0] for k,n in alternatives]
        assert min(usd)==10 and max(usd)==D('12.8')
        return min(usd)*qty, max(usd)*qty
    vg = prices.get(asset, {}).get('gems')
    if isinstance(vg,(int,float)):
        d=number(vg)*qty/500
        return d,d
    return None,None


def staged(path):
    for r in read(path):
        payload = json.loads(r['reward'])
        for k,n in payload.items():
            yield r['rnk'], k.split('_',1)[-1], int(n)


def run_one(key):
    orders={r['rnk']:r for r in read(OUT/f'{key}_orders.json')}
    usage=read(OUT/f'{key}_usage.json')
    assert len(orders)==20 and all(r['spend']>0 for r in orders.values()) and usage[19]['usage']>usage[20]['usage']
    claims=read(OUT/f'{key}_candidate_milestone.json')
    assert len({r['event_id'] for r in claims})==len(claims)
    assets=collections.defaultdict(collections.Counter)
    for r in read(OUT/f'{key}_rewards.json'):
        source='exchange' if r['reason_id']=='activity_exchange' else 'gameplay'
        assets[r['rnk']][source,r['asset_id'].split('_',1)[-1]]+=int(r['qty'])
    for rank,item,num in staged(OUT/f'{key}_candidate_milestone.json'):
        assets[rank]['milestone',item]+=num
    result=[]
    for k,u in enumerate(usage[:20],1):
        items=[]; lower=D(0);upper=D(0)
        for (source,asset),qty in sorted(assets[k].items()):
            lo,hi=value(asset,qty)
            items.append(dict(source=source,asset=asset,qty=qty,known_usd_low=str(lo) if lo is not None else None,
                              known_usd_high=str(hi) if hi is not None else None))
            lower+=lo or D(0); upper+=hi or D(0)
        spend=number(orders[k]['spend'])
        result.append(dict(rnk=k,uid=u['user_id'],server=u['server_id'],usage=u['usage'],spend=str(spend),
                           reward_low=str(lower),reward_high=str(upper),items=items))
    return result


def fish():
    a=read(OUT.parent/'首日积分榜前20'/'top20.json')
    result=[]
    for x in a:
        lo=number(x['component']['fishing'])+number(x['component']['shop'])
        result.append(dict(rnk=x['rank'],uid=x['uid'],server=x['server'],usage=x['score'],spend=x['spend'],reward_low=str(lo),reward_high=str(lo),items=[]))
    assert sum(number(r['reward_low']) for r in result)==D('6567.94')
    return result


def summarize(a):
    totals={k:sum(number(r[k]) for r in a) for k in ('spend','reward_low','reward_high')}
    totals['roi_low']=totals['reward_low']/totals['spend']
    totals['roi_high']=totals['reward_high']/totals['spend']
    return {'players':len(a),**{k:str(v) for k,v in totals.items()}}


scopes={'fish':fish(),**{k:run_one(k) for k in ('box','voyage','dig')}}
out={}
for k,rows in scopes.items():
    out[k]={'all':summarize(rows), 'spend_50_to_150':summarize([r for r in rows if 50<=number(r['spend'])<150]), 'detail':rows}
    print(k,out[k]['all'],out[k]['spend_50_to_150'])
(OUT/'comparison.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
