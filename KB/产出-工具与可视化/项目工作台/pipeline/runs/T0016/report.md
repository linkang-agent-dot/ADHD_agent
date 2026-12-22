# 资源监控 C039 · 2026-12-21 13:56（正式模式 DRY=0）

## 一、Unity
- **当前状态（本次自查 13:56:12–13:56:20，13:57:49 排队看板复核一致）**：租约 owner=leader、state=空闲，RESULT=0（桥接 21891 通、Unity 2022.3.61f1c1 PID 201560 在跑、git 正常）。
- **异常点**：租约空闲，但 Unity **isPlaying=True**；主仓 local/df-20261217 @c30633912af2 git status 187 条 / 基线 58，**差 +129**。与 11:28 Codex-Xmas1221 归还后的状态一致，13:29 agy_T0014_peertest 归还（C037 补测完成）时也没停 Play、没回基线。「归还后仍在 Play」第 3 次。
- **谁在用**：无人。**谁在等**：排队工具 0 个等候，`pipeline_need` 为空。→ 不用排顺序。
- **main_repo 锁**：13:55 取数时 XmasClient1221（codex，「准备独立客户端 dev/master MR」）持有；13:57 复查时已释放。
- **该还没还**：无。**收回了谁**：无（没有占用，不用走挂死回收）。
- **给下一个用的人的提示**：开工前先停 Play，并确认那 +129 条主仓改动是谁留下的（应为 Xmas 系列验收的残留）。本岗不改主仓、不操作 Unity。
- 盘是红灯：在 D/E 恢复之前，不给会产生大量文件的活排 Unity（打资源包、整包导入）。

## 二、磁盘
| 盘 | 剩余 | 灯色 |
|---|---:|---|
| C | 6.0G | 黄（<15G） |
| D | 2.7G | **红**（<5G） |
| E | 0.2G | **红**（<5G）。13:30 时 0.47G → 13:56 时 0.2G，还在掉 |

**本次动手**：没有。
- `disk_watch_helper.py facts`：wt_eligible / wt_backup_candidates / wt_archive_eligible 都是空的 → 没有跑 wt-remove、wt-backup、wt-archive-remove。
- 过程稿 `D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 6 天）：move_ok=false，原因是「里面有 11 个目录链接，不自动搬」，所以没有跑 stage-move。
- 工具拒绝（exit 3）：无（没有调用执行类命令）。
- `disk_cleanup.py scan`：可直接删 C 0.01G（是会话里的旧帧，归每小时的自动清理）、D 0、E 0。
- 自动清理是否在跑：ClaudeDiskCleanup 13:49 result=0；CodexThreeDriveSpaceGuard 13:30 result=0，腾出 0G，提示「安全候选不足，仍低于启动线 C/D/E」。

**等本人定的（scan 的「需确认」与大项）**：
1. E 盘写入方：`E:\x3-lfs-store` 47.36G（13:49 还在写）、`E:\CodexTemp` 6.24G（有 9 个目录链接）。E 只剩 0.2G，正在写 E 盘的 worktree 和 LFS 随时可能写失败。
2. C 盘拆帧和录屏可以搬到 D 盘，共 1.28G（P2_节日有效ARPC 的 takes 有 0.87G，NIKKE 参考录屏 0.2G）。但 D 盘本身是红灯，搬过去只是转移压力，先不搬。
3. 有残留改动的 worktree：`D:\X3Worktrees\qa-xmas1221-shop` 卡在 MERGE_HEAD、有 12540 条暂存改动；`xmas-w1-qa-text-20261207`、`w1-wheel-layout-01a24e80` 闲置 14 天、没有 MR、留着少量改动（都只有约 0G，删了也腾不出空间）。
- 页面文件：内存提交上限 68.4G、当前空闲 11.2G（已提交约 57.2G）。**不能缩**。scan_latest.md 末尾「改 16~24G」那条建议是错的，不要照做。

## 三、需要本人处理（全部是已知问题，不另外提醒）
1. E 盘红灯 0.2G：约第 42 次。根因是 lfs-store 47G 加页面文件，自动规则全部碰不到，需要本人决定 lfs-store 和 CodexTemp 怎么处理。
2. D 盘红灯 2.7G：第 2 次。可删和需确认都是 0；最大的几项是 `D:\_claude_archive` 5.98G（会话归档，删了就查不回历史）、`D:\CodexEvidence\CollectCard_20261204` 5.31G（有活跃会话引用）。
3. Unity 归还后仍在 Play、主仓 +129：第 3 次。排队工具归还时不核对基线，建议让 x3_agent_queue 在 release 时检查 isPlaying 和基线差。
