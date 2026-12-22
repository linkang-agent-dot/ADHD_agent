"""Recompute numeric v1 from the frozen 216 outcomes; never writes configuration.

Physical inventory, actual redemption purchasing power and R4 nominal package
accounting are separate ledgers. No invented cosmetic or material valuation.
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,json,math,hashlib,subprocess
import numpy as np

R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502/数值重算';E.mkdir(parents=True,exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');REF='3632a379b6e160a12cc19377ee3330d533cc080b'
GPU=500;S_NOMINAL_USD=.2;S_NOMINAL_GEMS=S_NOMINAL_USD*GPU
sources={}
def read(p):
 b=p.read_bytes();sources[str(p)]=hashlib.sha256(b).hexdigest();return b
def tab(b):
 a=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));return [dict(zip(a[5],r)) for r in a[6:] if r and r[0]]
def source(name):
 b=subprocess.check_output(['git','-C',str(W),'show',REF+':gdconfig/tsv/'+name+'.tsv']);sources['git:'+REF+':'+name]=hashlib.sha256(b).hexdigest();return tab(b)
old=json.loads(read(R/'整体数值_讨论稿_证据/计算扩展.json'))['base_v1']
schedule=json.loads(read(R/'档期顺延_1501_证据/计算结果.json'))
rows=list(csv.DictReader(io.StringIO(read(R.parent/'老虎机正式数值_20261104/_216结果对照.csv').decode('utf-8-sig'))))
assert len(rows)==216 and sum(int(x['weight']) for x in rows)==1000000
items={x['ID']:x for x in source('Item__Item')};exchange=source('ActvExchange__ActvExchange')
shop=[]
for x in exchange:
 if x['ContentID']!='1357':continue
 i='5304412' if x['ID']=='135702' else x['ChangeItem']
 shop.append({'source_row':x['ID'],'source_item':x['ChangeItem'],'item':i,'name':items[i]['Name'],'qty':int(x['ChangeItemNum']),
 'price':int(x['NeedItemNum']),'limit':int(x['Limit']),'price_ratio_to_box':1,'sort':int(x['Sort']),'label':x['Label'],
 'source_currency':'1243','new_currency':'3791002'})
assert len(shop)==15
return_plan=json.loads(read(R/'数值配置_v1_1502/纪念卡返场补充/返场配置计划.json'))
assert return_plan['applied']
actual_return_rows=tab(read(W/'gdconfig/tsv/ActvExchange__ActvExchange.tsv'))
for x in actual_return_rows:
 if x['ContentID']=='103791' and 3791017<=int(x['ID'])<=3791021:
  shop.append({'source_row':None,'source_item':x['ChangeItem'],'item':x['ChangeItem'],'name':items[x['ChangeItem']]['Name'],'qty':int(x['ChangeItemNum']),
   'price':int(x['NeedItemNum']),'limit':int(x['Limit']),'price_ratio_to_box':None,'sort':int(x['Sort']),'label':x['Label'],
   'source_currency':'1210 (historical comparable Circus box)','new_currency':'3791002'})
assert len(shop)==20 and sum(x['price']*x['limit'] for x in shop)==152498
reward={(1,0):('3791002',2),(2,1):('3791003',1),(3,1):('3791003',2),
 (2,2):('19003',1),(3,2):('19003',3),(2,3):('11004',1),(3,3):('11004',2),
 (2,4):('3791002',8),(3,4):('3791002',20),(2,5):('52003',1),(3,5):('52003',2),
 (2,6):('3791002',2),(3,6):('3791002',6)}
grouped=defaultdict(lambda:{'weight':0,'rows':0})
for x in rows:
 symbols=[int(y) for y in x['symbols'].split(',')];counts=Counter(symbols);same=max(counts.values());symbol=0 if same==1 else counts.most_common(1)[0][0]
 d=grouped[same,symbol];d['weight']+=int(x['weight']);d['rows']+=1
groups=[];ev=Counter();medal_pmf=np.zeros(41);box_pmf=np.zeros(21)
for q,p in [(5,.7),(10,.25),(20,.05)]:box_pmf[q]=p
for (same,symbol),x in sorted(grouped.items()):
 i,q=reward[same,symbol];p=x['weight']/1e6;ev[i]+=p*q
 if i=='3791002':medal_pmf[q]+=p
 elif i=='3791003':
  dist=box_pmf if q==1 else np.convolve(box_pmf,box_pmf)
  medal_pmf[:len(dist)]+=p*dist
 else:medal_pmf[0]+=p
 groups.append({'same':same,'symbol':symbol,**x,'p':p,'item':i,'name':('星璃纪念勋章' if i=='3791002' else '星璃勋章宝箱' if i=='3791003' else items[i]['Name']),'qty':q})
assert abs(medal_pmf.sum()-1)<1e-12
box_mean=float(box_pmf@np.arange(len(box_pmf)));box_var=float(box_pmf@(np.arange(len(box_pmf))-box_mean)**2)
medal_mean=float(medal_pmf@np.arange(len(medal_pmf)));medal_var=float(medal_pmf@(np.arange(len(medal_pmf))-medal_mean)**2)
assert abs(medal_mean-5.478445)<1e-10 and abs(ev['19003']-.054)<1e-10
STAGES=[(25,{'3791002':5}),(125,{'19003':1}),(250,{'3791002':25}),(500,{'3791002':25,'3791004':1}),
 (1000,{'19003':2}),(2000,{'3791002':50}),(2500,{'5304403':1}),(3000,{'3791002':75}),(4000,{'5304405':1})]
def stage(n):
 c=Counter()
 for g,d in STAGES:
  if n>=g:c.update(d)
 return c
assert stage(9982)['3791002']==180
syms=[4,6,2,1,3,5];targets=[1,3,3,2,2,2];awards=[2,2,4,4,5,8]
states=[tuple(targets[:i]+[p]+[0]*(5-i)) for i in range(6) for p in range(targets[i])]+[tuple(targets)];ix={s:i for i,s in enumerate(states)}
assert len(states)==14
mats={}
for m in [1,5,10]:
 mat=np.zeros((14,14))
 for j,s in enumerate(states):
  for x in rows:
   symbols=[int(y) for y in x['symbols'].split(',')];p=int(x['weight'])/1e6;z=list(s)
   for pos,symbol in enumerate(symbols):
    if symbol in symbols[:pos]:continue
    for k,(want,t) in enumerate(zip(syms,targets)):
     if want==symbol and (k==0 or z[k-1]>=targets[k-1]) and z[k]<t:z[k]=min(t,z[k]+symbols.count(symbol)*m)
   mat[j,ix[tuple(z)]]+=p
  assert abs(mat[j].sum()-1)<1e-10
 mats[m]=mat
earned=np.array([sum(a for p,t,a in zip(s,targets,awards) if p>=t) for s in states])
def daily(n,m=1):
 p=np.zeros(14);p[0]=1;p=p@np.linalg.matrix_power(mats[m],n//m)
 if n%m:p=p@np.linalg.matrix_power(mats[1],n%m)
 return float(p@earned)
def weekly(n,m=1):
 a,b=divmod(n,7);return (7-b)*daily(a,m)+b*daily(a+1,m)
def free_dist(visits=True,days=7):
 if not visits:return [(days,1.)]
 n=5*days;k=sum(n>=g for g in [10,20,30,50]);base=days+n+6*k;trials=n+k
 return [(base+j,math.comb(trials,j)*.25**j*.75**(trials-j)) for j in range(trials+1)]
FD=free_dist();assert abs(sum(n*p for n,p in FD)-69.5)<1e-10
small_powers={m:[np.array([1.])] for m in [1,5,10]}
def medal_distribution(n,m=1):
 # m-times machine spin scales its fixed rewards; opening each awarded box
 # independently adds the box-internal variance rather than scaling it by m².
 pm=np.zeros(40*m+1)
 for g in groups:
  p=g['p'];q=g['qty']*m;i=g['item']
  if i=='3791002':pm[q]+=p
  elif i=='3791003':
   z=np.array([1.])
   for _ in range(q):z=np.convolve(z,box_pmf)
   pm[:len(z)]+=p*z
  else:pm[0]+=p
 if n<=100:
  powers=small_powers[m]
  while len(powers)<=n//m:powers.append(np.convolve(powers[-1],pm))
  out=powers[n//m]
  for _ in range(n%m):out=np.convolve(out,medal_pmf)
  return out/out.sum()
 size=1<<(40*n+1).bit_length();f=np.fft.rfft(pm,n=size)**(n//m)
 if n%m:f*=np.fft.rfft(medal_pmf,n=size)**(n%m)
 out=np.fft.irfft(f,n=size)[:40*n+1];out=np.maximum(out,0);out/=out.sum();return out
def tail(p,t):return 1. if t<=0 else float(p[t:].sum()) if t<len(p) else 0.
def quant(p,q):return int(np.searchsorted(np.cumsum(p),q))
packs=old['paid_packs']
PREFIX=[(0,0),(25,499),(75,1498),(175,3497),(425,8496),(925,18495),(1425,28494)]
def procurement(days=7,windows=6):
 cap=1425*days+sum(p['B_S'] for p in schedule['flash'])*windows
 dp=np.full(cap+1,10**15,dtype=np.int64);dp[0]=0
 for _ in range(days):
  new=np.full_like(dp,10**15)
  for q,cents in PREFIX:
   if q==0:new=np.minimum(new,dp)
   else:new[q:]=np.minimum(new[q:],dp[:-q]+cents)
  dp=new
 for p in schedule['flash']:
  q,cents=p['B_S'],p['cents']
  for _ in range(windows):dp[q:]=np.minimum(dp[q:],dp[:-q]+cents)
 return np.minimum.accumulate(dp[::-1])[::-1]
main_dp=procurement(7,0)
definitions=[('免费',0,None,0),('小额预算',4.99,0,1),('中额预算',49.99,3,1),('199.96美元预算',199.96,3,4),
 ('299.97美元预算',299.97,4,3),('399.96美元预算',399.96,4,4),('普通皮肤目标',499.95,4,5),
 ('599.94美元预算',599.94,4,6),('私密皮肤目标',799.92,4,8),('全主货架满购',1994.58,-1,1)]
scenarios=[]
for label,budget,pidx,count in definitions:
 paid=int(np.flatnonzero(main_dp<=round(budget*100))[-1]);cash=float(main_dp[paid])/100
 n=paid+7;st=stage(n);gems=paid*100;vip_units=paid
 daily_by={str(m):weekly(n,m) for m in [1,5,10]};main_medal=medal_mean*n;medal=main_medal+st['3791002']+daily_by['1']
 by={}
 for m in [1,5,10]:
  pd=medal_distribution(n,m)
  # Daily and machine medals are correlated. These probabilities are rigorous
  # bounds using 0 <= daily <= 175, never an independence approximation.
  by[str(m)]={'main_medal_P10_P50_P90':[quant(pd,q) for q in [.1,.5,.9]],
   'frame_probability_lower':tail(pd,1000-st['3791002']),'frame_probability_upper':tail(pd,1000-st['3791002']-175),
   'frame_and_one_interaction_probability_lower':tail(pd,11000-st['3791002']),
   'frame_and_one_interaction_probability_upper':tail(pd,11000-st['3791002']-175)}
 scenarios.append({'label':label,'budget_ceiling':budget,'cash':cash,'consumed_coins':n,'paid_coins':paid,'direct_gems':gems,'direct_VIP_item_2022':vip_units,
  'stages':dict(st),'ordinary_guaranteed':n>=2500,'private_guaranteed':n>=4000,'supreme_guaranteed':False,
  'rank_qualified':n>=2500,'main_mean':{i:q*n for i,q in ev.items()},'medal_mean_main_opened_boxes':main_medal,
  'medal_mean_with_stage_daily_x1':medal,'daily_mean_by_multiplier':daily_by,'medal_range_main_only':[0,40*n],
  'books_mean_including_stage':n*ev['19003']+st['19003'],'by_multiplier':by,
  'direct_1h_speedup_mean':n*ev['11004']})
free={'coin_min':FD[0][0],'coin_max':FD[-1][0],'coin_mean':sum(n*p for n,p in FD),'distribution':FD,'by_multiplier':{}}
for m in [1,5,10]:
 lo=hi=dmean=0.
 for n,p in FD:
  dist=medal_distribution(n,m);fixed=stage(n)['3791002'];lo+=p*tail(dist,1000-fixed);hi+=p*tail(dist,1000-fixed-175);dmean+=p*weekly(n,m)
 free['by_multiplier'][str(m)]={'frame_probability_lower':lo,'frame_probability_upper':hi,'daily_medal_mean':dmean,
  'total_medal_mean':free['coin_mean']*medal_mean+sum(p*stage(n)['3791002'] for n,p in FD)+dmean}
# Same actual shop prices permit a direct purchasing-power comparison. Recompute
# box medal expectation from the current 111112-weight pool plus fixed product.
craft=next(x for x in source('ActvCrafting__ActvCrafting') if x['ID']=='1521')
pool=[x for x in source('ActvCrafting__ActvCraftingReward') if x['Group']==craft['RewardGroup']]
weight=sum(int(x['Weight']) for x in pool);box_medal_ev=1+sum(int(x['Weight'])*int(x['ItemNum']) for x in pool if x['ItemID']=='1243')/weight
assert weight==111112
old_reference=json.loads(read(R/'整体数值_用户口径_1443_证据/计算结果.json'))['box_reference']['cases']
comparisons=[]
for slot,c in zip([scenarios[2],scenarios[3],scenarios[7]],old_reference):
 mean=c['opens']*box_medal_ev+c['fixed_stage_medals']+c['paid_medals']
 comparisons.append({'slot_cash':slot['cash'],'box_cash':c['cash'],'box_opens':c['opens'],'box_fixed_stage_medals':c['fixed_stage_medals'],
  'box_medal_mean_exact':mean,'slot_medal_mean_x1':slot['medal_mean_with_stage_daily_x1'],
  'slot_medals_per_USD':slot['medal_mean_with_stage_daily_x1']/slot['cash'],'box_medals_per_USD':mean/c['cash'],
  'purchasing_power_per_USD_ratio':slot['medal_mean_with_stage_daily_x1']/slot['cash']/(mean/c['cash']),
  'boundary':'Frozen valid box purchase path and its 252/992/3002 opens; not a newly optimized 10-day all-channel maximum.'})
# The main store is a sequential daily chain, not independent shelves.
dp=procurement()
def cost_stats(gate,dist,pre=0,route=None):
 route=dp if route is None else route
 if any(gate-f-pre>=len(route) or route[max(0,gate-f-pre)]>=10**15 for f,p in dist):return {'expected':None,'unreachable':True,'min':None,'max':None,'P50':None,'P90':None}
 a=sorted((int(route[max(0,gate-f-pre)])/100,p) for f,p in dist);cum=0.;qs={}
 for cash,p in a:
  cum+=p
  for q in [.5,.9]:
   if q not in qs and cum>=q-1e-12:qs[q]=cash
 return {'expected':sum(c*p for c,p in a),'min':a[0][0],'max':a[-1][0],'P50':qs[.5],'P90':qs[.9]}
costs={}
for item,gate in [('5304403',2500),('5304405',4000)]:
 costs[item]={'threshold':gate,'main_chain_only_without_visit':cost_stats(gate,free_dist(False),route=main_dp),
 'main_and_flash_without_visit':cost_stats(gate,free_dist(False)),'main_and_flash_with_visit':cost_stats(gate,FD),
 'with_preowned_75_incremental':cost_stats(gate,FD,75),'preorder_price_to_add_if_bought_for_route':99.99,
 'boundary':'P50/P90 reflect random visit grants under perfect-information cheapest procurement, not observed user spending or an executable adaptive strategy guarantee.'}
late=[]
for days in range(1,8):
 route=procurement(days,3*min(days,2));dist=free_dist(True,days)
 late.append({'days':days,'full_flash_windows':3*min(days,2),'ordinary':cost_stats(2500,dist,route=route),'private':cost_stats(4000,dist,route=route)})
def main_path(gate):
 states={0:(0,[])}
 for day in range(7):
  new={}
  for coins,(cash,path) in states.items():
   for q,cents in PREFIX:
    k=coins+q;value=cash+cents
    if k not in new or value<new[k][0]:new[k]=(value,path+[q])
  states=new
 coins,(cash,path)=min(((q,x) for q,x in states.items() if q+7>=gate),key=lambda x:x[1][0])
 assert cash==main_dp[max(0,gate-7)]
 return {'required':gate,'paid_coins':coins,'free_coins':7,'cash':cash/100,'daily_paid_prefixes':path,
 'daily_cash':[dict(PREFIX)[q]/100 for q in path],'daily_consumed_cumulative':np.cumsum([q+1 for q in path]).tolist()}
paths={i:main_path(g) for i,g in [('5304403',2500),('5304405',4000)]}
capN=9982+6*sum(x['B_S'] for x in schedule['flash'])+91+75
assert capN==16898
caps={'main_only_coins':9982,'all_listed_source_normal_rule_coins':capN,'cash_all_listed_source_with_pre':3444.33,
 'main_only_expected':{i:q*9982 for i,q in ev.items()},'all_sources_expected':{i:q*capN for i,q in ev.items()},
 'main_only_medal_expected_with_opened_boxes':9982*medal_mean,'all_sources_medal_expected_with_opened_boxes':capN*medal_mean,
 'main_only_medal_separate_upper':40*9982+180+175,'all_source_medal_separate_upper':40*capN+180+175,
 'book_separate_upper':3*capN+3+300,'token_separate_upper':2*capN+105+20+45+1,
 'token_upper_explanation':'Direct tokens max2/coin, plus shop105 + best rank20 + preorder45 + flash stage1. Cannot co-occur with book maximum.',
 'book_upper_explanation':'Direct books max3/coin, plus stage3 + shop300.',
 'speedup_hours_separate_upper':2*capN,'shop_wood_separate_upper':300,'shop_metal_separate_upper':100,
 'growth_box_separate_upper':0,'shop_frame_upper':1,'shop_interaction_token_upper':3,
 'ordinary_upper':1,'private_upper':1,'supreme_nonrank_upper':0,'supreme_per_cross_group_upper':20,'rank_tokens_top20_per_group':141,'rank_tokens_all100_per_group':261,
 'shop_total_medal_cost_buyout':None,'shop_finite_total_medal_cost_buyout':sum(x['price']*x['limit'] for x in shop),'shop_sink_unlimited':True,
 'shop_stock':shop,'all_source_direct_gems':1891250,'flash_instance_extra_gems':1665000,
 'source_cap_boundary':'Normal purchase checks across declared main/visit/preorder/four flash SKUs only; paid callbacks, other holiday SKUs and extra invitations are not covered.'}
multiplier_moments={str(m):{'cost_coins':m,'medal_EV_per_spin':medal_mean*m,
 'medal_variance_per_spin':m*m*(medal_var-ev['3791003']*box_var)+m*ev['3791003']*box_var,
 'medal_variance_per_coin':m*(medal_var-ev['3791003']*box_var)+ev['3791003']*box_var} for m in [1,5,10]}
# R4: denomination bookkeeping, not a completed activity return calculation.
nominal=[]
for p in packs:
 val=p['S']*S_NOMINAL_GEMS+p['gems']+p['vip']*200
 nominal.append({'pack':p['id'],'cash':p['cents']/100,'coins':p['S'],'gems':p['gems'],'2022':p['vip'],'nominal_gems':val,'nominal_ROI_R4':val/(p['cents']/100*GPU)})
actual={};alignment=[]
def actual_table(name):
 if name not in actual:actual[name]=tab(read(W/'gdconfig/tsv'/(name+'.tsv')))
 return actual[name]
def check(name,ok,detail=None):alignment.append({'check':name,'passed':bool(ok),'detail':detail})
rw=defaultdict(list)
for x in actual_table('Reward__Reward'):rw[x['RewardID']].append(x)
def fixed_reward(group):
 d=Counter()
 for x in rw[str(group)]:
  assert x['ItemType']=='1' and x['DropType']=='1' and x['DropPara']=='10000' and not x['MaxNum'],(group,x)
  d[x['ItemID']]+=int(x['MinNum'])
 return dict(d)
actual_rows=[x for x in actual_table('ActvSlotMachineReward__ActvSlotMachineReward') if x['Group']=='103791']
check('216 outcome count and weight sum',len(actual_rows)==216 and sum(int(x['Weight']) for x in actual_rows)==1000000)
frozen={x['symbols']:int(x['weight']) for x in rows}
for x in actual_rows:
 symbols=[int(z) for z in x['Symbols'].split(',')];c=Counter(symbols);same=max(c.values());sym=0 if same==1 else c.most_common(1)[0][0];i,q=reward[same,sym]
 check('outcome '+x['Symbols'],frozen.get(x['Symbols'])==int(x['Weight']) and fixed_reward(x['RewardID'])=={i:q})
actual_shop=[x for x in actual_table('ActvExchange__ActvExchange') if x['ContentID']=='103791'];check('shop21 rows including five returning cards and unlimited acceleration sink',len(actual_shop)==21)
sink=next(x for x in actual_shop if x['ID']=='3791016')
check('unlimited sink equals recovery per medal',sink['ChangeItem']=='11001' and sink['ChangeItemNum']=='1' and sink['NeedItem']=='3791002' and sink['NeedItemNum']=='1' and sink['Limit']=='0' and sink['Sort']=='1')
for a,b in zip(sorted(actual_shop,key=lambda x:int(x['Sort']),reverse=True),shop):
 check('shop '+a['ID'],a['ChangeItem']==b['item'] and a['NeedItem']=='3791002' and int(a['ChangeItemNum'])==b['qty'] and int(a['NeedItemNum'])==b['price'] and int(a['Limit'])==b['limit'] and int(a['Sort'])==b['sort'] and a['Label']==b['label'])
for x,(gate,rs) in zip(sorted([x for x in actual_table('ActvTask__ActvTask') if x['ContentID']=='103791'],key=lambda x:int(x['Count'])),STAGES):
 check('stage '+str(gate),int(x['Count'])==gate and fixed_reward(x['Reward'])==rs)
for x,s,t,a in zip(sorted([x for x in actual_table('ActvSlotMachineDailyTask__ActvSlotMachineDailyTask') if x['ContentID']=='103791'],key=lambda x:int(x['Order'])),syms,targets,awards):
 check('daily '+str(s),int(x['SymbolIndex'])==s and int(x['Target'])==t and fixed_reward(x['RewardID'])=={'3791002':a})
for p in packs:
 cfg=next(x for x in actual_table('Pack__Pack') if x['ID']==str(p['id']));check('pack '+str(p['id']),int(cfg['Price'])==p['price_id'] and int(cfg['BuyCount'])==p['daily_limit'] and fixed_reward(cfg['Content'])=={'3791001':p['S'],'1002':p['gems'],'2022':p['vip']})
chain=next(x for x in actual_table('Pack__ChainPack') if x['ID']=='3791');ps=chain['CustomParameters'].split('|')
parallel=(len(ps)>4 and ps[0]=='5' and ps[4]=='1')
check('sequential chain with modeled daily prefixes',not parallel and chain['CustomParameters']=='',{'CustomParameters':chain['CustomParameters'],'daily_prefix_coin_cash':PREFIX,'server_gate':'GiftMeta.cs:1999; GiftUtils.cs:169; empty mode0 requires previous tiers bought'})
actual_rank=[x for x in actual_table('Rank__RankRewardSlotCfg') if x['RankType']=='103791'];rtokens=supremes=0
for x in actual_rank:
 d=fixed_reward(x['RewardID']);n=int(x['RankSlotEnd'])-int(x['RankSlotBegin'])+1;rtokens+=d.get('52003',0)*n;supremes+=d.get('5304411',0)*n
check('rank total tokens261 and supreme20',rtokens==261 and supremes==20,{'tokens':rtokens,'supreme':supremes})
check('medal box weighted 5/10/20',sorted((int(x['MinNum']),int(x['DropPara']),x['DropType'],x['ItemID']) for x in rw['379701'])==[(5,7000,'2','3791002'),(10,2500,'2','3791002'),(20,500,'2','3791002')])
for group,expected in [('379801',[(1,7500),(2,2500)]),('379802',[(6,7500),(7,2500)])]:
 check('visit weighted '+group,sorted((int(x['MinNum']),int(x['DropPara'])) for x in rw[group])==expected and all(x['ItemID']=='3791001' and x['DropType']=='2' for x in rw[group]))
check('preorder75 and retained token5',fixed_reward('379803')=={'3791001':75,'52003':5})
for j,x in enumerate(schedule['flash']):
 cfg=next(a for a in actual_table('Pack__Pack') if a['ID']==x['pack']);check('flash '+x['pack'],fixed_reward(cfg['Content'])=={'3791001':x['B_S'],'1002':x['B_gems'],'2022':x['vip_units']})
coupon=next(x for x in actual_table('ActvGiftCoupon__ActvGiftCoupon') if x['ID']=='3791')
check('coupon explicit wine only',coupon['ActivityCfgID']=='103791' and coupon['CouponItemID']=='3791004' and coupon['PriceDollar']=='1999' and coupon['PackIDs']=='3791106' and coupon['BonusItemIDs']=='7002' and coupon['Multiplier']=='2')
alignment_result={'checks':len(alignment),'passed':sum(x['passed'] for x in alignment),'failures':[x for x in alignment if not x['passed']],'entries':alignment}
(E/'配置读回对齐.json').write_text(json.dumps(alignment_result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
# Include the seventh, optional wine SKU in the complete shelf exposure. It supplies no entry coins.
caps.update(cash_currency_sources_with_pre=3444.33,optional_wine_cash_7days=139.93,
 cash_all_listed_source_with_pre=3584.26,currency_source_direct_gems=1891250,
 optional_wine_direct_gems=70000,all_source_direct_gems=1961250,
 optional_wine_base_7002=70,optional_wine_max_bonus_7002=10,
 all_source_vip_item2022=17925,
 remaining_medal_recycle_reward=82062012,remaining_medal_recycle_item=11001,
 remaining_medal_recycle_qty_per_medal=1,
 remaining_medal_recycle_minutes_separate_upper=caps['all_source_medal_separate_upper'])
result={'version':'NUMERIC_CONFIG_V1_1502_READBACK','GPU':GPU,'source_ref':REF,'groups':groups,'raw_item_EV':dict(ev),
 'box_medal_EV':box_mean,'box_medal_variance':box_var,'medals_EV_per_consumed_coin':medal_mean,'medals_variance_x1_per_coin':medal_var,'multiplier_moments':multiplier_moments,
 'medal_PMF_x1':medal_pmf.tolist(),'main_draw_cost':'3791001 x1; multiplier 5/10 scales one outcome, not independent draws',
 'stages':STAGES,'daily':{'symbols':syms,'targets':targets,'awards':awards,'cap_per_day':25,'cap_7days':175},'shop':shop,'unlimited_sink':sink,
 'scenarios':scenarios,'free_with_visits':free,'skin_costs':costs,'skin_executable_main_paths':paths,'late_entry':late,'daily_main_legal_prefixes':PREFIX,'box_comparison':comparisons,'caps':caps,'nominal_main_pack_accounting':nominal,
 'coupon':{'threshold_coins':500,'qty':1,'multiplier':2,'eligible_cash':19.99,'base_wine_7002':10,'bonus_wine_7002':10,'extra_cash_not_in_skin_costs':19.99,
 'current_UI_same_day_prerequisite_cash':284.94,'current_UI_same_day_total_cash_through_wine':304.93,'boundary':'UIChainPack requires all prior counts exhausted, so 2x99.99 before the final wine pack is visible.'},
 'valuation_boundary':['Official snapshot52003=5000 gems; protection55102 shop15000 implies4302 max15000, now replaced by11004. Full known-material strategy ROI is in the separate valuation report; global all-item/all-channel maximum remains unverified.',
  'The original15 shop rows match the current box1:1. Five returning cards use historical Circus box150/300-medal comparables; currencies are not declared cash-equivalent. Maximum additional eligible demand31650medals, zero when all five cards are already max level.',
 'R4 coin100 gems and item2022=200 gems are nominal source-conversion accounting only, never add consumed entrance coins to their downstream loot again.',
 '4302 no longer appears in the main pool; separate token/books/speed/resource maxima must not be summed as simultaneous outputs.',
 'Box-medal approximation uses fixed historical valid purchase paths, not a recalculated current 10-day globally optimal route.',
 'Rank-only means main/stage/shop/nested boxes must contain no5304411. Rank qualification does not guarantee a top20 place.'],
 'configuration_alignment':alignment_result,'skin_cost_validity':'Sequential daily main-chain prefixes + independently available flash offers; no independent main-tier assumption.',
 'source_sha256':sources}
(E/'计算结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def mdtable(h,rs):return '| '+' | '.join(h)+' |\n|'+ '|'.join(['---']*len(h))+'|\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in rs)
md='# 数值配置 v1：福箱 1:1 兑换模型重算\n\n> 给主对话使用：确认玩家花多少钱、拿到哪些实物，以及最坏投放边界；本文件不改配置。\n\n'
md+='## 关键结果\n\n'
md+=f'- 每消耗星璃老虎机币（3791001）×1，主池平均产出星璃纪念勋章（3791002）×{medal_mean:.6f}（含打开宝箱），方差 {medal_var:.6f}。\n'
md+=f'- 传奇技能书（19003）×{ev["19003"]:.6f}、1小时通用加速（11004）×{ev["11004"]:.6f}、万能传奇信物（52003）×{ev["52003"]:.6f}／币；这三项与勋章结果互斥。原4302因隐藏最优保护液现价15000钻，已从主池移除。\n'
md+='- 商店 15 档价格/数量/限购保持福箱 1:1：主题头像框（5304412）×1 为 1000 勋章、限1；万能互动信物（1230）×1 为10000勋章、限3。\n'
md+='- 普通皮肤（5304403）×1 固定2500耗币，私密皮肤（5304405）×1 固定4000耗币；按每天合法顺序前缀采购，主链七天无拜访最低分别$'+str(costs['5304403']['main_chain_only_without_visit']['min'])+'/$'+str(costs['5304405']['main_chain_only_without_visit']['min'])+'。不能把99.99档当独立档直接买。\n'
md+='- 至尊皮肤（5304411）×1 仅榜前20，2500耗币只是入榜资格。\n\n'
md+='## 各预算实物期望（七天、主货架、均匀分配每日抽数、1倍）\n\n'
md+=mdtable(['预算','耗币','勋章含日常阶段','技能书含阶段','1小时加速','直接信物','普通/私密'],[(f'${s["cash"]:.2f}',s['consumed_coins'],round(s['medal_mean_with_stage_daily_x1'],3),round(s['books_mean_including_stage'],3),round(s['main_mean']['11004'],3),round(s['main_mean']['52003'],3),f'{s["ordinary_guaranteed"]}/{s["private_guaranteed"]}') for s in scenarios])
md+='\n## 历史冻结路径购买力（已由完整10天价值复核取代）\n\n此节保留早期非最优路径证据，最终对齐见同级整活动价值复核。\n\n'
md+=mdtable(['老虎机$/福箱$','老虎机勋章期望','福箱勋章期望','每美元购买力比'],[(f'{x["slot_cash"]:.2f}/{x["box_cash"]:.2f}',round(x['slot_medal_mean_x1'],3),round(x['box_medal_mean_exact'],3),f'{x["purchasing_power_per_USD_ratio"]:.4f}') for x in comparisons])
md+='\n福箱用已冻结的有效购买路径252/992/3002抽重算；不是把旧7天最优路线冒充现10天最优。福箱每钥匙勋章EV='+str(box_medal_ev)+'，老虎机每$约5币，不能只比较每抽单价。\n\n'
md+='## 皮肤实际现金门槛\n\n'
md+=mdtable(['物品','七天不拜访最小$','含35次拜访E/P50/P90$','已购预购75币增量E$'],[(items[i]['Name']+'（'+i+'）×1',x['main_and_flash_without_visit']['min'],f'{x["main_and_flash_with_visit"]["expected"]:.4f}/{x["main_and_flash_with_visit"]["P50"]:.2f}/{x["main_and_flash_with_visit"]["P90"]:.2f}',round(x['with_preowned_75_incremental']['expected'],4)) for i,x in costs.items()])
md+='\n拜访为1/2币75%/25%，阶段6/7币75%/25%；35次拜访+三个阶段+7免费币合计均值69.5、范围60–98。预购如为本路线另买，要加$99.99；多倍券另买$19.99美酒，也不计入拿皮肤必须花费。P50/P90是随机拜访供给下“事后最便宜采购”的现金下包络，不是玩家行为预测。\n\n'
md+='主链可执行路径（每日先领免费币1，按合法前缀购买并消耗，示例把购买放在后几日；可换序）：\n\n'
md+=mdtable(['目标','日1～7付费币前缀','日1～7现金$','累计消耗含日免'],[(items[i]['Name']+'（'+i+'）',str(x['daily_paid_prefixes']),str(x['daily_cash']),str(x['daily_consumed_cumulative'])) for i,x in paths.items()])
md+='## 单价→给多少→总敞口\n\n'
md+=f'币名义价=$0.20×{GPU}=100钻，仅用于R4换币对账。主货架总量9982币；所列主货架/拜访/预购/抢购的入场币正常限购上界{capN}币，对应现金$3444.33。另计每日可选美酒包七天$139.93，完整所列货架现金$3584.26、直给钻石1961250、VIP点数道具2022共17925个；美酒7002基础70瓶，单张券额外10瓶。\n\n'
md+=mdtable(['项目','全渠道正常上界/说明'],[['勋章（3791002）',caps['all_source_medal_separate_upper']],['传奇技能书（19003）',caps['book_separate_upper']],['信物（52003）',caps['token_separate_upper']],['1小时通用加速（11004）',caps['speedup_hours_separate_upper']],['直接钻石（1002）',caps['all_source_direct_gems']],['头像框（5304412）',1],['万能互动信物（1230）',3],['普通/私密皮肤（5304403/5304405）','各1'],['至尊皮肤（5304411）','非榜0；每跨服组20']])
md+='\n以上为逐物品独立最坏上界，不能同次达到。主池已移除4302：信物最多2、书最多3、1小时加速最多2，三者互斥；商店木板最多300块、金属最多100件。全榜前100信物261/组，前20部分141/组。\n\n'
md+='## 回收敞口（与材料兑换互斥）\n\n老虎机币3791001和未开勋章箱3791003沿R2100各返钻石1002×1；兑换勋章3791002改为福箱相同R82062012，每枚返1分钟通用加速11001×1，券3791004结束失效。全部16898币消耗后若达到逐物品理论上界且所有勋章都不兑换，最多676275枚勋章→676275分钟通用加速（约469.635天）。这是极低概率极端上界，不能与商店兑换所得相加，也不能与不消耗入场币的回收同时达到。入场币单独全留存上界16898钻。未开宝箱上界33796个→33796钻，与打开箱后获得勋章的回收互斥。\n\n'
md+='## 数学和价值口径边界\n\n'
md+='单抽勋章PMF由13种结果混合；宝箱5/10/20权重70/25/5，均值7、方差13.5。倍率5/10作用一个共同随机结果，方差不能按独立多抽处理；多个宝箱依次开启时，箱内随机独立。日常按旧已核14状态序列计算，符号4/6/2/1/3/5，目标1/3/3/2/2/2，奖励2/2/4/4/5/8。\n\n'
md+='勋章余额与日常任务相关，JSON中头像框/互动获取概率用日常0～175严格夹界，不作独立假设。已补官方快照52003=5000钻、保护液现役钻价15000等依据，并计算完整已核材料路线：见整活动价值复核。该路线仍不等于全商品/全供币渠道价值上限，两未知商店物品保留估值缺口；R4名义4.25不能冒充整体回报率。\n\n'
md+='## 配置读回与未决项\n\n'
md+=f'- 当前读回检查{len(alignment)}项，通过{sum(x["passed"] for x in alignment)}项。失败项详见《配置读回对齐.json》。\n'
md+='- 主链是顺序链。每天合法付费币前缀0/25/75/175/425/925/1425，对应美元0/4.99/14.98/34.97/84.96/184.95/284.94；免费币先领。后置美酒包在当前客户端还要求99.99档2次买满：当天先花$284.94，再花$19.99，累计$304.93才能从链尾买到。不是拿到500耗币双倍券后就可单独花19.99使用。\n- 商店最后两档正式名为感恩鉴赏宝箱·蓝（230012）/感恩鉴赏宝箱·紫（230013），旧表备注未区分品质。\n- 领取/支付回调/跨服榜结算/活动结束回收的运行态未核，正常购买上界不能声称后台绝对硬上限。\n- 使用物理数量与购买力对标，旧绝对估值不作为完整活动ROI结论。\n\n'
md+='完整机器数据和来源SHA：同目录《计算结果.json》。\n'
(E/'数值复核.md').write_text(md,encoding='utf-8')
print(json.dumps({'medal_EV':medal_mean,'medal_variance':medal_var,'box_EV':box_medal_ev,'comparisons':comparisons,'caps':{k:v for k,v in caps.items() if k not in ['shop_stock']},'out':str(E)},ensure_ascii=False,indent=2))
