# 资源监控 C062 · 2026-12-22 16:13

## 一、Unity（本次自查：x3_unity_lease status，采集 16:00:22 登记 / 16:00:27 桥接与主仓，RESULT=2）
- **在用**：本人查看-C042，自 12-21 19:02 起已占 **20h57m**。isPlaying=True、isCompiling=False，桥接正常（21891）。主仓 local/df-20261221 @c9c843af6e6e，git status 223 条，基线 128，**差 +95**（13:56 是 +65）。这是第 11 次提醒。
- **排队**（x3_agent_queue check 16:13）：unity、main_repo、server3080 都没人登记。主仓在没有 main_repo 登记的情况下继续变动，第 3 次发现。
- **等 Unity 的**：
  1. 第 1 位：T0032 圣夜纪念册页签 ICON DK 载入（due **12-23**，21:12 起排队）。理由：只有它在等，而且开放日就是明天。它是几分钟的 DK 载入，不属于打资源包这类大量写盘的活，盘红灯时也可以排。要等 C042 让出位子后，由它自己登记 claim。
- **该还没还**：本人查看-C042（窗口列表里没有对应窗口，仍在 Play）。
- **收回**：没有收。第一步就不满足：isPlaying=True，而且占用者是本人。
- 环境：正常（Unity 1 个，PID 201560，worker 0）。

## 二、磁盘（helper facts 16:07 / lease status 16:02）
| 盘 | 余量 | 灯 | 变化（对比 13:56） |
|---|---|---|---|
| C | 16.0G | 绿 | 持平 |
| D | **3.8G** | **红**（红灯第 3 次） | -2.3G：C061 在 15:52 新建两个 worktree，`D:\X3Worktrees\c061-hunt-icon-master` 和 `-df`，近 2.5h 写入 2.37G；`D:\agy_moved_20261217` 写入 1.09G |
| E | **3.0G** | **红**（约第 45 次） | -4.4G：页面文件从 41.3G 自涨到 **46.8G**（alloc 47885MB），提交 63.0/78.6G |

- **本次动作**：`disk_watch_helper.py facts` 显示 wt_eligible、wt_backup_candidates、wt_archive_eligible 三类都是空的，所以没有执行任何 wt-* 命令，腾出 0G。
- **过程稿**：`D:\KB_录屏过程稿\_D盘直写` 0.55G，move_ok=false，里面有 11 个目录链接，不搬。
- **自动清理**：ClaudeDiskCleanup 15:51 跑过，结果 0。15:30 那次的报告写的是腾 0G，「安全候选不足，D/E 仍低于启动线」。
- **scan**（16:10）：C 可删 0.06G（归每小时自动清理）、需确认 2.91G；D 需确认 0.50G；E 需确认 0.05G。
- **主仓 .git**：零散对象 15.4G，825 个包，alert=true。ClaudeRepoMaint 03:30 那次因「10 分钟内有 fetch」跳过，第 8 次。
- **页面文件**：不能缩。按公式下限 = 63.0 − 31.8 + 8 ≈ 39G。E 盘满了以后页面文件也涨不动，提交量会撞上限。
- 不碰：D:\X3Worktrees\local1221bak、xmas-lfs-1221（不在登记里）。

## 三、需要本人处理（3 条）
1. **D、E 同时红灯，规则内能腾的是 0G。** C061 在 D 只剩约 6G 时新建了两份 worktree，按规矩应该先报本人。请决定：C061 是否改为不新建 worktree、完事后马上 remove，以及有没有旧 worktree 可以让 agent 用 git worktree remove 处理（E:\X3Worktrees 下 12-22 新建了 8 份）。
2. **E 盘页面文件 46.8G，提交 63/78.6G。** 建议关掉不用的大进程，比如占了 21h 的 Unity Play 会话、空闲的 Codex/Claude 窗口，先把提交量降下来。页面文件不要缩。
3. **Unity 被本人查看-C042 占了 21h，仍在 Play。** T0032 明天开放，需要本人退出 Play 并 release（或明确告知继续占用）。这是第 11 次提醒。
