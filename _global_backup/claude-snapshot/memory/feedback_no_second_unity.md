---
name: feedback_no_second_unity
description: X3 验收别让 agent 另开第二个 Unity，只用共享那一个
metadata:
  type: feedback
---
用户 11-02：「为啥又开了个Unity」「你让他别开新的」。老虎机窗口为绕开「主仓换 DLL 被重编覆盖」，在自己 worktree 另起独立 Unity，被用户叫停。

**Why:** 占内存和 C 盘（C 盘常年紧，worktree Library 一开就 2.4G+），多个 Unity 也让用户搞不清现场。
**How to apply:** 派 Codex 窗口做 X3 实机时只排队用共享 Unity（主仓 C:\x3-project\client）；要验分支代码而共享 client 不在那个分支时，先把方案报给用户定，不自行开第二个 Unity。见 [[project_codex_dispatch_leader]]。
