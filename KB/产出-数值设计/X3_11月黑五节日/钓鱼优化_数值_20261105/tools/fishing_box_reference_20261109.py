"""17:54福箱完整合法来源口径：冻结114838bf，不执行旧脚本写入器。"""
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
import csv,ast

ROOT=Path(__file__).resolve().parents[1]
REF=ROOT.parent/'第3包_20261030/接手_20261105'
SRC=ROOT/'收口_20261109/同店同币反推_1754/sources/box_114838'

def table(name):
    a=list(csv.reader((SRC/name).open(encoding='utf-8-sig'),delimiter='\t'))
    return [dict(zip(a[5],z)) for z in a[6:] if z and z[0].isdigit()]

rw=defaultdict(list)
for x in table('Reward__Reward.tsv'):rw[x['RewardID']].append(x)
@lru_cache(None)
def reward(g):
    result=Counter();rows=rw[str(g)];den=sum(int(x['DropPara']) for x in rows if x['DropType']=='2')
    for x in rows:
        chance=int(x['DropPara'])/(den if x['DropType']=='2' else 10000)
        q=(int(x['MinNum'])+int(x['MaxNum'] or x['MinNum']))/2
        if x['ItemType']=='1':result[x['ItemID']]+=chance*q
        elif x['ItemType']=='3':result.update({i:n*chance*q for i,n in reward(x['ItemID']).items()})
    return result

packs={x['ID']:x for x in table('Pack__Pack.tsv')};prices={x['Id']:x for x in table('Pack__PackPrice.tsv')}
chain=next(x for x in table('Pack__ChainPack.tsv') if x['ID']=='719')
options=[];inv=Counter();cash=0;points=0
for pid in chain['PackList'].split('|'):
    p=packs[pid];goods=reward(p['Content'])
    if goods.get('7002'):break
    for _ in range(int(p['BuyCount'])):
        inv.update(goods)
        if p['Price']:cash+=int(prices[p['Price']]['Dollar']);points+=int(prices[p['Price']]['Points'])
        options.append({'cash_cents':cash,'inventory':dict(inv,**{'__score__':points}),'entry':int(inv['1242'])})
options=[x for x in options if not any(y['cash_cents']<=x['cash_cents'] and y['entry']>x['entry'] for y in options)]
tree=ast.parse((REF/'tools/calculate_numeric_roi_v1.py').read_text(encoding='utf-8'))
fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='procurement');scope={'Counter':Counter}
exec(compile(ast.Module(body=[fn],type_ignores=[]),'<verified legal prefix procurement>','exec'),scope)
procure=scope['procurement']
craft=next(x for x in table('ActvCrafting__ActvCrafting.tsv') if x['ID']=='1521')
pool=[x for x in table('ActvCrafting__ActvCraftingReward.tsv') if x['Group']==craft['RewardGroup']]
weight=sum(int(x['Weight']) for x in pool)
MEAN=1+sum(int(x['Weight'])*int(x['ItemNum'])/weight for x in pool if x['ItemID']=='1243')
stages=[x for x in table('ActvCrafting__ActvCraftingOtherReward.tsv') if x['Group']==craft['OtherRewardGroup']]
cum=[x for x in table('ActvTask__ActvTask.tsv') if x['ContentID']=='629']
bp=[x for x in table('ActvBattlePassScore__BattlePassScoreReward.tsv') if x['Group']=='175']
BP={k:sum(reward(x[col])['1242'] for x in bp) for k,col in [('free','FreeReward'),('advance','AdvanceReward'),('super','SuperReward')]}

@lru_cache(None)
def reference(budget_cents,include_bp=True,include_recharge=True,days=10):
    cases=[]
    for adv,sup in [(0,0),(1,0),(0,1),(1,1)] if include_bp else [(0,0)]:
        bpcash=999*adv+1999*sup
        if bpcash>budget_cents:continue
        route=procure(options,days,budget_cents-bpcash)
        score=int(route['raw_supply'].get('__score__',0))
        # Both BP packages are in this fixed source's 629 whitelist.
        if adv:score+=int(prices[packs['130114']['Price']]['Points'])
        if sup:score+=int(prices[packs['130115']['Price']]['Points'])
        extra=sum(reward(x['Reward'])['1242'] for x in cum if score>=int(x['Count'])) if include_recharge else 0
        bpkeys=BP['free']*(1+sup)+BP['advance']*adv+BP['super']*sup if include_bp else 0
        opens=route['entries']+extra+bpkeys
        fixed=sum(reward(x['RewardID'])['1243'] for x in stages if opens>=int(x['NeedTime']))
        rawmedals=route['raw_supply'].get('1243',0)
        total=opens*MEAN+fixed+rawmedals
        cases.append({'budget_cents':budget_cents,'cash':route['cash']+bpcash/100,'main_keys':route['entries'],'recharge_score':score,'recharge_keys':extra,'bp_keys':bpkeys,'bp_advance':adv,'bp_super':sup,'opens':opens,'pool_medals':opens*MEAN,'stage_medals':fixed,'pack_medals':rawmedals,'medals':total,'daily_prefix_cash':[z['cash_cents'] for z in route['day_prefixes']], 'scope':'10日合法每日主链+本期BP任务满轨+629白名单主链及BP130114/130115累充+开箱阶段。'} )
    return max(cases,key=lambda z:(z['medals'],-z['cash']))

if __name__=='__main__':
    import json
    print(json.dumps({'mean':MEAN,'bp':BP,'samples':[reference(c) for c in [0,499,998,4999,15489,17496]]},ensure_ascii=False))
