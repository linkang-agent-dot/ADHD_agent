# 万圣节媒体盘点 PowerShell 管道与 Errata 路径错误

- 日期：2026-08-10
- 任务：盘点 X3 万圣节皮肤美术与视频的实际完成状态
- 现象：将 `foreach (...) { ... }` 的输出直接接管道触发 `An empty pipe element is not allowed`；随后误读 `errata\open\README.md`，实际 README 位于 `errata\README.md`。
- 根因：PowerShell 复合语句未先收集到变量；沿用过时的 README 子目录假设。
- 处理：改为先用数组/变量收集对象再格式化；通过 `rg --files` 定位 README，并按根目录真实路径读取。未修改媒体文件、未重新提交生成任务。
- 状态：open（重复错误，后续应固化为“复合循环先收集、Errata README 固定根目录”检查项）

- 再犯 2026-08-12：查询两条媒体任务状态时，在 foreach 代码块后直接接 Format-Table 触发 empty pipe element；随后按旧假设读取 open\\README.md 又报路径不存在。
