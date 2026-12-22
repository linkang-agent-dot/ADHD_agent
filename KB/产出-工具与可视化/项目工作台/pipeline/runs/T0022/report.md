# C041 资源监控 12-21 15:55（正式模式 DRY=0）

## 一、Unity（本岗自查，`x3_unity_lease.py status`，15:56:25 首查 / 15:59:08 复查）
- **谁在用**：没人登记。owner=leader，state=空闲，RESULT code=0。排队工具 unity / main_repo / server3080 三项 15:56:57 check 都没冲突。
- **环境**：Unity PID 201560（12-17 23:40 启动，工程 C:\x3-project\client），桥接 21891 两次探活都通。
- **异常**：没人登记，但 **isPlaying=True**（isCompiling=False）。主仓 local/df-20261217 @c30633912af2，git status 188 条，基线 58，**多出 130 条**。最近一次归还：14:57:00 Fletcher914-1221 用 x3_agent_queue 归还，写的是「完整背景录屏已结束，临时对象已销毁」。从那以后 Unity 一直在 Play，主仓多出的条数也一直在 +129~130。这是**第 4 次**出现「归还后仍在 Play」（前几次：11:28、13:29）。
- **谁在等**：facts 的 queue_waiting 为空，pipeline_need 也为空，所以**没有需要排位的条目**。
- **建议**：下一位 claim 的人先退出 Play，再还原主仓多出的 130 条，然后才开始自己的活；否则自己归还时会因为对不上基线被拒。只有活小的才排在前面。
- **该还没还**：无。
- **收回了谁**：无。现在没人占着，不需要走挂死回收的三步。
- **其他**：Fletcher914-1221 在 facts.windows 里对不上窗口名，没法判断那个窗口是否还开着。

## 二、磁盘
| 盘 | 剩余 | 灯色 | 和上次比 |
|---|---:|---|---|
| C | 9.0G | 黄 | 15:30 自动清理前是 8.67G |
| D | 7.5G | 黄 | 13:5x 是 2.7G（红灯），已回升 |
| E | 6.8G | 黄 | 13:5x 是 0.2G（红灯），已回升；自 12-17 起持续红灯，这次第一次转黄 |

- **scan**（`disk_cleanup.py scan`）：C 盘可直接删 0.30G，需确认 1.28G；D、E 两盘可删和需确认都是 0（只有保留项：D 14.81G，E 59.78G）。
- **本次动作**：只有下面两条，**实际腾出 0G**。
  - `disk_watch_helper.py wt-archive-remove "D:\X3Worktrees\w1-wheel-layout-01a24e80"` → **被拒**：ok=false，「备份后删除条件不满足：有保护/占用」。
  - `disk_watch_helper.py wt-archive-remove "D:\X3Worktrees\xmas-w1-qa-text-20261207"` → **被拒**，原因同上。
  - 两项在 facts 里都是 archive_eligible=true（detached、已推远端、闲置 340 小时、未提交改动分别 2 个和 4 个、大小约 0G）。工具执行前复核时判成「有保护」，可能是本会话提到了这两个路径，触发了活跃会话保护。照规则没有绕过。两项加起来不到 0.1G，不影响灯色。
- wt_eligible 和 wt_backup_candidates 都为空。
- **过程稿**：`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 6.1 天），move_ok=false，原因是里面有 11 个目录链接，没搬。
- **自动任务**：
  - ClaudeDiskCleanup 15:49 跑成（结果 0），15:30 那轮报「安全候选不足，C/D/E 仍低于启动线」。
  - ClaudeDiskWatchSonnet 14:11 跑成（结果 0）。
- **其余 worktree 没删的原因**：
  - qa-xmas1221-shop：卡在 MERGE_HEAD，有 12540 个未提交改动，有活跃会话保护。
  - xmas-cannon-batch-1218：1.2 小时前还有写入，有会话保护（!7900 已合并）。
  - xmas-cannon-nikke-df-20261212：310 个未提交改动，有会话保护。
- **内存提交**：已用 56.4G，上限 65.3G，余量 8.9G。上限比 13:5x 的 68.4G 降了约 3G。**不建议**缩小页面文件。
- **C/D 联动**：没有红灯，Unity 也没人占用，所以联动限制都不触发。

## 三、需要本人处理（3 条）
1. **主仓 .git 体检报警，且夜间整理从没跑过**：零散对象 16.0G，包 816 个（约 44.0G），alert=true。计划任务 ClaudeRepoMaint 的上次运行时间是 1999/11/30，结果码 267011（=任务从未运行），下次排在 12-22 03:30。facts 的 repo_maint 为空。请确认这个计划任务能不能正常触发（比如是不是要求登录才运行、触发器有没有生效）。这是本 bot **第 1 次**记录。
2. **Unity 没人登记，但还在 Play，主仓多出 130 条**：第 4 次。排队工具归还时不核对基线，建议在 x3_agent_queue 的 release 里加上 isPlaying 和基线检查。本岗不启动也不关闭 Unity，也不还原主仓。
3. **三盘都是黄灯，自动规则已经没有可清的候选**：C 9.0G，D 7.5G，E 6.8G。E 盘的大头还是 lfs-store（约 47G）和页面文件，都在永不碰清单里。C 盘可以看一眼 scan_latest.md 里「需确认」的 1.28G。这件事已知，按次数记录。
