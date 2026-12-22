# 资源监控 C043 · 2026-12-21 17:56（正式模式 DRY=0）

## 一、Unity（本次自查，采集 17:56:34–17:56:40）
- **谁在用**：`主仓升级-1221`（claude），事由「主仓升级：停Play+等重导入编译」，17:12:25 登记，已占 **0h44m**。排队工具里同名占着 `main_repo` 锁（ff merge 进行中，最近心跳 17:33:02）。
- **Unity 状态**：编辑器 PID 201560 在跑（12-17 23:40 启动），桥接 21891 通（120ms），isPlaying=False / isCompiling=False / isUpdating=False。
- **主仓**：local/df-20261221 @c9c843af6e6e，git status 128 条 / 基线 58，**+70**（升级进行中，属预期；归还时租约工具会按基线核对）。
- RESULT code=2（有人占着），环境正常。
- **谁在等**：`queue_waiting` 空，`pipeline_need` 空 → 无人排队，无需排序。
- **该还没还**：无。占用者是本人授权的主仓升级，facts.windows 里没有同名窗口，但只占 44 分钟、远低于 6 小时，不进入挂死判断。
- **收回**：无（未满 6 小时，不触发三步收回）。
- 提醒：升级跑完后下一个要用的人自己登记；位子不会自动轮到谁。

## 二、磁盘
| 盘 | 可用 | 灯 |
|---|---:|---|
| C | 16.2G | 绿 |
| D | 7.2G | 黄 |
| E | **1.7G** | **红** |

- **本次自动处理**：无。`disk_watch_helper.py facts`（17:57:29）里 `wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 全空，所以没有可跑的 wt-remove / wt-backup / wt-archive-remove；过程稿 `D:\KB_录屏过程稿\_D盘直写`（0.55G）因含 11 个目录链接 move_ok=false，没有跑 stage-move。腾出 0G，没有命令被拒绝。
- `disk_cleanup.py scan`：C 可直接删 0.11G / 需确认 1.28G；D、E 的可删和需确认都是 0。可直接删的 0.11G 归每小时的 ClaudeDiskCleanup 处理（17:50 跑成，result=0），本岗不重复。
- **E 盘急跌**：三盘守卫 17:30 时 E 还有 6.03G，17:56 只剩 1.7G（26 分钟少了 4.3G）。最近写入的是 `E:\x3-lfs-store`（48.57G，17:33 写入，时间和主仓升级对得上）和 `E:\CodexTemp`（6.37G，17:50）。**主仓升级还在拉 LFS，E 盘可能被写满，导致升级失败。** E 盘红灯约第 43 次（12-17 起），中间 15:56 一度回到 6.8G。
- worktree 五条件都没过（全部带活跃会话保护）：qa-xmas1221-shop（MERGE_HEAD 中间态，12540 条改动）、w1-wheel-layout-01a24e80 / xmas-w1-qa-text-20261207（各 0G，有少量改动，有保护）、xmas-cannon-batch-1218（1.83G，!7900 已合，3.2 小时前写过，有保护）、xmas-cannon-nikke-df-20261212（3.97G，0.1 小时前写过，有 310 条改动）。
- 非登记目录（不碰，只列）：D:\X3Worktrees\local1221bak 0.02G、D:\X3Worktrees\xmas-lfs-1221 0.47G。
- 自动任务：ClaudeDiskCleanup 17:50 跑成；CodexThreeDriveSpaceGuard 17:30 跑成，腾 0G（「安全候选不足」）；ClaudeDiskWatchSonnet 16:11 跑成。
- 内存提交 56.5G / 上限 69.2G（物理 31.8G）。页面文件**不能缩**；scan_latest.md 末尾「pagefile 改 16~24G」那条建议是错的，不采纳。
- C 盘：Agy 的 brain/conversations 是指向 D 盘的目录链接，没算进 C 盘。

## 三、需要本人处理的
1. **E 盘 1.7G，主仓升级还在写 LFS**（26 分钟跌了 4.3G）：自动规则腾不出空间。本人能做的、空间最大的一项是 `E:\D盘搬迁\CD_UI_NEW_2\.svn`（约 70G pristine），可以跑 `svn cleanup --vacuum-pristines`（别手删）；不然就先暂停写 E 盘的任务（CodexTemp 6.37G 那个窗口）。本岗没有权限执行这些。
2. **主仓 .git 一直没整理**：零散对象 15.5G、包 816 个、包总 44.0G，alert=true；ClaudeRepoMaint LastTaskResult=267011（从没运行过），第 2 次记录（C041 已 ask 过，这次不再单独问）。下一次计划运行在 12-22 03:30，可以到时看是否跑成。
3. D 盘 7.2G 黄灯：scan 里 D 盘可删和需确认都是 0，只记录。
