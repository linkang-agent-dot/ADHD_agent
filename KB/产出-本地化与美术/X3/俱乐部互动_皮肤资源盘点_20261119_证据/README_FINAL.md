# FINAL · 俱乐部互动皮肤资源盘点

负责人最关心：哪款连基础互动都缺，哪些只是未升级新版互动，以及优先补谁。

## 结论与处理建议（可调）

- HeroSkin 全200行：144换装为主统计，56原皮保留逐项矩阵。换装按阿米娜102004严格样板：1齐全、141部分、2没有。
- 优先核补103603拉拉队长·哈妮（史诗黑金染色，黑五礼包链已配）；其次101705窖藏侍酒师·赛米拉（猜酒杯50级奖励，实际排期待核）。两款均无专用基础九支和遮罩，运行时会回原皮。
- 其余142款基础九支及遮罩齐。部分不等于坏图：12款现有两层可用，耳语QTE仅102004；104703/104404有第三层亲密QTE，不能误判成完全无QTE。是否普遍升级新互动属于制作选择。
- HeroClubInteract合法复用基础行不算缺配置；仅有原皮回退不算换装专用资源齐全。品质按CollectTxt，103603不是实际黑金品质；103405才是黑金且基础资源齐。
- 以静态道具、奖励、礼包、活动引用判断投放线索，没有查询iGame实际开服。圣诞104704/104405只是返场候选；103001为2025存量，不当2026定稿。

## 可直接交付

- 上一级同名.md/.html：负责人结论、缺件清单及全200行逐项矩阵；HTML可搜索和筛选，单文件离线可用。
- inventory.json：整合记录；scan_df.json/scan_audit.json：两版逐项原始证据。
- runtime_build_evidence.json、unlock_items_check.json：代码收集与12解锁道具；75相关DK随scan明细，70个QTE JSON/OGG白名单已覆盖。
- validation.json：41项自验通过；checker_result.json：独立8项通过。report_*.png和isolated_*.png为桌面/手机及隔离副本截图。

## 版本与复用方法

分析锁定dev_festival cbd7ba2d50adb6aafcdc7830934383e3f6c528c9；audit-2026-11-18 4c1d969709cb2ee037d57feeeb3fc64450700851。
交付时dev_festival已前进至fcccf1a7872883ff388c3e57d8c1086ad17d4259。只读差分仅5表的每日礼包P3老虎机物资与礼包命名，不涉及任何皮肤、俱乐部资源或互动文本；final_branch_check.json与final_branch_delta.diff保留证据。audit未变。

复查入口：scan_club_skins.py读取锁定Git对象，normalize_inventory.py区分合法回退和新扩展，build_report.py生成报告，validate_report.py核统计与页面。使用git show/ls-tree/cat-file，不切分支、不拉取、不写源仓。必须先核锁定版本再复用脚本。
本轮未运行Unity、正式AB/CDN或逐帧造型检查。源文件存在、注册和收集规则齐，不代替正式包与真机表现验收。无废弃现役报告；同目录过程脚本与证据保留，不自行删除。
