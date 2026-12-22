# 每日礼包同类门槛文案 — 唯一交接入口

当前状态：WIP MR !5063 → dev_festival_11，opened、can_be_merged、无冲突、未合入；远端SHA已核c62f9a423c9d6641533137cb76f38908b6226381。leader验收后再合。

## 目标与决定

- 七条指定AO：103902/103903/103904/103905/103906/103907/103909，只把“任意礼包”补为“$4.99及以上”，每条16语言；保留各自奖励名和次日刷新句。
- 先逐个AO→ContentID→ActvKvkTask确认Task110~116均901/Parameter1=105/Count1；PackPrice105 Dollar499，不修改任务、价格、奖励或代码。
- 服务端按门槛以上累计计数：TriggerMeta.cs967在档位价高于本笔价时break，972对达到的901档加1；参数105之前的价格都≤499。普通购买GiftMeta.cs2699、全买2572进入此链，CommonTaskUpdater304按参数接收。完整带行号源码见Task901_服务端价格判定.md。
- 复用103912已审的16语资格表达，只替换购买资格短语；103906英语Buy/Purchase、韩语팩/패키지、土语句式差异均保留原句而逐格适配，不整句套其他节日奖励。
- 103904和103908原共用一条Text行：先拆出103904；103908未纳入本单，原译文保持。103912也保持。全部其他有效key值不变，无新增/丢失key，7key各出现一次。

## 版本与证据

- base=627e772adbd48bdcec26bbbd0e5ad7b6f98eeb32（开工最新df11，已含!5037/!5042）。本单差异仅AO7+/7-、Text8+/7-，无白名单或629拆组夹带。
- 内容审查冻结ref=58fbbab1b28919a0770670e66eeba3b794f5d3ca；最终候选c62与其完整tree同为78874347e7bcae84f2f750e8573fdcb64687c949，见reviewed_to_final_tree_equivalence.json。
- 初次58的提交缺少独立暂存区复核，事实保留；在另一WT构造最终候选，stage后单独工具调用读取cached stat/numstat/write-tree，下一工具调用才commit。见final_staged_review_before_commit.json；不改写旧提交或旧台账原文。
- preservation_proof.json：全部AO差异只有7个ActvDesc cell，Text只有7个目标key×16语变化；其他字段/有效译文保持。
- export_bytes_receipt.json：审查快照官方导表exit0，7任务bytes/112译文bytes通过；最终WTfresh导表日志为final_ExportTable.log，final_export_bytes_receipt.json已记录exit0和112语格/七任务反查。
- 配置审查/：7个T39、416行，四分片132/95/95/94行；清单6份快照、前三列seal保留。verify_ledger已exit0，统计68通过/22不通过/326不适用。22项为21运行部署未核+1发布门禁未闭环，不能宣称上线验收通过。
- text_width_warning_resolution.json：拆key新增一个继承空尾列的28宽行，所有表头外字段均空；未全表重写或删除旧尾列。

## 输出目录标记与接管

- 最终交付以最后delivery_receipt和MR_metadata为准；本README会在建WIP后更新。
- 58与旧WT保留为内容审查过程冻结；c62为最终提交候选。source_snapshot为原输入备份，不删除。
- apply_sibling_copy.py是本案固定7行的受断言保护脚本，不可不改IDS/BASE就用于新案。
- 配置验证不代替运行验收：实际宿主EndTime、部署、支付领奖、文案排版/设备裁切仍按台账交QA；本轮不碰Unity/主仓/iGame/Jenkins。
- !5055整体合并MR是上一单的已发布WIP，不自动向其源分支补推；本追加单另提WIP供leader按合并路线接续。

最终R1请同时看配置审查/R1_每日礼包同类门槛文案_离线审查.md（汇总冻结）与R1_台账验收补记_最终.md（当前门禁状态）；独立语言验收见independent_i18n_guard.json，12/13客观项、blockers0、历史重复key warn。

MR：[!5063](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5063)；最新交付状态见delivery_receipt.json及MR_metadata.json。
