---
name: feedback_no_cs_edit_during_play
description: X3 主工作区 Unity 在 Play（尤其登录过）时别往 Assets 写 .cs——触发重编会卡死在 Reloading Domain，要重启 Unity
metadata:
  node_type: memory
  type: feedback
  originSessionId: b94fc8ce-ab63-4987-aaaa-39365229b939
  modified: 2026-10-19T11:58:55.808Z
---

Unity Play 中（已进游戏/登录过）往 `C:\x3-project\client\Assets` 写或 ImportAsset `.cs`，会触发脚本重编并卡死在「Compiling Scripts / Reloading Domain」（零 CPU、零日志、bridge 无响应），只能重启 Unity。10-19 我改 UIActvCumRecharge.CitySuit.cs 时第二次踩到（另一会话已诊断同一卡死）。

**Why:** 共用的 Unity 一卡死，用户和其他会话都被打断；重启+重进游戏要好几分钟。
**How to apply:** 要改客户端代码：先 `EditorApplication.isPlaying=false` 等 play=False，再写文件/Import，编译完（compiling=False 且无 `error CS`）再进 Play。只在 Play 里调试就别落盘 .cs，改走反射/bridge 临时调用。相关 [[reference_unity_editor_stuck_diagnosis]] [[reference_x3_unity_bridge_direct]]。

- 2026-10-28 补：多会话共用一台 Unity 时，改 .cs/刷新编译前要**通知所有在用的会话**（不只最近联系的那个），并先查 EditorApplication.isPlaying；10-28 只通知了 8d，结果打断了黑五会话的 Play 实测（ForceDomainReload）。
