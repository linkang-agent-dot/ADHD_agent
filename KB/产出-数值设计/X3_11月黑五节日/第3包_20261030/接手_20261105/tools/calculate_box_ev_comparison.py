"""Reuse box probability/value method with common current inputs; docs only."""
from pathlib import Path
from collections import Counter
import json,hashlib,math
import numpy as np
import calculate_coin_unit_value as c
from coin_value_sources import tab,SLOT,REF,HASH,R
O=R/'福箱期望返还_2042';O.mkdir(exist_ok=True)
OLD=json.loads((R/'单币价值_2041/单币三口径_计算结果.json').read_text(encoding='utf-8'))
slotshop=tab('ActvExchange__ActvExchange',SLOT)['3791010'];boxshop=tab('ActvExchange__ActvExchange',REF)['135710']
for x,coin in [(slotshop,'3791002'),(boxshop,'1243')]:
 assert x['NeedItem']==coin and x['ChangeItem']=='55101' and x['ChangeItemNum']=='1' and x['NeedItemNum']=='25' and x['Limit']=='100'
MEDAL=c.VAL['55101']/25;assert MEDAL==24

def value(direct,pm):
 known={i:{'name':c.ITEMS.get(i,{}).get('Name',i),'quantity':q,'unit_gems':c.VAL.get(i),'contribution_gems':q*c.VAL[i] if i in c.VAL else None} for i,q in direct.items()}
 base=sum(x['contribution_gems'] for x in known.values() if x['contribution_gems'] is not None);m=float(pm@np.arange(len(pm)));ev=base+m*MEDAL
 return {'direct_items':known,'direct_gems':base,'medals':m,'medal_unit_gems':MEDAL,'medal_contribution_gems':m*MEDAL,'EV_gems':ev,'EV_USD':ev/c.GPU}
sd,sp,sm=c.pool_slot();bd,bp,bm=c.pool_box();sv=value(sd,sp);bv=value(bd,bp)
pool=[x for x in tab('ActvSlotMachineReward__ActvSlotMachineReward',SLOT).values() if x['Group']=='103791']
material=[next(iter(c.reward(x['RewardID'],SLOT))) not in ['3791002','3791003'] for x in pool]
total=sum(int(x['Weight']) for x in pool);pd=sum(int(x['Weight']) for x,b in zip(pool,material) if b)/total
target=bv['EV_gems'];lam=(target*(1-pd)-sv['medal_contribution_gems'])/(sv['direct_gems']-target*pd)
raw=np.array([int(x['Weight'])*(lam if b else 1) for x,b in zip(pool,material)]);scaled=raw/raw.sum()*total;ww=np.floor(scaled).astype(int)
for j in np.argsort(-(scaled-ww),kind='stable')[:total-ww.sum()]:ww[j]+=1
assert ww.sum()==total and min(ww)>0
nd=Counter();npmed=np.zeros_like(sp);chest=np.zeros(21);chest[[5,10,20]]=[.7,.25,.05];detail=[]
for x,w in zip(pool,ww):
 goods=c.reward(x['RewardID'],SLOT);i,q=next(iter(goods.items()));q=int(q);p=w/total
 if i=='3791002':npmed[q]+=p
 elif i=='3791003':
  z=np.array([1.])
  for _ in range(q):z=np.convolve(z,chest)
  npmed[:len(z)]+=z*p
 else:nd[i]+=q*p;npmed[0]+=p
 detail.append({'row':x['ID'],'reward':x['RewardID'],'item':i,'quantity':q,'weight_before':int(x['Weight']),'weight_candidate':int(w)})
assert abs(npmed.sum()-1)<1e-10
candidate=value(nd,npmed);offers,unknown=c.offers('103791','3791002',SLOT);f,meta=c.exchange(offers)
feasible=[]
for n in [1,2500,4000]:
 p,err=c.power(npmed,n);ev=(candidate['direct_gems']*n+float(p@f(np.arange(len(p)))))/c.GPU/n
 original=next(x for x in OLD['games']['slot']['returns'] if x['entries']==n);box=next(x for x in OLD['games']['box']['returns'] if x['entries']==n)
 feasible.append({'entries':n,'slot_before_USD_per_entry':original['known_feasible_USD_per_entry'],'box_USD_per_entry':box['known_feasible_USD_per_entry'],'slot_candidate_USD_per_entry':ev,'candidate_vs_box_fraction':ev/box['known_feasible_USD_per_entry']-1,'FFT_negative_mass_clipped':err})
basechain=OLD['slot_chain_baseline']['legal_prefixes'][-2];boxchain=OLD['box_chain']['legal_prefixes'][-1]
acq=[('同价首档／已推基座',sd,25/4.99,'slot_base'),('同价首档／推荐草案',sd,20/4.99,'slot_recommended'),('同价首档／福箱',bd,20/4.99,'box_regular'),('全链含免费／基座（无酒）',sd,basechain['entry']/(basechain['cents']/100),'slot_base_chain'),('全链含免费／推荐（无酒）',sd,1141/284.94,'slot_recommended_chain'),('全链含免费／黑五福箱',bd,boxchain['entry']/(boxchain['cents']/100),'box_chain'),('全来源样本／黑五福箱',bd,4578/714.88,'box_declared_sources')]
for iid in ['5304403','5304405']:
 a=OLD['procurement']['A']['skin_costs'][iid]['all_standard'];acq.append(('全来源最低取皮路径／推荐'+iid,sd,1/a['cash_per_available_coin_aggregate'],'slot_recommended_all_'+iid))
costs=[]
for title,d,per,code in acq:
 ev=sv if d is sd else bv;costs.append({'code':code,'title':title,'entries_per_USD':per,'USD_per_entry':1/per,'EV_USD_common24':ev['EV_USD'],'pool_return_ratio_common24':ev['EV_USD']*per})
# Alternative only: supply +10% vs current recommendation. Same cumulative/BP.
paid=c.procurement();p={**c.PLANS['A'],'ratio':.88};supply={i:c.cost_stats(p,g,paid) for i,g in zip(['5304403','5304405'],[2500,4000])}
out={'method':'福箱既有算法：概率归一×实物量×同价；勋章取金属档反推24钻共同标尺；实际整数库存另算','scope':'仅讨论测算，不改配置；24钻标尺EV不等于无限可兑现价值；皮肤/阶段/BP另列','slot_ref':SLOT,'reference_ref':REF,'GPU':c.GPU,'medal_anchor':{'item':'55101','unit_gems':c.VAL['55101'],'slot_row':'3791010','box_row':'135710','price_medals':25,'limit_each':100,'medal_gems':MEDAL},'slot':sv,'box':bv,'difference':{'gems':sv['EV_gems']-bv['EV_gems'],'USD':sv['EV_USD']-bv['EV_USD'],'slot_vs_box_fraction':sv['EV_gems']/bv['EV_gems']-1,'needed_EV_raise_fraction':bv['EV_gems']/sv['EV_gems']-1},'acquisition_and_return':costs,'alignment_candidate':{'knob':'仅所有直接材料结果权重统一乘系数，再全池归一/最大余数整数到1000000；勋章与宝箱组内相对权重不变','material_weight_multiplier_before_normalization':lam,'material_probability_before':pd,'material_weight_before':round(pd*total),'material_weight_candidate':sum(w for w,b in zip(ww,material) if b).item(),'target_gems_common24':target,'actual':candidate,'gap_gems_after_rounding':candidate['EV_gems']-target,'normal_entry_supply_changed':False,'skin_gates_changed':False,'rows':detail,'actual_finite_shop_sensitivity':feasible},'alternative_supply_plus10pct':{'baseline_ratio':.8,'candidate_ratio':.88,'paid_counts_recommended':[20,40,80,200,400],'paid_counts_candidate':[22,44,88,220,440],'skin_costs':supply},'legacy':{'chain711_record':{'regular_entries_per_USD':4.01,'full_chain_entries_per_USD':5.01,'package_ROI':4.25,'full_chain_USD':184.95,'full_chain_keys':926,'total_nominal_gems':393250},'current711_readback':{'USD':284.94,'keys':1401,'entries_per_USD':1401/284.94,'nominal_gems':607625,'nominal_ROI':607625/(284.94*500)},'notes':['4.25由钥匙名义125钻+搭售钻/VIP等构成，不是本次奖池期望返还率','旧box_roi_pure_item.py的GPU1000/BASE仅作算法溯源，本表统一当前官方面值和GPU500','旧脚本未含Product固定1，新模型按源码补齐；整数/限购按已有E[f(M)]而非兑期望余额']},'source_sha256':HASH}
out['alignment_candidate']['knob']='三类直接材料结果原权重统一乘系数，其余原权重不变，再全池归一/最大余数整数到1000000；整数化前保持组内比例，取整后有舍入微差，以最终216行为准'
current711=c.chain('711','1226',REF);full711=current711['legal_prefixes'][-1]
out['legacy']['current711_readback']={'USD':full711['cents']/100,'keys':full711['entry'],'entries_per_USD':full711['entry']/(full711['cents']/100),'chain':current711,'official_tool_one_copy_output':{'USD':284.94,'keys':1401,'not_full_UI_chain':True,'reason':'官方横比工具按PackList各档只展开一次，未乘211118的BuyCount5；不可作为当前完整链'}}
out['legacy']['notes'].append('当前711与719完整UI链均684.90美元/3001入场物；官方工具284.94/1401为各档仅一份输出，非买满前档的完整链')
(O/'福箱对老虎机_期望返还测算.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:out[k] for k in ['difference','acquisition_and_return']},ensure_ascii=False));print('lambda',lam,'material_weights',pd*total,out['alignment_candidate']['material_weight_candidate'],'candidateEV',candidate['EV_gems'],'finite',feasible,'supply_skins',{i:s['mean_perfect_information_cost'] for i,s in supply.items()})
