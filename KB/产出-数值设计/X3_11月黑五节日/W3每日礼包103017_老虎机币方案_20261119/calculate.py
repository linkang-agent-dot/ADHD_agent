from pathlib import Path
from fractions import Fraction as F
import json
P=Path(__file__).parent
facts=json.loads((P/'source_facts.json').read_text(encoding='utf-8'))
live=json.loads((P/'value_table_live_selected.json').read_text(encoding='utf-8'))
SRC='4c1d969709cb2ee037d57feeeb3fc64450700851'
s=facts[SRC]
livevalues={str(x['cells'][1]):F(str(x['cells'][2])) for x in live['selected'] if len(x['cells'])>2}
assert livevalues=={'1008':F('0.03'),'19003':F(1000),'52003':F(5000)}
GPU=F(500)
unit={k:v/GPU for k,v in livevalues.items()}
packs={x['ID']:x for x in s['packs']};prices={x['Id']:F(x['Dollar'])/100 for x in s['prices']}
def reward(d,group):return [x for x in d['rewards'] if x['RewardID']==group]
def core(rows):return sorted((r['ID'],r['RewardID'],r['ItemType'],r['ItemID'],r.get('MinNum',''),r.get('MaxNum',''),r.get('DropType',''),r.get('DropPara','')) for r in rows)
def contents(group):return {r['ItemID']:int(r['MinNum']) for r in reward(s,group)}
price=prices[packs['800060']['Price']];assert price==F('4.99')
for n in range(800060,800065):
 r=packs[str(n)];assert r['Content']=='40530' and r['BuyCount']=='1' and prices[r['Price']]==price
coin_qty=contents(packs['3791101']['Content'])['3791001'];assert coin_qty==25
unit['3791001']=prices[packs['3791101']['Price']]/coin_qty
assert unit['3791001']==F('0.1996')
compassanchors=[]
for pid in ['13017','13018','13019','13020']:
 r=packs[pid];c=contents(r['Content']);assert c.keys()=={'1057','1002','2022'}
 paid=prices[r['Price']];compassanchors.append({'pack':pid,'price':float(paid),'qty':c['1057'],'unit':float(paid/c['1057'])})
unit['1057']=prices[packs['13017']['Price']]/contents(packs['13017']['Content'])['1057']
assert unit['1057']==F('0.998')
assert {k:v for k,v in contents(packs['13017']['Content']).items() if k!='1057'}=={k:v for k,v in contents(packs['3791101']['Content']).items() if k!='3791001'}=={'1002':2500,'2022':25}
old=contents('40530');bonus=contents('40630')
assert old=={'1008':200000,'52003':5,'19003':15,'1057':10}
assert bonus=={'1008':200000,'19003':20}
parity={}
for ref in ['origin/dev_festival','origin/dev']:
 d=facts[ref]
 assert next(r for r in d['actvpack'] if r['ID']=='3013')==next(r for r in s['actvpack'] if r['ID']=='3013')
 assert core(reward(d,'40530'))==core(reward(s,'40530'))
 assert core(reward(d,'40630'))==core(reward(s,'40630'))
 for pid in [str(n) for n in range(800060,800065)]:
  r=next(x for x in d['packs'] if x['ID']==pid)
  assert all(r[k]==packs[pid][k] for k in ['Content','Price','BuyCount'])
 assert next(r for r in d['ao'] if r['ID']=='103017')['ContentID']=='3013'
 parity[ref]={'sha':d['sha'],'relevant_rows_equal':True}
def val(content):return sum(F(q)*unit[k] for k,q in content.items())
def num(f):return {'fraction':str(f),'float':float(f)}
baseline=val(old);bonusval=val(bonus);fullbaseline=5*baseline+bonusval
out={'gpu':500,'valuation_basis':'current P3 at official face value; slot coin and compass cash anchors','units_usd':{k:num(v) for k,v in unit.items()},'compass_cash_anchors':compassanchors,'price':num(price),'old':{'content':old,'per_pack_value':num(baseline),'per_pack_roi':num(baseline/price),'bonus':bonus,'bonus_value':num(bonusval),'full_value':num(fullbaseline),'full_roi':num(fullbaseline/(5*price))},'source_parity':parity,'plans':[]}
for label,fragments,books,coins in [('A',4,10,150),('B',3,5,250)]:
 content={'1008':200000,'52003':fragments,'19003':books,'3791001':coins}
 v=val(content);five=5*v;full=five+bonusval
 assert v<=baseline and (baseline-v)/baseline<F('0.001')
 total={k:5*q+bonus.get(k,0) for k,q in content.items()}
 out['plans'].append({'name':label,'per_pack':content,'coin_share':num(coins*unit['3791001']/v),'pack_value':num(v),'pack_roi':num(v/price),'pack_difference':num(v-baseline),'pack_difference_pct':num(100*(v/baseline-1)),'five_pack_value':num(five),'five_pack_spend':num(5*price),'bonus':bonus,'full_contents':total,'full_value':num(full),'full_roi':num(full/(5*price)),'full_difference_pct':num(100*(full/fullbaseline-1)),'coin_rate_vs_main_cash_pack':num(F(coins,25))})
(P/'calculation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(out,ensure_ascii=False,indent=2))
