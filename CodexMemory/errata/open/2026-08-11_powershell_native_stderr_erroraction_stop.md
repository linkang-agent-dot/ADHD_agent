# PowerShell 5 的 Native stderr 被 ErrorAction Stop 提前中断

- 日期：2026-08-11
- 任务：抖音媒体 CDN 自动预检脚本
- 现象：脚本需要把 curl 非零退出转为结构化 JSON，但 `$ErrorActionPreference='Stop'` 使 curl 写 stderr 时在状态归类前中断，最终只返回 exit 1。
- 根因：PowerShell 5 会把原生命令 stderr 包装为错误记录；全局 Stop 不适合需要主动捕获 native 非零退出码的健康检查。
- 处理：该预检脚本改为 Continue，并以 `$LASTEXITCODE` 作为事实判定；回归输出 `CDN_TLS_RESET` 且 exit 3。
- 状态：已修正

- 再犯 2026-08-20：Invoke 报 CallContext 类型加载异常，但 PowerShell 继续执行并输出 PASS，工具 exit 0
