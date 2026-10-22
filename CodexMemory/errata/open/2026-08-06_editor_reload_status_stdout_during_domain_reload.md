# Editor domain reload 期间反复 status 触发 stdout 异常

- 时间：2026-08-06
- 场景：直接设置 `EditorApplication.isPlaying=true` 后每秒调用 `editor_reload.py status` 等待进入 Play Mode。
- 现象：外层超时，`editor_reload.py` 在 `emit_json` / `sys.stdout.flush()` 报 `OSError: [Errno 22] Invalid argument`。
- 判断：Play Mode/domain reload 切换窗口中高频启动状态脚本，输出管道与子进程生命周期发生异常；这不是游戏业务错误。
- 修正：设置 Play Mode 后先给 Editor 固定缓冲时间，再低频、独立调用 status；不要在同一 PowerShell 循环内高频嵌套 Python 状态进程。
- 教训：Editor domain reload 阶段降低探测频率，并将动作与状态验收拆成独立命令。
