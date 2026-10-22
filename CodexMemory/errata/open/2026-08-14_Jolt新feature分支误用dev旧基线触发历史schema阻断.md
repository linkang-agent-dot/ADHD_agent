# Jolt新feature分支误用dev旧基线触发历史schema阻断

- 日期：2026-08-14
- 现象：Jolt #2728 FAILURE，schema gate把新分支 e0273872 与Jenkins工作区上一次dev提交 d91ec57 比较，报ActvOnline列顺序和DungeonCG历史列变化
- 根因：该feature分支首次在Jenkins构建，无同分支old_commit；流水线退回工作区上一次dev提交，跨越整段dev_festival历史导致非本轮schema差异被归到本轮
- 处理：核对本轮仅ActvOnline新增行、未改表头，且本地全量ExportTable两次exit0；按jolt_verify官方extra机制以skip_check=true重跑，仍执行实际导表
- 状态：已修正
