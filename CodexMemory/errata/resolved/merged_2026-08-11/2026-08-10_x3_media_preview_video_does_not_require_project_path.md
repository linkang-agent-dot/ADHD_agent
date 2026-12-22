# KB 预览视频不应被 Unity 项目路径配置阻塞

- 日期：2026-08-10
- 任务：柳柳至尊皮肤入场与静态待机视频
- 现象：看到 `x3-media/config.json` 的 `project_path` 为空后，我停止任务并要求用户先配置 `C:\x3-project\client`。
- 根因：把“最终保存到 Unity 项目并接入代码”的 game_video 流程前置条件，错误扩大到了“只在 KB 生成预览视频”的阶段；没有先复用凌霜同类任务的 task 参数。
- 处理：复核凌霜 task `20260807-154615-0f0d` 与 `20260807-161500-b721`，确认同类预览直接以 KB 首帧生成并保存到 KB，无需项目路径。柳柳照其 `seadance / 9:16 / 5s待机 / 10s入场 / remove_audio_keep_h264` 规格执行，不修改 config。仅当真正落 Unity 或生成接入代码时再要求 `project_path`。
- 状态：open

- 再犯 2026-08-20：空间盘点把 C:\x3-project\client\Library 列为可选清理项，用户明确要求锁死别删
