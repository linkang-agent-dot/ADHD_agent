# Path资源重放追加values却遗漏平行keys

- 日期：2026-11-05
- 现象：R6界面重放后的Path_Activity有2103个keys和2111个values，新8张图有GUID实体但按key无法命中。
- 根因：apply_replay.py只追加value块，没有同步维护Unity平行keys数组。
- 处理：追加前验证旧keys和values等长逐项对应，成对插入；用正式目标blob回归精确相同，8图实体物化后官方门禁0阻断。
- 状态：已修正

- 再犯 2026-11-12：bf_bg_18/19路径项已加入，但运行时解析成其他活动图片
