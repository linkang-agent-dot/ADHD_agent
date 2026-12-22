---
name: feedback_feature_dev_local_export
description: 功能开发(Codex窗口)验配置一律本地ExportTable,不触发jolt/Jenkins排队
metadata:
  type: feedback
---
功能开发窗口改完配置后，在自己的 worktree 跑本地 `ExportTable.py`，exit0 就算导表通过；不触发 jolt/Jenkins、不等队列，自己排进去还没开始的要取消。

**Why:** 2026-11-03 海妖 !4878 合 df11 后，jolt 报「任务不存在: excel」，补触发后又被 qa 导表堵在队列里干等。用户：「你让功能开发的都本地导表，不要排队了」。

**How to apply:** leader 派活指令里写「本地 ExportTable，不排 Jenkins」，别再写 jolt_verify；不在主仓 C:\x3-project 跑本地导表（有在途分支）。这条规则只管 Codex 功能开发窗口。其它情况下 push 后还要不要走 jolt，仍按 [[workflow_x3_auto_jolt_export]] 处理，正式包 / 发版另说。相关：[[project_codex_dispatch_leader]]

补（11-03 实测）：用稀疏 WT 跑本地导表时，女仆俱乐部素材检查会因为 client 资源没拉全而跳过。这一项只能报「未检查」，不能报「通过」；改到俱乐部素材时必须用完整 client 的 WT 跑。
