# 非TTY git commit钩子弹交互后stdin已关闭

- 日期：2026-08-26
- 现象：commit hook询问自动转码，exec返回session后write_stdin发送n失败，提示stdin closed
- 根因：非TTY提交无法可靠响应钩子交互，命令进程已退出但工具仍返回session片段
- 处理：后续先按hook报告离线转码并重新暂存，避免依赖交互；提交前预跑视频策略或使用明确非交互路径
- 状态：已修正
