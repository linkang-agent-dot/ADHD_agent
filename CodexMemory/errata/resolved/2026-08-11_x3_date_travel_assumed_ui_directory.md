# X3 与她同游检索误设独立 UI 目录

- 日期：2026-08-11
- 任务：纪念卡专属回忆复用链预研
- 现象：搜索时加入不存在的 `Assets\Scripts\UI\DateTravel` 路径，尽管其它真实目录返回了结果，命令仍以 exit 1 结束。
- 根因：按资源目录名猜测代码目录；实际“与她同游”脚本位于 `Assets\Scripts\UI\Date\`。
- 处理：后续只使用已确认的 `UI\Date`、`UI\Guide`、`UI\Tools` 路径；对可选目录先 `Test-Path`。
- 状态：open

- 复核：LESSONS 已收录，计入再犯（2026-08-14 周蒸馏）
