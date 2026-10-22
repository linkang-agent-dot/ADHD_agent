# 媒体 worker 读取可选 reference 时整批命令失败

- 日期：2026-08-07
- 任务：执行 x3-media task `20260807-174426-d8a5`
- 现象：并行读取上下文时，缺失可选的 `type-game_video.md` 导致整次 shell 调用返回失败；随后误读了 errata README 路径。
- 根因：未先按协议检查可选 reference 文件存在性；将 README 错估为位于 `open` 子目录。
- 处理：改为先枚举 references，再只读取存在文件；README 使用 `errata\README.md`。
- 状态：open
