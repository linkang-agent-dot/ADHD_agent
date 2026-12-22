# PowerShell 5 的 Native stderr 被 ErrorAction Stop 提前中断

- 日期：2026-08-11
- 任务：抖音媒体 CDN 自动预检脚本
- 现象：脚本需要把 curl 非零退出转为结构化 JSON，但 `$ErrorActionPreference='Stop'` 使 curl 写 stderr 时在状态归类前中断，最终只返回 exit 1。
- 根因：PowerShell 5 会把原生命令 stderr 包装为错误记录；全局 Stop 不适合需要主动捕获 native 非零退出码的健康检查。
- 处理：该预检脚本改为 Continue，并以 `$LASTEXITCODE` 作为事实判定；回归输出 `CDN_TLS_RESET` 且 exit 3。
- 状态：已修正

- 再犯 2026-08-20：Invoke 报 CallContext 类型加载异常，但 PowerShell 继续执行并输出 PASS，工具 exit 0

- 再犯 2026-11-13：只读木盘资源核查对native-assets.json直接rg产生约25MB单行base64输出被截断

- 再犯 2026-11-20：native全站回归功能检查和PASS回执已生成，末尾因不存在gui-evidence.json报错

- 再犯 2026-11-20：回收原帧2 staging缺E缓存原束退出，下一行attach仍执行，16020部分绑定而16022目录未建。
