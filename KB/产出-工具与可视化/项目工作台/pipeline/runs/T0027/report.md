# 资源监控 C044 · 2026-12-21 19:57

## 一、Unity（19:57:04~19:57:20 本岗自查，`x3_unity_lease.py status` RESULT=2）
- **谁在用**：本人查看-C042（leader 19:02:59 交给本人查看：W3 巡检叠加态＝主仓 df c9c843af6e6，Play 中，本地服 3080 在跑），已占 **0h54m**。
- 环境：Unity PID 201560 在跑，桥接 21891 正常（75ms），isPlaying=True / isCompiling=False / isUpdating=False；主仓 local/df-20261221 @c9c843af6e6e，git status 130 条，基线 128，**多 2 条**。
- **谁在等**：排队工具 queue_waiting 空、queue_active 空，管线 pipeline_need 空 → 没人等，不用排顺序。
- **该还没还**：无。占用者是本人自己查看，不是已停的 agent 窗口；没到 6 小时，不查挂死、不收回。
- **收回了谁**：无。
- 提醒：本人看完后要退出 Play，再 `release --who 本人查看-C042`，下一个用的人自己登记。

## 二、磁盘（19:57 status / 19:58 helper facts / scan 52s）
| 盘 | 余量 | 灯 |
|---|---:|---|
| C | 12.4G | 黄 |
| D | 7.0G | 黄 |
| E | **1.1G** | **红** |

- **这次清了什么**：没有。helper facts 里 wt_eligible / wt_backup_candidates / wt_archive_eligible 都是空的，所以 wt-remove / wt-backup / wt-archive-remove 一条都没跑，**腾出 0G**。过程稿 `D:\KB_录屏过程稿\_D盘直写`（0.55G）move_ok=false（里面有 11 个目录链接），stage-move 没跑。
- **被工具拒绝的**：本次没有执行类命令，所以没有拒绝。
- **worktree 为什么不能删**：qa-xmas1221-shop 1.09G 卡在 MERGE_HEAD 中间态，有 12540 个未提交改动，且有活跃会话保护；xmas-cannon-nikke-df 3.97G 2.1h 前还在写、有 310 个改动；xmas-cannon-batch-1218 1.83G 5.2h 前还在写，且有会话保护；w1-wheel-layout 和 xmas-w1-qa-text 都是 0G，有会话保护。另外 local1221bak 和 xmas-lfs-1221 没有在 worktree 里登记，不碰。
- **自动清理**：ClaudeDiskCleanup 19:49 跑成（result=0）；三盘自动清理 19:30 跑了，腾出 0G，原话是「安全候选不足，D:, E: 仍低于启动线」。
- **E 盘这次又掉的原因（新发现）**：`E:\pagefile.sys` 18:02 从 34G 涨到 **38.7G**（分配 38710MB，当前用 7.4G，峰值 9.9G）。内存提交 **60.6G / 上限 69.6G**（C039 是 57.2/68.4），因为提交量上来了，系统自动把页面文件撑大了。按公式算，页面文件不能低于 提交量 − 31.8 ＋ 8 ≈ 37G，**所以页面文件不能缩**。还有一点：E 盘只剩 1.1G，页面文件已经没地方再涨，提交量再加约 9G 就会分配失败。
- E 盘大项（scan「保留」档，本岗不能动）：x3-lfs-store 48.57G（17:33 写入）、CodexTemp 6.39G（18:05 写入，含 9 个链接）、两个圣诞炮 worktree 5.8G。「需确认」档 E 盘只有 wt_backup_20261201 0.05G。
- 主仓 .git：零散对象 15.5G，816 个包，alert=true；ClaudeRepoMaint LastTaskResult=267011（从来没跑过），下次计划 12-22 03:30。这是**第 3 次**记录，已经问过本人，这次不再单独问。facts.repo_maint 是空的（没有整理记录）。
- C 不涉及新建工程。没有新建 worktree 的请求。

## 三、需要本人处理（最多 3 条）
1. **E 盘红灯（第 44 次左右，12-17 起）＋页面文件涨到 38.7G**：提交量离上限只剩 9G，页面文件已经没法再涨。建议本人定：①`E:\CodexTemp` 6.39G 能不能清（要先拆链接）；②`E:\x3-lfs-store` 48.6G 里能不能清掉旧对象；③把吃内存的长会话关几个（当前提交 60.6G）。**不建议缩页面文件。**
2. 主仓 .git 零散 15.5G/816 包，ClaudeRepoMaint 从没跑成功过（第 3 次）。今晚 03:30 能不能跑成，取决于主仓锁有没有人占着。
3. D 盘 7.0G 黄灯，可清的候选是 0；`D:\_claude_archive` 6.03G（旧会话归档，删了就查不回）要不要清，需要本人决定。

## 自查
Unity 状态是本岗 19:57 自己查的；没有绕过工具删任何东西；没有强制收回，所以不需要两次复查记录。
