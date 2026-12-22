"""Publish current stage trial and live-reference lucky-box comparison. No TSV writes."""
from pathlib import Path
from collections import Counter
import json, markdown, datetime

R=Path(__file__).resolve().parents[1]
D=R/'累计奖励_对齐福箱_去双倍券_20261106'
v=json.loads((D/'配置试配与数值.json').read_text(encoding='utf-8'))
box=json.loads((D/'福箱累计奖励_现役参考.json').read_text(encoding='utf-8'))
cash=json.loads((D/'两皮现金路径.json').read_text(encoding='utf-8'))
def goods(xs):
    return '；'.join(f"{g['name']}（{g.get('item',g.get('ItemID'))}）×{g['qty']}" for g in xs)
priced=json.loads((D/'价值成本计算.json').read_text(encoding='utf-8'))
def stage_price(x):
    return f"${x['this_material_USD']:.2f}" if x['material_details'] else '仅外显，不计'
def cash_label(c):
    q=c['available_entries'];n=c['target_entries']
    return f"${c['cash_cents']/100:.2f}"+(f'（可得{q}枚）' if q!=n else '')
stage_table='\n'.join(f"|{s['gate']}耗币|{goods(s['goods'])}|{stage_price(s)}|${s['cumulative_material_USD']:.2f}|{cash_label(s['chain_only_cost'])}|${s['proposed_all_source_cost']['cash']/100:.2f}|{s['stage_only_return_to_cash']:.1%}|" for s in priced['slot_stages'])
box_table='\n'.join(f"|{s['gate']}次|{goods(s['goods'])}|{stage_price(s)}|${s['cumulative_material_USD']:.2f}|{cash_label(s['chain_only_cost'])}|{s['stage_only_return_to_cash']:.1%}|" for s in priced['box_stages'])
same_value_table='\n'.join(f"|{x['entries']}次|${x['slot_total_material_USD']:.2f}|${x['box_total_material_USD']:.2f}|{x['slot_vs_box_value_change']:.2%}|${x['slot_chain_cost']['cash_cents']/100:.2f} / ${x['box_chain_cost']['cash_cents']/100:.2f}|{x['slot_material_return_ratio']:.2f}倍 / {x['box_material_return_ratio']:.2f}倍|" for x in priced['same_consumption_comparison'])
bc=Counter()
for s in box['stages']:
    for g in s['goods']:bc[g['item']]+=int(g['qty'])
assert bc['1243']==6150 and bc['52003']==60
box_material=6150*.048+60*10+3*2400/500
slot_material=6150*.048+150*1.6
box_total=4000*.77939358125135+box_material
slot_total=5000*.70330736+slot_material
split={'传奇技能书（19003）':51.75,'万能传奇信物（52003）':.75,'神秘金属（55101）':26.25,'高级木板（55100）':40.5,'驯养经验（1142）':420000,'1小时通用加速（11004）':30}
split_table='\n'.join(f'|{k}|{q:g}|' for k,q in split.items())
exposure=json.loads((D/'更新发行与兑换敞口.json').read_text(encoding='utf-8'))
exposure_table='\n'.join(f"|{q['label']} / ${q['cash_cents']/100:.2f}|{q['consumed']}|{q['stage_medals_claimable']}|{q['stage_boxes_claimable']}|{q['main_plus_stage_medal_mean']:,.2f}|{q['skin']}|" for q in exposure['budget_paths'])
md=f'''# 星璃老虎机累计奖励：对照福箱加强版

**已定门槛：普通皮3000耗币、私密皮5000耗币、排行榜资格2500积分。双倍券取消。** 其余九档奖励按用户“门槛和奖励都调、勋章偏弱、参考福箱”的方向，已在本人工作区做下表试配；具体加强数量仍可继续讨论。当前没有推送、合并或部署。

**本次价值与成本结论（外显全部不计）：** 累计材料为老虎机$535.20／福箱$909.60；同样4000次，纯主链实付约$799.77／$799.61，主池＋累计材料为$3348.43／$4027.17，老虎机低约16.85%。这次只把价值对应和现金成本补齐，没有继续修改奖励数量。

## 1. 当前累计九档：价值和成本逐档对应

**本次按用户要求：皮肤、头像框等外显只列获取，不计入材料价值和返还比。** 勋章按共同24钻/枚＝$0.048；资源箱按内容期望$1.60/箱；信物官方$10/个；三种3小时加速各$4.80/个。宝箱本体与箱内物不重复相加。

成本两列分开：①**7天纯主链**，按实际前置顺序、限购、链内免费首档计算，包含每天免费1枚共7枚；②**推荐组合全来源**，主链原币量＋抢购多20%＋BP＋累充，同一7枚免费只计一次、BP钱计入现金。均不扣附钻/VIP价值，不计旧预购。福箱完整全来源未建模，不和其纯主链成本混比。

|累计条件|实际奖励|本档材料价值|累计材料价值|7天纯主链最低实付|推荐全来源最低实付|累计材料/主链实付|
|---|---|---:|---:|---|---:|---:|
{stage_table}

“本档”与“累计”分开算：3000/5000只有皮肤，本档材料栏不计，累计材料不会增加。最低采购有时多买出余币，成本括号列出可得数量；价值只按目标耗币和已达阶段计，余币不当作已开出奖励。最后一列**只算累计奖励本身，不含主池**，不是完整活动返还率。

“中间阶段”就是**两款皮肤之间的4000耗币档**，不是另一种积分或付费要求。原来在3000档仅发星璃纪念勋章（3791002）×75，现在移到4000，改成勋章×3000＋养成资源箱×100，让它成为通向私密皮的一档实物奖励。

领取完整累计路线：星璃纪念勋章（3791002）×**6150**＋星璃养成资源箱（3791005）×**150**＋普通皮（5304403）×1＋私密皮（5304405）×1。**不发星璃老虎机币（3791001），不发双倍券，不再额外直送万能传奇信物（52003）。** 排行榜资格仍2500积分，没跟普通皮一起抬。

## 2. 福箱现役到底怎么给

已读远端dev_festival@{box['source_ref']}：黑五福箱AO101047 → Crafting1521 → OtherRewardGroup1020 → 累计表10346～10359 → Reward67001～67014。

福箱实际窗口为10天；下面成本为**10天纯主链719**，同样包含链内免费档，不含BP/累充/抢购/拜访/预购，不扣礼包附钻/VIP。原始行号/Reward组保留在福箱累计奖励_现役参考.json；价值表优先显示实际物品和金额。

|累计开箱条件|福箱实际奖励|本档材料价值|累计材料价值|10天纯主链最低实付|累计材料/主链实付|
|---|---|---:|---:|---|---:|
{box_table}

福箱合计：黑五纪念勋章（1243）×**6150**、万能传奇信物（52003）×**60**；4000次发月下猎手·艾琳娜（5304702）×1，另有3小时建造加速（11015）×1、3小时招募加速（11025）×1、3小时研究加速（11035）×1。福箱是14档，老虎机当前保留9档，不为了照抄档数新增一批节点。

## 3. 为什么勋章对齐，但不照搬60个信物

此前老虎机累计只有勋章×180＋传奇技能书（19003）×3，以及1张券和两皮。刚才第一轮试配的1900勋章＋70箱也仍偏弱；本次参考福箱后改为6150勋章＋150箱。

福箱主池不直接投52003，累计60个信物是它的主要来源之一；老虎机主池每1000耗币已期望产出信物约27.189975个。若累计再照抄60个，会进一步放大信物投放，背离前面降低信物的方向。这里保留已有箱内**技能书34.5%、信物0.5%**，用随机养成箱增强英雄、船只、海妖和加速四条线。

累计150箱全部开启后的期望实物如下；是随机均值，不保证每人恰好拿到这个数，宝箱本体价值不再重复相加：

|箱内实际物品|150箱期望总数量|
|---|---:|
{split_table}

勋章6150枚足以覆盖头像框（5304412）×1的1000枚门槛，也可以换信物、技能书、材料或返场卡。它是兑换币，不能当入场币再抽奖。额外勋章会增加兑换需求，不能因商店有无限加速就宣称所有玩家都有足够需求。

## 4. 单价 → 给多少 → 总价值

与此前福箱对比使用同一标尺：勋章24钻/枚＝$0.048（有限商品共同价锚，不是固定回收售价）；信物官方5000钻＝$10；资源箱按既有权重展开均值800钻＝$1.60。三种3小时加速各官方2400钻＝$4.80。皮肤、头像框等外显按用户要求排除；BP材料、礼包附赠、每日与榜奖等不在这张局部回报表内。

|范围|勋章价值|其它已知材料|已知材料合计（美元）|
|---|---:|---|---:|
|老虎机原累计（180枚＋3本书）|$8.64|传奇技能书19003×3＝$6|$14.64|
|老虎机本次累计（6150枚＋150箱）|$295.20|资源箱3791005×150，展开均值$240|**$535.20**|
|福箱累计（6150枚＋60信物＋三种3h加速）|$295.20|信物52003×60＝$600；三种加速合计$14.40|**$909.60**|

### 同样抽数比较，外显全部排除

下面统一按**同样耗币次数**，两边都只算主池＋累计材料。成本统一使用纯主链，但保留活动真实时长（老虎机7天／福箱10天）；福箱同7天成本也在价值成本计算.json中留档，不用老虎机全来源优惠去比福箱纯主链。此前5000对4000的跨深度比较保留在历史JSON，不再作为本页对齐结论。

|同样次数|老虎机材料总值|福箱材料总值|老虎机价值差幅|主链实付：老虎机 / 福箱|材料/实付：老虎机 / 福箱|
|---|---:|---:|---:|---|---|
{same_value_table}

**外显不计、同样4000次时，老虎机材料$3348.43对福箱$4027.17，低16.85%；同样5000次低15.70%。** 所以这版不能因5000对4000的总值接近而称“已经与福箱同深度对齐”。本次只把价值和成本对应出来，没有继续改奖励去凑结果。上述材料比仍不含礼包附钻、BP非币奖励、每日、排行等其他投放，不称完整活动ROI。

同样4000次的材料差额共$678.74，其中主池差$304.34、累计差$374.40；双方纯主链现金相差约$0.16，投放差距在这套口径下清楚可见。外显获取条件照常列出，但不加入以上合计。

本次比原累计新增已知材料约$520.56/走完者；阶段箱最多可开出150个信物是独立极端，不是人均，期望只有0.75个。全服敞口应乘实际到达各档的人数，目前没有正式参与人数，不虚构总发行。

## 5. 两皮现金价位

按用户指定3000/5000为准，不再为硬凑$500/$800擅改门槛。沿当前讨论中抢购同价多20%、BP与累充的口径：

|路径|3000耗币普通皮|5000耗币私密皮|
|---|---:|---:|
|参加末期抢购的最低采购|**${cash['all']['ordinary']['cash']/100:.2f}**|**${cash['all']['private']['cash']/100:.2f}**|
|不参加抢购，只用主链＋BP＋累充＋七日免费|${cash['no_flash']['ordinary']['cash']/100:.2f}|${cash['no_flash']['private']['cash']/100:.2f}|

累计奖励不发入场币，商店也不把这些兑换币换回入场币，所以本次强化累计不会额外触发“抽奖→返入场币→再抽”的反馈，不用为它重新削直购。现金表已含实际买的BP；是有时段/限购条件的最低路径，不是所有玩家保证价。BP、累充、抢购新推荐仍待最终组合落地，本轮只改累计与取消本期券。

## 6. 双倍券怎么取消

- 原唯一投放源为500档Reward379304中的98503608；已改成4000档的养成箱奖励，本期Reward不再发3791004。
- ActvGiftCoupon3791的PackIDs由3791106清空为合法空数组，本期没有可用礼包。客户端GetGiftCouponChoices和服务端新授权校验均要求PackIDs.Contains；空白名单下不再提供新的选券与新授权。已有冻结授权或已支付订单仍可能按原purchase快照结算，不把它表述为追溯取消存量订单。
- 星璃美酒礼包3791106的基础售价与10瓶美酒保留，不再通过本期券翻倍；历史道具和通用框架不删表、不影响其它多倍券规则。界面旧券说明由接手联调同步去掉。

此处是静态配置/代码链核对，不冒称已实机验证选券入口消失、支付或退款流程。

## 7. 本地改动与验收边界

本人WT：D:/X3Worktrees/bf-slot-df-b776-20261105，基座eec0f714928。当前5张TSV试配：ActvTask、Reward、ActvGiftCoupon，加ActvOnline说明和Text16语的3000/5000门槛同步；排行榜表没改。最后三档实际是3000普通/4000材料/5000私密。

为保留既有Reward seq主键及组内连续性，500档与4000档互换各自专属组指针：500用单行组379308；4000用已有两行连续seq的379304。没有改既有seq ID，没有给同组插一个远处的新ID。两个组各只有一条本期Task引用，奖励和门槛已按Task→Reward→Item反查。

当前主池权重与箱内概率、主链、兑换价格、BP/累充草案、回收、视频字段均未借此次重做。原回收映射仍是入场币1钻、勋章1分钟通用加速；阶段合计6150勋章，较原180新增5970，其余额敞口按实际剩余算，不按6150×100钻。

## 8. 阶段改变后的发行与兑换承接

沿当前讨论中主链原给币、抢购多20%、BP/累充组合方案，同一预算最省供币量不变，但到达的门槛与可领累计奖励按本次更新。下表不把每日勋章175保底塞给每个人，不把养成箱再重复换成勋章；是“可领”量，不是实际领取人数或实际余额。

|预算代表 / 实付|可耗币|累计可领勋章3791002|累计可领箱3791005|主池＋累计勋章期望|皮肤|
|---|---:|---:|---:|---:|---|
{exposure_table}

完整路线比原累计多5970勋章；未达到4000档者不能把全部6150都算到自己头上。该组合方案下单号新供币上限20601（含既有预购75为20676），逐物品独立勋章极值含七日每日175分别为830365／833365。它们不是实际发行、不是全道具可同时取满，不能继续沿用旧180阶段勋章的上界。兑换有限总深152498、核心43600与已核材料68848不变，阶段加强会增加超R剩余币与材料饱和，完整需求仍未核。

新一轮本地官方ExportTable回执与实际bytes另附；没有改C#/协议，无需重编未变代码。独立数值差量复查在本目录追加。完整活动ROI、BuyLv服务端拒绝、真实耗币、同服同秒结算、未领补发/D14采集、资源与GUI仍未放行。未推送、未合并、未部署，不占共享Unity。
'''
review=D/'独立复查摘要.md'
if review.exists():md+='\n'+review.read_text(encoding='utf-8')
(D/'累计奖励_对照福箱.md').write_text(md,encoding='utf-8')
css='body{max-width:1380px;margin:auto;padding:40px 32px 90px;background:#f5f1e8;color:#24333b;font:17px/1.7 "Microsoft YaHei",sans-serif}h1{font-size:32px;color:#153b49;border-bottom:5px solid #bd8c42;padding-bottom:18px}h2{font-size:25px;color:#153b49;margin-top:45px}table{width:100%;border-collapse:collapse;margin:22px 0;background:#fffdf8}td,th{border:1px solid #dcd3c2;text-align:left;vertical-align:top;padding:12px 14px}th{background:#153b49;color:white}tr:nth-child(even){background:#f0eadf}strong{color:#8c3717}code{overflow-wrap:anywhere}@media(max-width:1000px){body{padding:20px 14px}table{display:block;overflow:auto}}'
(D/'累计奖励_对照福箱.html').write_text('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>星璃累计奖励·对照福箱</title><style>'+css+'</style><body>'+markdown.markdown(md,extensions=['tables'])+'</body></html>',encoding='utf-8')
out={'at':datetime.datetime.now().astimezone().isoformat(),'old_stage_known_USD':14.64,'new_stage_known_USD':slot_material,'box_stage_known_USD':box_material,'slot_5000_main_plus_stage_known_USD':slot_total,'box_4000_main_plus_stage_known_USD':box_total,'relative_difference':slot_total/box_total-1,'stage_box150_expanded':split,'actual_player_counts':'unknown','full_ROI':'cannot_verify','skins_and_BP':'separate'}
(D/'同标尺数值复核.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'page':str(D/'累计奖励_对照福箱.html'),'stage_value_USD':slot_material,'cash_ordinary':cash['all']['ordinary']['cash']/100,'cash_private':cash['all']['private']['cash']/100,'relative_known_budget':slot_total/box_total-1},ensure_ascii=False))
