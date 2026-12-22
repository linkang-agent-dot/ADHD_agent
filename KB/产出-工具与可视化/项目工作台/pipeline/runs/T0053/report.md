# 资源监控 C057 · 2026-12-22 13:56（正式模式 DRY=0）

## 一、Unity（本次自查 `x3_unity_lease.py status`，采集 13:56:32–13:56:49）
- **谁在用**：本人查看-C042，从 12-21 19:02 起占用 **18h53m**（工具标记“疑似挂死 >6h”）。RESULT=2。
- **运行状态**：Unity PID 201560 在线，桥接 21891 两次探活都通；**isPlaying=True**，isCompiling=False，isUpdating=False。
- **主仓**：local/df-20261221 @c9c843af6e6e，git status 193 条，基线 128，多 **+65**（11:57 时 +54，C046~C053 一直是 +12）。排队工具里 main_repo 没有人登记，这是第 2 次发现没登记就改主仓。
- **在等的**：排队工具 queue_waiting 为空，queue_active 为空。
  | 排位 | 任务 | 理由 |
  |---|---|---|
  | 1 | T0032 圣夜纪念册页签 ICON · DK 载入（due **12-23**，12-21 21:12 起排队） | 唯一在等的任务；开放日是明天，最急；不是验收任务；盘上没有红灯，DK 载入写入量也小，不受“红灯不排大写入活”的限制 |
  位子空出来后不会自动轮到它，T0032 要自己去 `claim`。
- **该还没还**：本人查看-C042 是给本人留的查看位，facts.windows 里没有同名窗口。按理应该还，但它还在 Play，**第 10 次提醒**。
- **收回**：无。挂死回收第一步就不满足（isPlaying=True 算“还在用”），所以没进入第二步复查，也没用 `--force`。

## 二、磁盘（`disk_cleanup.py scan` + `disk_watch_helper.py facts`，13:59）
| 盘 | 剩余 | 灯 |
|---|---|---|
| C | 19.2G | 绿 |
| D | 6.1G | 黄 |
| E | 7.4G | 黄 |
- **本次自动处理**：无。wt_eligible、wt_backup_candidates、wt_archive_eligible 三类都是空的，所以没跑任何 wt-* 命令，腾出 0G。
- **过程稿**：D:\KB_录屏过程稿\_D盘直写，0.55G，闲置 7 天。move_ok=false，原因是里面有 11 个目录链接，工具不自动搬，所以没跑 stage-move。
- **scan 三档**：C 可直接删 0.05G，需确认 2.64G（KB 拆帧，T0024 rec_raw 等，可以搬到 D，要本人定）；D 和 E 可直接删都是 0，E 需确认 0.05G。
- **非本工具建的目录（不碰，只列出）**：D:\X3Worktrees\local1221bak（0.02G），D:\X3Worktrees\xmas-lfs-1221（0.47G）。
- **自动任务**：ClaudeDiskCleanup 13:49 result 0；CodexThreeDriveSpaceGuard 13:30 result 0；ClaudeDiskAutoPurge 12:40 result 0。都跑成了。
- **E 盘页面文件**：分配 41.3G（12-21 是 34G），提交量 60.5/73.1G，物理内存 31.8G。按“提交峰值 − 31.8 + 8”算，下限约 37G，**不能缩**。
- **主仓 .git**：零散对象 15.3G，822 个包，alert=true。ClaudeRepoMaint 03:30 LastTaskResult=0，但因“10 分钟内有 fetch”跳过，这是**第 7 次跳过**（已知，不再单独问）。
- **被工具拒绝**：本次没有执行类命令，所以没有被拒的。

## 三、需要本人处理（都是已知问题，本次不 ask）
1. Unity 被本人查看-C042 占了 18h53m，一直在 Play；T0032 DK 载入明天（12-23）开放，还在等。主仓相对基线 +65，没有 main_repo 登记。看完请退出 Play 并 release。
2. D 6.1G / E 7.4G 黄灯，自动候选是空的。可选的人工处理：KB 拆帧 2.64G（C 盘）、_D盘直写 0.55G（含目录链接）。E 盘页面文件涨到 41.3G 是内存提交量涨上来导致的，不能缩。
3. 主仓 .git 零散对象 15.3G，夜间整理连续因为 fetch 跳过（第 7 次）。
