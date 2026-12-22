"""Summarize completed frozen review without rewriting its historical verdicts."""
from pathlib import Path
from collections import Counter
import csv,json,hashlib
R=Path(__file__).resolve().parents[1];O=R/'外部供币_BP与累充_2039';C=O/'配置审查_推荐A';rows=[]
for n in range(1,5):rows.extend(csv.DictReader((C/f'ledger_part{n}.csv').open(encoding='utf-8-sig')))
counts=Counter(r['结论'] for r in rows);assert len(rows)==446 and counts['']==0
rule={'must-check-042','bug-lib-021'};recycle={'must-check-135','bug-index-158'};partial={'bug-index-159'}
program={'must-check-073','precheck-list-027','bug-lib-014','bug-lib-020'}
md=f'''# BP与累充草案：配置审查问题归并

用户关心：两案能否讨论、哪些真实问题已修、哪些仍妨碍上线。

原冻结推荐A@2ff43907共446条：{counts['通过']}通过／{counts['不通过']}不通过或未核／{counts['不适用']}不适用；`verify_ledger.py`完整性✅。这不是全部条目通过，{counts['不通过']}行也不是{counts['不通过']}个独立BUG。备选B没有另跑全446条，不混称同等全清单验收。

当前A=a4563ffb595aa3bb61afdb51459c2abc766513eb，B=ff7e1a898025c324dafebe010e50afbdb956ff11；旧冻结台账保留原ref，以下独立差量使其可追溯到最新草案。两案只在本地，未推合部署，不在!5229。

## 已确认并已修的两类配置问题

|问题|原台账条目|实际修法与验证|
|---|---|---|
|新BP规则换行多转义|must-check-042、bug-lib-021|RuleTips379210及对应16语恢复源单反斜杠；32份语言bytes经客户端单层替换均无残留。见规则修复增量复核.json；attempt4确认该修复保持|
|子AO未领邮件发过期币|must-check-135、bug-index-158；bug-index-159相关子项|BP103794/累充103795各配3791001→2100，每日103792配3791002→82062012，主映射不变。新导表Data/SHA和24种串行关期静态模型通过；见补发回收修复增量复核.json与独立数值复查_回收差量.json|

第二类是**有条件静态通过**：主、每日、BP、累充同服同秒结束，不得在主消费期单独提前关闭子AO，否则会回收仍可用币。CloseType=1只约束正常全领奖后不早关，不拦后台强制关。每日508真实补发接入、在线/离线、故障重试、440误计分仍未实测。bug-index-159还含宝箱回收分类和实际余额，不能因补三格就整条报通过。

首次生成源BP同币多行导致整档数量重复的问题在冻结2ff前已修（全领224币），原attempt1仅历史；当前为attempt4，不能用attempt1输入验当前数量。

## 已确认仍需程序承接的缺口

BuyLv=0仅隐藏客户端买级，服务端CheckAddBattlePassScoreLevelReq未读该开关，构造请求仍可能扣钻加级。关联must-check-073、precheck-list-027、bug-lib-014、bug-lib-020为同一个问题，交ed/服务端owner补拒绝或明确允许买级再重算小R路径。当前配置没有伪称已禁止。

Task440回收、失败返还、退款是否误计分尚未被本轮证实为程序BUG；它是必须测试/必要时加成功耗币守卫的运行项。DIRECT并非缺失：共享代码实际使用UpgradeTotalCount+Count，25～1925静态消费链已核，不再保留“仅server零命中”的误判。

## 未核项按责任归并

|责任/讨论点|内容及边界|
|---|---|
|数值与业务拍板|两案选择、BP满级目标与真实达到率、17包中通用五款口径、返场卡具体价格/限额、榜前20/入榜门槛、未开兑换币箱按1钻回收的分类；全部是推荐或待讨论，不冒称获准|
|完整价值与目标人群|55000、154002、五卡独立价值，券条件价值、有限商店最优兑换、真实参与/付费/余额/持卡/上榜分布；理论16009/21582币上界不是人均发行或ARPC。官方面值与成交敏感性分列，毛采购成本和100钻补差账都不是币内在估值|
|ed代码/资源组合|本配置ref不包含507/508老虎机业务代码、UIOverride消费者、新协议tag、3740券和eb满级停售；因此入口、倍率扣发、规则概率格式、榜/每日/重登、问号版本与权益联动未验。不能向纯配置MR混代码去假装闭环|
|美术及英雄可得性|五AO仍临时沿旧halloween_marble背景/图标，ed替换或明确复用。星璃本体1044实际目标服获取依赖100572等窗口；普通皮ShowReq包含预购106911，配套版本需确认已拥有皮肤的列表/穿戴表现。资源登记不等于真实渲染|
|支付与同窗部署|新BP平台merchant与真实IAP三层到账、退款/翻倍时点、付款SKU排除依据；主103791必须提，103792/103793绑定不得单提；103794/103795各独立单，SID/schema/时区/同秒边界未固定，尚未实际部署|
|运行验收|真实计分/扣发、已满卡拒绝、同窗重触发限购、两真实Game服合榜、穿戴互动、已领/未领邮件与回收、跨日/离线/故障重试、最终日志；没有用静态模型冒充运行通过|
|历史流程债务|PC-002/gate-festival-002的161条历史单未全部固化成常驻复查规则，虽然本轮索引逐条已有结论，不能宣称常驻库债务已消失；Pack功能段规范授权亦属待补依据|

原“勋章3791002仍跳只消费币的店”是历史结论误用，主线程逐SHA反证后已由审查员改通过：当前与父1fd均为965207→103791。原precheck-list-050“无官方导表证据”也已用原attempt2真实输入SHA/日志/bytes补证改通过；没有把最新修复态混回原ref。

## 原不通过条目索引（保留原证据，按当前处置标注）

完整证据在配置审查_推荐A/ledger_part1～4.csv；下面只列索引，不重复粘贴全部技术证据。

|条目|原检查主题|当前处置|
|---|---|---|
'''
for r in rows:
 if r['结论']!='不通过':continue
 i=r['条目ID'];state='已修：换行差量' if i in rule else '已修映射；同窗运行条件未验' if i in recycle else '映射子项已修；箱分类/余额仍未核' if i in partial else '已证程序缺口，ed承接' if i in program else '待业务/部署/资源/运行/历史补证，见上表'
 title=r['条目原文'].replace('|','／').replace('\n',' ')[:95];md+=f'|{i}|{title}|{state}|\n'
(O/'配置审查_问题处置.md').write_text(md,encoding='utf-8')
record={'scope_ref':'2ff43907a613f41d0e453b92595e5ff2df619c0a','counts':dict(counts),'rows':446,'all_frozen_rows_covered':True,'not_all_rules_passed':True,'current_refs':{'A':'a4563ffb595aa3bb61afdb51459c2abc766513eb','B':'ff7e1a898025c324dafebe010e50afbdb956ff11'},'fixed_rule_rows':sorted(rule),'fixed_mail_map_rows':sorted(recycle),'partially_fixed_rows':sorted(partial),'real_server_BuyLv_gap_rows':sorted(program),'ledger_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in C.glob('ledger_part*.csv')},'remaining_failures_are_not_a_unique_bug_count':True}
(O/'配置审查汇总.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8');print('REVIEW_SUMMARY',dict(counts))
