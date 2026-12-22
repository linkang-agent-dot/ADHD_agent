# HTML→UGUI 开工并行预检再次因单项失败丢输出

- 日期：2026-08-11
- 任务：正式启动纪念卡 HTML→Prefab
- 现象：把 HTML 结构检索、skill 脚本清单、Unity/MCP 端口检查放进同一 Promise 组；其中至少一项 exit 1 后，仅返回了脚本清单，其它有效输出丢失。
- 根因：重复使用“任一子命令失败则整组 reject”的并行包装，不适合包含可能零命中的 `rg`/端口诊断。
- 处理：本任务后续不再用 Promise.all 包装可零命中的诊断；逐项调用并显式处理无命中。
- 状态：open

- 再犯 2026-08-12：对 21891/mcp 使用 html-to-ugui 的 Streamable HTTP 初始化脚本，未返回 Mcp-Session-Id。

- 再犯 2026-08-13：html-to-ugui 的 mcp_http_call.ps1 初始化连接失败，无法访问 127.0.0.1:8099/mcp

- 再犯 2026-08-13：将3个 rg 候选目录查询放入 Promise.all，其中任一零匹配 exit1 导致整组输出丢失

- 再犯 2026-08-14：在 21201266.prefab 中查 BtnBuy/UniformText 时零匹配，shell_command 再次被 exit 1 标成失败。

- 再犯 2026-12-16：还原 overlay 后主仓状态多出 UIMainFunctionPanel.prefab 修改

- 再犯 2026-12-16：Prefab 已移除 TierLabel，但 Unity 加载的 Combo 仍绑定旧节点
