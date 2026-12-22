# 2026-11-18 圣诞／公历新年补证

目标：给X3圣诞三阶段提供形式、外显、日序、时长、付费和价格依据；重点对照射击/打Boss。主交付：[圣诞新年形式对照](../../圣诞新年形式对照_20261118.md)。状态是静态研究，不是线上发奖或最终定稿。

## 接手顺序

1. 先看comparison_data.json（32款、逐格已核/未取到、版本与来源），再看主文射击/Boss专节与X3分阶段建议。
2. 先看existing_inventory.json/已有资料盘点.md，复用已有30款报告；另两款X-Clash、Star Trek按可得性缺口保留。各*_local_scan.json是已保存原件的词汇检索账，不是完整机制结论。
3. 新取原表/源码统一保存小JSON；包含原URL、HTTP200、原字节SHA和原始行/原文。focus_round*_receipts.json、foundation_fetch_receipts.json、foundation_code_receipts.json对应下载批次。元数据字节一致仅核元数据，不保证当前Lua与旧包同版。

## 按问题找原件

|问题|入口|边界|
|---|---|---|
|Last War圣诞共享Boss/新年|LastWar_season_rows.json、LastWar_boss_newyear_extract.json|2025圣诞/2026元旦测试配置，不当线上排期；个人榜1/2–3含气泡自选箱|
|Foundation射击/塔防|Foundation_shooting_extract.json|2025旧TD、未定年旧TPS、新常驻版分开；原Lua和旧数据冲突保留|
|WOS圣诞外显/树BP|WOS_134_christmas_extract.json|raw_1.34.19单独核；永久排名是预览、付费轨未闭|
|Kingshot/Lordrush圣诞|Kingshot_christmas_extract.json、Lordrush_christmas_extract.json|逐作核同ID名称；本作是奶酪派对，不能借WOS姜饼屋；gift490009缺行|
|Last Asylum攻击候选|LastAsylum_boss_candidate_extract.json、LastAsylum_christmasbattlemainpanel.json|无activitybase挂载，不当2025已开；原表critItem与代码字段形状未对齐|
|Top Force2026 Boss|TopForce_ActivityAttackBossTemplateConf.csv.json、TopForce_DropConf.csv.json|2026对照；Typ12箱组尚未展开到花车最终概率|
|Last Human本作圣诞|LastHuman_christmas_extract.json|913899七日签到可读；914056缺，不复制Last Z跑酷规则|
|P&C2024攻击/2025箱|../../PuzzlesAndChaos/节日限定拆解.md|本轮FestivalMonsterPanel只是入口/预览，未补战斗控制器|

## 复用和未决

- 数据骨架可复用：版本/年份→活动入口→操作/进度→实际奖励→支付商品；每个游戏替换ID、币种、权限、时间，按本作原件重核。
- 主报告把32款分成8组四列，每格带来源；只读表/语言无法确认的字段写未取到。公历2026新年与春节分开。
- Foundation现行Lua改读tps_td_event_new/level_new，不能填回8250001的2025旧TD；表中3次、5次和UI不限分别留原边界。
- 目前没有节日“击落飞艇”的完整竞品链或2025圣诞NIKKE镜头证据。P&C的特修斯飞艇是行军外观。
- 本轮仅md/json，无APK/视频/模型下载，无设备、项目仓、Unity、iGame操作，无清理/删除。

验证回执：validation.json（以实际存在且result=PASS为准）。最终文件指纹与交付状态：closeout.json（如尚不存在，说明尚未收口）。
