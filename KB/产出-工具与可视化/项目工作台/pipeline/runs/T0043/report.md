# 资源监控 C053 · 2026-12-22 09:56

## 一、Unity（本次自查：x3_unity_lease.py status，采集 09:56:16～09:56:21）
- **谁在用**：本人查看-C042，从 12-21 19:02 起占了 **14h53m**。登记时写的是「W3 巡检结束，留给本人查看（叠加 df c9c843af6e6，Play 中，本地服 3080 在跑）」。
- **状态**：RESULT code=2（占用）。桥接通，isPlaying=True，isCompiling=False；主仓 local/df-20261221 @c9c843af6e6e，git status 140 条，基线 128，多 12 条（从 C046 起一直是这个数）。
- **挂死回收**：占用超过 6h，但第一步查到 isPlaying=True，不满足条件，**没收回**。占用人是本人，不是 agent 窗口，也没法用窗口状态来判断。
- **谁在等 / 建议顺序**：
  1. T0032「圣夜纪念册页签 ICON」DK 载入：due 12-23（明天），从 12-21 21:12 开始排，已经等了约 12h45m。活小，排第一。本人退出 Play、release 之后，它自己去 claim。
  - 排队工具 queue_waiting 是空的，queue_active 也是空的。
- **该还没还**：本人查看-C042，第 7 次提醒（C046 起算），C049 已经 ask 过，这次不再单独 ask。
- **C 盘红灯**对 Unity 排期的影响：T0032 只是 DK 载入，产生的文件很少，不受限制。打资源包、整包导入这类活在 C 回到 5G 以上之前不排。

## 二、磁盘
| 盘 | 可用 | 灯 |
|---|---:|---|
| C | 2.0G | 🔴 红（第 5 次；08:03 是 1.75G） |
| D | 6.2G | 🟡 黄 |
| E | 11.1G | 🟡 黄 |

- **这次清理**：disk_watch_helper facts 给出的 wt_eligible、wt_backup_candidates、wt_archive_eligible 三类都是空的，所以没有执行任何删除或搬迁命令，**腾出 0G**。
  - D:\X3Worktrees\qa-xmas1221-shop（1.09G）：有 MERGE_HEAD 中间态，未提交改动 12540 个，闲置 23h（不到 24h），不满足条件。
  - E:\X3Worktrees\xmas-cannon-batch-1218（1.83G，!7900 merged）：活跃会话 3d4e306c 提到了这个路径，受保护，不满足条件。
  - 过程稿 D:\KB_录屏过程稿\_D盘直写（0.55G）：里面有 11 个目录链接，move_ok=false，不搬。
  - 非本套工具建的 D:\X3Worktrees\local1221bak、xmas-lfs-1221：不碰。
- **被工具拒绝的**：无（这次没有满足条件的候选，没有调用执行类命令）。
- **自动清理 09:30**：跑成了，C 从 2.08G 到 2.04G，腾 0G，输出「安全候选不足」。
- **scan 需确认（不执行）**：C 盘 2.91G，大头是 KB 拆帧/录屏，可以搬到 D：T0024 rec_raw 约 1.2G，P2_节日有效ARPC UnityNight takes 0.87G，NIKKE 参考录屏 0.2G。另有 C:\x3p-wt-4078-a2-runtime-1124 0.27G（无 MR、闲置 27.7 天、有改动）。D 盘有 D:\X3_mainrepo_backup_20261217 0.50G。
- **C 盘 C051 的根因**：WindowsApps 里 Codex 26.1106 和 26.1215 两个版本还都在（约 1.8G）。claude.exe.old 这次在常见位置没找到。
- **内存**：提交 56.7/70.3G，E:\pagefile 分配 38.5G（39387MB）。按「提交峰值 − 31.8G + 8G」算，下限约 33G，**不建议缩**。
- **主仓 .git**：零散 15.5G，820 个包，alert。ClaudeRepoMaint 03:30 因「10 分钟内有 fetch」跳过，这是第 4 次因 fetch 跳过。

## 三、需要本人处理的（都是已知问题，标第几次）
1. Unity：本人查看-C042 已占 14h53m，还在 Play。T0032 明天 due，在等这个位子。看完请退出 Play，然后 `x3_unity_lease.py release --who 本人查看-C042`（第 7 次提醒）。
2. C 盘 2.0G 红灯（第 5 次）：工具候选是空的。能腾空间的是删掉旧版 Codex 26.1106（约 1.8G，需要本人卸载）、把 KB 拆帧约 2.3G 搬到 D。两样都要本人定。
3. 主仓 .git 零散 15.5G：夜间整理因为 fetch 跳过，这是第 4 次。另外 C 低于 18.5G 时打包步骤本来就会跳过。
