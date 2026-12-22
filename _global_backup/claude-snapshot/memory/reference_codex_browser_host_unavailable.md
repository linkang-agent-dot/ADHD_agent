---
name: reference_codex_browser_host_unavailable
description: "Codex 报「The browser access host is unavailable」=该线程跑在 managed app-server 守护进程里而非桌面端进程,浏览器管道只给桌面端线程"
metadata:
  node_type: memory
  type: reference
  originSessionId: db6677f2-1bb0-4433-a017-097b7c59a6e1
  modified: 2026-12-02T10:04:29.612Z
---

2026-12-02 排查（发票下载线程连不上 Chrome）：

- 症状：`cua.listBrowsers/getBrowser` 报 `The browser access host is unavailable`；`cua.listWindows` 正常、`cua.getApp(Chrome窗口)` 超时 `get_window_state`。重装 browser 插件、`codex app .` 重开桌面端都无效。
- 根因：线程宿主是 `~\.codex\packages\app-server-daemon\releases\<ver>\bin\codex.exe app-server --managed-daemon`（与桌面端 ChatGPT.exe 下的 app-server 是两个进程）。浏览器访问管道（`BROWSER_USE_ACCESS_PIPE_PATH` 等，config.toml 里 node_repl `env_vars` 透传）由桌面端按线程建立（桌面日志 `browser_use_iab_backend_startup_ready ... sessionId=client-new-thread:*`），守护进程派生的 node_repl 拿不到 → 必报 unavailable。
- 判别：查 node_repl.exe 父进程链，父进程为 `--managed-daemon` 的 codex.exe 即中招；桌面端日志 `%LOCALAPPDATA%\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\Codex\Logs\<日期>\`。
- 已排除：`~\.codex\chrome-native-hosts-v2.json` 里旧版本条目路径失效（当前版本条目路径全 OK，不是原因）。
- 解法：在 Codex 桌面端新开对话做浏览器任务；别在守护进程托管的线程里修。重启守护进程会打断其上其他在跑线程，须先问用户。
