# 资源监控 C047 · 2026-12-21 23:56

## 一、Unity（23:56:22~23:56:27 本岗自查，`x3_unity_lease.py status`，RESULT code=2 有人占）
- **谁在用**：本人查看-C042，19:02:59 起占用 **4h53m**；桥接通（21891，52ms），isPlaying=**True**、isCompiling=False；主仓 local/df-20261221 @c9c843af6e6e，git status 140 条 / 基线 128，**差 +12**（C046 21:56 时也是 +12，两小时没变）。
- **谁在等**：排队工具 queue_waiting / queue_active 均空（更新于 19:03）。管线需求 1 条：
  1. **T0032 圣夜纪念册页签 ICON DK 载入**（due 12-23，21:12 起排队）——排第 1。理由：唯一等待者，活小（DK 载入+截图核对），开放日近；需等本人查看结束并归还后由 T0032 自己 claim。
- **该还没还**：占用者是本人自己（查看用），不属于 agent 忘还；但已 4h53m、Play 中，T0032 在等——请本人看完后 release。
- **挂死回收**：未满 6 小时，且 isPlaying=True、占用者是本人，**不动**。本次未收回任何租约。

## 二、磁盘（23:56 采集；scan + helper facts，正式模式 DRY=0）
| 盘 | 余量 | 灯 | 较 C046（21:56） |
|---|---:|---|---|
| C | 7.3G | 黄 | 8.9→7.3（-1.6G） |
| D | 6.3G | 黄 | 持平 |
| E | 10.5G | 黄 | 10.3→10.5（第 3 次脱红） |

- **本次动作**：无。`wt_eligible` / `wt_backup_candidates` / `wt_archive_eligible` 全空，未调用任何 wt-* 子命令，腾出 0G，无被工具拒绝项。
- **过程稿**：`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 6.4 天）move_ok=false，内含 11 个目录链接，不自动搬（同 C039）。
- **未满足条件的 worktree**：qa-xmas1221-shop 1.09G（MERGE_HEAD 中间态、12540 个未提交，闲置 13h<24h）；xmas-cannon-batch-1218 1.83G（活跃会话保护）；xmas-cannon-nikke-df-20261212 3.97G（310 个未提交 + 10 未跟踪，含 Display_Activity.asset）。非登记目录 local1221bak、xmas-lfs-1221 不碰。
- **需确认（scan，不执行）**：C 盘 2.64G，主要是 KB 下录屏拆帧，建议搬 D 但 D 也只剩 6.3G；最大项 `P2_节日有效ARPC_20261214\homerun\UnityNight\takes` 两个目录各 0.44/0.43G、T0024 rec_raw 共约 1.0G（今天 18:25~18:53 产生）。另 `E:\wt_backup_20261201` 0.05G 闲置 19.6 天。
- **自动清理**：ClaudeDiskCleanup 23:49 result=0；CodexThreeDriveSpaceGuard 23:30 result=0；ClaudeDiskWatchSonnet 22:11 result=0。均正常。
- **内存/页面文件**：提交上限 70.9G、可用 13.8G（提交约 57.1G）；E:\pagefile 分配 39.1G（C046 39.3G）、峰值 9.9G。按公式下限≈57.1−31.8+8≈33.4G，现 39.1G 不建议缩到该下限以下。
- **主仓 .git**：零散 15.5G / 818 包，alert=true；ClaudeRepoMaint LastTaskResult=267011（从未运行），下次 12-22 03:30，**第 5 次**记录，本人已知，不再单独问。

## 三、需要本人处理的
1. 本人查看-C042 已占 Unity 4h53m 且仍 Play，T0032 DK 载入（due 12-23）在等——看完请 `x3_unity_lease.py release --who 本人查看-C042` 并退出 Play。（第 2 次提及）
2. C 盘 2 小时掉 1.6G 到 7.3G，三盘全黄；可腾空间主要在 KB 录屏拆帧（约 2.6G，需本人决定搬/删）。
3. ClaudeRepoMaint 从未运行（267011），第 5 次。
