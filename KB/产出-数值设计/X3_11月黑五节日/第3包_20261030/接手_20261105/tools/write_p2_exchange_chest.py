"""Explain the exact P2 box and reconcile the already configured X3 coin box."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,hashlib,io,json,subprocess
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'P2兑换币宝箱补充';S=R.parent/'_sources';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');hashes={}
def read(p):
 b=p.read_bytes();hashes[str(p)]=hashlib.sha256(b).hexdigest();return b
def load(p):return json.loads(read(p).decode('utf-8-sig'))
def tab(n):
 a=list(csv.reader(io.StringIO(read(W/'gdconfig/tsv'/f'{n}.tsv').decode('utf-8-sig')),delimiter='\t'));return [dict(zip(a[5],x)) for x in a[6:] if x and x[0]]
items={}
for file in ['p2_slot_config_1111_rows_20261029T170913Z.json','p2_slot_config_1111_container_children_20261029T170913Z.json']:
 d=load(S/file)
 for x in d['matches']:items[int(x['values'][0])]=dict(zip(d['header'],x['values']))
box=items[111130233];contents=json.loads(box['A_MAP_category_param'])['drop'];assert contents['typ']=='single_random' and contents['num']==1
assert sum(x['wgt'] for x in contents['args'])==1000
ticket_mean=sum(x['num']*x['wgt']/1000 for x in contents['args'] if x['id']==111130223);assert abs(ticket_mean-5.4)<1e-10
d=load(S/'p2_slot_config_2188_rows_20261029T170523Z.json');weights=defaultdict(int);p2_direct=0;outcome_rows=[]
for x in d['matches']:
 f=x['fields'];weight=x['weight_from_component_21219742']
 for y in json.loads(f['A_ARR_reward']):
  if y.get('id')==111130233:weights[int(y['val'])]+=weight;outcome_rows.append({'id':f['A_INT_id'],'symbols':json.loads(f['A_ARR_symbols']),'boxes':y['val'],'weight':weight})
  if y.get('id')==111130223:p2_direct+=weight*y['val']/1000000
assert dict(weights)=={5:10000,2:25005};p2_boxes=sum(q*w/1e6 for q,w in weights.items());assert abs(p2_boxes-.10001)<1e-10
tasks=load(S/'p2_slot_config_2115_rows_20261029T170523Z.json');assert len(tasks['matches'])==15 and not any('111130233' in str(x) for x in tasks['matches'])
read(S/'gs_gacha.go')
rw=tab('Reward__Reward');pool=[x for x in tab('ActvSlotMachineReward__ActvSlotMachineReward') if x['Group']=='103791'];assert len(pool)==216 and sum(int(x['Weight']) for x in pool)==1000000
reward=defaultdict(list)
for x in rw:reward[x['RewardID']].append(x)
boxrows=reward['379701'];assert [(x['ItemID'],int(x['MinNum']),int(x['DropPara'])) for x in boxrows]==[('3791002',5,7000),('3791002',10,2500),('3791002',20,500)]
xboxweights=defaultdict(int)
for x in pool:
 for y in reward[x['RewardID']]:
  if y['ItemID']=='3791003':xboxweights[int(y['MinNum'])]+=int(x['Weight'])
assert dict(xboxweights)=={2:10000,1:25005}
xboxes=sum(q*w/1e6 for q,w in xboxweights.items());boxcoin=xboxes*7
m=load(E/'数值重算/计算结果.json');dep=load(E/'兑换丰富度补充/兑换丰富度与池深.json');snap=load(E/'review_snapshot_box_v1.json')
assert abs(xboxes-.045005)<1e-12 and abs(boxcoin-.315035)<1e-12 and abs(m['medals_EV_per_consumed_coin']-5.478445)<1e-12
def table(head,rows):return '\n|'+'|'.join(head)+'|\n|'+'|'.join('---' for _ in head)+'|\n'+''.join('|'+'|'.join(str(v).replace('|','／') for v in row)+'|\n' for row in rows)+'\n'
names={111130223:'月亮球兑换券',111130224:'机甲核心',11119797:'成长线宝箱自选2',11116304:'万能英雄碎片·橙色'}
p2rows=[[f"{names[x['id']]}（{x['id']}）×{x['num']}",x['wgt'],f"{x['wgt']/10:g}%",'箱内随机一项'] for x in contents['args']]
cases=[]
for c in dep['budget_cases']:
 n=c['slot_entry_coins'];cases.append({'budget':c['budget'],'cash':c['slot_cash'],'consumed':n,'expected_boxes':n*xboxes,'expected_coins_from_boxes':n*boxcoin,
 'total_coins_including_boxes_daily_stages':c['slot_expected_medals'],'finite_depth':152498,'finite_depth_fraction':c['slot_expected_medals']/152498})
out={'snapshot':snap['review_commit'],'base_snapshot':'a468cd57b09db3f58e2d42cd0350d6798ca99da0','p2':{'box_item':111130233,'name_source':'1111内部注释：周年庆2026老虎机-满月宝箱','name_lc':'LC_EVENT_slot_2026anni_chest_name','icon':151106629,
 'drop':contents,'outcomes':outcome_rows,'box_mean_per_consumed_token':p2_boxes,'tickets_mean_per_box':ticket_mean,'zero_ticket_probability':.42,'direct_tickets_EV':p2_direct,'total_tickets_EV':p2_direct+p2_boxes*ticket_mean,
 'show_probability_not_real_drop':'21219744展示条目arg1=10不等于主池真实3.5005%掉箱；使用21219742挂2188联合权重',
 'stages':'所取15个每日/阶段任务行未见此箱，已证实主池图案1二连/三连发箱；不据此推断P2所有活动从未另投'},
 'x3':{'box_item':3791003,'name':'星璃兑换币宝箱','currency_item':3791002,'currency_table_name':'星璃纪念勋章','same_currency_alias':'星璃兑换币',
 'reward_group':379701,'contents':[[3791002,5,.7],[3791002,10,.25],[3791002,20,.05]],'mean_coins_per_box':7,'variance_coins_per_box':13.5,
 'two_equal_box_symbols':{'reward':379202,'count':1,'probability':.025005},'three_equal_box_symbols':{'reward':379203,'count':2,'probability':.01},
 'box_mean_per_entry':xboxes,'coin_EV_from_boxes_per_entry':boxcoin,'main_coin_EV_including_boxes':5.478445,'coin_EV_box_share':boxcoin/5.478445,
 'numerical_delta':0,'new_item_count':0,'name_change_only':True,'normal_all_source_cap_box_coin_EV':16898*boxcoin,'cases':cases},'source_sha256':hashes}
(O/'P2与星璃宝箱对照.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
md='''### 参考 P2 兑换币宝箱

**用户要找的P2宝箱是满月宝箱（111130233）**，1111内部注释“周年庆2026老虎机-满月宝箱”，名称键LC_EVENT_slot_2026anni_chest_name、图标151106629。它不是月亮球券111130223本身，也不是另一种“成长线宝箱自选2”（11119797）。以下来自已冻结P2周年2026老虎机21129553的QA配置，不冒称生产实投数据。

#### P2原箱：哪层掉、开出多少

21219742挂2188共216个联合结果：宝箱图案（符号1）二连15结果合计权重25005/1000000＝**2.5005%**，给满月宝箱111130233×2；三连[1,1,1]行21880001权重10000＝**1%**，给111130233×5。掉箱结果合计**3.5005%**，每个×1转动平均**0.100010箱**。倍率1/5/10按同一结果乘数量，不是多次独立转动。

`gs_gacha.go:77`按dropCfg.Reward与倍率生成奖励、`:89～92`扣费后AddAssets，说明主奖池发的是宝箱Item；箱内内容由1111.A_MAP_category_param.drop的single_random/num1决定，每箱只随机出下表一项。配置UseNow=0；本轮未操作P2实机，不把配置追链当成P2运行录像。

'''+table(['P2实际箱内物品','权重 / 总1000','概率','一次开箱'],p2rows)+f'''
开出券的总概率58%，另外42%是其它奖励、当次券数为0。单箱券期望**5.4张**，不能说保底5.4。主池直接券12/32/80张的期望{p2_direct:.6f}，加箱内券0.100010×5.4＝0.540054，合计**{p2_direct+p2_boxes*ticket_mean:.6f}张/转**；不能再重复加整箱价值。每日六档券另算5/10/15/20/20/23，共93；已取得本活动15个任务/阶段行未见另发此箱。

注意21219744是展示概率配置，宝箱条目arg1=10不能当作真实10%掉箱；真实概率以上述联合结果为准。P2的A_FLT_value1000也不是本期X3钻价。

#### X3直接落版：星璃兑换币宝箱（3791003）

本期独立的**星璃兑换币**就是现表名“星璃纪念勋章”（3791002），用于103793兑换店；不是再造第三种币。原v1已配同结构箱3791003，本轮按用户认可正式确认并明确改名“星璃兑换币宝箱”，同步16语，**复用现有ID，不重复新增或叠加投放**。

'''+table(['落点','实际物品/内容','真实概率'],[
['主池宝箱图案二连 / Reward379202','星璃兑换币宝箱（3791003）×1','2.5005% / 权重25005'],
['主池宝箱图案三连 / Reward379203','星璃兑换币宝箱（3791003）×2','1% / 权重10000'],
['箱内 / Reward379701','星璃纪念勋章〔星璃兑换币〕（3791002）×5','70% / 权重7000'],
['箱内 / Reward379701','星璃纪念勋章〔星璃兑换币〕（3791002）×10','25% / 权重2500'],
['箱内 / Reward379701','星璃纪念勋章〔星璃兑换币〕（3791002）×20','5% / 权重500']])+f'''
每箱只抽一个档，100%开出币，最少5、最多20、均值**7枚**、方差13.5；批量使用按每个箱独立抽箱内奖励。一次5/10倍转动先把同一主池结果的箱数放大，再逐箱开，不把倍率当独立转动。

保留P2“主池出箱→背包使用→随机兑换币”的骨架，X3按福箱原价货架校准为二连1/三连2、纯币5/10/20；**不照搬P2二连2/三连5和机甲/成长自选箱等混合养成**。原4302自选箱已因最高选项15000钻修掉，本轮不借箱子把它加回来。

主池平均每消耗1枚老虎机币3791001，箱数0.045005，箱内币贡献**0.315035枚**；这部分已包含在主池总均值**5.478445枚**中，占{100*boxcoin/5.478445:.4f}%，不能再次往总产币加。当前各R预算、2500/4000耗币两皮肤约500/800美元位置与兑换限购均不变，不因箱名明确而额外增发。

#### 与福箱兑换、返场卡池深的平衡

'''+table(['七日预算 / 实付','消耗入场币3791001','箱数期望','箱内币3791002期望（已计总量）','总兑换币期望（含每日/阶段）','占有限店152498'],[[f"${c['budget']:,.2f} / ${c['cash']:,.2f}",c['consumed'],f"{c['expected_boxes']:.4f}",f"{c['expected_coins_from_boxes']:.2f}",f"{c['total_coins_including_boxes_daily_stages']:.2f}",f"{100*c['finite_depth_fraction']:.3f}%"] for c in cases])+'''
预算分层是可执行采购示例，不是数仓人均或实际开箱分布。原福箱15档有限池120848；五返场卡180079/80/83/84/88合计最多207张、31650枚币，五卡均未满时有限店152498；全满卡者新增0，仍按120848。已核材料68848、核心43600、核心加返场需求75250分别比较，1币换1分钟加速11001无限兜底保留。

完整主链$1994.58的55040.84总均值已经包含3144.68箱内币；不再多加这3144.68。最高正常已列供币16898条件下，箱内币均值5323.46已计入92754.76～92929.76的总条件均值。没有新增发行，因此本轮箱名/结构明确不会改变原来对3735/累充挤占的数值模型；实际消费意愿及全活动价值仍待核，不把“增一个说明”当增收入。

#### 怎么测这一项

审批的匹配版本测试环境中，从老虎机主池拿到箱后去背包使用；也可在获准隔离号用既有GMAddItem添加3791003用于开箱功能边界（不算真实付费来源）。逐次/批量开箱应只增3791002，每箱5/10/20；先测1箱、再测1000箱，理论总均值7000币、标准差约116.19枚，不把一次样本偏差当概率已严格验收。开出的币到103793花，核头像框、互动、养成与五卡满级禁换，不能把3791001入场币误当兑换币。

未开箱结束仍沿R2100各回1钻，已开箱币沿R82062012每币回1分钟加速；未开/已开不可双计补偿。本轮没有改回收，未开箱折价明显，说明已提示活动期内开箱，关期真实时序仍待实测。

本轮WT只将Item3791003.Name与对应16语实际自动key改清楚，其余数值字段已从配置反查确认不变。正式快照、导表和独立复查进度见P2兑换币宝箱补充；按用户要求先交配置与说明，复查不挡用户安排测试。共享主仓/Unity/3080/beta仍需leader明确排窗，未因本单擅自部署。
'''
(O/'参考P2兑换币宝箱.md').write_text(md,encoding='utf-8')
print(json.dumps({'snapshot':snap['review_commit'],'p2_item':111130233,'p2_boxes_EV':p2_boxes,'p2_ticket_EV_per_box':ticket_mean,'x3_item':3791003,'x3_coins_EV_per_box':7,'x3_box_coin_EV':boxcoin,'numeric_delta':0},ensure_ascii=False))
