"""Readable, deterministic appendix from the exchange capacity calculation."""
from pathlib import Path
import json
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'兑换丰富度补充'
d=json.loads((O/'兑换丰富度与池深.json').read_text(encoding='utf-8'))
def table(head,rows):return '|'+ '|'.join(head)+'|\n|'+'|'.join('---' for _ in head)+'|\n'+''.join('|'+ '|'.join(str(x).replace('|','／') for x in r)+'|\n' for r in rows)
rows=[]
for x in d['rows']:
 roi='未知/外显另列' if x['unit_gems'] is None else f"{x['gems_per_medal']:.4f}钻/勋章；{x['ratio_to_recovery']:.4f}倍回收"
 cash='不折价' if x['cash_attribution_ROI_slot_budget500'] is None else f"{x['cash_attribution_ROI_box_budget500']:.4f}" if x['cash_attribution_ROI_box_budget500'] is not None else '—'
 if x['cash_attribution_ROI_slot_budget500'] is not None:cash+='→'+f"{x['cash_attribution_ROI_slot_budget500']:.4f}"
 rows.append([x['broad_category'],str(x['source_row'] or '新增')+'→'+x['slot_row'],f"{x['name']}（{x['item']}）×{x['quantity']}",x['price_medals'],'不限次数' if x['limit']==0 else x['limit'],x['finite_stock_cost'] if x['limit'] else '无限',roi,cash])
md='''# 兑换丰富度补充：16档、15种商品、8类

用户关心：不同付费档能换什么，大R/超R有没有余币无处花。当前只在独立WT配数值，尚未接入实机。

## 需求源（本轮用户派单）

商品品类和档数至少对齐福箱，养成资源放够；列全福箱商品、价格、限购，并算池深对各R产币比，保证大R/超R有消费出口；主说明里附逐档品类与ROI。其他沿15:02已授权的数值配置试配，未拍板项按推荐落地，不能擅动共享环境。

## 配置结果

福箱当前15档、14种独立商品、7个大品类，老虎机原15档逐格同价同量同限购同排序；头像框换5304412。新增3791016：1勋章3791002→1分钟通用加速11001×1，Limit0无限、Sort1末位、备注已改正确。老虎机16档、15种商品、8个大品类。旧15档120848勋章容量不变，新兜底使全店容量无上限。

双端证据：ActivityMeta.Exchange.cs:170仅Limit>0才限购；UIActvExchange.ExchangeItem.cs:97明写Limit==0无限并不显示限购；UISlotMachineShop继承UIActvExchange。真实批量兑换、库存、并发、回收仍待实机。

## 全商品对照

'''+table(['品类','福箱档→老虎机档','实际物品','每次勋章价格','限购','有限库存池深','单枚价值/相对回收倍率','500预算兑换端ROI：福箱→老虎机'],rows)
md+='''
ROI定义：回收倍率=每勋章可换商品钻值÷11001单价13.3333。兑换端ROI按约500美元真实路径，将全部实付按预期勋章分摊后计算；未加礼包钻/VIP/主池其他材料，**不是整活动ROI**。外显/互动单列不折钻；55000、154002未知不赋零价。整体已核材料路线ROI仍用原独审报告，完整全商品/全渠道9/10的一项未核保持。

## 八预算池深与发行比

老虎机7天与福箱10天均用合法每日前缀，计主池、固定产币、每日（老虎机×1七天模型）、累计和礼包附件。免费不计算现金ROI。表中预算不是现网R层实证。

'''+table(['预算$','老虎机实付$','入场币','勋章期望','有限池占用','池深/产币','福箱实付$','开箱数','福箱勋章期望','有限池占用','池深/产币'],[[x['budget'],f"{x['slot_cash']:.2f}",x['slot_entry_coins'],f"{x['slot_expected_medals']:.3f}",f"{100*x['slot_finite_depth_fraction']:.3f}%",f"{x['slot_depth_to_expected_output']:.3f}",f"{x['box_cash']:.2f}",x['box_opens'],f"{x['box_expected_medals']:.3f}",f"{100*x['box_finite_depth_fraction']:.3f}%",f"{x['box_depth_to_expected_output']:.3f}"] for x in d['budget_cases']])
md+='''
有实际35次拜访的免费路线另计：平均69.5入场币、约419.592勋章（×1），不混入仅每日免费7币一行。

## 不能只看全店容量

有限总池120848；去掉外显/互动和两种未知价商品后，已核材料池68848；只看信物、技能书、传奇/幸运装备箱，核心池43600。主链满购平均55040.838，可能先买空核心。全渠道最高16898入场币条件下，勋章平均92754.764～92929.764，为有限池76.753%～76.898%；不表示所有玩家都把随机拜访领到最高。

极端勋章上界676275大于120848，有限货架不能绝对保证花完。新兜底成本1、次数无限、数量整数，任何可用整数余额可全部兑换；实际发量受供币约束，**无限容量不等于无限发行**。若不买其他商品，11001最多676275分钟/人（正常已列渠道上界），与原回收同物同量。

## 价值不重复与风险

新兜底与原末回收均1勋章→11001×1，故对任意余额b、原有限商品采购策略P，兑换价值函数仍是V(P)+(b-cost(P))×13.3333。选择即时兑换的部分，期末剩余余额相应减少；不能将“无限兑换”和“全量回收”相加。原整活动已核材料ROI不变，500/800皮肤固定门槛、至尊仅榜、框/互动价格与限额不变。

加速兜底解决容量与小额余币，不能证明它足够吸引大R；核心商品限购与玩家偏好仍需讨论。两未知估值、全渠道榜奖价值、真实交互/支付/跨日/跨服/关期等仍未验，不能因新货架通过而宣称整个活动全绿。

'''
md+=f"\n槽位源：{d['slot_snapshot']}。最新只读福箱来源：origin/dev_festival@{d['source_ref_current_box']}；15行逐格一致。\n"
(O/'兑换丰富度补充.md').write_text(md,encoding='utf-8');print('EXCHANGE_APPENDIX_WRITTEN')
