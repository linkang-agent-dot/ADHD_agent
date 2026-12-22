"""Three ledgers: cash procurement, all-source cash, and feasible payout value.
No game configuration, code, branches, or remote state are written.
"""
from pathlib import Path
from collections import Counter,defaultdict
import json,math,hashlib,subprocess
import numpy as np
from coin_value_sources import tab,rewards,SLOT,REF,HASH,O,R
from slot_bp_plan_model import BP,PLANS,LEVEL_GATES,visits
GPU=500
OFF=json.loads((R/'数值配置_v1_1502/整活动价值复核/官方完整道具价值摘录.json').read_text(encoding='utf-8'))
VAL={k:float(v['gems']) for k,v in OFF.items() if isinstance(v['gems'],(int,float))}
EVID={k:{'source':'official_snapshot','row':v['row'],'gems':v['gems']} for k,v in OFF.items() if k in VAL}
SHOP=tab('Shop__ShopItemCfg',REF)
for iid,rid in [('55100','30021'),('55101','30023'),('55102','1000041'),('230012','1603005'),('230013','1603006')]:
 x=SHOP[rid];assert x['ItemID']==iid and x['ConsumeItem']=='1002' and x['IsOn']=='1' and x['Open']=='1';VAL[iid]=float(x['Price'])/int(x['BuyNum']);EVID[iid]={'source':'diamond_shop','row':rid,'gems':VAL[iid]}
ITEMS=tab('Item__Item',SLOT)
GROUPS={}
def group(g,ref):
 key=ref,str(g)
 if key not in GROUPS:GROUPS[key]=rewards(str(g),ref)
 return GROUPS[key]
def reward(g,ref):
 rows=group(g,ref);weight=sum(int(x['DropPara']) for x in rows if x['DropType']=='2');out=Counter()
 for x in rows:
  p=int(x['DropPara'])/weight if x['DropType']=='2' else int(x['DropPara'])/10000;q=(int(x['MinNum'])+int(x.get('MaxNum') or x['MinNum']))/2
  if x['ItemType']=='1':out[x['ItemID']]+=q*p
  elif x['ItemType']=='3':out.update({i:n*q*p for i,n in reward(x['ItemID'],ref).items()})
  else:raise ValueError(('Unmodeled reward ItemType',x))
 return out
VAL['166006']=sum(VAL[i]*q for i,q in reward('1503',REF).items());EVID['166006']={'source':'weighted_contents','RewardID':'1503','gems':VAL['166006']}
choice=group('1506',REF);assert all(x['ItemID'] in VAL for x in choice);VAL['4302']=max(VAL[x['ItemID']]*int(x['MinNum']) for x in choice);EVID['4302']={'source':'select_max','RewardID':'1506','gems':VAL['4302']}
assert abs(VAL['166006']-2931.2)<1e-9 and VAL['4302']==15000 and VAL['11001']==13.3333

def chain(cid,entry,ref):
 c=tab('Pack__ChainPack',ref)[str(cid)];pk=tab('Pack__Pack',ref);pr=tab('Pack__PackPrice',ref);out=[];cash=coins=0;before_cash=before_q=0;rows=[]
 for pid in c['PackList'].split('|'):
  x=pk[pid];goods=reward(x['Content'],ref);v=pr.get(x['Price'],{});price=int(v.get('Dollar') or 0);q=int(goods[entry]);limit=int(x['BuyCount']);assert limit>0
  for count in range(1,limit+1):
   cash+=price;coins+=q;out.append({'pack':pid,'copy':count,'cents':cash,'entry':coins,'points_this_purchase':int(v.get('Points') or 0),'direct_entry_this_purchase':q,'cash_this_purchase_cents':price,'physical':dict(goods)})
  rows.append({'pack':pid,'name':x['Name'],'price_cents':price,'points':int(v.get('Points') or 0),'entry_each':q,'buy_limit':limit,'items':dict(goods),'marginal_dollars_per_entry':price/100/q if q else None,'entries_per_dollar':q*100/price if price else None,'cumulative_cash':cash/100,'cumulative_entry':coins,'cumulative_dollars_per_entry':cash/100/coins if coins else None})
 return {'chain_id':str(cid),'entry_item':entry,'rows':rows,'legal_prefixes':out}

def offers(content,currency,ref):
 out=[];excluded=[]
 for x in tab('ActvExchange__ActvExchange',ref).values():
  if x['ContentID']!=str(content):continue
  assert x['NeedItem']==currency;i=x['ChangeItem'];d={'row':x['ID'],'item':i,'name':ITEMS.get(i,{}).get('Name',i),'qty':int(x['ChangeItemNum']),'price':int(x['NeedItemNum']),'limit':int(x['Limit'])}
  if i in VAL:d.update(unit_gems=VAL[i],value_gems=int(x['ChangeItemNum'])*VAL[i]);out.append(d)
  else:excluded.append(d)
 return out,excluded
def exchange(offers,recycle=VAL['11001']):
 positive=[x for x in offers if x['limit']>0 and x['value_gems']>x['price']*recycle];cap=sum(x['price']*x['limit'] for x in positive);gain=np.zeros(cap+1)
 for x in positive:
  left=x['limit'];power=1
  while left:
   q=min(left,power);left-=q;power*=2;cost=q*x['price'];g=q*(x['value_gems']-x['price']*recycle);gain[cost:]=np.maximum(gain[cost:],gain[:-cost]+g)
 def f(m):
  a=np.asarray(m,dtype=np.int64);return a*recycle+gain[np.minimum(a,cap)]
 return f,{'positive_known_offers':positive,'saturation_medals':cap,'extra_known_gems_at_saturation':float(gain[-1]),'leftover_gems_per_medal':recycle,'unknowns_not_assumed_zero':True}

def pool_slot(mult=1):
 rows=[x for x in tab('ActvSlotMachineReward__ActvSlotMachineReward',SLOT).values() if x['Group']=='103791'];weight=sum(int(x['Weight']) for x in rows);assert len(rows)==216 and weight==1000000
 chest_rows=group('379701',SLOT);chest=np.zeros(max(int(x['MinNum']) for x in chest_rows)+1)
 for x in chest_rows:assert x['DropType']=='2';chest[int(x['MinNum'])]+=int(x['DropPara'])/sum(int(y['DropPara']) for y in chest_rows)
 pm=np.zeros(40*mult+1);direct=Counter();raw=Counter()
 for x in rows:
  p=int(x['Weight'])/weight;goods=reward(x['RewardID'],SLOT);assert len(goods)==1
  i,q=next(iter(goods.items()));q=int(q)*mult;raw[i]+=q*p
  if i=='3791002':pm[q]+=p
  elif i=='3791003':
   z=np.array([1.])
   for _ in range(q):z=np.convolve(z,chest)
   pm[:len(z)]+=p*z
  else:pm[0]+=p;direct[i]+=q*p
 assert abs(pm.sum()-1)<1e-10 and abs(float(pm@np.arange(len(pm)))-5.478445*mult)<1e-9
 return direct,pm,{'rows':216,'weight':weight,'raw_inventory_EV':dict(raw),'chest_EV_medals':float(chest@np.arange(len(chest))),'multiplier':mult}
def pool_box():
 cfg=tab('ActvCrafting__ActvCrafting',REF)['1521'];assert cfg['Consume']=='1242' and cfg['ItemNum']=='1' and cfg['Product']=='1243';rows=[x for x in tab('ActvCrafting__ActvCraftingReward',REF).values() if x['Group']==cfg['RewardGroup']];weight=sum(int(x['Weight']) for x in rows);pm=np.zeros(max(int(x['ItemNum']) for x in rows if x['ItemID']=='1243')+2);direct=Counter()
 for x in rows:
  p=int(x['Weight'])/weight;i=x['ItemID'];q=int(x['ItemNum'])
  if i=='1243':pm[q+1]+=p
  else:pm[1]+=p;direct[i]+=q*p
 assert abs(pm.sum()-1)<1e-10
 return direct,pm,{'config':'1521','group':cfg['RewardGroup'],'rows':len(rows),'weight':weight,'guaranteed_product_medal_each':1,'cosmetic_and_unknown_direct_outcomes':{i:q for i,q in direct.items() if i not in VAL}}
def power(p,n):
 if n==1:return p.copy(),0.
 size=1<<(n*(len(p)-1)+1).bit_length();z=np.fft.irfft(np.fft.rfft(p,n=size)**n,n=size)[:n*(len(p)-1)+1];negative=float(-z[z<0].sum());z=np.maximum(z,0);z/=z.sum();return z,negative
def return_cases(direct,pm,f):
 known=sum(VAL[i]*q for i,q in direct.items() if i in VAL);m=float(pm@np.arange(len(pm)));out=[]
 for n in [1,10,2500,3800,4000,5300,20000]:
  dist,negative=power(pm,n);exchange_mean=float(dist@f(np.arange(len(dist))));out.append({'entries':n,'mode':'independent_x1_draws','known_direct_gems_per_entry':known,'medals_EV_per_entry':m,'floor_exchange_gems_per_entry':m*VAL['11001'],'known_floor_USD_per_entry':(known+m*VAL['11001'])/GPU,'known_optimal_exchange_gems_total':exchange_mean,'known_feasible_USD_per_entry':(known*n+exchange_mean)/GPU/n,'FFT_negative_mass_clipped':negative})
 return out

# Legal currency-bearing prefixes; wine is a zero-entry SKU that can still earn902.
PREFIX=[(0,0),(50,499),(150,1498),(350,3497),(850,8496),(1850,18495),(2850,28494)]
FLASH=[(50,499),(200,1999),(1000,9999),(1000,9999)]
INF=10**12;BPC={k:np.r_[0,np.cumsum(v)] for k,v in BP.items()}
def procurement(days=7,windows=6,wine_gate='full'):
 cap=(2850*days+sum(p for p,c in FLASH)*windows)//50;dp=np.full((days+1,cap+1),INF,dtype=np.int64);dp[0,0]=0
 opts=[(p//50,0,c) for p,c in PREFIX]
 if wine_gate!='none':opts.append((57,1,30493))
 if wine_gate=='once':opts.append((37,1,20494))
 for _ in range(days):
  new=np.full_like(dp,INF)
  for k,w,c in opts:
   if not k and not w:new=np.minimum(new,dp)
   elif w:new[w:,k:]=np.minimum(new[w:,k:],dp[:-w,:-k]+c)
   else:new[:,k:]=np.minimum(new[:,k:],dp[:,:-k]+c)
  dp=new
 for p,c in FLASH:
  for _ in range(windows):k=p//50;dp[:,k:]=np.minimum(dp[:,k:],dp[:,:-k]+c)
 w,k=np.nonzero(dp<INF);return {'cash':dp[w,k],'points_normal':k*50,'wine':w,'wine_points':w*200}
def option_arrays(plan,paid,free,owned=0,allow_bp=True):
 arrays=[];flags=[(0,0),(1,0),(0,1),(1,1)] if allow_bp else [(0,0)]
 for adv,sup in flags:
  for common in range(6 if plan['cum_points'] else 1):
   pts=paid['points_normal']+paid['wine_points']+100*adv+200*sup+50*common;cum=np.zeros_like(pts)
   for gate,q in zip(plan['cum_points'],plan['cum_coins']):cum+=np.where(pts>=gate,q,0)
   base=np.rint(paid['points_normal']/2*plan['ratio']).astype(np.int64)+free+owned+cum;n=base.copy()
   for _ in range(22):
    lv=np.searchsorted(LEVEL_GATES,n,side='right') if allow_bp else np.zeros_like(n);grant=BPC['free'][lv]*(2 if sup else 1)+BPC['advance'][lv]*adv+BPC['super'][lv]*sup if allow_bp else np.zeros_like(n);z=base+grant
    if np.array_equal(z,n):break
    n=z
   else:raise ValueError('BP did not converge')
   arrays.append({'cash':paid['cash']+999*adv+1999*sup+499*common,'coins':n,'base_paid_coins':np.rint(paid['points_normal']/2*plan['ratio']).astype(np.int64),'cum':cum,'bp':grant,'level':lv,'points':pts,'wine':paid['wine'],'common':np.full_like(pts,common),'adv':np.full_like(pts,adv),'sup':np.full_like(pts,sup),'free':np.full_like(pts,free),'owned':np.full_like(pts,owned)})
 return {k:np.concatenate([a[k] for a in arrays]) for k in arrays[0]}
def choose(a,gate=None,budget=None):
 eligible=np.flatnonzero(a['coins']>=gate) if gate is not None else np.flatnonzero(a['cash']<=budget)
 if gate is not None:j=eligible[np.lexsort((a['coins'][eligible],a['cash'][eligible]))[0]]
 else:j=eligible[np.lexsort((a['cash'][eligible],-a['coins'][eligible]))[0]]
 return {k:int(v[j]) for k,v in a.items()}
def cost_stats(plan,gate,paid,allow_bp=True,visit=True,owned=0):
 cases=[(choose(option_arrays(plan,paid,f,owned,allow_bp),gate=gate),p) for f,p in visits(enabled=visit)];costs=sorted((r['cash']/100,p) for r,p in cases)
 def quant(q):
  v=0
  for c,p in costs:
   v+=p
   if v>=q-1e-12:return c
 mean=sum(r['cash']/100*p for r,p in cases);mean_n=sum(r['coins']*p for r,p in cases)
 return {'gate':gate,'mean_perfect_information_cost':mean,'minimum':min(c for c,p in costs),'maximum':max(c for c,p in costs),'P50':quant(.5),'P90':quant(.9),'mean_coins_available':mean_n,'cash_per_required_gate_coin':mean/gate,'cash_per_available_coin_aggregate':mean/mean_n,'median_free_case':choose(option_arrays(plan,paid,70 if visit else 7,owned,allow_bp),gate=gate),'best_case':min((r for r,p in cases),key=lambda r:(r['cash'],r['coins']))}
def main():
 slot_offer,slot_unknown=offers('103791','3791002',SLOT);box_offer,box_unknown=offers('1357','1243',REF);fs,smeta=exchange(slot_offer);fb,bmeta=exchange(box_offer)
 sd,sp,sm=pool_slot();bd,bp,bm=pool_box();sd10,sp10,sm10=pool_slot(10)
 games={'slot':{'source_ref':SLOT,'direct_EV':dict(sd),'meta':sm,'exchange':smeta,'unvalued_shop':slot_unknown,'returns':return_cases(sd,sp,fs)},'box':{'source_ref':REF,'direct_EV':dict(bd),'meta':bm,'exchange':bmeta,'unvalued_shop':box_unknown,'returns':return_cases(bd,bp,fb)}}
 games['slot']['single_x10_known_feasible_USD_total']=(sum(VAL[i]*q for i,q in sd10.items())+float(sp10@fs(np.arange(len(sp10)))))/GPU
 games['slot']['single_x10_floor_USD_total']=games['slot']['returns'][0]['known_floor_USD_per_entry']*10
 paid=procurement();paid_no_flash=procurement(windows=0,wine_gate='none');base={'ratio':1,'cum_points':[],'cum_coins':[],'gates':[2500,4000]};cost={}
 for key,p in [('baseline',base),*PLANS.items()]:
  allow=key!='baseline';out={'parameters':p,'skin_costs':{},'budget_paths':[]}
  for iid,g in zip(['5304403','5304405'],p['gates']):
   out['skin_costs'][iid]={'all_standard':cost_stats(p,g,paid,allow),'no_visit':cost_stats(p,g,paid,allow,False),'preowned75_incremental':cost_stats(p,g,paid,allow,True,75)}
  for label,b in [('免费',0),('小R',499),('中R',4999),('中R深度',19996),('大R起步',29997),('普通皮预算',50000),('私密皮预算',80000),('超R',199999)]:
   q=choose(option_arrays(p,paid,70,allow_bp=allow),budget=b);q.update(label=label,budget_cents=b,cash_per_available_coin=q['cash']/100/q['coins'] if q['coins'] else None);out['budget_paths'].append(q)
  # A broader server-only sequential unlock sensitivity, not a UI sales path.
  broad=procurement(wine_gate='once');out['server_previous_tier_bought_once_sensitivity']={iid:cost_stats(p,g,broad,allow) for iid,g in zip(['5304403','5304405'],p['gates'])}
  cost[key]=out
 cost['baseline']['main_chain_only']={iid:cost_stats(base,g,paid_no_flash,False,False) for iid,g in zip(['5304403','5304405'],base['gates'])}
 data={'version':'three_coin_ledgers_v1','slot_ref':SLOT,'reference_ref':REF,'USD_gems':GPU,'valuation_evidence':EVID,'games':games,'slot_chain_baseline':chain('3791','3791001',SLOT),'box_chain':chain('719','1242',REF),'procurement':cost,'sources_sha256':HASH,'scope':['Main payout and medal redemption only; skins/stages/rank/BP noncoin goods separate.','Known feasible routes are value lower bounds, not complete-value upper bounds. Unknown cosmetics/materials not assigned zero.','Each row uses fresh starting exchange inventory; cumulative2500/4000 rows share limits across all those draws.','Exact expected redemption uses whole medal PMF with bounded integer shop, not f(mean medals).','All-source cost includes once-only five generic progression SKUs and zero-entry wine after legal main prefixes; BP cash counted once and BP reinvestment converges.','Already-owned preorder75 is incremental-only; buying it new costs at least99.99 extra and may need earlier prerequisites.','Normal UI full previous-tier purchase vs server once-purchased unlock are separate scenarios.']}
 (O/'单币三口径_计算结果.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 for k,x in games.items():print(k,'direct',x['direct_EV'],'return USD',[(r['entries'],r['known_floor_USD_per_entry'],r['known_feasible_USD_per_entry']) for r in x['returns']])
 for k,x in cost.items():print(k,{i:{z:r['all_standard'][z] for z in ['minimum','mean_perfect_information_cost','P50','P90']} for i,r in x['skin_costs'].items()})
 print('singlex10',games['slot']['single_x10_known_feasible_USD_total']);return data
if __name__=='__main__':main()
