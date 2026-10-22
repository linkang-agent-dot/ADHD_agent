# X3 UI memory 路径迁移与巨型单文件 HTML 读取超时

- 日期：2026-08-07
- 任务：把凌霜互动新产物回填单文件 HTML
- 现象：按 AGENTS.md 的 `.Codex\projects\...\reference_x3_client_new_ui_workflow.md` 路径读取时报不存在；随后把 109MB 单文件 HTML 与知识库全文合在一次命令中读取，命令超时。
- 根因：该 memory 实际仍位于 `.claude\projects\C--Users-linkang\memory\`；同时单文件 HTML 内嵌多段 base64，全文读取并输出上下文会放大 I/O 和终端输出。
- 修正：用 `rg --files` 现查实际 memory 路径；巨型 HTML 不再输出全文，改为内存内按唯一 aria-label/step 正则定位、替换、计数验证后原子写回，超时设为 300 秒。
- 状态：已切换到实际路径和机械替换流程。

## 追加：正则跨 base64 卡片替换超时

- 现象：虽然三处模式预检查均可唯一命中，但对 109MB 字符串执行 `Regex.Replace(... .*? ... )` 时，.NET 正则引擎在内嵌视频 base64 上超时；校验在写临时文件前中止，正式 HTML 未受影响。
- 修正：不再对巨型 base64 使用跨段正则。改为先用唯一 `aria-label` 做 `IndexOf`，再向前 `LastIndexOf('<div class="asset">')`、向后 `IndexOf('</div>')` 得到卡片边界，使用字符串切片定点替换。
