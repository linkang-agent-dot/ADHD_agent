import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def load(name):
    obj=json.loads((ROOT/'evidence'/(name+'.json')).read_text(encoding='utf-8'))
    assert obj.get('error') is None,name
    return obj['data']
sales={(r['skin_id'],r['label']):r for r in load('christmas_selected_sales')}
owners={r['hero_id']:r['owners'] for r in load('hero_ownership_active')}
owners['1039']=load('christmas_rescan_hero')[0]['owners']
catalog=json.loads((ROOT/'evidence/christmas_rescan/catalog_scan.json').read_text(encoding='utf-8'))
assert [r['skin']['ID'] for r in catalog['candidates'] if r['christmas']]==['103001']
active={r['label']:r['active_players'] for r in load('sales_window_active')}
payers=load('sales_window_payers')[0]['paying_players']
card_payers=load('card_window_payers')[0]['paying_players']
assert active['10月完整月']==203606
assert payers==7487 and card_payers==2452
rows=[]
for pick,sid,hid,name in [('圣诞老款','103001','1030','糖杖小红帽·弗莱彻（传说/圣诞）'),('1月规划','103901','1039','星马赐福·卡蜜拉（限定/元旦，已移出圣诞）')]:
    sep=sales[(sid,'9月')]; octo=sales[(sid,'10月完整月')]
    rows.append(f"|{pick} {name} {sid}|{owners[hid]:,}|{sep['buyers']} / ${sep['usd']:,.2f}|{octo['buyers']} / ${octo['usd']:,.2f}|{100*octo['buyers']/payers:.4f}%|${octo['usd']/active['10月完整月']:.4f}|${octo['usd']/octo['buyers']:.2f}|")
claims=load('card_claims_dedup')[0]['claimants']; paid=load('card_paid_buyers_dedup')[0]
assert claims==1654 and paid['buyers']==39 and round(paid['usd'],2)==2219.42
text='''# 圣诞返场与异族纪念卡 · 按数据选定（11-19）

**11-19用户最新定（v1.13）**：圣诞阶梯按**老圣诞糖杖小红帽·弗莱彻103001＋新圣诞皮（人选待定）**，沿阶段2 12-16～22／第2包12-09；**卡蜜拉103901绑定1月活动**，不再补位圣诞，1月具体窗口／挂法待排。新皮品质、配置ID、美术及与现有英雄A/B的投放关系待定，不自动计为额外第3款；选人时核海妖/A/B/私密撞人。异族一期97、二期98及v1.10窗口不变。下方历史数据保留，不代表新皮实绩；不改配置。

## 往期圣诞皮全表

本轮重新读取master的HeroSkin 200行、Item 2,768行、Text 58,364行，核HeroSkin备注、获取道具及反向UseEffect=22引用、Text精确名称/描述键；排除英雄本体行。**严格圣诞共1款，扩大到跨年／元旦同期再有1款**；不能把冬季意象当圣诞来源，也不能把同皮肤的商品别名算成另一款。

|分类／皮肤ID|英雄／品质|当年投放方式与窗口|往期买家／收入（USD）|当前是否已返过|
|---|---|---|---|---|
|圣诞：103001 糖杖小红帽|弗莱彻1030／传说|备注“节庆-圣诞”；25圣诞抽奖排名奖励（Reward30451～30453→Item5303001）|原排名奖无可独立归因的皮肤买家／收入，写N/A；后续售卖统计：9月32／$3,059.68，10月40／$3,749.59|是，Chain643＋皮肤直购；4月起已有付费，11月仍有|
|同期元旦，**不计圣诞数**：103901 星马赐福|卡蜜拉1039／限定|备注“节庆-元旦”；26元旦限时直售Pack210516→TC1824：UTC01-01 00:00～01-14 23:59:59；其后常驻道具包210518、多档连购676|元旦首段观测北京01-01～15自然日：138／$6,898.62（含尾日，非严格TC边界）；9月32／$1,599.68，10月30／$1,499.70|是，常驻包＋6月起多档连购，11月仍有|

卡蜜拉HeroSkin名“星马赐福”、Item5303901及礼包名“星马低语”是同款：Item.UseParameter=`103901|-1`，没有第二款圣诞皮。品质按HeroSkin.CollectTxt原值“限定”，不擅写传说。元旦首段观测的同窗生产服付费3,564、活跃84,188：付费玩家购买率3.87%、模块ARPU $0.0819、ARPPU $49.99；观察窗覆盖北京时间01-15尾日，不能当精确首发期结算。

配置快照：master `'''+catalog['master_sha']+'''`。[全表扫描](evidence/christmas_rescan/catalog_scan.json) · [元旦链路与TimeCycle](evidence/christmas_rescan/newyear_mapping.json)。两款“已返过”指有后续售卖，不等于已查到全部运营人工返场批次。

## 皮肤推荐

用户最新把节日主题与投放月份绑定：弗莱彻是唯一明确往期圣诞皮，保留作老款；第二款改新圣诞皮，不再为凑两款借元旦。卡蜜拉历史数据留给1月活动规划；不因其买家或收入排名否定它，而是归回元旦档。新圣诞皮人选未定，无往期买家／收入，不填0、不套用卡蜜拉数据。排除黑五刚返的106111黑天鹅／106112秋林宁芙。

|选择／皮肤|英雄拥有代理¹|9月买家／USD|10月买家／USD|10月付费玩家购买率²|模块ARPU³|ARPPU|
|---|---|---|---|---|---|---|
'''+ '\n'.join(rows)+'''

售卖统计窗为北京09-01～30、10-01～31，生产服1000～9997。弗莱彻链643为个人触发后7天（TC5910）；卡蜜拉链676按开服第7天触发5天（TC5918），另有常驻包，**自然月不是统一的活动开关窗**。卡蜜拉只计含皮肤的210516/210518/2023007/2023008，排除本体和养成档2023005/6；全购含英雄内容，流水不是纯皮肤价值，不按金额直接排人气。¹11-12～18活跃41,533人中曾有对应英雄日志者，是历史拥有代理，**不是实时库存人数**。²分母为10月全服付费7,487人（非礼包曝光转化）；³ARPU分母为同窗活跃203,606人；ARPPU分母为该款买家。

**撞人**：海妖候选阿斯忒里亚／提亚马特与老款弗莱彻不同人；新圣诞皮及英雄A/B仍待拍，私密跟A/B同人，故新皮选人时再核对应关系，不能提前保证不撞人。卡蜜拉属于1月规划，仍需随1月人选复核。

## 异族卡推荐

**异族一期12-17～23＝艾琳娜97《猎月之约》；二期12-31～01-07＝克里斯塔尔98《包厢里的邀约》，均已选定。** 97有下表实绩支持；黑五另三期未开、无从实绩排序，98按换英雄、零新增美术原则选定，绝不声称收入胜出。若后续实绩或A/B撞人有新证据，可从99／100调整，不再把开后复核当作本轮批准前提。普通P1=A新卡、P3=B新卡保留，A/B本人仍待拍。

|黑五期／卡|UTC窗／状态|本轮领取与付费依据|
|---|---|---|
|P1 艾琳娜97|11-16～20，进行中|领卡1,654人；卡直购39买家／58笔／$2,219.42|
|P2 克里斯塔尔98|11-21～24，未开|无可比实绩，非0销量；已选定用于异族二期，11-25后数据供调整|
|P3 爱莉希雅99|11-25～29，未开|无可比实绩；11-30后可作替换依据|
|P4 星璃100|11-30～12-06，未开|无可比实绩；12-07后可作替换依据|

此模块同限生产服1000～9997、事件冻结至北京11-19 16:00前。P1只统计专属卡包2801128/129/130，**不是大富翁总收入**；跨SKU去重39，不把36＋14＋8=58当人数。付费玩家购买率=39／同窗全服付费2,452人=1.59%；39人均在领卡者中，领卡直购占比2.36%、领卡人ARPU $1.34（分母1,654），ARPPU $56.91（分母39）。后三期缺数限制保留，97/98继续按原用户授权选定；本轮新圣诞皮人选待定。

Datain/TRINO_HF证据沿已复核数据；本次只同步用户决定，不重复查询。订单pay_status=1、正金额、去重复行，USD为pay_price流水非净收入。[口径与SKU](口径统一.md) · [原始JSON/SQL](evidence/)。未购买、未建单、未提交配置。
'''
(ROOT/'返场与纪念卡数据推荐_20261119.md').write_text(text,encoding='utf-8')
print('Recommendation generated from final scoped evidence.')
