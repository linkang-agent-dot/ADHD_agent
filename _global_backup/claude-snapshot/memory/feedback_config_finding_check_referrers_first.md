---
name: feedback-config-finding-check-referrers-first
description: 配置「报问题」前的验证与审查规则合集（12-01 合并）：先扫全仓谁引用（孤儿行/ID 撞车/列位看错）、断链先查代码那道门、零渠道最后一步裸 grep、检查器判据先横比全表惯例、体检做完派独立 agent 二扫、审查必须做数值（现算单价→给多少→总敞口）不能只查关联性
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 2ea54e60-8e0b-4951-ab62-58e8c322e348
  modified: 2026-12-01T09:50:38.680Z
---

总原则：别把「看着不对」直接升格成「会出事」，也别把「引用都通 / 和来源一致」当成「没问题」。报异常前先做一步验证；放行前必须算值。

## 1. 定性「配错了」前先反查引用方
- 给某行定性「配错 / 少配 / 早开」前先扫全仓谁引用它；扫不到＝孤儿行，结论改「这行没人用」，动作改「删行或不管」。(原 config_finding_check_referrers_first)
  `for f in $(git ls-tree --name-only <br> tsv/); do git show <br>:$f | grep -nE "(^|\t)<ID>(\t|$)"; done`，或锁列 `awk -F'\t' '$<列号>=="<ID>"'`。
- 命中看列位不看数值：打印表头/注释行，或用 `actv_lookup.py` 带列号+字段名输出。Why：配置 ID 空间高度重叠，不同表数值相同是常态。09-01 周年外部审计报「TimeCycle 1833 让 W1-W2 拼图只剩 7 天」，我也认了还提了 MR；真相是四个拼图 TimeCycle 列本来就是 0（走 iGame），1833/1834 无人引用，ActvOnline 里的 1833 在第 5 格是 ContentID（指 ActvPuzzle 1833），TimeCycle 在第 8 格——看走一格。同日还把「同一条 BP 的两档包」当成两条 BP。(原 config_finding_check_referrers_first)
- 反向：字段 =0 / 为空不一定漏配，可能在导表豁免白名单里是故意的（X3 `SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`），先查白名单/代码那道门。(原 config_finding_check_referrers_first)
- 报「错位/BUG」前还要 grep 该案 KB 决策记录/数值方案/落地节有没有这个 ID；名字/备注列常滞后，只当线索不当证据。Why：10-08 把成就礼包 208516（$99.99）第 1 关解锁报成顺序错位（包名写「通关≥25关」+09-16 体检记过疑似），实际 09-21 纪念卡方案甲（`KB\产出-数值设计\X3_挖孔搬运\31_` 第七节）有意定在 1 关带卡×15。(原 config_finding_check_referrers_first)
- 同族：[[feedback_reskin_inspect_compare_source_first]]（巡检先拉克隆源横比——只用于排除误报，见 §5「一致≠通过」）、[[feedback_x3_timecycle_name_legacy]]（行名可能是残留）。列位与实证 [[reference_x3_timecycle]]、[[reference_x3_battlepass_type_migration]]。

## 2. 「没有发放渠道」定性阻断前先查代码那道门
- 判据不是「道具有没有发放行」，而是代码里消耗/校验它的门存不存在、有没有被调用；缺渠道+没有门＝展示不全的孤儿，不挡人。三步：① grep 消耗侧操作原因常量（X3 `SysOpReason.XXX`），只有声明无调用＝门已删/从没实现；② grep 该字段在非 ProtoGen 代码的引用，读类注释判「门槛校验」还是「UI 展示清单」；③ 反查真实获取路径：常见 `UseType=1` 道具靠 `UseEffect` 直发（22 皮肤 / 4 头像框 / 18 称号，`UseParameter[0]` 是目标 ID），一进包就转化、背包数恒 0。(原 dangling_item_check_code_gate_first)
- Why：09-01 周年外部审计报「🔴阻断·至尊皮解锁链断：HeroSkin 104303.AdvanceCost 第三件 5304313 零发放」，我照转述进台账和 MR，用户一句「进阶程序应该是删了」推翻：Item 5304311 UseType=1+UseEffect=22+UseParameter=104303 一进包直接解锁至尊皮；`SysOpReason.PLAYER_HERO_SKIN_ADVANCE_COST` 全仓零调用；`UIHeroSupremeSetPop` 只展示 N/3 进度。对照组 `PLAYER_HERO_CLUB_INTERACT_UNLOCK_COST` 有真实 `ReduceItemList` 调用才是真门槛。同报告另三条（累充档位差 10 倍、池2 SupremeSkinID 空、弹珠券超发）都对，唯独最吓人、需跨到代码才能证伪的那条是误报 ⇒ 需要看代码才能判的结论一律自己再验再往外说。见 [[project_x3_anniversary_blockA]] 台账 D35、[[feedback_art_subject_confirm_before_generating]]。(原 dangling_item_check_code_gate_first)
- ☠判「零渠道/可否返场」最后一步永远是 `git grep -w <itemID> -- tsv/` 全表裸扫，工具化渠道反查只当初筛。已知三盲区：①大奖/直发写在活动主表自己的列（PioneerCity.GrandRewardItemID、ActvVoyage.MemorialCardPreviewID）②Shop 型兑换店（`x3_item_drop_map.py` 不扫）③BI 推荐礼包：Reward 组 83xx 段（表头注释「8000-付费使用」）不被 `Pack__Pack.Content` 引用，运行时按 BI 档位组包。Why：09-08 霍普金斯三皮 53034/5303404/5303405 被报「零渠道」，裸扫发现全在 BI 推荐礼包（Reward 8344/8345/8346/8349/8352/8358/8360/8361/8364，$4.99~$49.99 Day2/Day3）常驻在卖。(原 config_finding_check_referrers_first)

## 3. 关闭/删除清单项前先反查谁引用它
- 删/关任何清单项（美术单、配置行、ID、模块）前 grep 全文（含生成器数据文件、台账、看板、执行单），引用它的项一起改；改完复核关闭件编号已完全不在交付物里；顺手收掉连带简化（少一个待拍板项/一类位区分）。划线≠关闭：状态列+原因+连带影响三样都写。Why：09-04 关 M22/M24/M38 美术单，M21「与 M38 关系待定」、M37「与 M24/M22 要能搭」、M14、顶部提示卡「四个外显位」还指向它们——交付物指向不存在项、残留假待办；状态列还留「⬜未提单」。(原 config_finding_check_referrers_first)

## 4. 给检查器写判据前先横比全表惯例
- 新增「某字段该是什么值」的自动检查前，先跑分布统计（`collections.Counter` 或按 ActvType/GroupId 看同位活动上期怎么配），分布与文档冲突以分布为准并回头修文档；工具 `KB\方法论\tools\x3_tsv_convention_scan.py`。引用 KB 规则做自动化判据时顺手验它在当前数据上还成不成立（KB 规则会过期）。Why：09-22 建 `x3-festival-precheck` 机检一天两踩：ServerMergeShield 按 must-check「必须留空」写，实查 597 行 423 行=1、08-18 已拍板节日活动一律 shield=1（07-29 的文档没回改），判据方向反了会报 52 个缺陷；MainEntrance/Calendar 都空判 BLOCK，实查 120 行同形态（周卡/星光集结入口走商城 PackType/宿主/自有面板），误报 4 个降为 WARN。(原 config_finding_check_referrers_first)

## 5. 审查必须做数值，不能只查关联性
- 凡改 Reward 道具/数量、Pack 内容、ItemRecycle 补偿、兑换价/限购：①从道具用途现算单价（兑换币/勋章＝兑换店换出物折钻÷消耗数；券/钥匙＝锚点礼包价÷张数；养成料查 [[reference_x3_roi_valuation]]），不拿配置里已有值当单价；②给出多少＝数量×单价，补偿>单价即错；③总敞口＝触发人数×人均量×单价，≥1000 万钻单列给用户。单价算不出＝不放行。和克隆源/上一期一致不是通过理由。Why：10-26 万圣集市 101352 勋章 1235 回收配钻×100（应 25），多补约 1.41 亿钻；10-13 我照抄周年 101347（事故后故意保留的错值），MR 自动审、封包总检、周提交审查全绿；补救写「和克隆源对比」，用户「这也是纯看关联性有没有漏」。相关 `KB\产出-数值设计\X3_万圣福箱_阿迪娜池\_决策记录_按模块.md`、[[project_x3_anniversary_blockA]]。(原 review_must_value_not_linkage)
- 给商店货币定价时同时扫所有发这种货币的地方（排行榜、任务、礼包、回收）算总敞口。Why：11-10 钓鱼日榜第 1 名每天 10000 鱼币×7 天，新商店信物才 5000，差点漏；leader 定日榜鱼币全去。(原 review_must_value_not_linkage)
- 规则落点：`C:\ADHD_agent\.claude\quality-gate\config-checklist.md` / `festival-review-checklist.md`「价值对账」、`KB\方法论\tools\x3_commit_review_scan.py` 2b、precheck.py AO-05b（关键词兜底，不替代现算）。根因「审查不读清单全凭发挥」已做成 skill `x3-config-review`（主会话不许自己写审查重点）。(原 review_must_value_not_linkage)

## 6. 体检/盘点做完必派独立 agent 二扫
- 派 agent 不给自己的结论（会锚定），只给身份锚点（活动 ID/表名/ID 段）、取表方式与解析坑、检查方向清单、「每条结论带表名+ID+字段实际值」证据要求；让它额外输出「已查无异常」（覆盖面证据可写进交付物）和「没能覆盖的部分」（需看代码/客户端的边界）。它回来的每条自己回表验证再采信（[[feedback_subagent_result_injection]]）。Why：09-16 挖孔数值总账，自查 12 条（3🔴）→二扫合并 28 条（7🔴），它独中的 4 条红线全属实（奖励关棋盘放不下宝物、核心电量获取跳到别的活动、排行榜配了奖不发、礼包 ContentID 填错层级）；验 5 条有 1 条概率算错（写 33% 实为 48.8%）。(原 config_audit_second_pass)
- 两类通用盲区：①容量检查算形状外接框，不只「总数≤容量」（3×3 棋盘塞不下 1×4 宝物，4≤9 却放不下）；②按 ID 号段扫表必漏（按 13701+2085xx 扫漏了同活动 2108501），正确口径是从 ActvOnline / ChainPack / AchievePack / ContentID 按引用关系反查。(原 config_audit_second_pass)
- 相关 [[workflow_config_bug_fix]] · [[feedback_verification_end_to_end]]。
