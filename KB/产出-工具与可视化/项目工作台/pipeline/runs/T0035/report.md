# 资源监控 C046 · 2026-12-21 21:56（正式模式 DRY=0）

## 一、Unity（自查采集 21:56:22~21:56:27，`x3_unity_lease.py status` RESULT=2 有人占用）
- **谁在用**：本人查看-C042，从 19:02:59 开始，已占 **2h53m**（登记事由：W3 巡检结束，留给本人查看；当时状态是主仓 df c9c843af6e6 叠加、Play 中、本地服 3080 在跑）。
- **环境**：Unity PID 201560（12-17 23:40 启动），桥接 21891 端口通（73ms，二次探活 True），**isPlaying=True**，isCompiling=False，isUpdating=False；主仓分支 local/df-20261221 @c9c843af6e6e，git status 140 条，基线 128，**多 12 条**（C044 那次是 +2）。
- **谁在等**：排队工具里没人在用、也没人在等（queue_active 和 queue_waiting 都空）；管线里等 Unity 的有 1 个：

| 排位 | 任务 | 阶段 | 开放日 | 理由 |
|---|---|---|---|---|
| 1 | T0032 圣夜纪念册页签 ICON：纪念令/圣夜换装穿帮 | DK 载入 | 12-23 | 只有它在等；开放日在 2 天内；DK 载入属于中等活，不会产生大量文件（各盘都不是红灯，可以排） |

  - 正在用的（本人查看）不打断。位子空出来不会自动轮到 T0032，它得自己跑 `claim`，退出码是 0 才能用。
- **该还没还**：占用者是本人自己开的查看租约，facts.windows 里没有同名窗口。占了 2h53m，一直在 Play（C044 19:57 记录时已占 0h54m）。如果已经看完，请本人 release，让 T0032 能接上。
- **收回**：没有。没满 6 小时，而且 isPlaying=True，第一步就不满足，不动。

## 二、磁盘（helper facts 21:57:44）
| 盘 | 可用 | 灯色 |
|---|---:|---|
| C | 8.9G | 黄（不到 15G） |
| D | 6.3G | 黄 |
| E | 10.3G | 黄（12-21 15:56 以来第 2 次不是红灯；E 上的 pagefile 已分配 39.3G） |

- **这次清理**：`disk_cleanup.py scan`（退出码 0）三档结果：C 可直接删 0.05G / 需确认 2.64G，D 两项都是 0，E 需确认 0.05G。`disk_watch_helper.py facts` 里 wt_eligible、wt_backup_candidates、wt_archive_eligible **都是空的** → 没执行 wt-remove / wt-backup / wt-archive-remove，**腾出 0G**。
- **过程稿**：D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 6.3 天）move_ok=false，原因是里面有 11 个目录链接，不跑 stage-move。
- **被工具拒绝的**：无（这次没有能执行的候选，所以没调用执行类命令）。
- **各 worktree 不满足条件的原因**：
  - qa-xmas1221-shop 1.09G：MERGE_HEAD 中间态，12540 个未提交改动，闲置 11h（不到 24h）
  - xmas-cannon-nikke-df-20261212 3.97G：310 个未提交改动 + 10 个未跟踪，闲置 4.1h
  - xmas-cannon-batch-1218 1.83G：活跃会话 3d4e306c 提到了这个路径，受保护
  - w1-wheel-layout-01a24e80 / xmas-w1-qa-text-20261207（都是 0G）：有未提交改动，活跃会话 5b488ebf 提到了路径，受保护
  - 另有两个目录不在登记里（不是本套工具建的，不碰）：D:\X3Worktrees\local1221bak 0.02G、xmas-lfs-1221 0.47G
- **自动任务**：ClaudeDiskCleanup 21:49 跑成功（结果码 0）；自动三盘 21:30 也跑了，回报「安全候选不足，三盘仍低于启动线」，腾 0G。
- **等本人定的**（scan 里「需确认」的大项，不执行）：C 盘录屏拆帧大约 2.5G 可以搬到 D，主要是 P2_节日有效ARPC homerun 两份 takes 各约 0.43G、pipeline\runs\T0024\rec_raw 六份共约 1.35G。但 D 盘只剩 6.3G，搬过去 D 也会更紧，属于拆东墙补西墙。
- **内存提交**：已用 57.4G / 上限 71.2G（物理内存 31.8G）。pagefile 从 C044 的 38.7G 又涨到 39.3G。**不能缩页面文件**。

## 三、需要本人处理的（最多 3 条）
1. **Unity 查看租约**：本人查看-C042 已占 2h53m，还在 Play，主仓 +12。看完请 `x3_unity_lease.py release --who 本人查看-C042` 并退出 Play，T0032（DK 载入，开放日 12-23）在等。
2. **主仓 .git 整理从没跑成**：ClaudeRepoMaint LastTaskResult=267011（从未运行，下次计划 12-22 03:30）。零散对象 15.5G / 818 个包 / 包体 44.3G，alert=true。**第 4 次记录**，已经问过本人，这次不单独 ask。
3. **三盘全黄，自动规则已经没有可清的**：剩下的空间只能靠本人做决定才能腾出来，比如清理圣诞炮系列 worktree（合计约 5.8G，现在受活跃会话保护）、P2 / lfs-store 这类大项。在本人拍板前保持现状。
