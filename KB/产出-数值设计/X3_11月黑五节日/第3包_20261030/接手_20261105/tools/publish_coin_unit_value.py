"""Add the coin-value ledgers to the reviewed handoff. Writes KB only."""
from pathlib import Path
import json, html, hashlib, re
from bs4 import BeautifulSoup
import markdown
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=R/'单币价值_2041'
D=json.loads((O/'单币三口径_计算结果.json').read_text(encoding='utf-8'))
def mt(head,rows):
 return '\n|'+'|'.join(head)+'|\n|'+'|'.join('---' for _ in head)+'|\n'+''.join('|'+'|'.join(str(x).replace('|','／').replace('\n','；') for x in row)+'|\n' for row in rows)+'\n'
def usd(v,n=2):return '$'+f'{v:,.{n}f}'
labels={'baseline':'已推完整基座：未加新BP／累充','A':'待选：保持2500／4000门槛，重分配供币','B':'备选：保持给币，提高两皮门槛'}
md='''# 单币价值：1枚星璃老虎机币究竟对应多少美元

用户关心：花多少钱能拿一枚币、抽一枚币实际给多少东西，以及普通皮约$500／私密皮约$800能否对上。

**先看三笔账：基座直购约$0.20／枚；补BP／累充后的推荐草案直购约$0.25／枚，综合取皮路径约$0.20／门槛币；1枚币主池已知材料加勋章保底兑换，期望返还面值至少约$0.5864。** 混合礼包还给钻石和VIP经验，毛现金除币数只表示取得成本，不能再把全部礼包售价独占归币，也不能当作币的独立价值。

**交付边界**：本章只补文档与模型。当前实现基点是完整基座WIP [!5230](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5230)，冻结f28549cb，仍有14处目标冲突；BP／累充两案a4563ffb、ff7e1a89尚未选定、未写入基座。下文旧!5229拆分分工已被完整基座分工替代。窗口11-30～12-06七天，未合并、未部署，不代表已能在游戏中实测。

## 名词对照与三种口径

'''
md+=mt(['名词','实物与ID','这里怎么算'],[
 ['入场币','星璃老虎机币（3791001）×1','消耗1枚记1次抽数，阶段与BP按实际耗币累计'],
 ['兑换币／勋章','星璃纪念勋章（3791002）×1','抽奖产出，只能购物；不当入场币再抽，不与3791001数量相加'],
 ['兑换币宝箱','星璃兑换币宝箱（3791003）×1','开5／10／20枚3791002，概率70%／25%／5%，期望7枚'],
 ['直购毛成本','现金÷礼包内3791001数量','边际看当档，均价看已合法购买前缀；含其他商品，非独立估值'],
 ['综合取得成本','现金÷全部可用3791001，或÷取皮门槛','分母明确区分实际拿币数和消耗门槛；免费人群为0现金但不是币无价值'],
 ['期望返还面值','传奇技能书19003、信物52003、加速11004与勋章兑换','1美元＝500钻；概率期望不是每次必给；皮肤、阶段、榜、BP实物另账'],
 ['BP／P50／P90／ROI','通行证／第50和90百分位／投入回报比','分位数为随机拜访下最低采购成本分布，不是人群付费分布或皮肤中奖率'],
 ['两个草案的简称','方案A＝保持门槛重分配供币；方案B＝保持给币提高门槛','只用于文件对照，不代替实际物品名称']])
md+='''
## ① 直购口径：每个主链礼包的边际价与均价

下表读取完整基座ChainPack3791→Pack3791100～3791106→Reward／PackPrice。每日重置；均价包含当天免费1枚，按正常界面买足前档再解锁。3791105限购2次，逐次列出。付费档都另含钻石（1002）和VIP经验（2022），美酒档没有入场币。

'''
rows=[];chain=D['slot_chain_baseline'];index={x['pack']:x for x in chain['rows']}
for p in chain['legal_prefixes']:
 x=index[p['pack']];q=p['direct_entry_this_purchase'];cost=p['cash_this_purchase_cents']/100
 rows.append([p['pack']+(' 第'+str(p['copy'])+'次' if x['buy_limit']>1 else ''),usd(cost),f'3791001 ×{q}',f'{q/cost:.5f}' if cost else '免费领取',usd(cost/q,5) if q else '无币，不适用',usd(p['cents']/100)+f'／{p["entry"]}枚',usd(p['cents']/100/p['entry'],5)])
md+=mt(['礼包ID','当档实付','星璃老虎机币数量','枚／美元','边际毛成本／枚','合法累计前缀','含免费币累计均价／枚'],rows)
md+='''
**推荐草案的变化**：25／50／100／250／500枚改为20／40／80／200／400枚，售价与限购不变，故当档毛成本分别$0.24950／$0.24975／$0.249875／$0.24995／$0.249975。日链买满不含酒为$284.94／1141枚＝$0.249728／枚；含酒$304.93／1141枚＝$0.267248／枚。备选草案维持基座数量。

服务端当前GiftMeta.cs的顺序检查只要求前档“买过一次”，不是界面假定的“买满次数”；因此美酒可能在只买一次$99.99后可购。模型已单列该更宽松路径敏感性，三版两皮最小采购结果均未改变。不能据此宣称真实界面已经验证。零币美酒3791106与5个通用进度包800060～800064都已纳入累充跳档搜索；通用包全期各一次，并非每日各一次。

## ② 全来源口径：同一枚币没有脱离路径的固定综合价

计算包含七天主链、12-05～06六场抢购、拜访、每日、选案后的BP与老虎机专属累充。拜访35次＋3次累计奖励：固定53枚、38次各25%追加1枚；加主链每日7枚后共60＋二项分布（38,25%），期望69.5枚，示例取70。预购旧持仓75枚另列增量；新买预购至少额外$99.99及前置成本，不能叫免费来源。

所有取皮采购是在免费结果已知、可买全七天货架下求最低现金，即完美信息下界。不是“首日$500马上出普通皮”，也不是实际节日ARPC。BP现金只计一次；返币消耗可推BP，迭代至稳定且不能越过限购。累计回馈按白名单积分，零币包也可能推档。

'''
rows=[]
for key,p in D['procurement'].items():
 for iid,t in p['skin_costs'].items():
  x=t['all_standard'];skin='普通皮肤（5304403）×1' if iid=='5304403' else '星夜女巫·星璃私密皮肤（5304405）×1'
  rows.append([labels[key],skin+f'／{x["gate"]}枚',usd(x['minimum']),usd(x['mean_perfect_information_cost']),usd(x['P50'])+'／'+usd(x['P90']),usd(x['cash_per_required_gate_coin'],6),usd(x['cash_per_available_coin_aggregate'],6)])
md+=mt(['版本','固定阶段实物与门槛','理论最低','平均最低采购现金','P50／P90','现金÷门槛币','现金÷实际可用币'],rows)
md+='''
“现金÷门槛币”回答为这件皮平均花多少钱；“现金÷实际可用币”包括礼包凑整多买的剩币，两者不能互换。推荐草案普通皮平均$499.6861、私密皮$799.6361，目标约$500／$800成立；完整基座未含BP／累充时，由于拜访等免费币，实际模型约$489.49／$789.44。

'''
rows=[]
for key,p in D['procurement'].items():
 for a in p['budget_paths']:
  rows.append([labels[key],a['label']+'／预算'+usd(a['budget_cents']/100),usd(a['cash']/100),f'{a["base_paid_coins"]}＋{a["free"]}＋{a["bp"]}＋{a["cum"]}＝{a["coins"]}',usd(a['cash_per_available_coin'],5)])
md+=mt(['版本','人群条件（模型预算）','实际采购现金','直购＋每日拜访＋BP＋累充＝3791001总数','综合毛成本／枚'],rows)
md+='''
此表是固定70枚免费结果下“该预算最大化拿币”，因此可能与“刚好取皮最低现金”路径不同。不同预算会选不同BP轨／累充档，综合单价会跳变；不能把$500一行比例套给所有玩家。BP/累充方案细节和逐级实物仍在末页“外部供币：BP与累充”。

'''
rows=[]
for key,p in D['procurement'].items():
 for iid,s in p['skin_costs'].items():
  x=s['preowned75_incremental'];rows.append([labels[key],iid,usd(x['minimum']),usd(x['mean_perfect_information_cost']),usd(x['P50'])+'／'+usd(x['P90'])])
md+=mt(['版本','皮肤ID（5304403普通／5304405私密）','已持有75币时最低新增现金','平均新增现金','P50／P90新增现金'],rows)
md+='''
## ③ 期望返还口径：按主池实际产物与商店兑现

每消耗星璃老虎机币（3791001）×1，216条结果总权重1,000,000，直接产物期望如下。官方面值只是一致的比较尺度，不等于现金回收或玩家成交价值。

'''
md+=mt(['实际物品','每币期望数量','独立单价','每币期望钻值'],[
 ['传奇技能书（19003）',0.054,'1000钻／本',54],['1小时通用加速（11004）',0.038995,'800钻／个',31.196],['万能传奇信物（52003）',0.026995,'5000钻／个',134.975],
 ['星璃纪念勋章（3791002），含宝箱打开',5.478445,'按实际商店／剩余兑换','见下表，不能又加一次箱价值'],
 ['其中星璃兑换币宝箱（3791003）',0.045005,'5／10／20勋章，箱均7','贡献0.315035枚勋章，已经计入5.478445']])
md+='''
直接已知材料合计220.171钻／币。所有勋章都走不限次兑换“1勋章→1分钟通用加速（11001）×1”，每分钟13.3333钻，得到可执行的保底价值路线：

`220.171＋5.478445×13.3333＝293.2167507185钻＝$0.586433501437／入场币`。

这不是奖池保证每抽给293钻，也不是完整返还上限。商店限购的便宜商品还能提高兑现价值，必须逐次算整数数量与剩余限购，不能把所有勋章永远当50钻。下面从0勋章、商店全库存开始，对每个随机勋章余额做有界整数最优兑换，再求期望，即E[兑换价值(随机余额)]；不使用“把期望余额直接兑换”的近似。每一行单独开一场活动，同一行内所有抽数共用整期商店限购。

'''
rows=[]
for x in D['games']['slot']['returns']:
 rows.append([f'{x["entries"]:,}次独立单倍抽',f'{x["medals_EV_per_entry"]*x["entries"]:,.4f}',usd(x['known_floor_USD_per_entry'],6),usd(x['known_feasible_USD_per_entry'],6),usd(x['known_feasible_USD_per_entry']*x['entries'])])
md+=mt(['耗币场景','3791002期望总数','每币：全换分钟保底路线','每币：已核商品最优可执行路线','已核材料及兑换总面值'],rows)
md+='''
**投入回报边界须显式讨论**：在推荐草案的2500／4000固定耗币路径，仅主池和已核商店材料期望面值就分别为$2706.0158／$4211.1820，除以平均最低采购现金$499.6861／$799.6361，已知材料下界比为5.4154／5.2664。尚未加入礼包钻石/VIP、BP实物、阶段/皮肤/榜等奖励。不能把“完整ROI未核”理解成可能低于这两个已知下界；若要求整活动ROI也不超过4.25，当前路线已经不满足。4.25此前是外部礼包配比口径，不自动成为整套抽奖活动的统一目标；须先确认整活动目标与福箱同口径对标，再定奖池/兑换价值。此处不修改配置。

商店已核更优商品完整清单：

'''
md+=mt(['兑换行','实物','每份勋章价','限购','每份已核钻值'],[[x['row'],f"{x['name']}（{x['item']}）×{x['qty']:,}",x['price'],x['limit'],f"{x['value_gems']:,.4f}"] for x in D['games']['slot']['exchange']['positive_known_offers']])
md+='''
已核有限商品总价68,848勋章；全部买完后，对比全换分钟的增量价值封顶1,647,728.9616钻。不限次加速继续承接剩余币，故大量抽取后已核每币兑现价值会回落。实际玩家可能优先换外显、互动或已拥有部分商品，必须重算其库存；上表“最优”只针对已核材料，不代表人人实际选择。

未独立定价的商品**不按0估值**，本路线主动不购买它们：

'''
md+=mt(['兑换行','实际物品','勋章单价','限购'],[[x['row'],f"{x['name']}（{x['item']}）×{x['qty']}",x['price'],x['limit']] for x in D['games']['slot']['unvalued_shop']])
md+='''
其中通用技能碎片55000、幸运家具木匣154002及五张返场卡是此前完整ROI尚未核定的7项；头像框／互动道具也不在本次材料路线中变造现金价值。皮肤阶段、累计奖励、排行榜、每日额外勋章、礼包伴生钻石/VIP、BP非币奖励均另账。因此本章可核单币材料返还，**不能据此放行完整活动ROI**。

## 两皮与一次10倍抽：取得成本和返还分别看

'''
md+=mt(['场景','基座直购名义账','完整基座七天模型','补BP／累充的推荐草案'],[
 ['普通皮肤（5304403）×1，2500币','2500×约$0.20＝约$500',usd(D['procurement']['baseline']['skin_costs']['5304403']['all_standard']['mean_perfect_information_cost'])+'平均最低采购现金',usd(D['procurement']['A']['skin_costs']['5304403']['all_standard']['mean_perfect_information_cost'])+'平均最低采购现金'],
 ['星夜女巫·星璃（5304405）×1，4000币','4000×约$0.20＝约$800',usd(D['procurement']['baseline']['skin_costs']['5304405']['all_standard']['mean_perfect_information_cost'])+'平均最低采购现金',usd(D['procurement']['A']['skin_costs']['5304405']['all_standard']['mean_perfect_information_cost'])+'平均最低采购现金'],
 ['一次10倍抽，实际消耗3791001×10','约$2.00直购毛成本','最低付费包$4.99买25币，10币不是独立SKU','约$2.50直购毛成本；两皮综合摊销约$2.00／10门槛币'],
 ['一次10倍抽，主池＋勋章兑换已核面值','与采购现金分账',usd(D['games']['slot']['single_x10_floor_USD_total'],6)+'保底路线',usd(D['games']['slot']['single_x10_known_feasible_USD_total'],6)+'全库存已核最优路线']])
md+='''
“一次10倍抽”是一次随机结果的数量乘10；10个宝箱各独立打开。它与10次独立单倍抽的均值相同、分布不同，有限整数兑换均值也不同：后者已核最优合计$10.163194，前者$10.422690；全换分钟的线性保底路线均$5.864335。不能把10倍点击误写成10个独立中奖机会。免费币也能进行10倍抽，此时新增现金可以为0。

备选方案的普通／私密门槛是3800／5300币，不能拿2500／4000乘它的综合单价声称可拿皮肤。至尊皮肤（5304411）×1仅走跨服积分榜，不在抽奖／阶段／兑换中估价。

## 往期同类：同样拆成采购、综合来源、返还三账

参考源固定为dev_festival@114838bf，先按活动类型＋ContentID联表，避免8501重号串错玩法。下表先给可以直接复核的主链渠道价格与状态返还，完整综合来源样本列在后续补充；不抄已经被当前配置更改的历史方案数字。

'''
box=D['box_chain'];b=box['legal_prefixes'][-1]
md+=mt(['玩法与入场物品','付费档：美元／当档入场数量','含后置免费档的整链毛均价','返还的同一钻值口径与限制'],[
 ['福箱AO101047／Crafting1521：钥匙（1242）×1','$4.99/20；$9.99/40；$19.99/80；$49.99/200；$99.99/400（首购1＋常规5次）',usd(b['cents']/100)+f'／{b["entry"]}＝'+usd(b['cents']/100/b['entry'],6)+'/把','直接材料287.697655钻＋4.249964枚节日勋章1243；全换分钟$0.688727/把；全库存1把最优已核$0.971200/把，皮肤5304702另算'],
 ['周年弹珠AO101030：弹珠币（1214）×1','$4.99/10；$9.99/20；$19.99/40；$49.99/100；$99.99/200（两档各1）','$284.94／699＝$0.407639/球','普通5口初始槽位标定产1215：70.883／81.135／82.257／77.552／69.723；需按商店和洞口/幸运环状态再折钻。真实结算用客户端物理上报，不能称固定美元返还'],
 ['黑五大富翁AO102815～102818：普通罗盘（1057）×1','$4.99/8；$9.99/16；$19.99/32；$49.99/80；$99.99/160（首购1＋常规5）','$684.90／1201＝$0.570275/个','从岛1出发本次已核379.666667钻＝$0.759333，另1202×21.583333及定向罗盘1058×0.0070922；普通投掷平稳位置落岛加跨点545.770833钻＝$1.091542，另1202×13.920833及1058×0.00531915；均排隐藏宝箱/商店/阶段/定向后续'],
 ['海妖挖孔AO108502：铲子（8501001）×1','$0.99/8；$2.99/20；$4.99/30；$9.99/50；$19.99/100；$49.99/250；$99.99/600（限5）','$588.89／3726＝$0.158049/把','L10随机无信息盲挖整盘8.3333铲得传奇技能书19003×1＝1000钻，条件比120钻/铲＝$0.24；L75整盘119铲得52003×4＝20000钻，条件比168.067227钻/铲＝$0.336134。不是单次点击即时返还']])
md+='''
整链都另给钻石与VIP经验，弹珠还给高级券1218、信物，大富翁另给21个定向罗盘1058及信物；这些不能再当入场物品本身的定价。福箱未用钥匙回收在当前101047是Reward2022→100钻/把，老虎机未用币是Reward2100→1钻/枚；这是**未消费余额的替代出口**，不能在已开箱/已抽奖产出上再加一次。政策差异需leader核，不在本次改配置。

弹珠当前洞目标39／45／6／6／15／36／40，旧703球约$200、福利2126券已失效；福利口标定30球产263.925张高级券，不是普通球直接回报。黑五大富翁用24岛Group11，ExpGroup全空，不套深海升级岛8倍模型；神秘岛278权重和4700归一化。挖孔当前累充101048／8505在$200积分档累计460铲，旧8503的300铲以及旧$399.84／3945～3968铲不能沿用。

'''
extra=O/'往期全来源_条件样本.md'
md+=extra.read_text(encoding='utf-8') if extra.exists() else '\n往期BP／累充全来源条件样本正在独立读源复核；本行未补齐前不声明往期综合单价已交齐。\n'
md+='''
## 外部给币统一折算基准：数量乘同一价值，再检取皮现金

**本轮建议统一记录已核保底路线：1枚3791001＝293.2167507185钻＝$0.586433501437期望材料面值。** 这提供稳定、可执行的共同换算账，取代拿“约$0.20直购毛成本”冒充独立价值。已有100钻／币只是旧名义补偿账。有限商店更优路线的估值随余额/限购而变，普通皮2500抽的已核材料路线约541.203164钻/币；给币时还须同时看这一条敏感性，不能用保底价值下界冒充完整ROI上限。

统一公式：原目标道具总钻值÷293.2167507185＝候选入场币总数；礼包ROI目标如4.25时，先以`美元×500×4.25－钻石／VIP／其他实物价值`得到“入场币可用预算”，再除该基准。**其他实物价值未核不能直接置0，完整ROI不能宣称锁住。** 按整期总量取整后分配到单次，避免每次向上取整累计超投。正式定稿须补完整价值并按各R库存重新跑商店增量期望，最后重新验证两皮500／800路径。

以下只是把现有数量放到同一价值账，不擅改配置或重选两套供币方案：

'''
V=D['games']['slot']['returns'][0]['known_floor_USD_per_entry']*500
external=[('每日免费：3791100',7),('七天拜访及累计奖励105609：期望',62.5),('已持有预购D14：增量',75),('通行证20级：免费轨',10),('通行证20级：高级轨',44),('通行证20级：至尊轨（不含免费翻倍）',160),('通行证全付费轨＋免费翻倍总计',224),('推荐草案累充103795：全部档位',2232),('备选草案累充103795：全部档位',4460)]
external +=[(f'抢购101051／推荐草案单场SKU {pid}',q) for pid,q in [('211241',20),('211242',80),('211246',400),('211248',400)]]
md+=mt(['来源','实际产物：3791001数量','统一基准下已核钻值','期望材料美元面值'],[[name,q,f'{q*V:,.4f}',usd(q*V/500,4)] for name,q in external])
md+='''
例：若原档明确给出的入场物预算为2500钻，则按本基准换8.526115枚，整期建议先取8枚（2345.734006钻），或取9枚并披露超出139.0钻；绝不能仍按100钻/枚发25枚后声称价值没变。这只是同预算换算示例，未替换现有拜访/预购/抢购。推荐草案20%减币时补的钻仍是旧100钻/枚名义补偿，**并没有保住这里的完整返还价值**；若改成按本基准补钻，会改变总物资敞口，应另开数值修订、重算整活动ROI与取皮路径，不能在文档里悄悄生效。

## 待拍板与未决（按影响排序）

'''
md+=mt(['事项','状态／建议','影响'],[
 ['整活动价值上限是否沿用礼包4.25','待明确；当前推荐两皮仅已核主池/兑换材料下界比5.4154／5.2664','如整活动也硬限4.25，当前配置已有已知超标，不能等未知品估值后才处理'],
 ['普通皮约$500、私密约$800、至尊只在榜','用户已定；推荐保留2500／4000并重分配供币','推荐草案全来源平均最低采购$499.6861／$799.6361，非实测成交或首日价'],
 ['BP／累充选案','待拍板；仍推荐保持门槛重分配供币，尚未写入基座','另一案增主池抽数与养成敞口，不能只看皮肤现金'],
 ['外部统一价值基准','建议本章293.2167507185钻已核保底路线作共同换算账；完整ROI约束仍要补价值','不能拿毛售价/币或旧100钻账当内在价值；现有给币数量未重写'],
 ['未知价值与整活动ROI','待核55000、154002、五卡等及礼包伴生品、阶段榜/BP，完整ROI不能放行','已核材料可执行路线是下界，非价值上限；不把未知算0'],
 ['回收与运行边界','福箱100钻/钥匙与老虎机1钻/币差异、BP购买等级/任务实消费/同窗回收仍待运行确认','文档与模型通过不等于游戏可玩，14冲突由leader协调'],
 ['往期全来源条件比较','以本章固定源与条件样本为准，不沿用过期节日方案','不同免费行为与抽奖状态不支持唯一全渠道常数']])
md+='''
## 来源与复算

老虎机冻结f28549cb5ef4aa68e2cd0f3ab4143c8e879c0b87；往期固定dev_festival@114838bf63f053cd85c0c309568e237bb3b5aada；BP草案a4563ffb595aa3bb61afdb51459c2abc766513eb／ff7e1a898025c324dafebe010e50afbdb956ff11。

计价来自`_sources/X3礼包投放整理_官方快照_20261030.xlsx`（SHA256 844e09cad0097fe7eab1d7f6fa5716f7944f4adc72f18205478bf268ab8c5ee4）及官方摘录；英雄书19003＝1000钻、万能传奇信物52003＝5000钻、1小时11004＝800钻、1分钟11001＝13.3333钻。神秘金属55101＝600钻／高级木板55100＝300钻来自现役钻店30023／30021；蓝/紫箱230012／230013用1603005／1603006，80／400钻。幸运英雄装备宝箱166006按Reward1503权重展开＝2931.2钻，选择箱4302按Reward1506最高选项＝15000钻。本账没有混入技能书500钻／信物1000钻的成交敏感性。

机器数据、每表SHA、采购路径与模型：[单币三口径_计算结果.json](../单币价值_2041/单币三口径_计算结果.json)、[只读源定位](../单币价值_2041/参考玩法候选_只读.json)、`tools/calculate_coin_unit_value.py`。来源为只读git show固定提交，不是共享工作区当前TSV。箱体→勋章只展开一次，赠币→BP反馈收敛后再算；概率分布卷积用FFT并记录微小负数截断量（最大约7×10^-11）。

独立复查与网页验收：

'''
audit=O/'独立数值复查摘要.md'
md+=audit.read_text(encoding='utf-8') if audit.exists() else '独立复查进行中，未声明本章验收完成。\n'
actual_names={'星夜女巫·星璃私密皮肤（5304405）':'星夜私语·星璃私密皮肤（5304405）','星夜女巫·星璃（5304405）':'星夜私语·星璃（5304405）','普通皮肤（5304403）':'星夜女巫·星璃普通皮肤（5304403）','：钥匙（1242）':'：黑五钥匙（1242）','：弹珠币（1214）':'：庆典弹珠（1214）','：普通罗盘（1057）':'：航海罗盘（1057）','：铲子（8501001）':'：打捞铲（8501001）'}
md=re.sub('|'.join(re.escape(x) for x in actual_names),lambda m:actual_names[m[0]],md)
(O/'单币价值_正文.md').write_text(md,encoding='utf-8')
begin='<!-- coin-unit-ledgers-begin -->';end='<!-- coin-unit-ledgers-end -->'
p=E/'数值配置_v1说明.md';old=p.read_text(encoding='utf-8');old=re.sub(re.escape(begin)+r'.*?'+re.escape(end)+r'\s*','',old,flags=re.S)
p.write_text(begin+'\n'+md+'\n'+end+'\n\n'+old,encoding='utf-8')
p=E/'数值配置_v1说明.html';s=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
for id in ['tab-11','panel-11','coin-unit-data','coin-unit-style']:
 x=s.find(id=id)
 if x:x.decompose()
for x in s.select('[role=tab]'):x['aria-selected']='false';x['tabindex']='-1'
for x in s.select('[role=tabpanel]'):x['hidden']=''
b=s.new_tag('button',id='tab-11',role='tab');b['aria-selected']='true';b['aria-controls']='panel-11';b['tabindex']='0';b['data-index']='11';b.string='单币价值';s.find(class_='tabs').insert(0,b)
a=s.new_tag('article',id='panel-11',role='tabpanel');a['aria-labelledby']='tab-11'
fragment=BeautifulSoup(markdown.markdown(md,extensions=['tables','fenced_code','sane_lists']), 'html.parser')
fragment.h1.name='h2'
for x in fragment.select('h2')[1:]:x.name='h3'
for t in fragment.select('table'):
 w=fragment.new_tag('div',attrs={'class':'table-wrap'});t.wrap(w)
for x in list(fragment.contents):a.append(x.extract())
s.select('article')[0].insert_before(a)
style=s.new_tag('style',id='coin-unit-style');style.string='#panel-11{font-size:16px}#panel-11 table{font-size:14px}#panel-11 h3{scroll-margin-top:240px}#panel-11 .coin-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:18px 0}#panel-11 .coin-card{background:#172b3c;color:#fff9ed;padding:18px}#panel-11 .coin-card b{display:block;color:#e2bf83;font-size:26px}#panel-11 .coin-card span{display:block;font-size:14px}@media(max-width:640px){#panel-11 .coin-cards{grid-template-columns:1fr}#panel-11{font-size:16px}}';s.head.append(style)
cards=BeautifulSoup('<div class="coin-cards"><div class="coin-card"><span>直购 · 完整基座 / 待选推荐草案</span><b>约 $0.20 / $0.25</b><span>每枚3791001的毛取得成本</span></div><div class="coin-card"><span>推荐草案 · 全来源取皮路径</span><b>约 $0.20</b><span>现金÷2500/4000门槛币，非固定市场价</span></div><div class="coin-card"><span>主池材料 + 全勋章换分钟</span><b>至少 $0.5864</b><span>每币期望已核材料面值，非现金回收</span></div></div>','html.parser')
a.h2.insert_after(cards.div)
style.string=style.string+'#panel-11 .coin-chart{overflow:auto;margin:20px 0}#panel-11 .coin-chart svg{width:960px;min-width:960px;max-width:none}'
chart=['<figure class="coin-chart" aria-label="两皮平均最低采购现金对照"><svg viewBox="0 0 960 220" role="img"><title>七天全来源模型：普通和私密皮肤平均最低采购现金</title><g font-family="Microsoft YaHei" font-size="17" fill="#172b3c">']
for n,key in enumerate(['baseline','A','B']):
 y=30+n*62;name=['完整基座','推荐：重分供币','备选：提高门槛'][n]
 chart.append(f'<text x="0" y="{y+15}">{name}</text>')
 for j,iid in enumerate(['5304403','5304405']):
  v=D['procurement'][key]['skin_costs'][iid]['all_standard']['mean_perfect_information_cost'];yy=y+j*23
  chart.append(f'<rect x="180" y="{yy}" width="{v*.72}" height="17" fill="{["#bd944e","#365164"][j]}"/><text x="{190+v*.72}" y="{yy+15}">{usd(v)} · {iid}</text>')
chart.append('<text x="180" y="218">金：星夜女巫·星璃普通皮／蓝：星夜私语·星璃私密皮（元＝美元）</text></g></svg></figure>')
heading=a.find(lambda t:t.name=='h3' and t.get_text().startswith('两皮与一次10倍抽'))
chart=[x.replace('viewBox="0 0 960 220"','viewBox="0 0 960 240"') for x in chart]
heading.find_next('div',class_='table-wrap').insert_after(BeautifulSoup(''.join(chart),'html.parser'))
# Earlier split-MR banners remain available as historical context, collapsed.
old_notices=[s.find(id=i).extract() for i in ['bp-draft-banner','config-mr-current'] if s.find(id=i)]
history=s.find(id='coin-historical-notices')
if history:history.decompose()
history=s.new_tag('details',id='coin-historical-notices');summary=s.new_tag('summary');summary.string='历史拆分MR说明（已被完整基座!5230分工替代）';history.append(summary)
for old in old_notices:history.append(old)
if history.find('aside'):s.find(id='panel-0').h2.insert_after(history)
for old in s.select('#coin-current-base'):old.decompose()
notice=s.new_tag('p',id='coin-current-base',attrs={'class':'notice'});notice.string='当前：完整基座 WIP !5230 · BP/累充两案待选 · 单币三口径见首章 · 未合并、未部署'
s.header.append(notice)
j=s.new_tag('script',id='coin-unit-data',type='application/json');j.string=json.dumps(D,ensure_ascii=False).replace('</',r'<\/');s.body.append(j)
p.write_text(str(s),encoding='utf-8')
print('COIN_CHAPTER_UPDATED',len(md),'chars',hashlib.sha256(p.read_bytes()).hexdigest())
