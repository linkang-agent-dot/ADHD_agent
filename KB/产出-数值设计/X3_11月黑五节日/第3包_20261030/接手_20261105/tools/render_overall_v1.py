"""Render one coherent, pending-approval numeric version as MD and self-contained HTML."""
from pathlib import Path
import json,html,hashlib
import markdown
R=Path(__file__).resolve().parents[1];D=json.loads((R/'整体数值_v1_证据/计算结果.json').read_text(encoding='utf-8'))
MD=R/'03_老虎机整体数值_v1.md';HTML=R/'03_老虎机整体数值_v1.html'
names={'COIN':'普通币E','CORE':'大奖核H','BOX':'补给箱B','COUPON':'3740双倍券','19003':'传奇技能书','4302':'养成自选箱','52003':'万能传奇信物','5304403':'基础传说5304403','5304405':'私密5304405'}
def rewards(rs):return '＋'.join(f'{names.get(i,i)}×{n}' for i,n in rs)
def table(headers,rows):return '\n'.join(['|'+'|'.join(headers)+'|','|'+'|'.join(['---']*len(headers))+'|']+['|'+'|'.join(str(v) for v in r)+'|' for r in rows])
def money(x):return f'${x:,.2f}'
def pct(x):return f'{x*100:.4f}%'
def num(x):return f'{x:,.2f}'
packs=table(['价格','S数量','附带钻石','2022道具数','每日限购'],[[money(p['cents']/100),p['S'],p['gems'],p['vip'],p['daily_limit']] for p in D['paid_packs']])
groups=table(['组合','概率','本次×1奖励'],[['全不同' if g['same']==1 else f"符号{g['symbol']}·{g['same']}同",pct(g['probability']),rewards(g['reward'])] for g in D['groups']])
stages=table(['累计消耗S','本档奖励（非累计）'],[[gate,rewards(rs)] for gate,rs in D['stages']])
scenarios=table(['定位情景','指定实付','总消耗S（含免费7）','书/箱/信物期望','未兑换E/H期望','材料ROI上界不含VIP/含VIP'],[[s['role'],money(s['cash_usd']),s['spent_S'],f"{s['main_expected']['19003']+s['stages'].get('19003',0):.2f} / {s['main_expected']['4302']:.2f} / {s['main_expected']['52003']:.2f}",f"{s['E_mean']:.2f} / {s['H_mean_before_cosmetic_spend']:.2f}",'—' if not s['cash_usd'] else f"{s['roi_no_vip_upper']:.4f} / {s['roi_with_vip_upper']:.4f}"] for s in D['scenarios']])
core=table(['倍率','完整至尊首次消耗均值','S的P10/中位/P90','按5S/$名义耗用','实际补500S档的期望实付'],[[f"×{m['multiplier']}",f"{m['mean_first_S']:.1f}S",'/'.join(f'{x:.0f}' for x in m['S_p10_p50_p90_p99'][:3]),money(m['nominal_mean_usd_at5S_per_usd']),money(m['greedy_99_99_policy_expected_cash'])] for m in D['core_models']])
compare=table(['指定实付','旧v2老虎机上界','本整体版上界（含H回收）','福箱同预算可行路径下界'],[[money(x['cash']),f"{x['slot_previous_upper']:.4f}",f"{x['slot_whole_v1_upper_incl_H_recycle']:.4f}",f"{x['box_lower']:.4f}"] for x in D['comparison']])
history=table(['历史R级','马戏14天节日总花费中位','机械摊7天参考','样本人数'],[[x['role'],money(x['whole14day_circus_p50']),money(x['seven_day_linear_reference_not_forecast']),x['users']] for x in D['history_R_budget_reference']])
minpaths=table(['目标','七天整数最低采购','五价档购买次数'],[[str(x['target_S'])+'S',money(x['cash_usd']),'/'.join(map(str,x['counts']))] for x in D['minimum_paths'] if x['target_S'] in [500,2000,3000,4000]])
md=f'''# 星璃老虎机整体数值 v1｜完整讨论版

用户关心：从少量参与到追星璃私密、再到至尊整套，整条玩法各花多少、给多少，是否与现有外显阶梯一致。

**本版提议一条整体路线：25S给首档 → 2000S基础传说 → 3000S星璃私密 → 4000S完整至尊硬保底。所有价格、门槛、H兑换与3740联动均未批准、未写配置。** 旧《02_私密皮投放方案_待审》不再单独拍板；本版中的3000S也只是整版讨论基线。

## 1. 先把一版说完整

|层级|本版内容|获取方式|讨论中的深度|
|---|---|---|---|
|日常参与|技能书、自选箱、通用信物、普通币E|216联合结果/13组合随机|免费1S/日，首档25S|
|大奖进度|大奖核H|31.1995%请求获得H；阶段固定补H|H只换外显组件|
|基础传说|5304403（104403）|2000S累计固定1件|最低$399.78；4包99.99实付$399.96|
|星璃私密|5304405（104405）|3000S累计固定1件|最低$599.75；6包99.99实付$599.94|
|完整至尊|基础皮＋5304411＋5304412＋82046|H合计2800；4000S固定阶段H保证兜底|常用99.99补货策略均值见下，8包$799.92兜底|

“星璃”在本文指私密道具5304405，不含取得英雄本体的额外成本。目标玩家要已有星璃本体或存在可验证的同期本体渠道；目前两款私密皮都还没挂Reward，不能称已从累充删除。福箱角色艾琳娜5304704保留累充名额，另线落实。

## 2. 售币与完整供给

S=3791001，每次×1消耗1S；×5/×10分别消耗5/10S，只随机一次、所有奖励及榜分同比放大。不得用独立三轴概率代替216联合分布。

{packs}

每天免费1S，七天7S。付费全期最多9975S、$1994.58，合计9982S；五档相同比例，尾数仅带来很小差异。礼包直给钻石/VIP保留，S不与打捞铲混用，不加入任何多倍券BonusItemIDs，也不由E/H/B反向兑换。

七天整数最低采购（价格顺序4.99/9.99/19.99/49.99/99.99；各日限购都满足）：

{minpaths}

最低采购是七天规划、零初始库存且有7次免费重置的结果，不是上线当日价。每日满购最多1425S，不能一天达成2000/3000S。售币包的每日刷新与总次数须在最终配置和真实支付中验证，不能只凭Pack表有行就声称生效。

## 3. 三层奖池：随机材料、H进度、固定外显

13类合计100%，对应原P2的216条联合结果，ID/符号/权重保留：

{groups}

符号1=B，2=19003，3=4302，4=E，5=52003，6=H；显示顺序4/6/1/2/3/5。B内只出E20/40/80，概率70%/25%/5%，每箱期望28E；不额外塞H、S或养成物，避免二层随机账失控。普通箱使用新专属Reward组，不改现役1074的共享内容。

每消耗1S的原生产出期望：书0.054、自选箱0.038995、通用信物0.026995、E15.088565（已展开B）、H0.451995。**私密/基础/至尊本体的主池直接掉率均0**。31.1995%是请求获得H的概率，不是获得皮肤的概率；×10改变波动，不改变每消耗S的期望。

## 4. 九阶段与2800H硬保底

{stages}

阶段按累计实际消耗S计，非请求次数，整期一次、不日重置。全领合计：E120、技能书3、H2800、基础/私密各1、3740券1。最后一档H1680使**即使随机H为0，累计阶段也恰好支付全部2800H组件**；没有“抽得越多再返S”的递归放大。

H兑换：5304411需2100H、5304412需500H、82046需200H，各限1；基础皮2000S已保底。2800是本版跟随整条阶梯重新定的讨论值，未沿旧1600H照抄，否则基础皮前移后会使整套通常在约$500提前齐、削弱$600私密后的目标。

## 5. 星璃与至尊：期望、最低、保底分开

- **星璃私密**：3000S固定发1件，达到并成功领奖为100%，之前本渠道为0；没有随机提前私密。七天最低$599.75；按六包99.99的明确购买路线，期望实付等于确定实付$599.94。它与现有$600私密累充锚对齐，是本版的讨论建议，用户尚未同意。
- **完整至尊**：固定消耗门槛保证在4000S可齐；七天最低兜底采购$799.73，常用八包99.99为$799.92。由于随机H，有可能提前齐；理论最早受基础皮限制为2000S，极端最低采购$399.78，这不是可宣传的正常成本。
- 研究模拟每个倍率各50,000样本，固定种子，结果如下。名义耗用=消费S/5；**名义耗用不是实际买包付的钱**。

{core}

实际补货策略：只买99.99档，每包500S、日限2；库存不足下一抽才买，日限用完顺延次日并领当日免费，足够H并有基础即停。未消耗的已购S仍是库存，不能从实付里扣掉。模型也保存逐样本事后最低采购均值，但那含未来中奖信息，不能当作可执行购买策略。

×1在3000S样本中未观察到整套提前齐（不是理论概率0）；×5约{pct(D['core_models'][1]['full_by_3000'])}、×10约{pct(D['core_models'][2]['full_by_3000'])}。所以本版是“主要消费深度阶梯”，没有硬性禁止至尊早于私密；若要求绝不早于私密，需要另加兑换阶段门槛，单列待拍板。

历史依据：现役可核私密累充为$600；10-08的$400私密BP计划已在10-10撤销，不能用作现役成交锚。外显价位阶梯曾要求填补$400～600空档、让更深目标继续承接，本版以传说约400、私密约600、整套约800实现这一条线，不能解读为已有用户批准。

## 6. 各R级的预算路径与期望产出

以下是**投放定位情景，不是实测R级平均花费，也不是付费预测**。预算分配给老虎机、买哪档与次数明确后，才能得到这些期望；各R级真实参与率/花费还需上线后数据验证。

{scenarios}

书含已达阶段；自选箱、信物为主池期望。E包括主池、B展开、已达阶段和每日；H为外显兑换前库存期望。它们不是一次实际发奖量，也没有假定每位玩家都同时买空所有货架。表中按七天均匀×1消耗，每日采用真实符号顺序/动态前置的14状态Markov精算。

中R示例拿257S，不到基础/私密；大R示例1007S，仍无保证皮肤，×1达到3000分上榜资格的模拟概率{pct(D['scenarios'][3]['rank_qualify_probability_x1_simulated'])}，更不保证前20。超R示例3007S保证私密和基础，不保证完整至尊；4007S情景才有完整至尊确定保底。

历史对照（复用已存马戏14天回归，整节日、所有节日模块合计的付费玩家中位；非本活动预算）：

{history}

“摊7天”仅为机械参考，不是时间稳定性已证实的预测。超R参考约$166/周远低于追私密$600，所以私密只定位顶部追求，不能宣称超R普遍可得。小中R单笔主要在4.99～19.99舒适区，49.99情景本身就更积极，不能拿情景标签代替真实R分群。

## 7. 双货币、每日与兑换的闭环

S只负责入场；双产出货币为E/H。B只是装E的随机箱，不是第三种兑换币。流向：现金/免费→S→材料＋B/E/H；E→材料/钻石；H→外显组件。没有E/H/B→S、H→材料或跨节日换币入口。

|E货架|单次消耗|单次所得|全期限购|
|---|---|---|---|
|技能书|80E|19003×1|20|
|金属|80E|55101×4|25|
|木板|80E|55100×10|25|
|信物|160E|52003×1|10|
|尾币|80E|钻石250|不限次|

高价值货架合计7200E/45000钻；吃完后边际为3.125钻/E。整数兑换、余数/限购真实执行，不能把均值币数直接当保证可换数量。H货架如第4节，各限1；不重复补领、不换回H。

|每日顺序|收集符号|本档目标|奖励E|
|---|---|---|---|
|1|4|1|10|
|2|6|3|10|
|3|2|3|15|
|4|1|2|15|
|5|3|2|20|
|6|5|2|30|

每日最多100E，七天700E，不返S、不出H；前档“达标”解锁后档，不是领完才解锁，未解锁期间不追溯。AO103792仍为505独立壳，数据/领奖唯一归主103791；兑换AO103793使用现有13。七天边界、UTC刷新和主实例唯一绑定仍须实现验收。

## 8. 3740联动：一张券、一个老礼包，不翻老虎机供给

**本版讨论值：500S阶段额外1张2倍券，整期每人最多1张；只用于Pack11600（$19.99），BonusItemIDs只放7002异国美酒。** 现役11600→Reward8994实际是10瓶，券后共20瓶、额外10瓶；不再把旧稿的候选当已定白名单。4903007本版不放。

联动封顶：获券本身不收费；若使用需额外实付$19.99。未使用时只是一张券库存，不预发10瓶进老虎机主账。已使用路线把整个$19.99和20瓶单列；按相同礼包现价作比较，其基础10瓶对应$19.99、券补贴额外10瓶，现金与原物不重复计价。最低达500S采购$99.87，再买美酒总$119.86；它是老礼包再转化路径，不降低私密/至尊的S门槛。

老虎机所有售S包、E/H/B、现金钻石1002、VIP包装2022、充值积分均不进入BonusItemIDs。券倍率不放大累计消耗或榜分。规则字段讨论值：ActivityCfgID103791、PriceDollar1999（美分）、PackIDs=[11600]、BonusItemIDs=[7002]、Multiplier2，CouponItemID/规则ID待占号；目前正式GiftCoupon TSV尚未落，不能声称现役可用。

备券与支付由已有凭证机制冻结内容；确定取消才取消，未知支付不能释放重用；未预约券到期失效，已预约未决支付按锁定快照继续结算，退款按实际基础＋额外奖励回收，禁止靠重放/取消/退款重复得到券或奖励。真实支付、到期跨日、取消/退款和包触发条件仍须验。

## 9. 回收与全期敞口

本版建议S/E/H/未开B本期有效，余额分别走R2100、1个返1钻，**任何一个都不超过1钻**；不补VIP，不把E按正常货架价值回收。未用券不补钻。相比旧v2的仅S回收，本版新增E/H/B收口，是待用户确认的整体规则。

B需在期内打开；结束后不允许再生成过期E。实施要验证结算/领奖与回收顺序，以及晚到邮件/退款恢复物品的过期处理；不能只配一列ItemRecycle就宣称闭环已生效。

每人七天付费上限$1994.58、9975S，含免费最多9982S；每日E≤700、阶段E120、H2800、书3；基础/私密/三个H组件各限1，券最多1张/额外10瓶。满购主池期望书539.028、自选箱389.248、信物269.464、E150614.056、H4511.814。加阶段和每日，E期望上界151434.056，H兑换前期望7311.814；H全套花2800，剩余H的期望只在确实未消费时按1钻补。

概率极端的全链保守单项上界见计算JSON：技能书含主池3n＋阶段3＋E店最多20本；信物含主池2n＋E店10＋榜1最多20个。它们不是精确可达的最大值，不能把不同随机结果的互斥上界加成一个可同时达成的收益。全服敞口=每人模型×实际参与人数/购买结构；当前没有参与率，不编造GMV或总发奖人数。

## 10. ROI唯一账与同期对照

统一1USD=500钻、19003=500钻、52003=1000钻、4302取可选最优3200钻，55101=125、55100=50；2022按同历史账200钻/道具。不得混用旧替代成本表52003=2500/5000/10000。缺成交锚物和外显保留实物，外显不折钻。

总材料账含：礼包钻石/VIP＋主池（B只展开一次）＋已达阶段＋每日＋受限兑换＋到期补偿上界。E兑换用凹的分数松弛构成上界；H正常不估外显价值，只将“全部H未兑换、各返1钻”加成材料回收上界。真实兑换了H的玩家补钻更少；不把H和兑出的皮肤同时折钻。E/B残余1钻已被E松弛上界覆盖，不能再重复加。

以下含VIP、对老虎机任意倍率每日按700E作上界；福箱沿同账完整材料的可行路径下界，实际实付略有尾差，不是假定所有采购路线同ROI：

{compare}

主池之外的榜奖/多倍券美酒支出是条件项另列，不能普发给所有人抬ROI。三档福箱下界减3SE后仍高于本版老虎机上界。这里只证明这三条冻结路线比较成立，不声称所有R/所有消费路线都不高于福箱；小R因免费7S与首档补贴，ROI可更高。只有正式配置落地后的全链重算和上线监控，才代表最终投放。

## 11. 排行榜

本服整期前20，RankCondition3000分，ScoreByResult1/3/5，期望2.95985分/S；按均值约1013.56S、名义$202.71可到资格线，但随机分数与名次不保价。免费7S即使全三同最多35分。

|名次|信物52003|头衔|
|---|---|---|
|1|20|82046×1|
|2|15|82047×1|
|3|10|82047×1|
|4～10|8|82048×1|
|11～20|4|无|

满额总141信物/服/期。82046为榜1提前获＋H兑换双渠道，不能继续宣传榜1独占；榜1已有头衔则整套只需另花2600H，属于条件优势，不套给所有玩家。DAU中位104仅作本服名额规模参考，不等于104人都会付费；不足20名达线则名额留空。

## 12. 与原派单、R6、旧v1/v2相比

|模块|R6或旧版本|本整体v1|改动依据|
|---|---|---|---|
|原11-04派单|要求完整奖池/币价/阶段/ROI/白名单，不是批准任何值|兑现为这一整版及HTML|不把任务书当定稿配置|
|R6主池|216联合行，但实发QA×1技能书/信物，无预览皮肤|保留216权重，映射到材料/E/H/B|补齐真实经济层；不按QA上线|
|售币|R6无正常售币；旧v1 5S/转、30～600S；v2 1S/转、25～500S|沿v2的1S/转和5S/$结构|贴近福箱4次/$参照，五价档线性|
|外显阶段|R6九档20～430占位；v2私密2000、基础3000|基础2000、私密3000、至尊4000保底|把私密整体放回$600锚，让传说先承接$400空档|
|H经济|v2全套1600、阶段合1600|全套2800，末档H480→1680，总2800|基础前移后需防止通常约$500就整套齐；新平均深度约3700S|
|首档|v2 40S|25S/E20|4.99一包也能触及一次确定阶段奖励|
|每日/店|R6×1占位；v2已重算|沿v2的100E/日与受限货架|保留可复算材料价值，不另起估值|
|3740|白名单候选待审，未有正式券供给|500S一次性1券，11600只翻7002|让约100美元参与者有老礼包加购钩子，同时不翻S|
|回收|R6仅S→R2100；v2 E/H不补|S/E/H/B余额均1钻，未预约券失效|用最多1钻规则明确关期收口，并单列H补偿上界|
|榜|R6前100/1分/同奖励|本服前20/3000分/五段奖励|把资格和名次分开，榜奖不普发进ROI|

## 13. 待用户一起拍板

1. 是否接受本整版2000S传说／3000S私密／4000S至尊硬保底的阶梯；**不是单独确认私密3000S**。
2. H全套2800及2100/500/200拆价；是否允许随机提前至尊，还是要加“私密阶段达成后才换”的硬门槛。
3. 25～500S五价档、各日限购、每天免费1S及E货架库存。
4. 500S送一次券、仅11600×7002翻2倍；不需要该加购路线时整版移除券，不能扩进售S包。
5. S/E/H/B均以R2100返1钻的关期规则，以及未决订单处理。
6. 本服前20、3000分和82046双渠道；独立私密皮IsHide修复、获取跳转、本体资格与目标服同步验。

批准后再落正式316行清单及本版差量、占号和完整i18n；旧v2 CSV不能直接原样执行。本轮只写KB文档/模型/HTML，既有WT配置不动，不commit/push/合入、不去WIP、不碰Unity/主仓/部署/iGame。

## 14. 来源、模型与接管

- 原任务书：`C:/ADHD_agent/CodexDispatch/drafts/20261104_老虎机正式数值方案.md`；R6固定源298edf4a5bf，现役准备WT内容基线44ab、HEAD b776，详本目录README。
- 完整前版：`../老虎机正式数值_20261104/福箱对齐_v2/`及父目录v1，216结果与原始行冻结；不是只按02私密小稿发散。
- 价位/估值：共享memory `reference_x3_roi_valuation`、`project_x3_cosmetic_price_ladder`、`reference_x3_festival_spend_gradient`；历史R级取已有gradient.json，未新查询数仓。
- 本版唯一机器值：`整体数值_v1_证据/计算结果.json`；复算`python tools/calculate_overall_v1.py`→`python tools/render_overall_v1.py`。源码/冻结证据SHA保存在JSON，模型不写任何仓库。
- 13组合精确EV、七天整数DP、每日14状态精算；H首次齐套/榜资格为显式种子的研究模拟，不是运行取证。独立复查另附，不以自己计算替代审查。
'''
MD.write_text(md,encoding='utf-8')
body=markdown.markdown('\n'.join(md.splitlines()[1:]),extensions=['tables','fenced_code'])
body=body.replace('<table>','<div class="table-wrap"><table>').replace('</table>','</table></div>')
style='''
:root{--ink:#182b3b;--paper:#f3f0e8;--gold:#ab7c2f;--line:#d8d3c6;--muted:#596a73;--panel:#fffdf6}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.7 "Microsoft YaHei","PingFang SC",sans-serif}
header{background:var(--ink);color:#faf5e7;padding:40px max(24px,calc((100vw - 1200px)/2));border-bottom:6px solid var(--gold)}.eyebrow{font:14px/1.5 Consolas,monospace;color:#dbc18b;letter-spacing:.12em}
h1{font-size:clamp(32px,4vw,54px);line-height:1.25;margin:14px 0 18px;font-weight:600}header p{max-width:850px;margin:12px 0;color:#dce4e5}.status{display:inline-block;border:1px solid #c9aa67;padding:4px 12px;font-size:14px;color:#ead7af}
.route{display:grid;grid-template-columns:repeat(3,1fr);gap:0;margin:30px 0 5px;border-top:1px solid #7c8a91}.route div{padding:16px 20px 0 0}.route b{display:block;font:30px/1.5 Consolas,monospace;color:#e3c98b}.route span{font-size:15px}
main{max-width:1200px;padding:30px 24px 70px;margin:auto}.discussion{padding:18px 22px;border-left:5px solid var(--gold);background:#fff9e6;margin-bottom:28px}.discussion b{display:block}
.sim{background:var(--panel);border:1px solid var(--line);padding:24px;margin-bottom:34px;box-shadow:0 12px 35px #182b3b0a}.sim h2{margin:0 0 8px;font-size:25px;border:0;padding:0}.controls{display:flex;gap:18px;align-items:center;flex-wrap:wrap;margin:18px 0}select,button{font:inherit;padding:9px 13px;border:1px solid #a4a99f;background:white;color:var(--ink);border-radius:3px}select{min-width:220px;max-width:100%}button{cursor:pointer}.active{background:var(--ink);color:white;border-color:var(--ink)}button:focus,select:focus{outline:3px solid #c29b56;outline-offset:3px}
.metric-grid{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--line);border-left:1px solid var(--line)}.metric{padding:18px 16px;border-right:1px solid var(--line);border-bottom:1px solid var(--line)}.metric small{display:block;font-size:14px;color:var(--muted)}.metric strong{font:27px/1.5 Consolas,monospace;display:block;color:var(--ink)}.metric em{font-style:normal;font-size:14px;color:var(--muted)}
.track{height:12px;background:#dfdfd2;margin:28px 0 6px;position:relative}.fill{height:100%;background:var(--gold);transition:width .2s}.ticks{display:grid;grid-template-columns:repeat(4,1fr);font-size:14px;color:var(--muted)}.ticks span{text-align:right}.ticks span:first-child{text-align:left}.result-line{margin:16px 0 0;padding:12px 16px;background:#e9eee9;color:#274839}.sub{font-size:14px;color:var(--muted)}
article{max-width:1120px;margin:auto}article h2{font-size:27px;line-height:1.4;border-top:2px solid var(--ink);padding-top:20px;margin-top:48px}article h3{font-size:21px}p,li{overflow-wrap:anywhere}a{color:#795519;text-decoration-thickness:1px;text-underline-offset:3px}code{font:14px/1.6 Consolas,monospace;background:#e8e5db;padding:2px 5px;overflow-wrap:anywhere}.table-wrap{overflow-x:auto;margin:20px 0 24px;border:1px solid var(--line);background:#fffdf7}table{border-collapse:collapse;width:100%;min-width:630px;font-size:15px;line-height:1.65}th{text-align:left;background:#e6e9e4;color:#273c43;font-size:14px}td,th{padding:11px 13px;border-bottom:1px solid #dedbd0;vertical-align:top}tbody tr:last-child td{border:0}tbody tr:nth-child(even){background:#f8f6ed}strong{font-weight:650}li{margin:8px 0}footer{border-top:1px solid var(--line);font-size:14px;color:var(--muted);padding:22px 24px;max-width:1200px;margin:auto}
@media(max-width:700px){header{padding:27px 20px}.route{grid-template-columns:1fr}.route div{border-bottom:1px solid #687880;padding:10px 0}.route b{display:inline;font-size:25px;margin-right:12px}.metric-grid{grid-template-columns:repeat(2,1fr)}main{padding:22px 16px 45px}.sim{padding:18px 14px}.metric{padding:13px 10px}.metric strong{font-size:23px}article h2{font-size:23px}.controls{gap:12px}.ticks{font-size:13px}}
@media print{header{background:white;color:#182b3b;padding:0}.route b,header p{color:#182b3b}.sim{break-inside:avoid}main{max-width:none;padding:10px}.table-wrap{overflow:visible}table{min-width:0;font-size:11px}button,select{display:none}article h2{break-after:avoid}}
'''
payload=json.dumps(D,ensure_ascii=False).replace('</','<\\/')
script='''
const D=JSON.parse(document.getElementById('numeric-data').textContent);let mult='1';
const role=document.getElementById('roleSelect');D.scenarios.forEach((s,i)=>{const o=document.createElement('option');o.value=i;o.textContent=s.role+' · $'+s.cash_usd.toFixed(2);role.append(o)});role.value='4';
const fmt=(v,n=2)=>Number(v).toLocaleString('en-US',{maximumFractionDigits:n,minimumFractionDigits:n});
const evalue=e=>Math.min(e,7200)*6.25+Math.max(0,e-7200)*3.125;
function render(){const s=D.scenarios[Number(role.value)], e=s.main_expected.COIN+(s.stages.COIN||0)+s.daily_E_by_mult[mult];
 const mat=s.material_plus_cashback_gems_upper-evalue(s.E_mean)+evalue(e),roi=s.cash_usd?fmt(mat/(s.cash_usd*500),4)+'×':'—';
 const ps=s.full_set_probability_simulated_by_mult[mult];
 const items=[['实付预算','$'+fmt(s.cash_usd),'指定购买路径，不是R级均值'],['有效消耗',fmt(s.spent_S,0)+' S','含七次免费；倍率不送抽数'],['普通币期望',fmt(e)+' E','主池＋阶段＋每日，兑换前'],['大奖核期望',fmt(s.H_mean_before_cosmetic_spend)+' H','组件兑换前，非保证库存'],['传奇书期望',fmt(s.main_expected['19003']+(s.stages['19003']||0)),'不含E店换书'],['材料ROI上界',roi,'不含VIP；含H回收上界'],['达到榜资格',fmt(s.rank_qualify_probability_by_mult[mult]*100,2)+'%','研究模拟；不保证名次'],['当前预算整套',fmt(ps*100,2)+'%','0%样本不代表理论不可能']];
 document.getElementById('metrics').innerHTML=items.map(x=>'<div class="metric"><small>'+x[0]+'</small><strong>'+x[1]+'</strong><em>'+x[2]+'</em></div>').join('');
 document.getElementById('fill').style.width=Math.min(100,s.spent_S/4000*100)+'%';
 document.getElementById('result').textContent=(s.spent_S>=3000?'已到私密固定档':'未到私密固定档')+' ｜ '+(s.spent_S>=4000?'完整至尊已有确定保底':'完整至尊尚未保底')+' ｜ 双倍券 '+s.coupons+' 张（若用需另付 $19.99）';
 document.querySelectorAll('[data-mult]').forEach(b=>b.classList.toggle('active',b.dataset.mult===mult));}
role.addEventListener('change',render);document.querySelectorAll('[data-mult]').forEach(b=>b.addEventListener('click',()=>{mult=b.dataset.mult;render()}));render();
'''
page='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>星璃老虎机 · 整体数值讨论版 v1</title><style>'''+style+'''</style></head><body>
<header><div class="eyebrow">X3 / BLACK FRIDAY / 3791 + 3740</div><h1>先看整条线，再定星璃</h1><span class="status">整体讨论版 V1 · 全部数值待拍板 · 未改配置</span><p>材料有日常回报，外显有分层目标。将私密、基础、至尊放进同一张预算表里，连同概率、库存、回收和多倍券一起讨论。</p><div class="route"><div><b>约 $400</b><span>2000S · 基础传说</span></div><div><b>约 $600</b><span>3000S · 星璃私密</span></div><div><b>约 $800</b><span>4000S · 整套硬保底</span></div></div></header>
<main><div class="discussion"><b>这是一版完整建议，不是单独批准私密 $600。</b>旧02私密小稿暂不拍板。下方所有门槛、H价格、券与回收都可随整版调整；当前正式配置仍是R6占位。</div>
<section class="sim"><h2>把预算放进去，看这一版能拿到什么</h2><div class="sub">按投放定位选择一个明确采购情景；结果是期望或上界，不是承诺实际每抽发奖。</div><div class="controls"><label>预算路径 <select id="roleSelect" aria-label="预算路径"></select></label><div role="group" aria-label="抽奖倍率"><button data-mult="1">×1</button> <button data-mult="5">×5</button> <button data-mult="10">×10</button></div></div><div class="metric-grid" id="metrics"></div><div class="track"><div class="fill" id="fill"></div></div><div class="ticks"><span>0</span><span>2000 传说</span><span>3000 私密</span><span>4000 保底</span></div><div class="result-line" id="result"></div></section>
<article>'''+body+'''</article></main><footer>完整冻结模型与明细在同案KB中。本页不加载外网字体/图片/脚本，可作为单文件转发；交互只展示计算结果，不修改任何游戏配置。</footer><script type="application/json" id="numeric-data">'''+payload+'''</script><script>'''+script+'''</script></body></html>'''
HTML.write_text(page,encoding='utf-8')
(R/'整体数值_v1_证据/交付指纹.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [MD,HTML,R/'整体数值_v1_证据/计算结果.json']},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'md':str(MD),'html':str(HTML),'html_bytes':HTML.stat().st_size},ensure_ascii=False))
