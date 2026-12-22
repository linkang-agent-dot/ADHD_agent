"""Add a self-contained discussion chapter to the existing numeric v1 report."""
from pathlib import Path
from collections import Counter,defaultdict
import csv,io,json,hashlib,html,shutil,subprocess
import markdown
from bs4 import BeautifulSoup
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039';E=R/'数值配置_v1_1502'
M=json.loads((O/'两方案_精确采购与供币模型.json').read_text(encoding='utf-8'));S=json.loads((O/'往期BP与累充_原始证据.json').read_text(encoding='utf-8'))
def table(raw):
 a=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'));return {r[0]:dict(zip(a[5],r)) for r in a[6:] if r and r[0]}
def wt(key):return Path(f'D:/X3Worktrees/bf-slot-bp-cum-{key.lower()}-20261106')
def tab(key,name):return table((wt(key)/'gdconfig/tsv'/f'{name}.tsv').read_bytes())
ITEMS=tab('A','Item__Item');names={k:x['Name'] for k,x in ITEMS.items()}
def item(i,q):return f'{names.get(str(i),"名称待查")}（{i}）×{q:,}'
def mt(headers,rows):return '\n|'+'|'.join(headers)+'|\n|'+'|'.join('---' for _ in headers)+'|\n'+''.join('|'+'|'.join(str(v).replace('|','／').replace('\n','；') for v in row)+'|\n' for row in rows)+'\n'
def money(v):return '$'+f'{v:,.2f}'
def inventories(key):
 rw=tab(key,'Reward__Reward');groups=defaultdict(Counter)
 for x in rw.values():groups[x['RewardID']][x['ItemID']]+=int(x['MinNum'] or 0)
 return groups
groups=inventories('A')
def goods(c):return '；'.join(item(i,q) for i,q in c.items() if q)
def flags(r):return '高级＋至尊／$29.98' if r['advance'] and r['super'] else '至尊／$19.99' if r['super'] else '高级／$9.99' if r['advance'] else '不买付费轨'

md='''# 外部供币：BP 与累充（两套本地草案，待用户拍板）

用户关心：补齐 BP／累充后，普通皮约 $500、私密皮约 $800 是否还守得住，以及这次到底多给了多少东西。

**状态：本节是 !5229 之后的新增讨论草案，不在该 WIP MR 中，不推不合。两套 TSV 独立落 WT；旧十页数值属于 !5229 基线。正式窗口仍是 11-30～12-06 七天，至尊皮肤（5304411）仍只走积分榜。**

## 两种处理办法

'''
rows=[]
for key in ['A','B']:
 p=M['plans'][key];a=p['skins']['5304403']['all_current_channels'];b=p['skins']['5304405']['all_current_channels']
 rows.append([p['parameters']['label'],str(p['parameters']['gates'][0])+'／'+str(p['parameters']['gates'][1]),'主链＋抢购币量×0.8，少给的币按原名义100钻/枚补钻' if key=='A' else '主链和抢购币量不变；普通3800、私密5300、阶段中间档4500；榜资格3800',money(a['minimum'])+'／'+money(b['minimum']),money(a['P50'])+'／'+money(b['P50']),money(a['P90'])+'／'+money(b['P90'])])
md+=mt(['方案（全称）','普通／私密耗币门槛','供币处理','七天最低实付','采购基准P50','采购基准P90'],rows)
md+='''
**推荐“保持2500/4000门槛，重分配供币”**：对已有累计轨、排名门槛及主池养成敞口改动较小。主链单币毛成本由约$0.20变成约$0.25，玩家仍按全部供币拿约$500/$800两皮；拿走的币用钻补回原名义账，不假称养成整活动ROI已闭合。

第二种方案保留熟悉的主链/抢购数量，但两皮沿途多抽1300次：普通+52%、私密+32.5%。每取一皮因此额外期望发出传奇技能书（19003）×70.2、万能传奇信物（52003）×35.0935、1小时通用加速（11004）×50.6935、兑换币（3791002）×7121.9785，尚不含新增BP实物。这个代价不能被“取皮价格仍约500/800”遮住。

两套 BP 都是20级；累计25分解锁第1级，后面每级增加100分，满级1925分。每消耗1枚星璃老虎机币（3791001）记1分，1/5/10倍率按实际耗币，不按点击次数。**不用福箱的集结/采集/情报通用任务，不共享旧BP内容**。1925分是本期预算路径推导的试配，不是数仓实测人均；满级目标与免费/中R到达情况见分档表，后续可在1000～2000耗币区间讨论调整，调整后须重算返票与物资。

## 名词与计价对照

'''
md+=mt(['项目','实际物品/ID','本节口径'],[
 ['通行证（BP）','Battle Pass；AO103794／Content3792','免费、高级、至尊三条奖励轨；至尊轨不等于至尊皮肤'],
 ['投入回报比（ROI）','奖励独立价值合计÷实际付费（同单位）','不能用礼包售价÷入场币数量当币内在价值；本期完整ROI仍未核'],
 ['采购成本分位数 P50/P90','第50／90百分位','随机拜访下完美信息最低采购成本，非真实人均付费或皮肤中奖率'],
 ['本地对照代号','方案A＝保持门槛重分配供币；方案B＝保持给币提高门槛','仅用于文件/模型对照，具体投放均按下列实物ID与数量列出'],
 ['入场币',item('3791001',1),'用于实际消耗、累计取皮与BP进度；本节BP/累充发的是它'],
 ['兑换币',item('3791002',1),'老虎机主池产出；不是入场币，不能直接与BP币数或店深相加'],
 ['兑换币宝箱',item('3791003',1),'5/10/20兑换币，70%/25%/5%；每箱均7；已包含于主池单币均5.478445'],
 ['充值积分','PackPrice.Points','例如$4.99包给50分，$9.99给100分；积分不是美分'],
 ['普通/私密',item('5304403',1)+'；'+item('5304405',1),'固定累计档，不是随机皮肤概率'],
 ['至尊通行证','Pack3791202／$19.99','BP档名；不发至尊皮肤5304411。高级3791201要另买$9.99']])
md+='\n## 往期结构、数量和每美元给币\n\n来源origin/dev_festival'+(O/'01_往期BP与累充结构对照.md').read_text(encoding='utf-8').split('来源origin/dev_festival',1)[1]
md+='''
## 新老虎机BP：20级完整实物清单

高级$9.99／Price107／100充值积分；至尊$19.99／Price111／200积分，均本期限购1。两档可分别购买，合计$29.98；**至尊不包含高级轨**，仅让生效期间新领取的免费轨翻倍，已领免费不追补。

免费/高级/至尊20档币数合计为10/44/160；至尊把免费币再加10，故全买全领合计224入场币。旧福箱对应7/35/128钥匙，以原名义钥匙$0.25对老虎机币$0.20约1.25倍换算，低量档累计取整到10/44/160；其余同款实物逐档不变。**这个是原草案名义币值的相对替换说明，不是实际内在价值或完整ROI结论。** 新包不照搬“2000%/2350%”展示标签。

'''
lv=sorted([r for r in tab('A','ActvBattlePassScore__BattlePassScoreReward').values() if r['Group']=='3792'],key=lambda r:int(r['Level']))
md+=mt(['付费轨／前提','现金','新增星璃老虎机币（3791001）','满级新增币/美元（仅币数量，不是完整ROI）'],[
 ['高级通行证；20级全领','$9.99','44枚',f'{44/9.99:.4f}'],
 ['至尊通行证；20级全领，所有免费均在生效后领取','$19.99','160枚＋免费额外10枚＝170枚',f'{170/19.99:.4f}'],
 ['高级＋至尊；同上','$29.98','44＋160＋免费额外10＝214枚；另有原免费10枚',f'{214/29.98:.4f}']])
md+='\n直接累计积分模式（ScoreMode=1）已按真实共享消费链核实：生成UpgradeTotalCount为0～1825，服务端与UI判断均再加本档Count，实际领取门槛为25～1925。server/MakeLink.py把CSSharedHotfix/Game编入服务端，不得只查server目录未命中就判该模式无效。此为静态链路核实，实机仍未验。\n'
md+=mt(['等级／累计耗币','免费轨（未翻倍）','高级轨 $9.99','至尊轨 $19.99'],[[str(i+1)+'／'+str(M['bp']['unlock_threshold'][i]),goods(groups[r['FreeReward']]),goods(groups[r['AdvanceReward']]),goods(groups[r['SuperReward']])] for i,r in enumerate(lv)])
full=Counter()
for r in lv:full.update({i:q*2 for i,q in groups[r['FreeReward']].items()});full.update(groups[r['AdvanceReward']]);full.update(groups[r['SuperReward']])
md+='\n两档全买、20级全领且免费均在至尊生效后领取：'+goods(full)+'。免费翻倍份不能再当成单独第三个BP购买奖励；早领免费后再买至尊会少于此上界。\n'
official=json.loads((E/'整活动价值复核/官方完整道具价值摘录.json').read_text(encoding='utf-8'));value_rows=[];subtotal=0
for iid,q in full.items():
 if iid=='3791001':continue
 v=official[iid];assert isinstance(v['gems'],(int,float));g=q*v['gems'];subtotal+=g;value_rows.append([item(iid,q),v['gems'],f'{g:,.4f}','官方快照“道具表”第'+str(v['row'])+'行'])
assert abs(subtotal-80666.6656)<1e-6
md+='\n### BP非币实物：单价、数量和官方面值小计\n\n来源：`第3包_20261030/_sources/X3礼包投放整理_官方快照_20261030.xlsx`（SHA256 `844e09cad0097fe7eab1d7f6fa5716f7944f4adc72f18205478bf268ab8c5ee4`），摘录位于`数值配置_v1_1502/整活动价值复核/官方完整道具价值摘录.json`。这里只算上面全轨全领的18种非入场币实物，免费轨的原奖励也在内，不能直接除以$29.98当付费BP完整ROI。\n'
md+=mt(['实际物品与给量','官方单价（钻/件）','数量×单价（钻）','具体出处'],value_rows)
md+='\n合计官方面值 **80,666.6656钻**，仅作同一本账的物资小计；原有224入场币已有1925耗币的达标前置、且已进入反馈模型，不再虚构独立币值加一遍。只将传奇技能书19003由1000改500钻、万能传奇信物52003由5000改1000钻的双参数敏感性小计为54,666.6656钻；其它物品仍用官方面值，因此不能称“全部实际成交价值”。通用加速合500分钟，建造/研究各180分钟另列。\n'
md+='''
## 专属累充：档位与每档给币

所有档都是累计充值积分达标后各领一次；并非在每个档重新支付一次，也不按当天重置。参考101048的TaskType902＋白名单语义，新建Content3793，避免串旧8505进度。

'''
for key in ['A','B']:
 p=M['plans'][key]['parameters'];total=0;rr=[]
 for i,(points,q) in enumerate(zip(p['cum_points'],p['cum_coins'])):
  total+=q;rr.append([str(i+1),points,'约'+money(points/10),item('3791001',q),total])
 md+='\n### '+p['label']+'\n'+mt(['档','累计充值积分','名义美元附近（非精准最省路径）','本档实际奖励','累计入场币'],rr)
 md+='\n满档累计'+str(total)+'枚；以$99.99/1000积分的标准代表路径到20000分为$1999.80，约'+f'{total/1999.8:.4f}'+'枚/美元。真实取皮搜索使用每笔美分及Points，不用这个约数替代DP。\n'
md+='''
### 白名单：17个实际在售包候选

'''
pk=tab('A','Pack__Pack');pp=tab('A','Pack__PackPrice');white=json.loads((O/'方案A/配置草案.json').read_text(encoding='utf-8'))['whitelist']
md+=mt(['品类','Pack ID与名称','价格／积分','售卖边界'],[['老虎机主链' if pid.startswith('37911') else '新BP' if pid.startswith('37912') else '抢购第2期' if pid.startswith('211') else 'W3通用每日',pid+' '+pk[pid]['Name'],money(int(pp[pk[pid]['Price']]['Dollar'])/100)+'／'+pp[pk[pid]['Price']]['Points'],'主玩法期间每日前缀限购' if pid.startswith('37911') else '本期每档1次' if pid.startswith('37912') else '12-05～06，实际抢购窗口' if pid.startswith('211') else 'AO103017→ActvPack3013；11-30～12-06'] for pid in white])
md+='''
“黑五通用包”暂按W3实际通用进度礼包800060～800064纳入，**待leader确认**；五款分别在第1～5天解锁，全期各限购一次，解锁后保留到活动末，不是每天五款重刷。它们不给老虎机币，却各给50充值积分和本身的养成物，$4.99／款。**精确采购已枚举0～5款通用包**：虽然多数情形同价主链更划算，累充断点处通用包仍能省一分钱，不能因零直接给币就从模型排除。101048末五包13701～13705当前实际是打捞铲补给，未机械复制。

新增BP3791201/3791202同时追加进黑五总累充100652～100656原白名单，保留所有旧SKU；专属累充仍只有17候选包。总累充、专属累充与BP可用同一笔合格现金，但现金只扣一次，不能把三份入口当三份新收入。白名单积分不会被3740美酒券翻倍；该券只加美酒，不加老虎机币/钻/VIP/充值积分。

## 七天取皮最低与随机拜访分位数

搜索包含：七日主链合法逐档前缀（每日25/50/100/250/500两次的原结构，方案A按20/40/80/200/400两次）、六个抢购会话各SKU限一次、五款全期各限一次的通用进度礼包800060～800064、免费每日1币、五次拜访/日及访问里程碑随机币、四种BP购买位、充值积分累计阈值及BP返票反馈。BP返的币再次转动会再得BP积分，反复求到固定点，20级有限，不当独立赠品直接加一遍。

BP付费先于免费轨领奖；等级默认按真实消耗积累。输出的“期望最低”是**知道拜访结果后选最便宜采购**的离散计算基准，不是实际玩家均付费，也不是承诺无信息自适应策略。P50/P90是该采购成本分布，不是皮肤中奖概率。

'''
rr=[]
for key in ['A','B']:
 for iid,which in [('5304403','普通皮'),('5304405','私密皮')]:
  for scope,lab in [('all_current_channels','全部新增渠道＋拜访'),('no_visits','不做拜访'),('preowned75_incremental','已持有预购75币，仅算本段新增支出')]:
   x=M['plans'][key]['skins'][iid][scope];rr.append([key+' '+which,lab,money(x['minimum']),money(x['mean_perfect_information_minimum']),money(x['P50']),money(x['P90'])])
md+=mt(['方案/实物','条件','最低','期望最低基准','P50','P90'],rr)
md+='\n预购75币若是为这条路径新买，须额外计其原购买现金$99.99，并检查售卖时点；它不在老虎机专属累充的W3追溯白名单。**已有沉没资产的边际价无法同时保证与零资产玩家绝对同价**，因此约500/800锚对未持有旧预购的新本段付费，已有资产优惠显式列出，不偷偷当免费。标准美元档价、不计账户旧钻/券、平台折扣及退款；本段BP买级敏感性见风险段。\n'
md+='\n## 各R预算路径与能走到哪\n\n以下是配置上能执行的预算代表路径，不冒充数仓人均或新增ARPC。表中的主池勋章期望已经含宝箱，未加阶段180/每日0～175，也未加商店/榜奖；全物品BP按实际购轨与进度另领。\n'
for key in ['A','B']:
 md+='\n### '+M['plans'][key]['parameters']['label']+'\n'
 md+=mt(['预算代表','实际付费','BP购买／等级','付费主币＋累充币＋BP币＋免费币','合计可耗币','皮肤/进度','主池兑换币期望'],[[r['label']+' '+money(r['budget_cents']/100),money(r['cash_cents']/100),flags(r)+'／Lv'+str(r['bp_level']),str(r['raw_paid_coins'])+'＋'+str(r['cum_coins'])+'＋'+str(r['bp_coins'])+'＋'+str(r['free_coins']),r['consumed'],'私密＋普通' if r['private'] else '普通' if r['ordinary'] else '不到普通固定档',f"{r['main_medal_mean']:,.2f}"] for r in M['plans'][key]['budget_paths']])
 rr=[]
 for r in M['plans'][key]['budget_paths']:
  stock=Counter()
  for row in lv[:r['bp_level']]:
   stock.update({i:q*(2 if r['super'] else 1) for i,q in groups[row['FreeReward']].items()})
   if r['advance']:stock.update(groups[row['AdvanceReward']])
   if r['super']:stock.update(groups[row['SuperReward']])
  assert stock['3791001']==r['bp_coins']
  rr.append([r['label'],f"{r['consumed']*.054+stock['19003']:.3f}",f"{r['consumed']*.026995+stock['52003']:.3f}",f"{r['consumed']*.038995+stock['11004']:.3f}",goods(stock)])
 md+='\n以下是**主池均值＋本路径BP**的三类养成数量；不含阶段、商店及榜奖，不能当全活动总量。最后一列列出该路径BP的全部实物，以免把通行证只按币估值。\n'
 md+=mt(['预算代表','传奇技能书（19003）数量期望','万能传奇信物（52003）数量期望','1小时通用加速（11004）数量期望','本路径BP全部实物（按实际轨与等级）'],rr)
md+='''
免费行按完整七天拜访期望四舍五入代表，不是保证每人都有该数。小R可用兑换币换成长/分钟；互动道具（1230）×1价格10000兑换币和头像框（5304412）×1价格1000仍按福箱。大R要冲普通/私密档；超R取得两皮后仅能继续争排行榜至尊皮与稀有物，是否愿继续花费需要实测偏好，不能因有无限加速就宣称超R一定继续。

本模型把每笔BP钱计入总预算，所以不能将“新增$29.98 BP”直接加到原收入上；买BP会替代一部分主链。相同预算下主币路线上不必买高级轨（其养成物可能有吸引力），这也是必须同时展示其它实物的原因。3735通用英雄/船只包未被擅自纳入专属白名单；若实际跨货架分流20%预算，会使进度低于表中专注老虎机的最优路线，不能给两个玩法各算全份预算。

## 总投放、兑换池深与回收敞口

'''
md+=mt(['方案','全部已列正常规则入场币最大（含旧预购75）','主池含箱兑换币期望','兑换币独立极值（再加阶段/每日）','传奇技能书独立上界，非同时取满'],[[key,x['caps']['max_entry_including_preowned75'],f"{x['caps']['mean_medals_main_only']:,.2f}",x['caps']['separate_medal_upper'],x['caps']['not_simultaneous_book_upper']] for key,x in M['plans'].items()])
md+='\nBP全轨额外实物完整清单已在上面列明；主池每次平均传奇技能书（19003）0.054、万能传奇信物（52003）0.026995、1小时通用加速（11004）0.038995。三种分别乘各R耗币量，再加已领取BP、阶段、商店与榜奖，不能只看单价、不算给多少。以上上界分别取极值，不能合成同一个玩家同时拿满；没有服组人数与真实持仓，不能把人均上界当实际发行。\n'
md+='\n21档兑换有限总价152498兑换币；全满五张返场卡者有效有限价120848，核心材料池43600。两套仍有1兑换币换1分钟通用加速（11001）×1不限次，能消耗余额不代表有足够吸引力。入场币3791001和未开箱3791003回收2100=钻石1002×1；勋章3791002回82062012=1分钟加速11001×1。独立复查发现“只配主AO”不能转换子AO未领奖励，**已补配置**：BP103794、专属累充103795各配3791001→2100；每日103792配3791002→82062012，主映射不变。BP全未领币最多224枚换224钻；累充全部未领币，保持门槛方案2232枚换2232钻、保持给币方案4460枚换4460钻；每日最多175勋章换175分钟。它们是上述投放中未领取部分的替代，不能和已领取/已消耗全部奖励再次相加。\n'
md+='\n补发路径按本AO映射直接转换邮件附件；背包路径先查余量、成功扣除才补偿，所以同批后处理AO读到0，不会给同一余额再补一次。三个CloseType均1，正常全领奖不会提前关闭。**硬边界：主、每日、兑换、BP、累充必须同服同一实际结束秒；禁止主玩法仍在时单独提前下线每日/BP/累充**，否则子AO会回收全背包同币。若要支持单独提前关子AO，需程序增加主消费期守卫或仅转换邮件；当前草案不支持这种操作。每日508接入真实SendActivityRewardMail及在线/离线全顺序仍交ed实测，静态修法不等于运行验收。\n'
md+='\n完整ROI仍缺通用技能碎片（55000）×1、幸运家具木匣（154002）×1及五返场卡的独立价值与实际需求数据；原9/10缺口没有被“多了BP”消掉。方案A补钻使用原草案名义100钻/币，保持对应SKU原名义账；这是守同一口径的配置相对变化，不是声明全活动价值通过。\n'
md+='\n## 晚入场与七天节奏\n'
rr=[]
for key,x in M['plans'].items():
 for row in x['late_entry']:rr.append([key,row['days'],money(row['ordinary']['P50']),money(row['private']['P50']),row['window_assumption']])
md+=mt(['方案','剩余天数','普通皮采购P50','私密皮采购P50','窗口边界'],rr)
md+='\n11-30开主玩法/BP/专属累充三份同秒窗口；11-30～12-04用免费、拜访、主链与BP稳定推进；12-05～06抢购第2期补币但与3735/全球累充同预算竞争。晚入场模型假设能覆盖最后两天抢购；如果进场更早却在抢购前离开，或实际时段少开，不能照用同样价格。结束前先开兑换币箱/领取BP和累充，回收不自动等于替玩家实现所有商店价值。\n'
md+='''
## 已发现的程序/运行边界，不由TSV假装解决

1. `BuyLv=0`只表示草案不展示钻石买级入口；当前服务端`CheckAddBattlePassScoreLevelReq`未检查该开关。需要ed/服务端owner补齐并验证，**不宣称配置已经彻底禁止钻买级**。因为取皮门槛都高于1925，取皮最省路径本来必满BP，另做“允许满BP补贴”上界得到相同的约500/800价格；小R预算的BP进度会受库存钻石/强请求影响，部署前必须关闭这个缺口或重算允许买级的路径。
2. TaskType440来自正常Storage消耗事件；GM已过滤，3791001.IsCount=1。要用成功转动、失败返还、活动回收、退款回扣各验一次，确保不为非真实抽奖重复记分；不能只凭配置指向440就称实测成功。
3. BP高级/至尊购买位独立，至尊免费翻倍只对生效后未领档，退款继承既有3715策略；不清免费已领位，不能写成每次退款可无限翻倍。本模型为有效未退款标准支付路径。
4. 两新AO不在GroupSchedule自动绑定；都需要独立iGame单且同窗同服，不能因为Group168或同Content命名就认为已经开。前后端还要与507/508新老虎机代码及正确协议tag组合。
5. BP行ID按`Group*100+Level`，任务编码按`Content*10000+TaskID`，所以本次Task3791必须小于10000；新Content/Group3792未共享旧期。ID/奖励序号已在dev、master、dev_festival及!5229源四份核空。

## 新配置、提单待办及待拍板

'''
for key in ['A','B']:
 d=O/f'方案{key}';meta=json.loads((d/'配置草案.json').read_text(encoding='utf-8'));exp=json.loads((d/'导表回执.json').read_text(encoding='utf-8'));commit=json.loads((d/'本地提交.json').read_text(encoding='utf-8'))['commit']
 md+='\n- '+M['plans'][key]['parameters']['label']+'：`'+meta['wt']+'`，分支`'+meta['branch']+'`；本地提交`'+commit+'`；改'+str(len(meta['paths']))+'张TSV，官方全量导表exit '+str(exp['exit_code'])+'，日志`'+str(exp['log'])+'`。只本地，未推合；会所素材/DK强校验因无client目录跳过，不能替代实机。\n'
md+='\n新AO103794（22/BP3792）与103795（5/累充3793）已写入黑五iGame提单总表两条**待办**；未实际提iGame/部署。服号、时区、起止秒与方案选择仍待固定。BP包3791201/3791202独立，新增奖励组3798101～3798160、3799101～3799110；有序Reward行号及三分支精确SHA见各方案配置草案JSON。\n'
md+=mt(['影响顺序','待定问题','推荐/边界'],[
 [1,'选保持门槛重分配供币，还是保持给币提高门槛','推荐前者，保持取皮沿途主池养成敞口；后者多抽1300次，先评养成冲击'],
 [2,'20级/满级1925耗币与10/44/160币、$9.99/$19.99','均为新BP推荐值，未冒称用户已定；至尊名为BP，不发至尊皮'],
 [3,'专属累充返点曲线','保持门槛方案10档2232币、含7000积分档；保持给币方案照挖孔9档4460币'],
 [4,'通用白名单是否就是800060～800064','暂按W3逐日解锁、全期每款1次的进度包；13701～13705实际铲包，未直接混入，需leader确认'],
 [5,'钻石买级策略与成功耗币语义','推荐禁止钻买级，须补服务端校验/真实事件测试后才发布；未补前仅草案'],
 [6,'已有预购75币如何展示优惠','新现金锚约500/800；已有资产边际价会更低，明确披露，不伪造同价'],
 [7,'实际窗口与服组','11-30～12-06业务窗已定；时区/秒/SID待leader统一，BP累充各提独立单'],
 [8,'完整ROI/实际满级率及需求','未知七SKU/人群/余额不填0，不承诺收入或所有BP人均满级']])

# A small inline scientific-free report chart; no external resources.
labels=[('原v1全渠道',489.66,789.61),('保持门槛＋重分配供币',M['plans']['A']['skins']['5304403']['all_current_channels']['P50'],M['plans']['A']['skins']['5304405']['all_current_channels']['P50']),('保持给币＋提高门槛',M['plans']['B']['skins']['5304403']['all_current_channels']['P50'],M['plans']['B']['skins']['5304405']['all_current_channels']['P50'])]
svg='<svg viewBox="0 0 1000 280" role="img" aria-label="两皮采购基准P50与旧版本对比" style="min-width:900px;width:100%;height:auto;background:#f5ead2">'
for i,(label,v,w) in enumerate(labels):
 y=28+i*82;svg+=f'<text x="18" y="{y+12}" font-size="15">{html.escape(label)}</text><rect x="260" y="{y}" width="{v*.72}" height="23" fill="#b47831"/><text x="{270+v*.72}" y="{y+17}" font-size="14">普通 {money(v)}</text><rect x="260" y="{y+29}" width="{w*.72}" height="23" fill="#23475d"/><text x="{270+w*.72}" y="{y+46}" font-size="14">私密 {money(w)}</text>'
svg+='</svg>'
md=md.replace('## 名词与计价对照','<div class="table-wrap">'+svg+'</div>'+ '\n\n图为标准无退款支付、随机拜访下的离散最省采购P50，不是运营人均。\n\n## 名词与计价对照',1)
ind=O/'独立数值复查.json'
if ind.exists():
 j=json.loads(ind.read_text(encoding='utf-8'));md+='\n## 独立数值复查\n\n'+j.get('summary','见JSON')+'\n\n以下人工意见按原文保留，所审为修复关期映射前的两案；其中第4项已用上节三条配置映射修补静态缺口，同服同秒、禁止提前单关及运行测试仍是硬边界。\n\n'+ '\n'.join('- '+str(x) for x in j.get('human_review',[]))+'\n'
delta=O/'补发回收修复增量复核.json'
if delta.exists():md+='\n最新补发回收修复的独立差量证据另见`外部供币_BP与累充_2039/补发回收修复增量复核.json`；旧冻结台账不改写成新提交通过。数值独审的正常给币、采购和完整ROI结论须与该差量一起读。\n'
config_meta=O/'配置审查_推荐A/meta.json'
if config_meta.exists():
 reviewed=[]
 for n in range(1,5):reviewed.extend(csv.DictReader((config_meta.parent/f'ledger_part{n}.csv').open(encoding='utf-8-sig')))
 counts=Counter(r['结论'] for r in reviewed)
 if not counts['']:
  md+='\n## 配置审查与最新差量边界\n\n推荐方案对五个AO的446条原冻结台账已完整，'+str(counts['通过'])+'通过／'+str(counts['不通过'])+'不通过或未核／'+str(counts['不适用'])+'不适用；这是台账完整，不是446条全部通过，也不是同等数量的独立BUG。规则换行与子AO关期映射两类问题已在最新提交独立差量复核，原台账保留原ref。已确认仍需程序补的是BuyLv服务端拒绝；其它运行、资源、实际提单、人口与完整价值按模块汇总在`外部供币_BP与累充_2039/配置审查_问题处置.md`。备选方案只做数值与修复差量核对，未冒称另跑446条。未执行新507/508程序编译、部署、真实支付或连续录屏。\n'
(O/'02_老虎机BP与专属累充_两方案待审.md').write_text(md,encoding='utf-8')
p=E/'数值配置_v1说明.html';raw=p.read_text(encoding='utf-8');backup=O/'新增BP章节前_v1说明.html'
if not backup.exists():shutil.copyfile(p,backup)
soup=BeautifulSoup(raw,'html.parser')
for selector in ['#tab-10','#panel-10','#bp-draft-banner','#bp-draft-table-style']:
 node=soup.select_one(selector)
 if node:node.decompose()
style=soup.new_tag('style',id='bp-draft-table-style');style.string='#panel-10 th,#panel-10 td{min-width:6.5em}';soup.head.append(style)
button=soup.new_tag('button',id='tab-10');button.attrs.update({'role':'tab','aria-controls':'panel-10','aria-selected':'false','data-index':'10','tabindex':'-1'});button.string='外部供币：BP与累充';soup.select_one('nav.tabs').append(button)
section=soup.new_tag('article',id='panel-10');section.attrs.update({'role':'tabpanel','aria-labelledby':'tab-10','tabindex':'0','hidden':''});section.append(BeautifulSoup('<h2>11 / 外部供币：BP与累充</h2>'+markdown.markdown(md,extensions=['tables','fenced_code']), 'html.parser'))
for t in section.find_all('table'):
 wrapper=soup.new_tag('div',attrs={'class':'table-wrap'});t.wrap(wrapper)
soup.select_one('main').append(section)
banner=soup.new_tag('aside',id='bp-draft-banner');banner.attrs['style']='margin:12px auto;padding:18px;max-width:1180px;border:3px solid #b47831;background:#fff4dc;color:#172b3c;overflow-wrap:anywhere';banner.append(BeautifulSoup('<strong>新增待拍板：BP＋专属累充，两套本地草案</strong><p>请看最后一个分页“外部供币：BP与累充”。推荐保留2500/4000耗币门槛并重分配供币，普通/私密采购P50约$499.65/$799.60；另一案保留给币、改3800/5300门槛。新增内容不在!5229，未推未合；旧十页是该MR基线，不应把旧模型和新供币混算。</p>', 'html.parser'));soup.body.insert(0,banner)
p.write_text(str(soup),encoding='utf-8')
mdpath=E/'数值配置_v1说明.md';old=mdpath.read_text(encoding='utf-8');marker='<!-- slot-bp-cum-discussion-chapter -->'
if marker in old:old=old[:old.index(marker)]
mdpath.write_text(old.rstrip()+'\n\n'+marker+'\n\n'+md,encoding='utf-8')
(O/'说明页哈希.json').write_text(json.dumps({'html_path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'tabs':11,'new_chapter':'panel-10','draft_not_in_mr_5229':True},ensure_ascii=False,indent=2),encoding='utf-8')
print('DISCUSSION_PUBLISHED_11_TABS',len(md),'characters')
