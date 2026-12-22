# GRFal 参数探查与 errata README 路径

- 日期：2026-08-10
- 任务：执行 x3-media `game_video` 异步任务 `20260810-153313-17e6`
- 现象：尝试用 `call_grfal.py --tool-info generate_video` 探查参数时，脚本报不支持 `--tool-info`；随后按 AGENTS.md 的字面路径读取 `errata\open\README.md`，该文件实际不存在。
- 根因：未先依据脚本 `-h` 已列出的受支持参数选择探查方式；AGENTS.md 中 README 路径描述与实际目录结构不一致，README 位于 `errata\README.md`。
- 处理：改用 `--list-tools`/脚本源码确认 `generate_video` 参数；errata 格式读取父目录 `C:\ADHD_agent\CodexMemory\errata\README.md`。
- 状态：open

- 再犯 2026-08-12：调用 call_grfal.py --tool-info generate_image 返回 unrecognized arguments，未能获取工具参数。随后按实际帮助改用 --list-tools/脚本源码确认。
