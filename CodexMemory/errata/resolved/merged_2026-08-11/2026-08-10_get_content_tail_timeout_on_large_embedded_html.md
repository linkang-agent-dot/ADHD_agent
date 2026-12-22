# Get-Content Tail 读取大型内嵌 HTML 超时

- 日期：2026-08-10
- 任务：定位纪念卡 Demo 内容按钮逻辑
- 现象：对约 51MB、包含超长 base64 行的 HTML 执行 `Get-Content -Tail 260 | Select-String`，30 秒超时。
- 根因：PowerShell 逐行解析超长 data URI 成本过高，即使 Tail 也未能在时限内完成。
- 处理：改用 `rg` 配合 `--max-columns` 定位短代码行；后续大型自包含 HTML 禁用 `Get-Content -Tail` 做源码检索。
- 状态：open


- 再犯 2026-08-13：检索HTML关键行时Pattern含双引号和单引号，PowerShell将后半段解析成额外位置参数

- 再犯 2026-08-14：Get-Date与Get-Content -Tail 1合并命令timeout设10秒，PowerShell总耗时超过限制，尾行未返回。

- 再犯 2026-08-14：Get-Content 全读 Pack.tsv 后解析 280003 列映射，10 秒超时

- 再犯 2026-08-20：Editor.log 增长到约 90MB 后 Get-Content -Tail 80 超过 40 秒无输出，只能中止
