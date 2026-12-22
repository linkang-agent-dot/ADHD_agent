"""2026-11-05 14:39 user price/channel decision. KB output only, no configuration writes."""
from pathlib import Path
from collections import Counter,defaultdict
import ast,csv,hashlib,io,json,math,subprocess
import numpy as np
R=Path(__file__).resolve().parents[1];E=R/'整体数值_用户口径_1439_证据';E.mkdir(exist_ok=True)
OLD=R.parent/'老虎机正式数值_20261104/福箱对齐_v2';WT=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
base=json.loads((R/'整体数值_讨论稿_证据/计算扩展.json').read_text(encoding='utf-8'));v=base['base_v1'];sources={}
def read(p):
 raw=p.read_bytes();sources[str(p)]=hashlib.sha256(raw).hexdigest();return raw
bundle=json.loads(read(OLD/'source_bundle.json'));T=bundle['tables'];items={x['ID']:x for x in T['Item__Item.tsv']}
def current_table(name):
 a=list(csv.reader(io.StringIO(read(WT/'gdconfig/tsv'/name).decode('utf-8-sig')),delimiter='\t'));h=next(i for i,x in enumerate(a) if x and x[0]=='ID')
 return [dict(zip(a[h],x)) for x in a[h+1:] if x and x[0].isdigit()]
current_shop=current_table('ActvExchange__ActvExchange.tsv');current_items={x['ID']:x for x in current_table('Item__Item.tsv')}
reference=[x for x in T['ActvExchange__ActvExchange.tsv'] if x['ContentID']=='1357'];assert len(reference)==15
cur={x['ID']:x for x in current_shop}
for x in reference:
 for k in ['ChangeItem','ChangeItemNum','NeedItem','NeedItemNum','Limit']:assert cur[x['ID']][k]==x[k],(x['ID'],k)
items.update(current_items)
assert items['5304403']['Name']=='星夜女巫·星璃' and items['5304405']['Name']=='星夜私语·星璃'
club=next(x for x in current_table('HeroClubInteract__HeroClubInteract.tsv') if x['ID']=='44')
assert club['耳语解锁道具']==club['亲昵解锁道具']=='1230'
server_path=WT/'server/GameServer.Hotfix/PlayerMeta/HeroClub/HeroClubMeta.InteractLayer.cs'
server=read(server_path).decode('utf-8-sig');assert 'InteractLayerWhisper => 1' in server and 'InteractLayerIntimate => 2' in server
client_rel='client/Assets/Scripts/UI/Club/UIHeroClub.InteractLayer.cs';target='44ab0baacaa8875b9c6f7a45b32e8e61f51dde13'
client=subprocess.check_output(['git','-C',str(WT),'show',target+':'+client_rel]);sources['git:'+target+':'+client_rel]=hashlib.sha256(client).hexdigest()
assert b'IsSupremeFormUnlocked() ? GetLayerUnlockItemID(layer) : 0' in client
packs=v['paid_packs'];ev=v['main_ev'];unit=v['unit'];unit.update({'1015':.01,'1008':.01})
stages=[(25,{'exchange_coin':20}),(125,{'19003':1}),(250,{'exchange_coin':100}),(500,{'exchange_coin':100,'coupon':1}),
 (1000,{'19003':2}),(2000,{'exchange_coin':200}),(2500,{'5304403':1}),(3000,{'exchange_coin':300}),(4000,{'5304405':1})]
def stage(n):
 c=Counter()
 for gate,rs in stages:
  if n>=gate:c.update(rs)
 return c
assert stage(9982)=={'exchange_coin':720,'19003':3,'coupon':1,'5304403':1,'5304405':1}
shop=[]
for x in reference:
 item='5304412' if x['ID']=='135702' else x['ChangeItem']
 rare=x['ID'] in ['135702','135703'];factor=.08 if rare else 4
 price=int(round(int(x['NeedItemNum'])*factor));assert abs(price-int(x['NeedItemNum'])*factor)<1e-9
 shop.append({'source_row':x['ID'],'source_item':x['ChangeItem'],'item':item,'name':items[item]['Name'],'qty':int(x['ChangeItemNum']),
  'currency':'rare_token' if rare else 'exchange_coin','price':price,'limit':int(x['Limit']),'source_medal':int(x['NeedItemNum']),'price_ratio':factor,
  'known_unit_gems':unit.get(item),'source':x})
assert next(x for x in shop if x['item']=='5304412')['price']==80
assert next(x for x in shop if x['item']=='1230')['price']==800
assert all(x['item']!='5304411' for x in shop)
# Walk nested item rewards. A cosmetic in a box must not bypass the rank-only rule.
rw=defaultdict(list)
for x in T['Reward__Reward.tsv']:rw[x['RewardID']].append(x)
walk=[];seen=set();queue=[x['item'] for x in shop]+['4302']
while queue:
 i=queue.pop()
 if i in seen:continue
 seen.add(i);x=items.get(i,{})
 if x.get('UseEffect')=='22':assert x.get('UseParameter','').split('|')[0]!='104404',i
 if x.get('UseEffect') in ['2','20']:
  group=x.get('UseParameter','').split('|')[0];children=[r['ItemID'] for r in rw.get(group,[])]
  assert children,(i,group)
  walk.append({'item':i,'reward_group':group,'children':children});queue.extend(children)
assert '5304411' not in seen
# Exact daily expectation, reuse the frozen 216 outcomes and same sequential 14-state rules.
rows=list(csv.DictReader((R.parent/'老虎机正式数值_20261104/_216结果对照.csv').open(encoding='utf-8-sig')))
syms=[4,6,2,1,3,5];targets=[1,3,3,2,2,2];awards=[10,10,15,15,20,30]
states=[tuple(targets[:i]+[p]+[0]*(5-i)) for i in range(6) for p in range(targets[i])]+[tuple(targets)];ix={s:i for i,s in enumerate(states)}
outcomes=[([int(z) for z in x['symbols'].split(',')],int(x['weight'])/1e6) for x in rows];mats={}
for m in [1,5,10]:
 mat=np.zeros((14,14))
 for j,s in enumerate(states):
  for symbols,p in outcomes:
   z=list(s)
   for pos,symbol in enumerate(symbols):
    if symbol in symbols[:pos]:continue
    for k,(want,t) in enumerate(zip(syms,targets)):
     if want==symbol and (k==0 or z[k-1]>=targets[k-1]) and z[k]<t:z[k]=min(t,z[k]+symbols.count(symbol)*m)
   mat[j,ix[tuple(z)]]+=p
  assert abs(mat[j].sum()-1)<1e-10
 mats[m]=mat
earned=np.array([sum(a for p,t,a in zip(s,targets,awards) if p>=t) for s in states])
def daily(n,m):
 p=np.zeros(14);p[0]=1
 for _ in range(n//m):p=p@mats[m]
 for _ in range(n%m):p=p@mats[1]
 return float(p@earned)
def weekly(n,m):
 a,b=divmod(n,7);return (7-b)*daily(a,m)+b*daily(a+1,m)
def min_cost(target,days):
 maxu=sum(p['S']//25*p['daily_limit']*days for p in packs);dp=[math.inf]*(maxu+1);dp[0]=0
 for p in packs:
  step=p['S']//25
  for _ in range(days*p['daily_limit']):
   for j in range(maxu,step-1,-1):dp[j]=min(dp[j],dp[j-step]+p['cents'])
 lo=max(0,math.ceil((target-days)/25));best=min(dp[lo:],default=math.inf)
 return None if not math.isfinite(best) else best/100
# Fractional concave upper bound restricted to the shelves with transaction-value anchors.
known=[x for x in shop if x['currency']=='exchange_coin' and x['known_unit_gems'] is not None]
known.sort(key=lambda x:x['qty']*x['known_unit_gems']/x['price'],reverse=True)
def valued_shop_upper(coin):
 total=0.;alloc=[]
 for x in known:
  q=min(x['limit'],coin/x['price']);coin-=q*x['price'];value=q*x['qty']*x['known_unit_gems'];total+=value
  alloc.append({'source_row':x['source_row'],'item':x['item'],'qty_fractional_upper':q*x['qty'],'gems':value})
 return total+coin,alloc
N=100000;SEED=14393791;rng=np.random.default_rng(SEED)
definitions=[('免费',0,None,0),('小额预算',4.99,0,1),('中额预算',49.99,3,1),('199.96美元预算',199.96,3,4),
 ('299.97美元预算',299.97,4,3),('399.96美元预算',399.96,4,4),('普通皮肤目标',499.95,4,5),
 ('599.94美元预算',599.94,4,6),('私密皮肤目标',799.92,4,8),('全货架满购',1994.58,-1,1)]
scenarios=[]
for label,cash,pidx,count in definitions:
 if pidx is None:n=7;gems=vip=0
 elif pidx==-1:n=9982;gems=997500;vip=9975*200
 else:n=packs[pidx]['S']*count+7;gems=packs[pidx]['gems']*count;vip=packs[pidx]['vip']*count*200
 st=stage(n);e_mean=n*ev['COIN']+st['exchange_coin']+weekly(n,1);e_upper=n*ev['COIN']+st['exchange_coin']+700;h_mean=n*ev['CORE']
 direct=n*sum(ev[i]*unit[i] for i in ['19003','4302','52003'])+st['19003']*500
 evalue,allocation=valued_shop_upper(e_upper);valuation=direct+gems+evalue+h_mean
 evalue_x1,_=valued_shop_upper(e_mean);valuation_x1=direct+gems+evalue_x1+h_mean
 by={}
 for m in [1,5,10]:
  q,rem=divmod(n,m);h=(rng.multinomial(q,[.688005,.241995,.07],size=N)@np.array([0,1,3]))*m
  if rem:h+=rng.multinomial(rem,[.688005,.241995,.07],size=N)@np.array([0,1,3])
  frame=h>=80;tokens=np.minimum(3,np.maximum(0,(h-frame*80)//800));remain=h-frame*80-tokens*800
  by[str(m)]={'frame_probability':float(frame.mean()),'interaction_expected':float(tokens.mean()),'interaction_p_atleast1':float((tokens>=1).mean()),'interaction_p_atleast2':float((tokens>=2).mean()),'interaction_p_all3':float((tokens>=3).mean()),'H_p10_p50_p90':np.quantile(h,[.1,.5,.9]).tolist(),'remaining_H_mean':float(remain.mean()),'daily_exchange_coin_mean':weekly(n,m)}
 scenarios.append({'label':label,'cash':cash,'S':n,'stages':dict(st),'base_guaranteed':n>=2500,'private_guaranteed':n>=4000,'supreme_guaranteed':False,'rank_qualified':n>=2500,
 'rank_points':n,'E_mean_x1':e_mean,'E_mean_daily_max_upper':e_upper,'H_mean':h_mean,'main_expected':{i:n*x for i,x in ev.items()},
 'books_incl_stage':n*ev['19003']+st['19003'],'direct_gems':gems,'VIP_gems':vip,'known_route_valuation_gems_upper_incl_vip':valuation+vip,
 'known_route_roi_upper_incl_vip':None if not cash else (valuation+vip)/(cash*500),'known_route_roi_upper_excl_vip':None if not cash else valuation/(cash*500),
 'known_route_roi_upper_x1_incl_vip':None if not cash else (valuation_x1+vip)/(cash*500),'known_route_roi_upper_x1_excl_vip':None if not cash else valuation_x1/(cash*500),
 'E_known_shelf_fractional_allocation':allocation,'by_multiplier':by,'all_boxes_to_speed_hours_mean':n*ev['4302']*4,'all_boxes_to_wood_mean':n*ev['4302']*20,'all_boxes_to_metal_mean':n*ev['4302']*10})
costs={'ordinary_fixed':{'item':'5304403','threshold':2500,'minimum_7day':min_cost(2500,7),'five99_policy_expected':499.95,'P50':499.95,'P90':499.95},
 'private_fixed':{'item':'5304405','threshold':4000,'minimum_7day':min_cost(4000,7),'eight99_policy_expected':799.92,'P50':799.92,'P90':799.92}}
late=[{'days':d,'capacity':1426*d,'ordinary_min':min_cost(2500,d),'private_min':min_cost(4000,d)} for d in range(1,8)]
# Same-budget box medal distribution; explicit fixed product + random result + stage + purchased extras.
box=json.loads(read(OLD/'福箱完整材料账.json'));facts=box['facts']['1521'];box_cases=[];boxrng=np.random.default_rng(SEED+1)
for c in box['cases']:
 if c.get('cid')!='1521' or 'sequential' not in c.get('route',''):continue
 # Main route only; omit companion recharge/daily variants here.
 if c.get('recharge_tasks') or c.get('daily_days'):continue
 n=c['opens'];st_medals=sum(s['items'].get('1243',0) for s in facts['stages'] if n>=int(s['NeedTime']))
 raw=c.get('raw_supply',{});extra=raw.get('1243',0)
 med=boxrng.multinomial(n,[500/111112,11111/111112,1-11611/111112],size=N)@np.array([500,10,0])+n+st_medals+extra
 box_cases.append({'cash':c['spent_usd'],'opens':n,'fixed_stage_medals':st_medals,'paid_medals':extra,'medals_mean':float(med.mean()),'p10_p50_p90':np.quantile(med,[.1,.5,.9]).tolist(),'frame_1000_probability':float((med>=1000).mean()),'frame_then_interaction1_11000_probability':float((med>=11000).mean()),'source_case_mean':c['medals_mean']})
assert len(box_cases)==3,len(box_cases)
ratios=[]
for s,c in zip([scenarios[2],scenarios[3],scenarios[7]],box_cases):
 ratios.append({'slot_cash':s['cash'],'box_cash':c['cash'],'ordinary_coin_per_medal_mean':s['E_mean_x1']/c['medals_mean'],'rare_token_per_medal_mean':s['H_mean']/c['medals_mean'],
 'relative_E_purchasing_power_with4x_prices':s['E_mean_x1']/4/c['medals_mean'],'relative_H_purchasing_power_with008x_prices':s['H_mean']/.08/c['medals_mean']})
# Structural output caps; unknown-value shelves are kept as physical inventory, never valued at zero.
cap={'paid_USD':1994.58,'paid_S':9975,'free_S':7,'total_S':9982,'stage_exchange_coin':720,'stage_books':3,'fixed_H':0,'base_each_max':1,'private_each_max':1,'frame_max':1,'interaction_max':3,'supreme_nonrank_max':0,'supreme_rank_max_per_cross_group':20,'rank_tokens_per_cross_group':141,
 'separate_books_hard_bound':9982*3+3+300,'separate_universal_tokens_hard_bound':9982*2+105+20,'direct_gems_max':997500,
 'known_shelf_cost_total':sum(x['price']*x['limit'] for x in known),'known_shelf_value_total':sum(x['qty']*x['known_unit_gems']*x['limit'] for x in known)}
for p in [R/'整体数值_讨论稿_证据/计算扩展.json',R.parent/'老虎机正式数值_20261104/_216结果对照.csv']:read(p)
result={'version':'USER_DECISION_20261105_1439_DOCUMENT_ONLY','user_fixed':['普通皮肤约500美元','私密5304405约800美元','至尊皮肤只走排行榜','头像框参考福箱','必须有互动道具','兑换逐档参考福箱'],
 'GPU':500,'source_cfg_commit':bundle['cfg_commit'],'WT_content_target':target,'items':{k:{'name':x.get('Name'),'desc':x.get('Desc'),'effect':x.get('UseEffect'),'parameter':x.get('UseParameter')} for k,x in items.items() if k in set([z['item'] for z in shop]+['5304403','5304405','5304411','82046','82047','82048','3791001','4302','11004','55102','7002','1002','2022','1242','1243','5304712'])},
 'packs':packs,'groups':v['groups'],'main_ev':ev,'stages':stages,'shop':shop,'costs':costs,'late_entry':late,'scenarios':scenarios,'box_reference':{'ao':facts['ao'],'crafting':facts['crafting'],'exchange_ao':next(x for x in T['ActvOnline__ActvOnline.tsv'] if x['ID']=='101357'),'rows':reference,'ranks':facts['ranks'],'cases':box_cases},
 'shop_currency_ratio_basis':ratios,'nested_reward_audit':walk,'club_interaction':{'config_row':club,'whisper_count':1,'intimate_count':2,'both_count':3,'supreme_UI_gate':True,'private_104405_own_interact_row_exists':False,'not_runtime_verified':True},
 'rank_proposal':{'scope':'本期活动跨服组内世界榜','top_supreme':20,'qualify_points':2500,'score_by_result':[1,1,1],'supreme_item':'5304411','points_equal_consumed_S':True,'formal_cfg_id':'候选103791，须核跨服类型与新榜归属'},
 'cap':cap,'history_ARPC':base['history_ARPC'],'special3735':base['special3735'],'sample_count':N,'seed':SEED,'source_sha256':sources,
 'valuation_boundary':'只对已锚定物品货架给分数松弛上界；新增未估值货架必须列实物，不把本值称为全商店/全活动总价值上界。H/头像框/互动/皮肤不估钻；未花H按1钻补偿仅为上界。'}
(E/'计算结果.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(E/'福箱逐档对标.json').write_text(json.dumps(shop,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'costs':costs,'ratio_basis':ratios,'box_cases':box_cases,'cap':cap,'scenario_summary':[{k:s[k] for k in ['label','cash','S','E_mean_x1','H_mean','known_route_roi_upper_incl_vip']} for s in scenarios]},ensure_ascii=False,indent=2))
