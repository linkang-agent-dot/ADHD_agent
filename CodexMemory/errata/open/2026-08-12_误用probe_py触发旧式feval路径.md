# 误用probe.py触发旧式feval路径

- 日期：2026-08-12
- 任务：列出当前纪念卡UI窗口准备自动点击
- 现象：probe.py windows 实际调用feval stdio，并把HTTP端口21891当feval端点，30秒超时
- 根因：未先确认probe.py的传输实现，违反Editor默认只用HTTP MCP的既定路线
- 处理：立即停止使用probe.py；点击能力纳入Editor-only窄探针并通过client.py HTTP MCP调用
- 状态：open
- 强制新建理由：true
