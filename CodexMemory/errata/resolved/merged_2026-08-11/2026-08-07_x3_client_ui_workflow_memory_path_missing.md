# X3 客户端新 UI workflow memory 路径缺失

- 日期：2026-08-07
- 任务：纪念卡正式 UI 版本组件复用调研
- 现象：按 AGENTS.md 路径读取 `C:\Users\linkang\.Codex\projects\C--Users-linkang\memory\reference_x3_client_new_ui_workflow.md` 报文件不存在。
- 根因：索引路径与当前磁盘 memory 实际位置发生漂移。
- 处理：先用 `rg --files` 定位同名文件；若不存在，则以 `X3客户端GUI知识.md` 和当前客户端仓真实 prefab/资源为权威源，并回写索引漂移。
- 状态：open

- 再犯 2026-11-25：读取GameMainLogicEditor/GameMainLogicEditor.asmdef报不存在
