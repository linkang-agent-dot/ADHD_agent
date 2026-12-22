"""Publish card scope, historical channels and bounded demand from actual config."""
from pathlib import Path
import csv,hashlib,io,json,subprocess,math
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'纪念卡返场补充'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
plan=json.loads((O/'返场配置计划.json').read_text(encoding='utf-8'))
depth=json.loads((E/'兑换丰富度补充/兑换丰富度与池深.json').read_text(encoding='utf-8'))
snapshot=json.loads((E/'review_snapshot_cards_v2.json').read_text(encoding='utf-8'))
cards=plan['cards'];assert plan['applied'] and len(cards)==5
hashes={}
def table(name):
 p=W/'gdconfig/tsv'/f'{name}.tsv';b=p.read_bytes();hashes[str(p)]=hashlib.sha256(b).hexdigest()
 a=list(csv.reader(io.StringIO(b.decode('utf-8-sig')),delimiter='\t'));return [dict(zip(a[5],x)) for x in a[6:] if x and x[0]]
offers={x['ID']:x for x in table('ActvExchange__ActvExchange')};items={x['ID']:x for x in table('Item__Item')}
levels=table('MemorialCard__MemorialCardLevel');definitions={x['ID']:x for x in table('MemorialCard__MemorialCard')}
channels={79:'世界杯福箱/兑换1516与排行1006；返场参照兑换210036：400荣耀币（1147）×1卡，限99。',
80:'深海转盘、排行2000、成就礼包及兑换134002：400深海珍珠（1201）×1卡，限99。7/3～16的59服数仓样本为2115卡/861人，其中兑换1978、礼包137；不是全服人均。',
83:'马戏福箱阶段/排行2006、登录、拼图、航海里程碑、礼包及兑换134302：150马戏勋章（1210）×1卡，限5。',
84:'马戏福箱高阶卡：兑换134315给鎏金魅影180084×1，49.99美元礼包给180084×3，6个99.99美元礼包各给180084×3，原方案合计22卡。礼包共享奖励组须按每个礼包入口计，不能去重漏算。',
88:'8月尼罗/航海改版：里程碑、礼包和兑换134502（3000航海货币1202×1卡，限3）。8/19批次数值检查用20+39+3=62设计，8/24回归确认8/20版本；不把9月周年档混入。'}
hero_ids={79:1040,80:1034,83:1020,84:1020,88:1023}
rows=[]
for c in cards:
 item=str(c['item']);row=offers[str(c['exchange_id'])]
 assert row['ContentID']=='103791' and row['ChangeItem']==item and row['ChangeItemNum']=='1'
 assert row['NeedItem']=='3791002' and int(row['NeedItemNum'])==c['price'] and int(row['Limit'])==c['limit']
 d=definitions[str(c['card'])];assert d['PropertyGroup']==c['group']
 curve=sorted([x for x in levels if x['Group']==c['group']],key=lambda x:int(x['Level']))
 assert sum(int(x['Num']) for x in curve)==c['max_cards'] and c['limit']<=c['max_cards']
 assert '965208' in items[item]['ObtainID'].split('|')
 c['channels']=channels[c['card']];c['hero_id']=hero_ids[c['card']]
 c['activity_cap_copies']=c['limit'];c['activity_cap_medals']=c['price']*c['limit']
 remaining=c['limit'];attained=0
 for level in curve:
  if remaining<int(level['Num']):break
  remaining-=int(level['Num']);attained=int(level['Level'])
 c['level_from_zero_at_return_limit']=attained;c['unused_copies_from_zero']=remaining
 c['unit_value_gems']=None;c['valuation_boundary']='未核独立钻价，不能填零或据此称整活动ROI已验证'
 rows.append([f"{c['name']}（{item}）×1 / 卡{c['card']}",f"{c['hero']}（{c['hero_id']}）",c['event'],f"{c['group']} / {c['max_level']}级 / {c['max_cards']}张",str(c['price'])+'勋章',c['limit'],f"{attained}级、余{remaining}张",f"{c['exchange_id']} / {c['activity_cap_medals']:,}"])
def mdtable(head,rs):return '\n'.join(['|'+'|'.join(head)+'|','|'+'|'.join(['---']*len(head))+'|']+['|'+'|'.join(str(v).replace('|','／') for v in row)+'|' for row in rs])+'\n'
cases=[]
for b in depth['budget_cases']:
 balance=math.floor(b['slot_expected_medals']);remaining=balance;alloc=[]
 # A readable feasible stock allocation, not a player's choice or expected purchase count.
 for c in cards:
  q=min(c['limit'],remaining//c['price']);remaining-=q*c['price']
  if q:alloc.append(f"{c['name']}（{c['item']}）×{q}")
 cases.append(dict(budget=b['budget'],cash=b['slot_cash'],mean_balance=b['slot_expected_medals'],rounded_balance=balance,allocation=alloc,remainder=remaining,
  boundary='把勋章均值向下取整的可行预算示例；不是随机兑换张数的数学期望。假定五卡均未满级，且不买任何其他商品。'))
out={'snapshot':snapshot['review_commit'],'code_source':plan['code_source'],'cards':cards,'added_medal_capacity_max':31650,
 'additional_copies_max':207,'eligible_added_capacity_range':[0,31650],'finite_shop_depth_range':[120848,152498],
 'all_rows':21,'unique_items':20,'broad_categories':9,'budget_examples':cases,'source_sha256':hashes,
 'max_level_rule':'当前实际等级已到该等级组最高级时禁换；不把背包未用卡算作等级；未满级批量购买不会自动按剩余升级需求截断。',
 'total_exposure':'N名玩家每卡最多Limit*N张且满级者0张；全卡合计至多207*N张、消耗至多31650*N勋章；实际受产币、需求、满级与不重复兑换约束。'}
(O/'返场数值与来源.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
md='''### 返场纪念卡：五张卡逐行兑换，复用满级拦截

用户所说“返场纪念卡宝箱”在本版落实为兑换页内连续五行、统一“返场纪念卡”标识，商品直接发各张纪念卡；**未制作一个自选箱道具，也未新增页签**。这样能复用 linkang-eb 的通用卡满级拦截；真正自选箱需要过滤所有已满卡的额外代码，不在本版偷偷扩做。

兑换花的是**星璃纪念勋章（3791002）**，由星璃老虎机币（3791001）消耗后产出；不能把两种币混为同一物品。每行数量1卡、全活动限购，已有满级者不可买。

#### 名单、实际等级组与本期限额

'''+mdtable(['实际商品 / 卡ID','角色','原节日','等级组 / 最高级 / 从未解锁到满级张数','价格','全活动限购','从零买满本期限购可到','兑换行 / 库存勋章'],rows)+'''
满级张数是把 MemorialCardLevel.Num 从解锁级开始逐级相加，并非统一20或62。老世界杯/深海卡各399，马戏两卡分别82/22，尼罗卡62；本次**不改旧卡等级曲线**。每卡限购均小于等于满级张数，且沿用原兑换档99/99/5/1/3，不承诺靠这一期兑换从零升满。

#### 价格对标与当时投放渠道

当前黑五福箱101047→Crafting1521→兑换1357没有直接纪念卡档，蓝/紫感恩鉴赏宝箱230012/230013是另一系统，不能当同类卡价。采用历史**马戏福箱101026→Crafting1517→兑换1343**的纪念卡档：134302为幻紫魅影（180083）×1、150马戏勋章（1210）、限5；134315为鎏金魅影（180084）×1、300马戏勋章、限1。

本次绿茵之星（180079）、远航之歌（180080）、幻紫魅影（180083）各×1建议150星璃勋章；鎏金魅影（180084）、王后的私局（180088）各×1建议300。世界杯/深海原400荣耀币/珍珠、尼罗原3000航海货币只是历史表内标价，**跨币种不能直接算现金折扣**；老卡返场统一150/300是暂按推荐的商业决策，不冒充用户已经拍板。

本轮试配明确接受的排序例外：原15档按用户“照福箱结构”的要求保留折扣信物优先，不强改成全店价格降序；五张返场卡位于原货架之后、无限加速之前，按原节日/卡号79→80→83→84→88连续陈列，让150勋章的低门槛卡先被看见，所以150档排在300档之前。依据用户“其余未拍板先按推荐落一版实测”的授权采用该试配顺序，**不是声称正式定稿**；正式版若改贵价优先，应同时更新Sort和对照说明，不能把此次有意顺序当漏填Sort。

'''
for c in cards:md+=f"- **{c['name']}（{c['item']}）**：{c['channels']}\n"
md+='''
未纳入：海妖低语180081、深渊回响180082有海妖爬塔100575～100578任务57503/57603/57703/57803的真实投放，属于伟大航道常驻链；海螺密语180089是常驻航海改版。月下定心180090、星海私宴180085、周年私誓180087、黑潮旗舰180091按周年9/9最终提单属于9月档，不能因旧8/28草稿而列为8月节日。它们可另议返场，不自行扩入本单。

#### 池深、各预算消费能力与总敞口

五卡新增有限容量：绿茵之星180079×99×150＝14,850；远航之歌180080×99×150＝14,850；幻紫魅影180083×5×150＝750；鎏金魅影180084×1×300＝300；王后的私局180088×3×300＝900。合计**207卡、31,650勋章**。货架变为**21档、20种商品、9个品类**，原福箱15档仍逐格保留，1分钟加速11001仍1勋章不限次数。

未满五卡者有限池从120,848增至152,498勋章；若五卡全已满级，新增可消费量为0，有限池仍120,848。实际个人容量＝120848＋Σ（该卡未满级×价格×限购）；“近满级但囤卡”边界见下段，不把全部玩家都当有31,650需求。

'''+mdtable(['七日预算 / 实付','勋章均值','均值取整余额的可行单卡购买示例','剩余勋章'],[[f"${c['budget']:,.2f} / ${c['cash']:,.2f}",f"{c['mean_balance']:,.2f}",'；'.join(c['allocation']) or '不足150；可选技能书19003或1分钟加速11001',c['remainder']] for c in cases])+'''
以上逐行假定所有卡均未满、把余额优先花返场卡、其他商品不购买；**不是实际玩家人均或兑换张数期望**。仅七天免费7币路线均值45.59勋章，通常不足一张；完成35次拜访的免费路线另有约419.59勋章，可用均值预算示例换2张150档或1张300档，仍受随机余额约束，不保证免费必得。

约$500、$800路线勋章均值14,014.46/22,307.13，可分流旧卡补完需求，但换卡不增加阶段耗币或榜分；2500/4000币普通/私密位置不变。主链满购$1994.58平均55,040.84勋章，五卡未满时能覆盖全部返场库存31,650后留23,390.84均值预算；若原核心信物/技能书/装备货架43,600与返场卡都想买，合计75,250，大于这条路线均值。最高已列供币渠道的条件均值92,754.76～92,929.76仍可能超过该核心+返场需求；全卡已满者更早饱和，因此保留无限加速消费口。

全体N名合格玩家每张卡上限为该行限购×N，已满玩家该卡为0；五卡总上界207×N张，新增勋章消费不超过31650×N。没有活跃/等级分布与购买意愿数据时，不造一个全服实际发行量。每卡单价、给几张、总敞口已分别列明；不把背包卡数、消费币、兑换物三次计价。

纪念卡缺少本轮已核的独立钻价，单价钻值及兑换现金ROI保留“未核”，**不是0**。既有已核材料路线仍可选择不买返场卡而保持原计算；这不证明加入卡后的全物品最高ROI。新增可选收藏投放、55000技能碎片/154002家具、全渠道与榜奖完整价值上界仍要独立复核。返场价会分流3735、累充和其他纪念卡消费，暂按推荐后需看实测与真实持有分布，不把新增池深当作必增收入。

#### 已满级拦截的实现与测试边界

复用 linkang-eb **365dc4512f7f254f7f595f77ec4308b7d7c1bf5d**（目标dev_festival的未合代码），仅在本WT脚本三方重放5个C#文件及既有16语“已满级”文本。不是声称已并入origin/dev_festival，也未另写一套判断。

卡道具UseEffect15→UseParameter实际卡ID→PropertyGroup→动态最高等级：客户端置灰显示“已满级”；服务端在扣款前返回1043004。满级商品会排除常规可兑换红点，但首次未见SKU的NEW判断在该过滤之前，**已满卡首次返场仍可能出现NEW和入口提醒**；已作为eb通用代码待改进项交leader，不冒称红点完全过滤。每行直接1800xx才适用；自选箱不自动继承。已有等级满才拦，**未使用的背包卡不计等级、近满级批量兑换不自动截断**，这是复用代码现有边界，交leader与eb确认是否需要扩范围，不默改他人通用逻辑。

真实验收需覆盖五张卡各自未解锁/未满/满级、同屏普通商品、首次NEW与常规红点的区别、UI复用滚动后文案恢复、旧客户端直接请求时服务端拒绝且余额/卡数不变、跨行批量/重登/限购重置。既有卡获取途径只追加兑换入口965208，保留原有全部ObtainID；同时修正实际读取的卡册GetTips/GetMoreTips与背包ObtainTips，共15个16语key，保留历史渠道并补本次限时返场；五行标签补自动生成的TXT_ActvExchange_Label_3791017～3791021。不是只改一个没被消费者读取的通用key。不改角色解锁与等级组。共享环境尚未获准，离线编译不是这些运行结果。

建议实测路径：owner批准后从103791老虎机真实入口进入103793兑换页，核21商品和五个“返场纪念卡”标签；用149/150与299/300枚3791002核金额边界，依次兑换五卡并手动使用，回卡册核张数、等级和来源提示。优先使用owner提供的未满/已满两个隔离账号；已有服务端方法 `GMResetMemorialCardUpgradeTest(int memorialCardId)` 可按卡ID重置为1级、持卡100，用于升级用例，**它不是一键满级**。79/80从1级还需398张，重置的100张仍差298；83/84/88的100张足够继续在面板升满。该方法会改该卡测试状态，只能由owner在获准的测试号上使用，本轮未执行。升满后回店核按钮灰显“已满级”、重复/直接请求不扣余额；滚出再滚回核遮罩文本不污染普通商品，最后验限购与结束回收。

#### 本补充待拍板

1. **暂按推荐已落**：五张7/8月实际节日卡，150/300勋章，限99/99/5/1/3；是否收紧老399张卡的限购与返场稀缺度。
2. **暂按推荐已落**：“返场纪念卡”统一标识、五张直接商品，未做实体自选宝箱。若坚持宝箱，另评估已满卡过滤与全满禁用代码。
3. **待确认边界**：满级判实际已升级等级；囤足未用卡和近满批量剩余，是否也要限制。
4. **待数据/估值**：五卡真实持有等级、需求、独立价值及全活动投放，不能靠有限池总标价代替。
5. **待leader测试窗口批准**：共享3080/Unity叠加、归属登记、满级/非满级两套账号及连续录屏；不部署beta、不改共享配置。

#### 来源与接手入口

- 配置：本目录返场配置计划.json、返场数值与来源.json（含输入SHA、卡/兑换行及完整曲线）；冻结审查对象 `'''+snapshot['review_commit']+'''`。
- 世界杯：KB/产出-数值设计/X3_7月排期_世界杯+深海节甘特.html（6/27开、7月继续）；深海：memory/reference_x3_deepsea_memorial_card.md（7/3～16样本）。
- 马戏：KB/产出-本地化与美术/X3/马戏节/纪念卡/_纪念卡设计方案.md（82/22最终曲线）；现役历史兑换134302/134315。
- 尼罗：KB/产出-数值设计/X3_卡册优化/2026-08-19_周年尼罗航海_T2纪念卡批次数值检查.md；KB/产出-数据分析/X3_纪念卡航海尼罗收入_20260824/纪念卡版本效果回归_20260824.html。
- 排除9月卡：KB/产出-数值设计/X3_周年庆/_W2上线提单清单_20260909.md，最终W1为9/7～13、W2为9/16～20，优先于8/28旧草稿。
'''
(O/'返场纪念卡说明.md').write_text(md,encoding='utf-8')
print(json.dumps({'cards':len(cards),'additionalCopiesCap':207,'addedDepthMax':31650,'finiteDepthMax':152498,'snapshot':snapshot['review_commit']},ensure_ascii=False))
