# 会话开工读取路径与 PowerShell Filter 参数错误

- 日期：2026-08-11
- 任务：复核 X3 UI Demo 上游知识与技能
- 现象：先使用不存在的 `.Codex\projects` 路径读取共享 memory；随后给 `Get-ChildItem -Filter` 传入字符串数组而报错。
- 根因：没有先按 `CLAUDE.md` 真源路径核实目录；误以为 PowerShell `-Filter` 支持多个值。
- 处理：改读 `.claude\projects\...\memory` 真路径；多文件筛选改用单次枚举后 `Where-Object`。
- 补充现象：首次联调把必填 HTML 路径漏传给 `validate_v5.js`，并把含双引号的复合正则错误嵌入 PowerShell 字符串，造成验证命令与 `rg` 同时报错。
- 补充处理：先读取脚本 usage，再显式传入单文件路径；`rg` 改用多个 `-e` 单引号模式，验证通过后才继续。
- 再犯（2026-08-11，周年开箱资源盘点）：再次按 AGENTS 文本尝试读取不存在的 `.Codex\projects` 共享 memory，并再次尝试读取 `errata\open\README.md`；已改为先核验现存目录，固定使用 `.claude\projects` 与 `errata\README.md`。
- 补充现象：一次大块 `apply_patch` 因 CSS 色值上下文差一位未命中；切换完整 UI 资产后，旧验证器仍强制要求已删除的 `unlockButtonLabel`。
- 补充处理：改为先重读目标片段、按 CSS/HTML/JS 小块精确修改；同步把验证契约更新为 `interactionBase`、`unlockAction`、`set-popup-asset`，再取得新鲜通过证据。
- 补充现象：模块1资源盘点时把 `foreach (...) { ... } | Format-Table` 直接接在语句块后，PowerShell 解析为空管道元素。
- 补充处理：先用 `$rows = foreach (...) { ... }` 收集对象，再单独执行 `$rows | Format-Table`。
- 补充现象：交接包文档补丁直接用 JS 模板字符串承载含 Markdown 反引号内容，导致 `SyntaxError`；随后 Markdown checklist 的原文以 `-` 开头，diff 删除行漏写第二个 `-`，造成上下文不匹配。
- 补充处理：补丁改用字符串数组 `join("\\n")`，含 checklist 的删除行按“diff 标记 + 原文连字符”写成 `-- [ ] ...`，并拆成小补丁验证。
- 补充现象：复制目录内容时给 `Copy-Item -LiteralPath` 传入 `*`，通配符不会展开；创建 errata 新文件时首版 patch 的新增行漏写 `+`；随后再次误读 `open\\README.md`。
- 补充处理：目录复制统一改为 `Get-ChildItem -LiteralPath ... -File | Copy-Item`；新增文件先检查标准 patch 语法；errata 规则固定从根目录 README/LESSONS 读取。
- 补充现象：调用 `wait_agent` 时误传 `timeout_ms=1000`，低于工具要求的最小 10000ms。
- 补充处理：后续协作等待统一使用不低于 10000ms 的超时，并优先采用分钟级等待避免忙轮询。
- 补充现象：检索 UX 功能切图时把 Skill 声明中的 `E:\AIProgram\A-X3Gxd` 未验证路径直接加入 `rg`，导致整条检索 exit 1；随后又对大范围目录做递归 `Get-ChildItem`，耗时且同样被零匹配退出码污染。
- 补充处理：可选根先 `Test-Path`，不存在就跳过；先在已验证 Skill 根内 `rg --files`，再按关键词定向搜索。
- 补充现象：查看两个任务状态时再次把 `foreach {}` 语句块直接接到管道，触发 `An empty pipe element is not allowed`。
- 补充处理：严格执行规则卡：先 `$rows=@(foreach(...){...})`，再 `$rows | Format-Table`，不再把语句块直接接管道。
- 状态：已修正

- 再犯 2026-08-13：Get-ChildItem C:\\ -Recurse 搜 editor_reload.py 60 秒超时，虽已输出命中路径

- 再犯 2026-11-02：读取仓库规则时Get-ChildItem的Filter被传AGENTS.md,CLAUDE.md数组而报类型转换错
