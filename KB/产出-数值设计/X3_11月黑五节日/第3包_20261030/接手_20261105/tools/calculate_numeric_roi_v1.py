"""Official-sheet + frozen production-config return ledger, no config writes.

Entrance goods are consumed, never valued again beside their downstream loot.
Finite exchange and end recycling are competing uses of each remaining medal.
Unknown valuations remain unknown, not zero. Results are a feasible known-value
lower bound, with a narrow daily-task interval and an explicit unknown inventory.
"""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,json,hashlib,subprocess,math,copy
import numpy as np
import openpyxl

R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502/整活动价值复核';E.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');REF='df10a675fe42f8688dc3d9f415b9c0e88006c6b1';GPU=500
source_hash={};tables={}
def table(n):
 if n not in tables:
  b=subprocess.check_output(['git','-C',str(W),'show',REF+':gdconfig/tsv/'+n+'.tsv']);source_hash['git:'+REF+':'+n]=hashlib.sha256(b).hexdigest()
  a=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));tables[n]=[dict(zip(a[5],r)) for r in a[6:] if r and r[0]]
 return tables[n]
official_path=R.parent/'_sources/X3礼包投放整理_官方快照_20261030.xlsx'
source_hash[str(official_path)]=hashlib.sha256(official_path.read_bytes()).hexdigest()
assert source_hash[str(official_path)]=='844e09cad0097fe7eab1d7f6fa5716f7944f4adc72f18205478bf268ab8c5ee4'
book=openpyxl.load_workbook(official_path,data_only=True,read_only=True);official={}
for row,r in enumerate(book['道具表'].iter_rows(values_only=True),1):
 try:k=str(int(r[1]))
 except (TypeError,ValueError,IndexError):continue
 official[k]={'sheet':'道具表','row':row,'name':r[0],'gems':r[2]}
book.close()
items={x['ID']:x for x in table('Item__Item')};shop=table('Shop__ShopItemCfg')
rewards=defaultdict(list)
for x in table('Reward__Reward'):rewards[x['RewardID']].append(x)
values={k:float(x['gems']) for k,x in official.items() if isinstance(x['gems'],(int,float))}
evidence={k:{'method':'official_snapshot','source':v} for k,v in official.items() if k in values}
for i,rid in [('55100','30021'),('55101','30023'),('55102','1000041'),('230012','1603005'),('230013','1603006')]:
 x=next(x for x in shop if x['ID']==rid)
 assert x['ItemID']==i and x['ConsumeItem']=='1002' and x['IsOn']=='1' and x['Open']=='1'
 values[i]=float(x['Price'])/int(x['BuyNum']);evidence[i]={'method':'actual_diamond_shop','row':x,'value':values[i]}
assert values['55102']==15000 and values['55100']==300 and values['55101']==600
def qty(x):return (int(x['MinNum'])+int(x.get('MaxNum') or x['MinNum']))/2
def reward_mean(group):
 rows=rewards[str(group)];out=Counter();weighted=[r for r in rows if r['DropType']=='2'];total=sum(int(r['DropPara']) for r in weighted)
 for x in rows:
  p=int(x['DropPara'])/total if x['DropType']=='2' else int(x['DropPara'])/10000
  if x['ItemType']=='1':out[x['ItemID']]+=p*qty(x)
  elif x['ItemType']=='3':out.update({i:q*p*qty(x) for i,q in reward_mean(x['ItemID']).items()})
 return out
choices=reward_mean('1506');choice_rows=rewards['1506'];choice_values=[]
for x in choice_rows:
 i=x['ItemID'];assert i in values,i;choice_values.append({'item':i,'name':items[i]['Name'],'qty':qty(x),'unit':values[i],'total':qty(x)*values[i]})
values['4302']=max(x['total'] for x in choice_values);evidence['4302']={'method':'select_box_max','group':'1506','options':choice_values,'chosen':max(choice_values,key=lambda x:x['total'])}
gear=reward_mean('1503');assert all(i in values for i in gear)
values['166006']=sum(values[i]*q for i,q in gear.items());evidence['166006']={'method':'weighted_box_EV','group':'1503','children':[{**official[i],'ID':i,'expected_qty':q} for i,q in gear.items()]}
assert abs(values['166006']-2931.2)<1e-9 and values['4302']==15000
# A missing value stays absent. Furniture cannot be priced merely by cloning
# an event shop; those medals do not have an independently fixed sale value.
unknown_inventory=[{'item':'55000','name':items['55000']['Name'],'max_shop_qty':100,'why':'Official value blank; no diamond-priced row in checked Shop/ActvExchange/BlackMarket tables.'},
 {'item':'154002','name':items['154002']['Name'],'max_shop_qty':1,'why':'Reward1505 has21 equal-weight furniture outcomes, all official values blank; no direct diamond shop row.'}]
for n in ['BlackMarket__BlackMarketItem','BlackMarket__BlackMarketPrice','ActvExchange__ActvExchange']:table(n)
external={'5304412','5304712','1230','5304403','5304405','5304411','5304702'}
ex=[x for x in table('ActvExchange__ActvExchange') if x['ContentID']=='103791']
reference_ex=[x for x in table('ActvExchange__ActvExchange') if x['ContentID']=='1357']
assert len(ex)==len(reference_ex)==15
valued=[];excluded=[]
for x in ex:
 i=x['ChangeItem'];d={'row':x['ID'],'reference_row':str(135701+int(x['ID'])-3791001),'item':i,'name':items[i]['Name'],
  'qty':int(x['ChangeItemNum']),'price':int(x['NeedItemNum']),'limit':int(x['Limit'])}
 if i in values:d.update(unit=values[i],value=values[i]*d['qty']);valued.append(d)
 else:d['reason']='external separately listed' if i in external else 'unknown unit value';excluded.append(d)
RVAL=values['11001'];assert RVAL==13.3333
ao={x['ID']:x for x in table('ActvOnline__ActvOnline')}
assert '3791002,82062012' in ao['103791']['ItemRecycle']
assert reward_mean('82062012')=={'11001':1.0}
assert reward_mean('2100')=={'1002':1.0}
# Exact bounded-knapsack value at every medal balance. Baseline is recycle all
# medals for one1-minute speedup each. Items with nonpositive incremental value
# are optimally skipped. Finite stocks saturate, then each excess medal recycles.
def exchange_dp(offers,recycle=RVAL):
 offers=[x for x in offers if x['value']>x['price']*recycle]
 cap=sum(x['price']*x['limit'] for x in offers);gain=np.zeros(cap+1);chunks=[];decisions=[]
 for j,x in enumerate(offers):
  left=x['limit'];power=1
  while left:
   count=min(power,left);left-=count;power*=2;cost=count*x['price'];g=count*(x['value']-x['price']*recycle)
   take=gain[:-cost]+g;flags=take>gain[cost:]+1e-9
   selected=np.zeros(cap+1,dtype=np.bool_);selected[cost:]=flags
   gain[cost:]=np.maximum(gain[cost:],take);chunks.append((j,count,cost));decisions.append(selected)
 def f(coins):
  z=np.asarray(coins,dtype=np.int64);return z*recycle+gain[np.minimum(z,cap)]
 def allocation(coins):
  c=min(int(coins),cap);counts=Counter()
  for (j,q,cost),decision in reversed(list(zip(chunks,decisions))):
   if decision[c]:counts[j]+=q;c-=cost
  consumed=sum(offers[j]['price']*q for j,q in counts.items());result=[{**offers[j],'purchases':q,'total_items':q*offers[j]['qty'],'total_cost':q*offers[j]['price'],'total_value':q*offers[j]['value']} for j,q in sorted(counts.items())]
  return {'balance':int(coins),'purchases':result,'recycled_medals':int(coins)-consumed,'recycle_item':'11001','recycle_value':(int(coins)-consumed)*recycle,'total_value':float(f(coins))}
 return f,allocation,{'positive_offers':offers,'saturation_cost':cap,'saturated_incremental_value':float(gain[-1])}
f,allocation,exchange_meta=exchange_dp(valued)
def power_distribution(p,n):
 size=1<<(n*(len(p)-1)+1).bit_length();z=np.fft.irfft(np.fft.rfft(p,n=size)**n,n=size)[:n*(len(p)-1)+1];negative=float(-z[z<0].sum());z=np.maximum(z,0);z/=z.sum();return z,negative
def valued_inventory(inv):
 known=sum(values[i]*q for i,q in inv.items() if i in values)
 unknown={i:q for i,q in inv.items() if i not in values}
 return known,unknown
price={x['Id']:int(round(float(x['Dollar']))) for x in table('Pack__PackPrice')}
assert [price[k] for k in ['105','107','111','116','115']]==[499,999,1999,4999,9999]
packs={x['ID']:x for x in table('Pack__Pack')};chains={x['ID']:x for x in table('Pack__ChainPack')}
def daily_options(cid,entry,include_wine=False):
 inv=Counter();cash=0;opts=[]
 for pid in chains[cid]['PackList'].split('|'):
  p=packs[pid];goods=reward_mean(p['Content']);assert all(float(q).is_integer() for q in goods.values())
  if goods.get('7002') and not include_wine:break
  for _ in range(int(p['BuyCount'])):
   inv.update(goods)
   if p['Price']:cash+=price[p['Price']]
   # Always claim a consecutive free node after a paid node before retaining an option.
   opts.append({'cash_cents':cash,'inventory':dict(inv),'entry':int(inv.get(entry,0))})
 # For a given entry count/cash keep the route containing all free rewards.
 out={}
 for x in opts:out[(x['entry'],x['cash_cents'])]=x
 return list(out.values())
def procurement(options,days,budget):
 # Exact legal daily-prefix budget optimizer: maximum usable entry supply,
 # then least cash; keep the actual direct reward inventory and daily path.
 states={0:(0,Counter(),[])}
 for _ in range(days):
  new={}
  for entries,(c,inv,path) in states.items():
   for j,x in enumerate(options):
    cost=c+x['cash_cents']
    if cost>budget:continue
    q=entries+x['entry']
    if q not in new or cost<new[q][0]:new[q]=(cost,inv+Counter(x['inventory']),path+[j])
  states=new
 q=max(states);c,inv,path=states[q]
 return {'entries':q,'cash':c/100,'raw_supply':dict(inv),'day_prefixes':[options[j] for j in path]}
slot_options=daily_options('3791','3791001');box_options=daily_options('719','1242')
# Never stop a day between a paid node and the following free node if that free
# node yields strictly more supply at identical cash.
def undominated(opts):
 return [x for x in opts if not any(y['cash_cents']<=x['cash_cents'] and y['entry']>x['entry'] for y in opts)]
slot_options=undominated(slot_options);box_options=undominated(box_options)
slot_cfg=next(x for x in table('ActvSlotMachine__ActvSlotMachine') if x['ID']=='103791')
pool=[x for x in table('ActvSlotMachineReward__ActvSlotMachineReward') if x['Group']=='103791'];assert len(pool)==216
medal_p=np.zeros(41);slot_direct=Counter();weight=sum(int(x['Weight']) for x in pool)
box_medals=reward_mean('379701');bpm=np.zeros(21)
for x in rewards['379701']:bpm[int(x['MinNum'])]=int(x['DropPara'])/10000
for row in pool:
 p=int(row['Weight'])/weight;goods=reward_mean(row['RewardID'])
 if goods.get('3791002'):medal_p[int(goods['3791002'])]+=p
 elif goods.get('3791003'):
  n=int(goods['3791003']);z=bpm if n==1 else np.convolve(bpm,bpm);medal_p[:len(z)]+=p*z
 else:medal_p[0]+=p;slot_direct.update({i:q*p for i,q in goods.items()})
assert abs(medal_p.sum()-1)<1e-12
slot_material_EV,slot_unknown=valued_inventory(slot_direct);assert not slot_unknown
slot_stages=sorted([x for x in table('ActvTask__ActvTask') if x['ContentID']=='103791'],key=lambda x:int(x['Count']))
craft=next(x for x in table('ActvCrafting__ActvCrafting') if x['ID']=='1521')
bp=[x for x in table('ActvCrafting__ActvCraftingReward') if x['Group']==craft['RewardGroup']];bw=sum(int(x['Weight']) for x in bp)
box_direct=Counter();box_medal_p=np.zeros(51)
for row in bp:
 p=int(row['Weight'])/bw;i=row['ItemID'];q=int(row['ItemNum'])
 if i=='1243':assert q%10==0;box_medal_p[q//10]+=p
 else:box_direct[i]+=p*q;box_medal_p[0]+=p
box_material_EV,box_external_EV=valued_inventory(box_direct)
box_stages=[x for x in table('ActvCrafting__ActvCraftingOtherReward') if x['Group']=='1020']
cases=[]
for budget in [50,200,500,800,1994.58]:
 pair={'budget':budget,'slot':None,'box':None}
 for game,days,opts,entry in [('slot',7,slot_options,'3791001'),('box',10,box_options,'1242')]:
  path=procurement(opts,days,round(budget*100));n=path['entries'];raw=Counter(path['raw_supply']);raw.pop(entry,None)
  # Reusable raw-supply medals enter the exchange balance, not value ledger.
  medals_from_pack=int(raw.pop('1243',0));direct_value,direct_unknown=valued_inventory(raw);stage=Counter()
  for x in slot_stages if game=='slot' else box_stages:
   gate=int(x['Count'] if game=='slot' else x['NeedTime'])
   if n>=gate:stage.update(reward_mean(x['Reward'] if game=='slot' else x['RewardID']))
  medal_stage=int(stage.pop('3791002' if game=='slot' else '1243',0));stage_value,stage_unknown=valued_inventory(stage)
  if game=='slot':
   dist,negative=power_distribution(medal_p,n);counts=np.arange(len(dist));fixed=medal_stage
   medmean=float(dist@counts)+fixed;low=float(dist@f(counts+fixed));high=float(dist@f(counts+fixed+175));main_value=n*slot_material_EV;main_physical={i:q*n for i,q in slot_direct.items()};external_pool={}
  else:
   dist,negative=power_distribution(box_medal_p,n);counts=np.arange(len(dist))*10;fixed=n+medal_stage+medals_from_pack
   medmean=float(dist@counts)+fixed;low=high=float(dist@f(counts+fixed));main_value=n*box_material_EV;main_physical={i:q*n for i,q in box_direct.items() if i in values};external_pool={i:q*n for i,q in box_external_EV.items()}
  expected_medal=(float(medal_p@np.arange(len(medal_p)))*n+fixed) if game=='slot' else (float(box_medal_p@np.arange(len(box_medal_p)))*10*n+fixed)
  assert abs(medmean-expected_medal)<.001,(game,n,medmean,expected_medal)
  total_low=direct_value+main_value+stage_value+low;total_high=direct_value+main_value+stage_value+high
  pair[game]={'days':days,'spend_path':path,'opens_or_consumed':n,'known_direct_package_value':direct_value,'known_direct_package_physical':dict(raw),
   'main_known_material_EV_per_entry':slot_material_EV if game=='slot' else box_material_EV,'main_known_material_total':main_value,'main_physical_expected':main_physical,
   'stage_known_value':stage_value,'stage_physical':dict(stage),'unvalued_stage':stage_unknown,'unvalued_direct':direct_unknown,'pool_external_expected_items':external_pool,
   'medal_mean_without_slot_daily':medmean,'finite_optimal_exchange_known_EV_lower':low,'finite_optimal_exchange_known_EV_with_max_daily_upper':high,
   'known_total_value_lower':total_low,'known_total_value_subset_upper':total_high,
   'whole_activity_known_value_ROI_lower':total_low/(path['cash']*GPU),'whole_activity_known_value_subset_ROI_upper':total_high/(path['cash']*GPU),
   'optimal_known_exchange_at_floor_mean_medals':allocation(math.floor(medmean)),
   'FFT_negative_mass_clipped':negative,'medal_moment_absolute_error':abs(medmean-expected_medal),'unknown_shop_stocks_not_valued':unknown_inventory}
 candidate=copy.deepcopy(pair['slot']);n=candidate['opens_or_consumed'];boxes=candidate['main_physical_expected'].pop('4302')
 candidate['main_physical_expected']['11004']=candidate['main_physical_expected'].get('11004',0)+boxes
 difference=boxes*(values['4302']-values['11004']);candidate['main_known_material_total']-=difference
 candidate['main_known_material_EV_per_entry']=slot_material_EV-slot_direct['4302']*(values['4302']-values['11004'])
 candidate['known_total_value_lower']-=difference;candidate['known_total_value_subset_upper']-=difference
 candidate['whole_activity_known_value_ROI_lower']=candidate['known_total_value_lower']/(candidate['spend_path']['cash']*GPU)
 candidate['whole_activity_known_value_subset_ROI_upper']=candidate['known_total_value_subset_upper']/(candidate['spend_path']['cash']*GPU)
 pair['slot_candidate_4302_to_11004']=candidate
 pair['known_value_ROI_ratio_lower_to_box_known']=pair['slot']['whole_activity_known_value_ROI_lower']/pair['box']['whole_activity_known_value_ROI_lower']
 pair['candidate_known_value_ROI_ratio_lower_to_box_known']=candidate['whole_activity_known_value_ROI_lower']/pair['box']['whole_activity_known_value_ROI_lower'];cases.append(pair)
output={'version':'OFFICIAL_VALUE_FROZEN_V2_RETURN_LEDGER','ref':REF,'GPU':GPU,'official_source':{'path':str(official_path),'sha256':source_hash[str(official_path)],'spreadsheet':'1gOCYBTtnxUiviDNiGwIX1vMAGRgQIyv76Nmd7ngBDF0','sheet':'道具表'},
 'valuations':{i:{'name':items.get(i,{}).get('Name',official.get(i,{}).get('name')),'gems':values.get(i),'evidence':evidence.get(i)} for i in set(list(slot_direct)+['4302','55102','55100','55101','52003','19003','11001','166006']+[x['ChangeItem'] for x in ex])},
 'unknowns':unknown_inventory,'shop_valued':valued,'shop_excluded':excluded,'exchange_optimization':exchange_meta,'slot_daily_legal_options':slot_options,'box_daily_legal_options':box_options,
 'slot_main_material_EV':slot_material_EV,'candidate_main_material_EV':slot_material_EV-slot_direct['4302']*(values['4302']-values['11004']),'box_main_material_EV':box_material_EV,'cases':cases,
 'scope':['Official snapshot values are used consistently for all known-valued slot and box items; missing values only supplemented by cited actual diamond prices.',
 '4302 uses highest-value selectable protection fluid55102×1=15000 gems; no arbitrary zero for protection fluid.',
 'Medal1-minute speedup recycling is a competing alternative to spending medals, not extra income added after spending.',
 'Slot daily tasks are correlated with medals: exact joint expectation is bounded by daily0..175, not assumed independent. Random primary and finite exchange use full payout distributions.',
 'Budgets select maximum entry quantity under actual legal sequential daily prefixes; this is an executable path, not a claim of globally maximum whole-activity utility.',
 'Known-value lower bounds exclude unknown shop items by choosing not to buy them; excluded items are not claimed worthless. All cosmetics and rank outcomes remain separately listed.',
 'Same-budget comparison uses current box10-day and slot7-day windows, the actual current Chain719 bonus300medals+5tokens and all reached stages; no stale paths.',
 'Rank contested rewards and optional wine purchases are separate; their unknown player-specific attainment cannot be guaranteed in the main-loop return.',
 'The ROI range is a known-valued subset with a daily-task bound, not a finite bound on full unknown item values.'],
 'optional_wine':{'max_paid_USD':139.93,'base_wine':70,'coupon_extra_wine':10,'direct_gems':70000,'VIP_2022':700,'known_value_all_with_coupon':70*values['7002']+10*values['7002']+70000+700*values['2022'],
  'same_day_prerequisite_USD':284.94,'incremental_wine_USD':19.99,'not_added_to_coin_only_main_budgets':True},
 'all_declared_source_cap_with_wine':{'cash':3584.26,'direct_gems':1961250},'source_sha256':source_hash}
(E/'整活动价值复核.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def mdt(headers,rows):return '| '+' | '.join(headers)+' |\n|'+ '|'.join(['---']*len(headers))+'|\n'+''.join('| '+' | '.join(map(str,r))+' |\n' for r in rows)
md='# 整活动价值复核：当前版、最小修正候选、福箱\n\n'
md+='> 本报告供主对话裁定4302投放是否过高。只计算，不改配置；当前版冻结`'+REF+'`。\n\n'
md+='## 判断\n\n'
md+='**当前版的已核材料路线回报显著高于福箱同预算有效路线；最小候选在所有五档中，即使把老虎机日常奖励取满175勋章，仍低于福箱同策略已核回报。** 这是下述具体路线的比较，不是全活动全物品效用或全局最优的证明。\n\n'
md+='规则固定为：不兑换通用技能碎片（55000）和幸运家具木匣（154002），两者购买数量为0，**没有把未知单价设成0**；皮肤、头像框、互动道具与榜奖外显单列，不纳入材料钻值。有限商店在已核价商品中作整数最优，剩余勋章每枚回收1分钟通用加速（11001）×1；已花勋章不再回收。\n\n'
md+=mdt(['预算$','老虎机实付$','福箱实付$','当前材料路线ROI下界','候选材料路线ROI范围','福箱材料路线ROI','候选最大/福箱'],[(x['budget'],x['slot']['spend_path']['cash'],x['box']['spend_path']['cash'],f'{x["slot"]["whole_activity_known_value_ROI_lower"]:.4f}',f'{x["slot_candidate_4302_to_11004"]["whole_activity_known_value_ROI_lower"]:.4f}～{x["slot_candidate_4302_to_11004"]["whole_activity_known_value_subset_ROI_upper"]:.4f}',f'{x["box"]["whole_activity_known_value_ROI_lower"]:.4f}',f'{x["slot_candidate_4302_to_11004"]["whole_activity_known_value_subset_ROI_upper"]/x["box"]["whole_activity_known_value_ROI_lower"]:.4f}') for x in cases])
md+='\nROI统一为`材料钻值 / (实际美元支出×500)`，含礼包直给钻石、VIP点道具2022、主池全部材料、阶段奖励、最优有限兑换及剩余回收。未用入场币100钻名义值重复计值。老虎机日常与主池相关，表中范围按日常0～175勋章严格夹住；候选上界依然低于福箱已核路线下界，所以这个方向性结论不依赖独立假设。\n\n'
md+='## 关键单价及证据\n\n'
md+='官方完整缓存：`'+str(official_path)+'`，SHA256 `'+source_hash[str(official_path)]+'`，对应同一份GSheet道具表；ID由浮点整数化后匹配，禁止因float ID漏行。\n\n'
md+=mdt(['道具','单价（钻）','出处'],[
 ['万能传奇信物（52003）×1',5000,'道具表943行'],['传奇技能书（19003）×1',1000,'道具表708行'],
 ['1小时通用加速（11004）×1',800,'道具表530行'],['1分钟通用加速（11001）×1',13.3333,'道具表527行'],
 ['100 VIP点数（2022）×1',200,'道具表146行'],['异国美酒（7002）×1',3000,'道具表231行'],
 ['高级木板（55100）×1',300,'ShopItem30021：钻石1002买1个'],['神秘金属（55101）×1',600,'ShopItem30023：钻石1002买1个'],
 ['保护液（55102）×1',15000,'ShopItem1000041：IsOn/Open=1，15000钻买1个'],
 ['养成材料自选宝箱（4302）×1',15000,'UseEffect20→Reward1506六选一，取保护液最高值'],
 ['幸运英雄装备宝箱（166006）×1',2931.2,'Reward1503：传奇96/史诗1024/无暇8880权重，官方单件35000/8000/2000'],
 ['感恩鉴赏宝箱·蓝（230012）×1',80,'ShopItem1603005；有鉴赏家权益时1602001为40'],
 ['感恩鉴赏宝箱·紫（230013）×1',400,'ShopItem1603006；有鉴赏家权益时1602002为200'],
 ['硬木板（1015）/冒险阅历（1008）×1',.03,'官方道具表15/9行；本次不混用促销价']])
md+='\n4302可选物全部现算：\n\n'
md+=mdt(['可选道具','数量','单价钻','总钻值'],[(x['name']+'（'+x['item']+'）',x['qty'],x['unit'],x['total']) for x in choice_values])
md+='\n`15000 > 6000/6000/5000/3200/1000`，所以不能继续用旧摘录中4302=3200或估6000。保护液的15000是实际开放钻石行，既不是同类插值，也不是用本活动ROI反推。\n\n'
md+='## 当前版与最小候选改动\n\n'
md+='候选仅将symbol3双相同/三相同的养成材料自选宝箱（4302）×1/×2改成1小时通用加速（11004）×1/×2。216联合权重、勋章、技能书、信物、皮肤、商店价格、每日及礼包完全不变。\n\n'
md+=mdt(['主池每消耗1币','当前版钻EV','候选钻EV'],[['传奇技能书（19003）×0.054',54,54],['万能传奇信物（52003）×0.026995',134.975,134.975],['4302×0.038995 或11004×0.038995',584.925,31.196],['主池材料合计（不含勋章兑换）',773.9,220.171]])
md+='\n每币材料差553.729钻。当前版技能书/信物/自选箱与勋章是互斥结果，按联合池各自概率乘数量求和；勋章只在后续兑换/回收时赋值，不重复计。\n\n'
md+='## 各渠道拆账\n\n'
for pair in cases:
 md+='### 预算$'+str(pair['budget'])+'\n\n'
 md+=mdt(['路线','耗币/开箱','礼包钻值（含VIP）','主池材料钻值','阶段材料钻值','有限兑换/回收期望钻值','外显/未知另列'],[(name,x['opens_or_consumed'],round(x['known_direct_package_value'],3),round(x['main_known_material_total'],3),round(x['stage_known_value'],3),f'{x["finite_optimal_exchange_known_EV_lower"]:.3f}～{x["finite_optimal_exchange_known_EV_with_max_daily_upper"]:.3f}',str({**x['unvalued_stage'],**x['pool_external_expected_items']})) for name,x in [('老虎机当前',pair['slot']),('老虎机候选',pair['slot_candidate_4302_to_11004']),('福箱',pair['box'])]])
 md+='\n主池完整实物期望：\n\n'
 md+=mdt(['路线','实物期望（不含勋章）'],[(name,'；'.join(items.get(i,{}).get('Name',i)+'（'+i+'）×'+str(round(q,6)) for i,q in x['main_physical_expected'].items())) for name,x in [('老虎机当前',pair['slot']),('老虎机候选',pair['slot_candidate_4302_to_11004']),('福箱',pair['box'])]])
 md+='\n以主池+固定阶段勋章的均值向下取整余额展示最优已核兑换（只是单余额例子；表内期望由完整随机余额分布计算，未把“均值代入”当期望）：\n\n'
 a=pair['slot']['optimal_known_exchange_at_floor_mean_medals']
 md+=mdt(['道具','实得数量','花勋章','钻值'],[(z['name']+'（'+z['item']+'）',z['total_items'],z['total_cost'],round(z['total_value'],3)) for z in a['purchases']]+[['1分钟通用加速（11001）回收',a['recycled_medals'],a['recycled_medals'],round(a['recycle_value'],3)]])
 md+='\n'
md+='## 有限兑换的数学口径\n\n'
md+='令`r=13.3333钻/勋章`，商品i成本c、价值v、限购L。`F(m)=m×r + max Σ[nᵢ×(vᵢ-cᵢ×r)]`，约束`Σnᵢcᵢ≤m，0≤nᵢ≤Lᵢ`。用二进制拆分的有界整数背包逐余额求解；超过全部正收益商品总价后增益饱和，多余勋章只回收。对完整主池余额分布求`E[F(M)]`，没有把全部商品独立最大值相加。\n\n'
md+='福箱按现役10天、老虎机7天分别枚举每天合法链式前缀，在预算内选最大可用入场量并保留真实全部礼包附件；不是声称全局最大效用采购。福箱$200预算路径1010开箱，跨过1000抽额外1600勋章，因此不能套旧7天992抽对照；$1994.58预算的合法最大开箱路径实付$1949.49，余$45.09未花，不能假装全部已付。当前719首个99.99档附300勋章+5信物，在实际到达该节点的路径全部计入。\n\n'
md+='## 未知项及边界\n\n'
md+='- 通用技能碎片（55000）×最多100、幸运家具木匣（154002）×最多1：官方价空，已核钻石商店、钻石兑换与黑市未找到可用钻锚；家具箱Reward1505的21件家具官方也都为空。本路线购买数量为0，明确不把其单价写0。\n- 头像框、万能互动信物、普通/私密/至尊皮肤和排名称号均按实际数量另列，不伪造钻价；无法用本表证明未知全局最优上限。\n- 鉴赏家半价改变蓝/紫藏品箱替代购价，本表采用公开无权益价80/400，并在证据中列明半价40/200，不能混进其它道具一本账。\n- 榜奖是竞争性结果，未保证进前20；日常用0～175夹界，不把它与余额错误独立化。\n- 可选美酒七天增购$139.93，直钻70000、2022×700、美酒基础70+券额外10，合已核价值450000钻；这属于额外现金分母，不塞进上述主币预算。末尾美酒当天仍先买满主链284.94再花19.99。\n- 本期全部已列渠道含美酒总现金正常上界3584.26、直钻1961250；旧3444.33/1891250仅覆盖币渠道，不能当全活动总上界。\n\n'
md+='机器证据：《整活动价值复核.json》含每件单价出处、完整礼包路径/奖励、逐档商店值、主池期望、阶段、余额分布误差、公式及输入SHA；《官方完整道具价值摘录.json》保留全表值。脚本`tools/calculate_numeric_roi_v1.py`可重跑。\n'
(E/'整活动价值复核.md').write_text(md,encoding='utf-8')
print(json.dumps({'slot_EV':slot_material_EV,'box_EV':box_material_EV,'cases':[{ 'budget':x['budget'],'slot_cash':x['slot']['spend_path']['cash'],'box_cash':x['box']['spend_path']['cash'],'slot_ROI_low':x['slot']['whole_activity_known_value_ROI_lower'],'candidate_ROI_low':x['slot_candidate_4302_to_11004']['whole_activity_known_value_ROI_lower'],'box_ROI_known':x['box']['whole_activity_known_value_ROI_lower'],'ratio':x['known_value_ROI_ratio_lower_to_box_known'],'candidate_ratio':x['candidate_known_value_ROI_ratio_lower_to_box_known']} for x in cases]},ensure_ascii=False,indent=2))
