# 柳柳评审页：Codex memory 与 errata README 路径误判

- 日期：2026-08-10
- 任务：制作柳柳至尊整体评审 HTML。
- 现象：按 AGENTS 文案读取 `C:\Users\linkang\.Codex\projects\...\reference_x3_client_new_ui_workflow.md` 失败；随后误把 errata 说明文件写成 `errata\open\README.md`，再次读取失败。
- 根因：本机共享项目 memory 真源仍在 `C:\Users\linkang\.claude\projects\...\memory\`；errata 说明位于 `C:\ADHD_agent\CodexMemory\errata\README.md`，不在 `open\`。
- 处理：重新定位并改读真实路径；后续先 `Test-Path` 或读取已存在的同类 errata，避免照抄失效别名。
- 状态：open
