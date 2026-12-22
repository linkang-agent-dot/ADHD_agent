"""Shop breadth, finite capacity and comparable purchase routes; never write config."""
from pathlib import Path
from collections import Counter,defaultdict
import ast,csv,hashlib,io,json,subprocess
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'兑换丰富度补充';O.mkdir(exist_ok=True)
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');hashes={};cache={}
tip=subprocess.check_output(['git','-C',str(W),'rev-parse','origin/dev_festival']).decode().strip()
def table(n,source=False):
 key=(n,source)
 if key not in cache:
  p='gdconfig/tsv/'+n+'.tsv';b=subprocess.check_output(['git','-C',str(W),'show',tip+':'+p]) if source else (W/p).read_bytes()
  hashes[(tip+':' if source else 'WT:')+p]=hashlib.sha256(b).hexdigest()
  rows=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));cache[key]=[dict(zip(rows[5],r)) for r in rows[6:] if r and r[0]]
 return cache[key]
model=json.loads((E/'数值重算/计算结果.json').read_text(encoding='utf-8'))
roi=json.loads((E/'整活动价值复核/整活动价值复核.json').read_text(encoding='utf-8'))
items={x['ID']:x for x in table('Item__Item')};offers=[x for x in table('ActvExchange__ActvExchange') if x['ContentID']=='103791']
box_offers=[x for x in table('ActvExchange__ActvExchange',True) if x['ContentID']=='1357']
assert len(offers)==21 and len(box_offers)==15
finite=[x for x in offers if int(x['Limit'])>0];sink=next(x for x in offers if x['ID']=='3791016')
base=[x for x in finite if 3791001<=int(x['ID'])<=3791015]
returns=[x for x in finite if 3791017<=int(x['ID'])<=3791021]
return_depth=sum(int(x['NeedItemNum'])*int(x['Limit']) for x in returns)
assert len(finite)==20 and len(base)==15 and len(returns)==5 and return_depth==31650
assert sink['Limit']=='0' and sink['NeedItemNum']==sink['ChangeItemNum']=='1' and sink['ChangeItem']=='11001'
depth=sum(int(x['NeedItemNum'])*int(x['Limit']) for x in finite)
box_depth=sum(int(x['NeedItemNum'])*int(x['Limit']) for x in box_offers)
assert box_depth==120848 and depth==152498
source_match=[]
for a,b in zip(sorted(box_offers,key=lambda x:int(x['ID'])),sorted(base,key=lambda x:int(x['ID']))):
 fields=['ChangeItemNum','NeedItemNum','Limit','Sort','Label','RefreshType','DiscountCoupon','ShowType','ShowValue','ItemType']
 assert all(a[k]==b[k] for k in fields),(a['ID'],b['ID'])
 assert b['ChangeItem']==('5304412' if a['ChangeItem']=='5304712' else a['ChangeItem'])
 source_match.append({'box':a['ID'],'slot':b['ID'],'same_price_qty_limit_sort':True})
rw={}
def reward(group,source):
 if source not in rw:
  rw[source]=defaultdict(list)
  for x in table('Reward__Reward',source):rw[source][x['RewardID']].append(x)
 rows=rw[source][str(group)];out=Counter();weight=sum(int(x['DropPara']) for x in rows if x['DropType']=='2')
 for x in rows:
  p=int(x['DropPara'])/(weight if x['DropType']=='2' else 10000);q=(int(x['MinNum'])+int(x['MaxNum'] or x['MinNum']))/2
  if x['ItemType']=='1':out[x['ItemID']]+=p*q
  elif x['ItemType']=='3':out.update({i:z*p*q for i,z in reward(x['ItemID'],source).items()})
 return out
def options(cid,entry,source):
 packs={x['ID']:x for x in table('Pack__Pack',source)};prices={x['Id']:int(x['Dollar']) for x in table('Pack__PackPrice',source)}
 chain=next(x for x in table('Pack__ChainPack',source) if x['ID']==cid);inv=Counter();cash=0;result=[]
 for pid in chain['PackList'].split('|'):
  p=packs[pid];goods=reward(p['Content'],source)
  if goods.get('7002'):break
  for _ in range(int(p['BuyCount'])):
   inv.update(goods);cash+=prices[p['Price']] if p['Price'] else 0
   result.append({'cash_cents':cash,'inventory':dict(inv),'entry':int(inv[entry])})
 return [x for x in result if not any(y['cash_cents']<=x['cash_cents'] and y['entry']>x['entry'] for y in result)]
# Reuse the tested legal-prefix optimizer without executing its module's writer.
tree=ast.parse((R/'tools/calculate_numeric_roi_v1.py').read_text(encoding='utf-8'))
fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='procurement');scope={'Counter':Counter}
exec(compile(ast.Module(body=[fn],type_ignores=[]),'<existing legal-prefix procurement>','exec'),scope);procure=scope['procurement']
so=options('3791','3791001',False);bo=options('719','1242',True)
assert so==roi['slot_daily_legal_options'] and bo==roi['box_daily_legal_options'],'Relevant current source packages changed: recompute base ROI before publication'
craft=next(x for x in table('ActvCrafting__ActvCrafting',True) if x['ID']=='1521');assert craft['Product']=='1243' and craft['ItemNum']=='1'
pool=[x for x in table('ActvCrafting__ActvCraftingReward',True) if x['Group']==craft['RewardGroup']];ws=sum(int(x['Weight']) for x in pool)
box_mean=1+sum(int(x['Weight'])*int(x['ItemNum'])/ws for x in pool if x['ItemID']=='1243')
assert abs(box_mean-4.2499640002879975)<1e-9
box_stages=[x for x in table('ActvCrafting__ActvCraftingOtherReward',True) if x['Group']==craft['OtherRewardGroup']]
scenarios={x['consumed_coins']:x for x in model['scenarios']};cases=[]
for budget in [0,5,50,200,300,500,800,1994.58]:
 a=procure(so,7,round(budget*100));b=procure(bo,10,round(budget*100));n=a['entries'];s=scenarios[n]
 stage=sum(reward(x['RewardID'],True)['1243'] for x in box_stages if b['entries']>=int(x['NeedTime']))
 bm=box_mean*b['entries']+stage+b['raw_supply'].get('1243',0)
 sm=s['medal_mean_with_stage_daily_x1']
 cases.append({'budget':budget,'slot_cash':a['cash'],'slot_entry_coins':n,'slot_expected_medals':sm,'slot_finite_depth_fraction':sm/depth,
  'slot_core_depth_fraction':sm/43600,'slot_depth_to_expected_output':depth/sm,
  'box_cash':b['cash'],'box_opens':b['entries'],'box_expected_medals':bm,'box_finite_depth_fraction':bm/box_depth,'box_depth_to_expected_output':box_depth/bm,
  'returning_card_capacity_max':return_depth,'slot_core_plus_returns_depth_fraction':sm/(43600+return_depth),
  'returning_card_mean_balance_basic_upper':min(203,int(sm//150)),
  'frame_plus_one_interaction_mean_budget_available':sm>=11000,'whole_shop_can_be_bought_out':False,'sink_remainder_capacity':'unlimited'})
categories={
 '52003':('英雄养成','传奇英雄信物'),'5304412':('外显','头像框'),'5304712':('外显','头像框'),'1230':('互动','万能互动信物'),
 '154002':('家具','家具随机箱'),'166004':('装备养成','装备箱'),'166006':('装备养成','装备箱'),'55000':('英雄养成','技能碎片'),
 '19003':('英雄养成','技能书'),'55100':('装备养成','强化材料'),'55101':('装备养成','强化材料'),
 '1015':('基础资源','基础资源'),'1008':('基础资源','基础资源'),'230012':('鉴赏养成','鉴赏宝箱'),'230013':('鉴赏养成','鉴赏宝箱'),'11001':('加速','通用加速')}
for x in returns:categories[x['ChangeItem']]=('纪念卡','七八月返场纪念卡')
v=roi['valuations'];reference=next(x for x in cases if x['budget']==500);rows=[]
for x in sorted(offers,key=lambda x:int(x['ID'])):
 k=x['ChangeItem'];q=int(x['ChangeItemNum']);cost=int(x['NeedItemNum']);limit=int(x['Limit']);value=v.get(k,{}).get('gems')
 if k=='1008' or k=='1015':value=.03
 if k=='166004':value=35000
 gem_per_medal=None if value is None else value*q/cost
 rows.append({'source_row':str(135701+int(x['ID'])-3791001) if x in base else None,'slot_row':x['ID'],'broad_category':categories[k][0],'subcategory':categories[k][1],
  'item':k,'name':items[k]['Name'],'quantity':q,'price_medals':cost,'limit':limit,'finite_stock_cost':cost*limit if limit else None,
  'unit_gems':value,'gems_per_medal':gem_per_medal,'ratio_to_recovery':None if value is None else gem_per_medal/13.3333,
  'cash_attribution_ROI_slot_budget500':None if value is None else gem_per_medal*reference['slot_expected_medals']/(reference['slot_cash']*500),
  'cash_attribution_ROI_box_budget500':None if value is None or x not in base else gem_per_medal*reference['box_expected_medals']/(reference['box_cash']*500),
  'ROI_boundary':'不是整活动ROI；以500美元预算实际路线，将全部实付按勋章均值分摊；直给钻/VIP/主池其他材料另算且不可重复加总。'})
known=tuple(x for x in base if x['ChangeItem'] not in ['5304412','1230','154002','55000'])
known_depth=sum(int(x['NeedItemNum'])*int(x['Limit']) for x in known);assert known_depth==68848
core_depth=sum(int(x['NeedItemNum'])*int(x['Limit']) for x in finite if x['ChangeItem'] in ['52003','19003','166004','166006']);assert core_depth==43600
free=model['free_with_visits']['by_multiplier']['1'];mean_max=model['caps']['all_sources_medal_expected_with_opened_boxes']
current_snapshot=json.loads((E/'review_snapshot_cards_v2.json').read_text(encoding='utf-8'))['review_commit']
output={'source_ref_current_box':tip,'slot_snapshot':current_snapshot,'finite_rows':20,'all_rows':21,'distinct_box_items':len({x['ChangeItem'] for x in box_offers}),
 'distinct_slot_items':len({x['ChangeItem'] for x in offers}),'box_broad_categories':sorted({categories[x['ChangeItem']][0] for x in box_offers}),
 'slot_broad_categories':sorted({categories[x['ChangeItem']][0] for x in offers}),'finite_depth':depth,'known_material_depth':known_depth,'core_material_depth':core_depth,
 'box_finite_depth':box_depth,'returning_cards_depth_max':return_depth,'core_plus_returns_depth_max':43600+return_depth,
 'eligible_finite_depth_range':[120848,152498],'returning_cards_depth_formula':'sum(price * activity_limit for each not-max-level card); zero if all five cards already max level',
 'full_depth':'unlimited','source_row_matches':source_match,'rows':rows,'budget_cases':cases,
 'free_with_35_successful_visits':{'expected_entry_coins':69.5,'expected_medals_x1':free['total_medal_mean'],'finite_depth_fraction':free['total_medal_mean']/depth,'conditional':'有实际完成35次拜访且领取10/20/30档；不是仅每日免费7币'},
 'max_declared_supply':{'entry_coins':16898,'cash_including_optional_wine_and_pre':3584.26,'main_medal_mean_conditioned_on_max_entries':mean_max,
  'total_expected_medals_bounds':[mean_max+180,mean_max+355],'finite_depth_fraction_bounds':[(mean_max+180)/depth,(mean_max+355)/depth],
  'physical_medal_separate_extreme_upper':676275,'unlimited_sink_minute_upper_if_no_other_exchange':676275,
  'conditions':'达到最高入场币供给且全消耗；拜访随机达最高不是无条件期望，支付/重复发奖异常不在正常上界内'},
 'source_hashes':hashes,'checks':{'all_base15_match_current_origin':True,'budget_options_equal_independently_reviewed_routes':True,'infinite_sink_value_equals_previous_recovery':True,'no_cash_ROI_for_free':True},
 'limitations':['500美元预算分摊ROI不是整活动ROI，整活动独审仍9/10、1项cannot_verify。','不限加速保证有地方花，不保证每人偏好加速；核心稀有货架限购仍需实测判断。','不增至尊、普通、私密、互动的发行限额；不改变已定价格锚和排行名额。']}
(O/'兑换丰富度与池深.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'origin':tip,'finiteRows':20,'allRows':21,'finiteDepth':depth,'returnDepth':return_depth,'knownMaterialDepth':known_depth,'coreDepth':core_depth,'budget_cases':cases},ensure_ascii=False))
