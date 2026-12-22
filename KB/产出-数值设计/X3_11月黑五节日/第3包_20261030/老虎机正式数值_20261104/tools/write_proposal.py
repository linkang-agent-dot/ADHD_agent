"""Render the frozen numeric proposal and field-by-field CSV. KB outputs only."""
from pathlib import Path
import csv,json,hashlib,math

OUT=Path(__file__).resolve().parents[1]
x=json.loads((OUT/'计算结果.json').read_text(encoding='utf-8'))
def mdtable(header,rows):
    return '| '+' | '.join(header)+' |\n| '+' | '.join(['---']*len(header))+' |\n'+''.join('| '+' | '.join(str(v) for v in r)+' |\n' for r in rows)
def names(i):return {'COIN':'普通兑换币 E','CORE':'大奖核 H','BOX':'星璃补给箱 B','19003':'传奇技能书19003','4302':'养成自选箱4302','52003':'万能传奇信物52003','5304405':'私密皮肤5304405','5304403':'基础传说皮肤5304403'}.get(i,i)
def items(rs):return '＋'.join(f'{names(i)}×{int(n)}' for i,n in rs)
sc=x['scenarios']; cap=x['cap_7day']
PACK_IDS={'FREE':3791100,'105':3791101,'107':3791102,'111':3791103,'116':3791104,'115':3791105}
pack_table=mdtable(['候选Pack.ID','美元','PriceId','入场币S','钻石','2022道具数','每日限购'],[[PACK_IDS[p['price_id']],f"${p['usd']:.2f}",p['price_id'],p['coins'],p['gems'],p['vip_items'],p['daily_limit']] for p in x['packs']])
group_table=mdtable(['组合','结果行数','合计权重/100万','概率','单倍率奖励'],[[('全不同' if g['same']==1 else f"符号{g['symbol']}·{g['same']}同"),g['rows'],g['weight'],f"{g['probability']*100:.4f}%",items(g['reward'])] for g in x['groups']])
stage_table=mdtable(['累计消耗S','×1等效转数','本档奖（非累计）'],[[n,n//5,items(r)] for n,r in x['stages']])
scenario_table=mdtable(['预算情景','实付','消耗S/×1转数','书/4302/信物主池均值','普通币总均值','核心总均值','材料价值上界·钻','ROI不含VIP/含VIP'],[[s['label'],f"${s['usd']:.2f}",f"{s['consumed_coins']}/{s['spins_x1']}",f"{s['main_expected_items']['19003']:.3f}/{s['main_expected_items']['4302']:.3f}/{s['main_expected_items']['52003']:.3f}",f"{s['ordinary_coin_mean']:.2f}",f"{s['main_expected_items']['CORE']+s['stage_rewards'].get('CORE',0):.2f}",f"{s['material_value_upper']:.2f}",f"{s['roi_excluding_vip_upper']:.4f}x/{s['roi_including_vip_upper']:.4f}x"] for s in sc])
benchmark_table=mdtable(['同节日实物锚','4.99档','9.99档','19.99档','49.99档','99.99档'],[
 ['打捞铲13701~13705',30,50,100,250,600],['本案入场币S',30,60,120,300,600],
 ['本案×1转数',6,12,24,60,120],['两者附带钻石',2500,5000,10000,25000,50000],['两者附带2022道具数',25,50,100,250,500]])
path_table=mdtable(['目标','最低7天采购成本','付费S＋免费S','五档各买次数'],[[n['consumption_target'],f"${n['usd']:.2f}",f"{n['paid_coins']}＋35",'/'.join(map(str,n['pack_counts']))] for n in x['cheapest_7day_paths']])
rank=[(1,1,20,'82046×1'),(2,2,15,'82047×1'),(3,3,10,'82047×1'),(4,10,8,'82048×1'),(11,20,4,'无')]
rank_table=mdtable(['名次','信物52003','头衔'],[[f'{a}' if a==b else f'{a}~{b}',n,t] for a,b,n,t in rank])
daily_table=mdtable(['任务ID','符号','目标/前置','奖励普通币E'],[[211597265+i,s,f'{t}/'+('无' if i==0 else str(211597264+i)),v] for i,(s,t,v) in enumerate(zip([4,6,2,1,3,5],[1,3,3,2,2,2],[10,10,15,15,20,30]))])

text=f'''# 星璃老虎机正式数值方案 v1（待用户审定）

用户关心：正式给多少、要花多少拿外显、会不会超发，以及程序应改哪些格。

推荐保留P2真权重和六类结果，**新入场币S每转消耗5个；普通兑换币E与大奖核H不作为入场币**。私密皮肤2400币累计必得，至尊的完整前置＋三组件约$600可达、4800币最差保底。正式限购和所有数量在本页闭合；未写仓库，未获业务定稿。

## 1. 盘子与价值口径

7天、零初始S、仅本案供给、每天领一次免费包。S=3791001（R6已有“星璃老虎机币”）；E、H、B是待分配新ID的别名，不能复用铲8501001或把同一个币既当消耗又当兑换产出。iGame负责开关，TimeController=0；本轮不部署。

1USD={x['GPU']}钻。成交账：19003=500钻、52003=1000钻、55100=50钻、55101=125钻、55102=1000钻、11004=800钻。来源为共享比价工具UNIT和memory；加速800是历史保留钻价，不能称纯现金成交价。VIP2022按200钻/道具作**敏感项**，主结果同时报不含VIP。技能书官方面值1000、信物面值5000的旧账未混入本表。

4302沿现役自选箱，不改全局内容：Item.UseEffect=20→Reward1506六选一。六项成交钻值分别为1000、1000、1000、1250、3200、500，理性最优为**3200钻/箱**（4小时加速）。这不是历史6000估值，也不是官方面值。可选择信物的玩家实际拿到的价值低于上界，需按实际篮子理解。

E由限购货架反推：80E换1书/4金属/10木板，160E换1信物，都是6.25钻/E。限购用尽后的250钻/80E是3.125钻/E。H只换外显，不标钻价；S只按真实采购成本进入分母，不把它与玩出来的奖励同时计价。

## 2. 代币与礼包供给

{pack_table}

另有每日免费包S×5（不含钻石/VIP），每UTC日一次，7天共35S。奖励、阶段、每日任务、兑换店、榜奖**均不返S**，消除可再投入的递归放大。付费包彼此自由购买，不用链式强制买前档；$99.99只是代币包，非皮肤直售。

以13701命名“锚点档”为对标：$4.99都是30个，**S和铲的该档名义单价均$0.166333**。一转5S约$0.8317，不能把一转当一铲。其余档S约6个/$，中间三档比铲5个/$多20%，明确作为本轮统一线性推荐；不是原铲数量照搬。所有档钻石/VIP结构一致，整数取整造成的ROI差不到0.2%。

{benchmark_table}

付费刷新绑定主活动PackDailyRefresh=1、Pack.ContentID=103791、BuyCount=表中次数；不是Pack表存在PackDailyRefresh字段。沿用PackType30的13701关联模式；免费包必须核现役免费购买路径并同一活动、每日一次。免费候选Pack.ID=3791100，其余五档候选号见表。新建ItemObtain候选ID=3791001，Item3791001.ObtainID=3791001；获取行IsOn=1、Sort=100、ObtainType=10、Value=3791100|3791101|3791102|3791103|3791104|3791105、FunctionUnlockID=1042、Prompt=0，其余字段参考100572留空。类型10沿UIHelper.TryShowActvWindowPack直接打开六档列表，首个Pack.ContentID=103791用于反查活动；此路径不要求另造PackTypeInfo商城分类。1042现役是PlayerLvLimit=3的付费商城，与本活动等级6不冲突。候选号仅在本机缓存dev/df/df11/qa及R6/!4876引用核空，未登记、未写入，实施前再核远端和并发分支。配置作者须验服务端504能正确接入现役每日礼包刷新；若不支持，补实现并真测，不能只写PackDailyRefresh就声称限购封顶。

## 3. 216结果与13组合

完整逐行对照在`_216结果对照.csv`。216条的ID/三符号/单行权重原样保留P2快照，合计1,000,000。**不能用每轴独立概率生成三符号**；轴概率是展示边际，真实联合分布以216行为准。

符号1=B随机补给箱；2=19003；3=4302；4=E；5=52003；6=H。RuleSymbolOrder保持4,6,1,2,3,5；SymbolItems与三轴图标一起换到本表语义。

{group_table}

B用X3现役普通随机箱机制（Item1074的UseType3/UseEffect2作为行为模板），新建独占奖励组：E×20/40/80，DropType=2，DropPara=700/250/50，三项互斥、总权1000；每箱E的EV=28。新箱UseParameter指向该新组；不能改1074原组2023。取消旧草案箱内H、4302、信物的二次随机投放，使箱中箱敞口可闭合。

每次×1转的期望实物：19003×0.054、4302×0.038995、52003×0.026995、E×15.088565（已展开B）、H×0.451995。材料价值上界={x['main_ev_gems_per_spin_upper']:.8f}钻/转；每消耗1S={x['main_ev_gems_per_consumed_coin_upper']:.8f}钻。以4.99档成本计，**主池ROI上界{x['main_roi_at_30coin_4_99_upper']:.4f}x**。这不是整活动ROI，整活动还包括钻石/VIP、阶段和每日。

×1/5/10分别扣5/25/50S，只抽一次，奖励和榜分同比乘倍率，EV/消耗不变；×10的方差更大。普通入包后手动打开B，箱数量随倍率放大；箱内只给E，不产生S或H。

## 4. 阶段奖、外显概率与保底

阶段以**累计消耗S数量**计，不是请求次数，也不是倍率次数。TaskType440、Parameter1=S，以下是绝对Count，各档只领一次、前档不作为金额加总。

{stage_table}

九档累计：E120、技能书3、H400、私密5304405×1、基础传说5304403×1。养成价值2250钻；H/皮肤不另估价。没有阶段返S或每日重置阶段。

至尊兑换拆三件：5304411=300H、5304412=75H、82046=25H，各限1，总400H。基础皮肤104403在3600S档用5304403保证取得，不要求额外买直售；核HeroSkin.ShowReq中的旧106911引用改为本期可见条件。按现役AdvanceCost真实进阶，不绕过客户端/服务端判定。

**本推荐会让82046有“榜1提前拿＋400H套装路径”两渠道**；82047/82048仍为榜奖。原因是82046本来就是至尊进阶必需组件；若坚持它只能榜1独占，则无法同时承诺全体4800币完整至尊保底，必须二选一。本方案推荐双渠道，需用户审定；更新物品来源/头衔文案，禁止继续宣传榜1独占。榜1先拿82046的玩家可只花375H买另两件，省下25H不作材料兑换。

至尊/私密**直接随机掉落概率为0**。随机只掉H：二同6概率24.1995%、三同6概率7%，至少得一包H概率31.1995%/请求；不是直接得皮肤概率。私密2400S累计必得；至尊须基础＋400H。最差随机一H不出，4800S九阶段已发400H，且3600S有基础，因此完整保底成立，不需要新增随机保底计数器。

100,000条研究模拟（不是实机）：×1/×10核满400的消耗中位均3000S；×10 P10/P90为2450/3300S。无基础玩家受3600S基础档限制，×10到3600S具备400H的样本比例{x['core_models'][1]['full_by_3600']*100:.3f}%，样本不足不能写100%；4800S的保底是确定性阶段之和，不依赖模拟。

7天每天免费5S、每档限购均满足时，穷举整数采购最低成本如下；顺序为4.99/9.99/19.99/49.99/99.99。

{path_table}

因此推荐私密约$395、完整至尊约$595，极差保底约$795。已有104403者可提前至H足够时（中位3000S，不能用它替代无基础成本）。这是本活动单点坑深，不等同“超R全员会付这么多”。memory中超R7天节日花费中位约$168~175只是全天节日总预算，$600属于顶部追求；以中R$4.99~19.99舒适单笔承接，避免强推大额。

## 5. 兑换店

|货架|消耗|单次所得|全期限购|
|---|---|---|---|
|技能书|80E|19003×1|20|
|升星材料|80E|55101×4|25|
|改装材料|80E|55100×10|25|
|万能信物|160E|52003×1|10|
|尾币|80E|1002×250|不限次|
|至尊皮肤组件|300H|5304411×1|1|
|至尊主题头像框|75H|5304412×1|1|
|至尊头衔组件|25H|82046×1|1|

本店NeedItem不得填S或8501001；S不直换信物。高价值货架共消耗7200E、总值45000钻，之后边际价格减半。尾币无限项的Limit按现役语义填写（0是否无限须核代码）；**不得把其“0”与有限项混用**。H无材料回兑口，S/E/H三者互不互换，不借其他节日币开套利口。外显各限1，重复外显不折回H/E/S。已获榜1头衔时按实际缺件兑换，勿强制重复购买。

## 6. 排行

推荐**本服总榜、整期结算一次、只有前20有奖励**。RankCondition=600分，ScoreByResult=1/3/5保持P2；均值{x['score_mean_per_spin']:.5f}分/×1转，因此600分约203等效转、1015S，约$169名义投入。真实达榜由随机分数决定，不能承诺最低现金门槛或名次。

{rank_table}

前20满额合计141个信物＋1璀璨/2黄金/7白银头衔，材料141000钻/服/期（外显不计价）。冠军追加材料ROI为20000/(实际花费×500)，例如仅$170参赛且碰巧榜1约多0.2353x，**不是所有玩家都加榜1**。角色达门槛不足20就留空，不降门槛补满，也不把单服DAU104当作104个付费参赛者。前20相对DAU104约19.2%，仅是名额规模提示，不是预计获奖率。日活中位104来自派送，非本窗新跑数仓。

RankRewardSlot裁成1/2/3/4~10/11~20五档；删除本活动31~100奖段，禁止空挡接回共享379108同奖。AO应关联本服榜并核CActvOnline.MainRankID派生值；客户端排行按钮和服务端UpdateActivityRankScore均读取MainRankID，不能仅以TSV RankID有值证明记榜。这里是配置作者的实现核对项，不在本轮改代码。

## 7. 独立的“老虎机每日”

AO103792/ActvType505维持独立节日页签，数据仍归主实例103791，UTC日重置。保持前档**达标**解锁、非“领奖”解锁；未解锁期间不追溯。同请求×10的符号出现数×10，但只执行一次真实符号序列。

{daily_table}

首档由旧5改1，保证免费1转也有概率拿到首奖；后五档不改原符号目标。日上限100E=625钻、七天上限700E=4375钻，完全不返S、不产H。模拟必须按ApplySymbols的首次符号出现顺序和实时前置判定，不用“总共收集过就算”代替。各预算在七天均匀×1游玩的每日E均值已列入下面总表；其余倍率只保证上限，不保证相同日完成率。

## 8. 三档预算与整体ROI

{scenario_table}

中R例为1个49.99包，也可用5个9.99包得到同样300S，差$0.04；大R为4个49.99包；超R为6个99.99包。三例都在7天限购以内，免费包35S已算，前两例需要将消耗在七天分配才能取得列示的每日均值。直接钻石分别25000/100000/300000，2022分别250/1000/3000。不是对R级实际购买率或收入的预测。

“材料价值上界”包括主池全部产物、4302按最优选项、B开箱、阶段养成、每日实际模拟均值、E先吃高价限购再换尾币。有限货架不足整数一份的残币、随机波动下均值超限等都用分数松弛作**保守上界**，不是保证实际到账。H不与兑换出的外显双计；E不在兑换奖励之外再次计价；S不在产出中计价。榜奖是名次条件项，未混进每人期望，另给单服总量和冠军敏感项。

外显：中R/大R例无阶段皮肤；超R例取得5304405＋5304403，H均值约609，可买至尊三组件（用均值不能承诺每人足够，实际3600S概率/4800S硬保底见上）。之后多余H没有材料回兑。商店完成至尊三件的收益以外显列示，不当作609H的钻价值。

## 9. 同节日对照与使用限制

同账对照优先比“花同样的钱拿到哪些实物”。本案包与打捞铲13701~05同价都附足额钻石＋同量VIP，因此仅直给部分的ROI约3.0x（不含VIP约1.0x）。本案在此基础增加主玩法/阶段/每日，三预算完整上界为3.80→3.73→3.64x；没有“越抽越赚”的后段养成倍率。满买后E触及高价货架上限，边际回报进一步下降。

同期挖孔的已复核650/1200/2400门槛，对应7天固定路径$49.91/$99.88/$199.76，分别是7天普通/永久普通/传说榜资格；本案私密约$395和至尊约$595层级更深，不能拿普通皮成本称同品质持平。源见`../../海妖挖孔排行榜_3768/收口_20261102/50_100_200改版/用户目标与换算.md`（从本目录到黑五根应为上两级）。

福箱当前用户定4000次基础传说保底；过去2.38x/挖孔1.04x等是旧账和旧模型数字，不直接与本表成交账相减。大富翁的700抽8x也是历史设计口径，不能作为本期已核ROI。**本轮已经完成相同礼包结构/同币价/同品质成本边界对照；未声称福箱、挖孔、大富翁的现行全活动收益与本案等值。** 当前同节日完整模型仍有挂机、BP、累充、货币最优兑换与随机棋盘条件，不能编一个精确数补格。对应可核事实与缺项见`同节日对照表.md`；实施前若要求全活动等值，须补三玩法同账完整模型，不能据本案继续加奖。

## 10. 全期敞口与落地边界

全买：${cap['usd']:.2f}、付费S={cap['paid_coins']}＋免费35，最多消耗{cap['consumed_coins']}S={cap['spins']}等效×1转。阶段只触发一次，H400＋两皮各1；每日最多700E。主池期望：书{cap['main_expected']['19003']:.3f}、4302 {cap['main_expected']['4302']:.3f}、信物{cap['main_expected']['52003']:.3f}、E {cap['main_expected']['COIN']:.3f}、H {cap['main_expected']['CORE']:.3f}。外显货架各限1，核心不兑换养成。

概率极端情况下单项主池硬上限（**互斥、不可相加**）：书7203、4302箱4802、信物4802、H7203、E（全命中三同B并每箱80E）384160；再加相应阶段/每日/榜奖。不能用期望数冒充绝对封顶，随机抽奖不存在“材料最多只给均值”的承诺。四舍五入概率与10倍相关性不改变该上限。配额控制靠真实有限采购、有限货架，而不是编概率截断。

清理：按用户16:45新规则，兑换道具回收补偿最多1钻/个。S未消耗部分直接复用现役Reward组2100（R2100，Item1002×1），AO103791.ItemRecycle=3791001,2100；此项已由linkang-54在298edf4a5bf完成。**不新建回收Reward组、不使用3钻档**。本金回收不可与“已全消耗”奖励同时相加。E/H本稿不作钻石或VIP补偿；若后续安排补偿也不能超过1钻/个。到期清理策略须明确实现，且不复用于未来活动。不得发2022作兑换币补偿。

落地逐格见`落地清单.csv`。新ID先由linkang-54查dev/df/qa及在途分支注册后替换别名；Reward.ID不取max+1。配置顺序：独占新Item/Reward→216行RewardID重映射→阶段/每日/兑换/榜→Pack与免费获取→AO关联与回收→官方本地导表和引用/真实刷新/领奖/进阶核验。本轮没有写配置、导表、编译、实机或发版，不将方案复查当作实现验收。

## 决策与复用

- 保留的骨：216联合权重、一次随机、倍率放大、1/3/5计分、九阶段、六每日顺序。
- 本轮的皮：S/E/H三货币职责、5S一转、奖励量、商店/礼包、外显获取成本。
- 否决把旧4302面值6000直接套用：新账展开最高3200；否决H随意标钻价、拿平均核数承诺皮肤；否决只投5304411却缺104403/框/头衔；否决直接把同服前100名全发同奖。
- 需要用户审的业务项：本推荐整套数值，特别是5S/转与约$395/$595/$795外显层级、82046双渠道、本服前20/600分。用户未审之前不得把本文件标“已定”。
'''
(OUT/'方案.md').write_text(text,encoding='utf-8')

fields=['模块','表','定位键','字段','当前值','建议值','关联与校验','状态']
changes=[]
def add(module,table,key,field,old,new,check,status='建议·未写配置'):
    changes.append(dict(zip(fields,[module,table,key,field,old,new,check,status])))
add('入场币','Item__Item','3791001','Desc','同时用于转动及兑换','仅用于转动；5个一次','S不再作为兑换店NeedItem')
for alias,name,typ in [('E','星璃兑换币','普通不可直接使用货币'),('H','星璃大奖核','普通不可直接使用货币'),('B','星璃补给箱','UseType=3;UseEffect=2;UseParameter=R_BOX')]:
    add('新道具','Item__Item',alias,'ID/Name/Type/UseType/UseEffect/UseParameter','未分配',f'{name};{typ}','先注册ID；B参考1074行为，不改1074；E/H不复用S')
add('B随机池','Reward__Reward','R_BOX','ItemID/MinNum/MaxNum/DropType/DropPara','不存在','E*20/40/80;MaxNum空;DropType=2;权重700/250/50','独占新组，三项互斥，总权1000')
for g in x['groups']:
    alias=f"R_{g['same']}_{g['symbol']}"
    add('13组合奖励','Reward__Reward',alias,'ItemType/ItemID/MinNum/MaxNum/DropType/DropPara','QA占位',items(g['reward'])+';ItemType=1;MaxNum空;DropType=1;DropPara=10000','同组多行表示全部发，不要随机互斥；独占组')
for r in csv.DictReader((OUT/'_216结果对照.csv').open(encoding='utf-8-sig')):
    add('216结果','ActvSlotMachineReward__ActvSlotMachineReward',r['result_id'],'RewardID','QA379101~379106',r['reward_alias'],f"Group=103791;Symbols={r['symbols']};Weight={r['weight']}均不变")
for fld,old,new in [('CostItem','3791001(dac666ea915已切换)','3791001(保持)'),('CostNum','1','5'),('SymbolItems','19001,19002,19003,52001,52002,52003','B,19003,4302,E,52003,H')]:
    add('主玩法','ActvSlotMachine__ActvSlotMachine','103791',fld,old,new,'倍率1/5/10;ScoreByResult=1/3/5;PreviewItems不变')
for j,(gate,rs) in enumerate(x['stages']):
    tid=37910101+j;alias=f'R_STAGE_{j+1}'
    add('阶段','ActvTask__ActvTask',tid,'Count/Parameter1/Reward','旧20~430;3791001;379107(dac666ea915)',f'{gate}/3791001/{alias}','TaskType440;PreTrace=0;只领一次；Order100-j')
    add('阶段奖励','Reward__Reward',alias,'ItemType/ItemID/MinNum/DropType/DropPara','未分配',items(rs)+';全部必得','新组每物一行；ItemType1/DropType1/DropPara10000')
for i,(s,t,v) in enumerate(zip([4,6,2,1,3,5],[1,3,3,2,2,2],[10,10,15,15,20,30])):
    add('每日','ActvSlotMachineDailyTask__ActvSlotMachineDailyTask',211597265+i,'SymbolIndex/Target/RequiredTaskID/RewardID','QA奖励379109~14',f'{s}/{t}/'+('0' if i==0 else str(211597264+i))+f'/R_DAILY_{i+1}','ContentID103791;Order1~6;前置达标解锁，不追溯')
    add('每日奖励','Reward__Reward',f'R_DAILY_{i+1}','ItemID/MinNum/DropType/DropPara','19001*1',f'E/{v}/1/10000','不返S/H，日总100E')
for i,r in enumerate(x['shop']):
    add('普通兑换','ActvExchange__ActvExchange',f'SHOP_E_{i+1}','ContentID/NeedItem/NeedItemNum/ChangeItem/ChangeItemNum/Limit','3791001~3耗3791001换材料(dac666ea915)',f"103791/E/{r['cost']}/{r['item']}/{r['qty']}/{r['limit']}",'ItemType1;有限配额全期，不日刷')
add('尾币兑换','ActvExchange__ActvExchange','SHOP_E_TAIL','NeedItem/NeedItemNum/ChangeItem/ChangeItemNum/Limit','无','E/80/1002/250/无限(按现役代码填)','不能用未核的Limit=0代表无限')
for it,c in [('5304411',300),('5304412',75),('82046',25)]:
    add('核心兑换','ActvExchange__ActvExchange','SHOP_H_'+it,'ContentID/NeedItem/NeedItemNum/ChangeItem/ChangeItemNum/Limit','无',f'103791/H/{c}/{it}/1/1','完整套装共400H；已获物不要重复购买')
add('旧货架','ActvExchange__ActvExchange','3791001/3791002/3791003','三行原货架','3791001换19001/19002/52003','替换成新普通货架并撤掉原义','本Content103791不存在消耗S的兑换行')
add('排行','Rank__RankCfg','103791','RankCondition/MaxRankSize/MailMaxRankNum','1/2000/2000','600/20/20','本服总榜；未达标留空；Sort方向沿现役Type6核实')
for i,(a,b,n,t) in enumerate(rank):
    add('榜段','Rank__RankRewardSlotCfg',f'3791010{i+1}','RankSlotBegin/RankSlotEnd/RewardID','QA同奖',f'{a}/{b}/R_RANK_{i+1}','RankType103791;各段不交叠')
    add('榜奖','Reward__Reward',f'R_RANK_{i+1}','ItemID/MinNum','QA379108',f'52003*{n};'+t,'全部必得；外显无钻估值')
add('榜尾','Rank__RankRewardSlotCfg','37910106/07/08','旧16~100奖段','仍有同奖','撤销这三行，前五行已覆盖1~20','不删其它RankType的行')
for p in x['packs']:
    alias='PACK_S_'+str(p['price_id'])
    add('付费包','Pack__Pack',str(PACK_IDS[p['price_id']]),'Price/PackType/ContentID/Content/BuyCount/TimeCycleID','未建',f"{p['price_id']}/30/103791/R_{alias}/{p['daily_limit']}/0",'独立自由购买；以AO生命周期与PackDailyRefresh日刷；注册PackID')
    add('付费包奖励','Reward__Reward','R_'+alias,'ItemID/MinNum','无',f"3791001*{p['coins']};1002*{p['gems']};2022*{p['vip_items']}",'三项必得，不把2022道具数当VIP点数')
add('免费包','Pack__Pack','3791100','Price/PackType/ContentID/Content/BuyCount','无','Price留空/30/103791/R_FREE/1','参考免费包231020的Price空/Type30/BuyCount1；需核服务端504日刷，不新增假PriceId')
add('免费包奖励','Reward__Reward','R_FREE','ItemID/MinNum/DropType/DropPara','无','3791001/5/1/10000','只给S不附钻/VIP')
add('礼包入口','Item__Item','3791001','ObtainID','空','3791001','候选获取ID，已查本地缓存各分支空闲；正式写前再核并登记')
add('礼包入口','ItemObtain__ItemObtain','3791001','IsOn/Sort/ObtainType/Value/ObtainName/FunctionUnlockID/Prompt','不存在','1/100/10/3791100|3791101|3791102|3791103|3791104|3791105/星璃老虎机补给/1042/0','参考100572的ACTV_WINDOW_PACK；首个Pack.ContentID=103791；不另造PackTypeInfo；候选非已登记')
add('主AO','ActvOnline__ActvOnline','103791','PackDailyRefresh/TopResource/RankID/CrossServerRank','空/3791001/103791/空(dac666ea915)','1/3791001|E|H/103791/空或0','MainRankID派生必须有效；MainEntrance/Group168沿现有；不改TC0')
add('子AO','ActvOnline__ActvOnline','103792/103793','ContentID/TopResource/UIOverride','已拆分','103791;每日TopResource=3791001;店TopResource=E|H;店UIOverride=UISlotMachineShop','子活动跟主实例，一起开关；不新开独立数据源')
add('回收核对','Reward__Reward','2100','ItemID/MinNum/DropType/DropPara','1002/1/1/10000','保持原值','复用现役R2100；不新增组、不修改共享奖励','现役已核·不修改')
add('回收','ActvOnline__ActvOnline','103791','ItemRecycle','3791001,2100(298edf4a5bf)','3791001,2100(保持)','用户新规上限1钻/个；不新增回收Reward组','已由linkang-54完成·本窗仅记文档')
add('至尊前置','Hero__HeroSkin','104403','ShowReq','含旧actvstart106911','本期存在/已拥有可见条件','保留player_level10语义，按现役表达式审核；不改104404 AdvanceCost')
for it in ['5304411','5304412','5304403','5304405','82046','82047','82048']:
    add('来源文案','Item__Item',it,'ObtainTips/Desc','暂无或旧渠道','按本方案阶段/兑换/榜渠道写本期来源','82046双渠道必须经用户审定；同步PlayerTitle/i18n来源键')
add('累充','ActvOnline__ActvOnline','100652~100656','RechargePointPackWhitelist','当前集合','确认本期计入范围后并入五个新付费PackID','另owner字段；只给注册ID清单、不覆盖现有包、不混入免费Pack')
add('实现核对','客户端/服务端','504每日刷新/505关联/至尊进阶','行为','未本窗运行','绑定主实例；每日限购真重置；每转消耗5；阶段按S数；400H可进阶','本轮只出方案；这些需要linkang-54导表+实机证明，不能记方案已通过即实现已通过')
with (OUT/'落地清单.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(changes)
print(json.dumps({'proposal':str(OUT/'方案.md'),'csv_rows':len(changes)},ensure_ascii=False))
