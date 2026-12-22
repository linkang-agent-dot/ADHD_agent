---
name: reference_x3_unity_full_reimport_stuck
description: X3 共享 Unity 卡在「Importing (iteration N)」几小时的诊断法 —— 主仓文件被整体重写（事故恢复/重新检出）后首次刷新=全量重导，且越来越慢
metadata:
  node_type: memory
  type: reference
  originSessionId: 232422f3-93a9-4219-8e65-b75b47360f94
  modified: 2026-11-30T08:10:21.813Z
---

**现象（2026-11-30 实测）**
- 主仓 `C:\x3-project\client` 的 Unity 标题栏一直显示 `Importing (iteration 4xx) ... busy for 2:00+`。
- 2 小时导入约 1.8 万个资源，项目共约 4.4 万个非脚本资源。
- 后期每 45 秒只导入 7 个，iteration 每分钟涨约 5。

**根因**
- 11-27 18:16 主仓事故恢复时，所有文件被重新写了一遍，文件时间全变了。
- 这个 Unity 的 `Library/SourceAssetDB` 还停在 11-27 12:21，期间没刷新过。
- 所以第一次刷新（日志里的 `RefreshV2(ForceUpdate)` 加 asmdef 变化，通常是某个窗口经 MCP 触发刷新或编译）会把整个项目重导一遍。
- 越导越慢：导入期间不断开新一轮，每一轮都要全项目扫描一次，只导入几个资源。

**诊断三步**
1. Unity 标题里的 iteration 数和忙碌时长：`(Get-Process Unity).MainWindowTitle`。
2. 对比两个时间：资源文件的修改时间 vs `client/Library/SourceAssetDB` 的修改时间。文件比 SourceAssetDB 新很多，就是全量重导。
3. Editor.log 被 Unity 锁住时，用 `[IO.File]::Open(path,'Open','Read','ReadWrite,Delete')` 读。相隔 45 秒各数一次 `Start importing` 的行数，算出速率。
   - 日志里的 `Clipper2Lib~` 孤儿 meta 警告每轮扫描都会打，三条分支都有，**不是**卡住的原因。

**处理**
- 建议关掉 Unity 重开：已导入的不丢，剩下的在启动时一次性导完，不再一轮一轮扫描。
- 这是共享 Unity，关之前必须问用户，也要先确认没有别的窗口在用（本地服可能还在跑）。

**顺带发现的风险**
- 从 worktree 推送时，钩子会去读写主仓 `.git`（FETCH_HEAD，以及 `git -C C:/x3-project show <新提交>`）。
- 所以「只在 worktree 里干活」并没有完全隔离主仓。

相关：[[reference_x3_worktree_cleanup]]
