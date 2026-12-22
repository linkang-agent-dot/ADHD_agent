
---
# 磁盘监控 12-20 00:12（正式）
**三盘余量**：C 11.3G（黄）/ D 9.1G（黄）/ E 0.1G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（备份候选和 `wt_archive_eligible` 均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 4.4 天）里有 11 个目录链接，不自动搬

**待确认（5 条）**：
1. E 盘余量 0.1G（红灯）｜E 盘｜实际已满，在这种状态下写入可能失败（备份、导表、git）｜建议：优先处理 `E:\pagefile.sys`（系统托管约 35G，峰值只用约 12G）。改自定义上限 16~24G 并重启，可回收 10~18G。
2. `E:\X3Worktrees\xmas-syh-ship-1217` ｜ 1.06G ｜ 工作区干净，但有 1 个提交不在任何远端分支，也没提过 MR，闲置 2.1 天 ｜ 建议：先确认这个提交要不要，再推送或提 MR；之后才能 remove，能回收约 1G。
3. 共享 Unity 疑似挂死 ｜ 占用 54h29m，归属 XmasCannon-Claude-StallTest，超过 6 小时阈值 ｜ 主仓 git status 184 条，比基线多 126 条 ｜ 建议：确认该验证是否已结束，结束则释放租约。
4. `D:\X3`（1.59G）和 `D:\X3_mainrepo_backup_20261217`（0.50G）｜合计 2.09G ｜ 闲置约 2.1~2.4 天，未满 3 天 ｜ 建议：确认不再需要后删除，D 盘余量 9.1G，低于 15G 线。
5. C 盘录屏和拆帧图 ｜ 约 1.3G，集中在 `P2_节日有效ARPC_20261214\...\takes\57d094db35` 和 `...\f22cb09c2f`（各约 0.44G），另有 NIKKE 参考录屏 0.20G ｜ 建议：搬到 `D:\KB_录屏过程稿`。注意 D 盘也只剩 9.1G，最好搬到 E 或删除不需要的拆帧。

**其余未满足条件的 worktree**：
- xmas-cannon-nikke-df-20261212（3.88G）：有 87 处未提交改动和 10 个未跟踪项，0.2 小时前刚写入，活跃会话占用。
- xmas-cannon-batch-1218（1.82G）：!7747 仍开着，活跃会话占用。
- xmas-carnival-special（1.18G）：!7594 仍开着。
- xmas-elysia-skin11-1217（1.6G）：591 处未提交改动，没有 MR，闲置 1.5 天，不满 7 天。
- xmas-accept-1217（1.18G）：13 处未提交改动，没有 MR，闲置 1.3 天。
- xmas-syh-ship-1217（1.06G）：工作区干净，但没有 sha 等于 HEAD 的 MR（见待确认 2）。
- xmas-rise-stall-1217（0.01G）：8 处未提交改动，没有 MR，闲置 1.5 天。
- w1-wheel-layout-01a24e80：detached HEAD，2 处未提交改动，没有 MR，闲置 12.5 天，不自动备份删除。
- xmas-w1-qa-text-20261207：detached HEAD，4 处未提交改动，没有 MR，闲置 12.5 天，不自动备份删除。

<sub>exit=0 用时 90s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 02:13（正式）
**三盘余量**：C 11.0G（黄）/ D 9.1G（黄）/ E 0.1G（🔴红，极危）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates` 和 `wt_archive_eligible` 都为空）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 4.5 天）`move_ok=false`，原因是里面有 11 个目录链接，不自动搬。

**待确认（5 条）**
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘只剩 0.1G，随时可能写满。该文件由系统托管，峰值只用约 12G。 ｜ 建议：改成自定义上限 16~24G，重启后回收 10~18G。这是 E 盘最大的可回收项。
2. E:\CodexTemp ｜ 5.30G ｜ 含 9 个 junction，近 2 天有写入。 ｜ 建议：确认 xmas_cannon 相关流程结束后，先拆链接再清理。
3. E:\x3-lfs-store ｜ 47.2G ｜ 12-18 有写入，已列保留。 ｜ 建议：E 盘红灯，请人评估能否 `git lfs prune`，或把 LFS 缓存换到别的盘。
4. D:\CodexEvidence\CollectCard_20261204（5.31G，闲置 9.5 天，Unity Hub 引用中）和 D:\_claude_archive（5.49G）｜ D 盘 9.1G 偏低 ｜ 建议：确认证据已无用后清 CollectCard；`_claude_archive` 删了就查不回旧会话，要慎重。
5. D:\X3（1.59G，闲置 2.2 天）、D:\X3_mainrepo_backup_20261217（0.50G）｜ 流程目录，闲置未满 3 天。 ｜ 建议：到 12-21 后再确认，可删。

**共享 Unity**：占用方 XmasCannon-Claude-StallTest 已占用 56h29m，系统标记为疑似挂死（超过 6h）。Unity 的 isPlaying=True。主仓 git 状态有 184 条，比基线 58 多 126 条。建议人工确认是否释放。

**其余未满足条件的 worktree**：
- D:\X3Worktrees\w1-wheel-layout-01a24e80：有 2 个未提交改动，detached HEAD，无 MR（闲置 12.6 天，不会自动清）
- D:\X3Worktrees\xmas-w1-qa-text-20261207：有 4 个未提交改动，detached HEAD，无 MR（闲置 12.6 天）
- D:\X3Worktrees\xmas-carnival-special（1.18G）：!7594 还开着
- E:\X3Worktrees\xmas-accept-1217（1.18G）：有 13 个未提交改动，无 MR，闲置 1.4 天
- E:\X3Worktrees\xmas-cannon-batch-1218（1.82G）：!7747 还开着，且有活跃会话在用
- E:\X3Worktrees\xmas-cannon-nikke-df-20261212（3.88G）：有 87 个改动和 10 个未跟踪项，2.2 小时前有写入，会话保护中
- E:\X3Worktrees\xmas-elysia-skin11-1217（1.6G）：有 591 个未提交改动，无 MR，闲置 1.6 天
- E:\X3Worktrees\xmas-rise-stall-1217：有 8 个未提交改动，无 MR，闲置 1.6 天
- E:\X3Worktrees\xmas-syh-ship-1217（1.06G）：工作区干净，但 HEAD 没有对应的 MR，闲置 2.2 天

<sub>exit=0 用时 101s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 04:11（正式）
**三盘余量**：C 10.7G（黄）/ D 9.1G（黄）/ E 0.0G（红，已写满）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（没有候选）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 4.6 天）不能自动搬，里面有 11 个目录链接。

**待确认（5 条）**：
1. E 盘 0.0G ｜ 红灯 ｜ 主仓 git 报"Error cleaning Git LFS object: not enough space"，写 `E:\x3-lfs-store\tmp` 失败，`xmas-cannon-nikke-df-20261212` 的 git status 也失败。 ｜ 建议：先腾 E 盘空间再继续。最大的可动项是 `E:\pagefile.sys`，系统托管约 35G，峰值只用约 12G。把上限改成 16~24G 并重启后，能回收 10~18G。另外 `E:\x3-lfs-store`（47.2G）正在写入，不要动。
2. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.88G ｜ MR !7210 已合并到 dev_festival，但 git status 失败（疑似 E 盘满导致），4.2 小时前有写入，且被活跃会话 3d4e306c 保护。 ｜ 建议：E 盘腾出空间后复查。确认干净且没人用，下一轮会按五条件自动处理。
3. 共享 Unity ｜ — ｜ 登记 owner=XmasCannon-Claude-StallTest，占用 58h29m（起点 12-17 17:42），已超过 6 小时，疑似挂死。Unity PID 201560 在运行，桥接端口正常，`isPlaying=True`。 ｜ 建议：问一下该窗口是否还在用。已废弃就释放归属，并退出 Play。
4. 过程稿 `D:\KB_录屏过程稿\_D盘直写` ｜ 0.55G ｜ 闲置 4.6 天，但含 11 个目录链接，不能自动搬。 ｜ 建议：人工确认后手动搬到 E 盘。注意 E 盘现在是 0G，要先腾空间。
5. C 盘录屏/拆帧（scan 的 c_media，合计约 1.2G，大头是 `…P2_节日有效ARPC_20261214\homerun\UnityNight\takes\57d094db35` 0.44G 和 `\f22cb09c2f` 0.43G，各有约 3000 张图） ｜ 约 1.2G ｜ 建议：搬到 `D:\KB_录屏过程稿\…`，或确认不要了再删。D 盘也只剩 9.1G，搬过去只是挪位置。
   另有闲置的旧备份目录，需人工确认：`E:\wt_backup_20261201`/`20261202`/`20261208`/`20261214`（合计约 0.05G）；D 盘的 `D:\X3`（1.59G）、`D:\X3_mainrepo_backup_20261217`（0.5G），都在 2~3 天内写过，还没到自动清理线。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：detached HEAD，2 个未提交改动，无 MR，闲置 12.7 天
- xmas-w1-qa-text-20261207（D）：detached HEAD，4 个未提交改动，无 MR，闲置 12.7 天
- xmas-carnival-special（D，1.18G）：MR !7594 还开着
- xmas-accept-1217（E，1.18G）：13 个未提交改动，无 MR，闲置 1.4 天
- xmas-cannon-batch-1218（E，1.82G）：MR !7747 还开着，被活跃会话保护
- xmas-elysia-skin11-1217（E，1.6G）：591 个未提交改动，无 MR，闲置 1.7 天
- xmas-rise-stall-1217（E）：8 个未提交改动，无 MR，闲置 1.7 天
- xmas-syh-ship-1217（E，1.06G）：干净，但没有 HEAD 对应的 MR，闲置 2.3 天，有 1 个提交不在任何远端分支
- 非登记目录：无

<sub>exit=0 用时 96s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 06:12（正式）
**三盘余量**：C 10.7G（黄）/ D 9.1G（黄）/ E 0.1G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 4.7 天）里有 11 个目录链接，工具不自动搬。

**待确认（6 条）**：
1. E 盘整体 ｜ 剩 0.1G ｜ 红灯，随时可能写入失败，`wt-backup` 和 `stage-move` 也都会被拒 ｜ 建议：先腾出 E 盘空间再做其他事。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 后重启，可回收 10~18G，是最大的单项。
3. `E:\CodexTemp` ｜ 5.30G ｜ 近 2 天有写入，含 9 个 junction（如 `xmas_cannon_stage4\local-tables`）｜ 建议：确认 Xmas 阶段 4 已收工后，先拆链接再清。
4. `D:\X3`（1.59G）和 `D:\X3_mainrepo_backup_20261217`（0.50G）｜ 合计 2.09G ｜ agent 过程目录，闲置 2.4~2.6 天，快满 3 天 ｜ 建议：确认不再用后删除，可解 D 盘黄灯。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 25.5 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 26.7 天）｜ 有未提交改动、无 MR ｜ 建议：先看改动是否还要，再 `wt-backup` 后移除。
6. C 盘 KB 下录屏拆帧，主要是 `P2_节日有效ARPC_20261214\...\takes\57d094db35` 和 `takes\f22cb09c2f`（各约 0.44G）｜ 合计约 1.5G ｜ 建议：搬到 `D:\KB_录屏过程稿`，但 D 盘也黄灯，要先解 D 盘空间。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：有 2 处未提交改动，detached HEAD，无 MR，闲置 12.8 天（只有 0.0G）
- xmas-w1-qa-text-20261207：有 4 处未提交改动，detached HEAD，无 MR，闲置 12.8 天（只有 0.0G）
- xmas-carnival-special（1.18G）：!7594 仍开着
- xmas-cannon-batch-1218（1.82G）：!7747 仍开着，且有活跃会话占用
- xmas-cannon-nikke-df-20261212（3.88G）：有 87 处未提交改动，闲置仅 6.2 小时，有活跃会话占用，没有 sha 与 HEAD 一致的 MR
- xmas-elysia-skin11-1217（1.6G）：有 591 处未提交改动，无 MR，闲置 1.7 天
- xmas-accept-1217（1.18G）：有 13 处未提交改动，无 MR，闲置 1.5 天
- xmas-rise-stall-1217（0.01G）：有 8 处未提交改动，无 MR，闲置 1.8 天
- xmas-syh-ship-1217（1.06G）：工作区干净，但没有 sha 与 HEAD 一致的 MR，闲置 2.4 天

另：共享 Unity 被 XmasCannon-Claude-StallTest 占用已 60h29m，疑似挂死，建议确认是否释放。

<sub>exit=0 用时 85s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 08:12（正式）
**三盘余量**：C 10.6G（黄）/ D 9.1G（黄）/ E 0.0G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（`D:\KB_录屏过程稿\_D盘直写` 0.55G 闲置 4.7 天，含 11 个目录链接，不自动搬）

**待确认（6 条）**：
1. E 盘 0.0G ｜ 红灯 ｜ 主仓 git 已因 LFS 写 `E:\x3-lfs-store\tmp` 报 "not enough space"，Unity、拉取、导表都可能受影响 ｜ 建议：现在先腾 E 盘。清理 E 盘下 `wt_backup_*`（见第 4 条）和 `CodexTemp`，并看 `pagefile.sys`（第 2 条）。
2. `E:\pagefile.sys` ｜ 系统托管约 35G ｜ 峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的一块空间。
3. `E:\CodexTemp` ｜ 5.30G ｜ 近 2 天有写入，含 9 个 junction（如 `xmas_cannon_stage4\local-tables`）｜ 建议：确认 xmas_cannon 阶段任务已结束后，先拆链接再删。
4. `E:\wt_backup_20261202` / `20261208` / `20261214` ｜ 合计约 0.05G ｜ 闲置 5~18 天 ｜ 建议：这几份只占 0.05G，腾不出多少空间，但可以顺手确认后删。
5. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.88G ｜ scan 显示 !7210 merged，但 `git status` 失败（E 盘写满可能是原因），活跃会话 3d4e306c 在引用 ｜ 建议：E 盘腾出空间后先查 git 状态，没有未提交改动且会话结束后 remove。
6. `D:\X3` 1.59G ＋ `D:\X3_mainrepo_backup_20261217` 0.50G ｜ 过程稿目录，闲置约 2.5~2.7 天 ｜ 建议：到 3 天后，如果确认已无用就删。D 盘 9.1G 也是黄灯。
附：C 盘约 1.4G 是 KB 下的录屏/拆帧目录（P2_节日有效ARPC 的 takes 两个共 0.87G，另有 NIKKE 参考录屏 0.20G 等），建议搬到 D 盘过程稿目录。注意 D 盘本身只剩 9.1G，搬完 D 会更紧，所以更建议直接确认后删除。

**共享 Unity 异常**：登记 owner=XmasCannon-Claude-StallTest 已占用 62h29m（超过 6h，疑似挂死）。编辑器 PID 201560 仍在 Play 状态，桥接正常。建议确认是否释放。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：有 2 个未提交改动，detached HEAD，无 MR
- xmas-carnival-special（D，1.18G）：!7594 仍开着
- xmas-w1-qa-text-20261207（D）：有 4 个未提交改动，detached HEAD，无 MR
- xmas-accept-1217（E，1.18G）：有 13 个未提交改动，无 MR，闲置 1.6 天
- xmas-cannon-batch-1218（E，1.82G）：!7747 仍开着，有活跃会话保护
- xmas-cannon-nikke-df-20261212（E，3.88G）：`git status` 失败，有活跃会话保护
- xmas-elysia-skin11-1217（E，1.6G）：有 591 个未提交改动，无 MR，闲置 1.8 天
- xmas-rise-stall-1217（E）：有 8 个未提交改动，无 MR，闲置 1.8 天
- xmas-syh-ship-1217（E，1.06G）：干净，但 HEAD 无对应 MR，闲置 2.5 天

<sub>exit=0 用时 104s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 10:13（正式）
**三盘余量**：C 10.6G（黄）/ D 9.1G（黄）/ E 0.0G（红，已写满）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无 / 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写` 0.55G，里面有 11 个目录链接，`move_ok=false`，不自动搬）

**待确认（5 条）**：
1. `E:\x3-lfs-store` ｜ 47.2G ｜ E 盘 0.0G，git LFS 写入已报 "not enough space"（主仓 git 状态读取失败）。 ｜ 建议：现在最急。先腾 E 盘空间，再在 C:\x3-project 里 `git lfs prune --verify-remote --dry-run` 看能回收多少。盘满时别跑 gc。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用到约 12G。 ｜ 建议：把上限改成 16~24G 后重启，能回收 10~18G，是 E 盘最大的可回收项。
3. 共享 Unity 占用 ｜ - ｜ 登记 owner=XmasCannon-Claude-StallTest 已占用 64h，疑似挂死（超过 6h）。 ｜ 建议：确认这个测试还要不要用，不用就释放。登记占用期间相关 worktree 都受保护。
4. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.88G ｜ scan 显示 !7210 merged，但 HEAD 后面又有提交；git status 因磁盘满失败；活跃会话 3d4e306c 在用。 ｜ 建议：腾出空间、会话结束后再判，先别删。
5. `E:\CodexTemp` 5.3G + `D:\CodexEvidence\CollectCard_20261204` 5.3G ｜ 共 10.6G ｜ CodexTemp 含 9 个目录链接；CollectCard 被 Unity Hub 引用，已闲置 9.8 天。 ｜ 建议：确认没用后，先拆链接再删 CodexTemp；CollectCard 关掉 Unity Hub 后评估搬走或删除。
另：`D:\_claude_archive` 5.51G 是旧会话归档，不在待确认项里，只能搬走，别删。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：detached HEAD，2 处未提交，无 MR，闲置 12.9 天
- xmas-w1-qa-text-20261207（D）：detached HEAD，4 处未提交，无 MR，闲置 12.9 天
- xmas-carnival-special（D，1.18G）：!7594 还开着
- xmas-accept-1217（E，1.18G）：13 处未提交，无 MR，闲置 1.7 天
- xmas-cannon-batch-1218（E，1.82G）：!7747 还开着，且有活跃会话
- xmas-cannon-nikke-df-20261212（E，3.88G）：见待确认第 4 条
- xmas-elysia-skin11-1217（E，1.6G）：591 处未提交，无 MR，闲置 1.9 天
- xmas-rise-stall-1217（E）：8 处未提交，无 MR，闲置 1.9 天
- xmas-syh-ship-1217（E，1.06G）：干净，但没有 sha=HEAD 的 MR，闲置 2.5 天

<sub>exit=0 用时 111s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 12:11（正式）
**三盘余量**：C 10.4G（黄）/ D 9.1G（黄）/ E 0.0G（红）
**本次自动处理**：
- 删除 worktree：无（没有满足五条件的）
- 备份：无 / 过程稿搬迁：无（`D:\KB_录屏过程稿\_D盘直写` 0.55G 里有 11 个目录链接，不自动搬）

**待确认（5 条）**
1. E 盘整体 ｜ 0.0G ｜ 红灯。主仓 git LFS 写 `E:\x3-lfs-store\tmp` 时报"磁盘空间不足"，并导致 `git status` 失败 ｜ 建议：先腾出 E 盘空间，别在 E 上跑 git/LFS 写操作，也别跑 gc。
2. `E:\pagefile.sys` ｜ 系统托管约 35G，峰值只用约 12G ｜ 建议：把上限改成 16~24G 后重启，可回收 10~18G，是最大的单项。
3. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.88G ｜ MR !7210 已合并，但 `git status` 失败，且有活跃会话 3d4e306c 在用 ｜ 建议：该会话结束后检查 git 状态是否异常（E 盘写满很可能是原因），确认后 remove。
4. `E:\wt_backup_20261202`、`20261208`、`20261214`、`E:\CodexTemp`（5.30G，含 9 个链接） ｜ 合计约 5.4G ｜ 建议：确认不再需要后手动清理。`E:\wt_backup_*` 共 3 个，加起来只有约 0.05G；5.3G 几乎都在 `E:\CodexTemp`，删前要先拆链接。
5. C 盘录屏拆帧（`C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\` 下的 `57d094db35`、`f22cb09c2f`） ｜ 约 0.87G ｜ 建议：搬到 D 盘过程稿目录。D 盘自己也只剩 9.1G，需先腾 D。

其他：
- `D:\X3` 1.59G 和 `D:\X3_mainrepo_backup_20261217` 0.50G 闲置约 2.6~2.9 天，未满 3 天，可等满 3 天再看。
- 共享 Unity 登记占用 66h29m（owner=XmasCannon-Claude-StallTest），疑似挂死。
- `E:\D盘搬迁\CD_UI_NEW_2\.svn` 约 70G，可 `svn cleanup --vacuum-pristines`。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，未提交 2 个，无 MR
- xmas-carnival-special：MR !7594 还开着
- xmas-w1-qa-text-20261207：detached HEAD，未提交 4 个，无 MR
- xmas-accept-1217：未提交 13 个，无 MR，闲置 1.8 天
- xmas-cannon-batch-1218：MR !7747 还开着，有活跃会话保护
- xmas-cannon-nikke-df-20261212：git status 失败，有保护（见待确认第 3 条）
- xmas-elysia-skin11-1217：未提交 591 个，无 MR，闲置 2.0 天
- xmas-rise-stall-1217：未提交 8 个，无 MR，闲置 2.0 天
- xmas-syh-ship-1217：干净，但 HEAD 没有对应 MR，闲置 2.6 天

<sub>exit=0 用时 103s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 14:12（正式）
**三盘余量**：C 10.6G（黄）/ D 8.8G（黄）/ E 0.6G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选都为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 5 天）里有 11 个目录链接，不自动搬。

**待确认（6 条）**：
1. E 盘 0.6G，已到红灯 ｜ E:\pagefile.sys 约 35G ｜ 峰值只用约 12G ｜ 建议：把分页文件上限改成 16~24G，重启后能回收 10~18G。这是 E 盘最大的一块可回收空间。
2. `E:\wt_backup_20261202`、`E:\wt_backup_20261208`、`E:\wt_backup_20261214` ｜ 合计约 0.05G，几乎没占空间 ｜ 名字像备份，不自动删 ｜ 建议：别指望靠它们腾空间。真要腾 E 盘，看 E:\CodexTemp（5.3G，含 9 个链接）和 E:\x3-lfs-store（47G，近 2 天有写入）有没有可清的部分。
3. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动，无 MR，3 个提交不在任何远端分支，闲置 2.1 天 ｜ 建议：多半是 ProtoGen 导表产物。先确认分支有没有推远端，再决定是否 `git checkout .` 后 remove。到第 7 天会进入自动备份后删除。
4. `D:\X3`（1.59G）和 `D:\X3_mainrepo_backup_20261217`（0.5G） ｜ 共约 2.1G ｜ 过程目录，闲置 2.7 天和 3.0 天 ｜ 建议：D 盘 8.8G，确认用不到就删。`D:\X3_mainrepo_backup_20261217` 是主仓备份，删前请确认。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 25.8 天）、`C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 27 天） ｜ 都有未提交改动，无 MR ｜ 建议：太久没动。先确认改动是否还要，不要就 remove，要就备份。
6. C 盘录屏和拆帧：`C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\` 下两个目录，各约 0.44G，共 0.87G；另有 NIKKE 参考录屏 0.2G ｜ 建议：搬到 D:\KB_录屏过程稿。但 D 盘也只有 8.8G，更合适的做法是先清第 4 条再搬。

**其余未满足条件的 worktree**：
- 共享 Unity 状态：占用已 68 小时，状态是 XmasCannon-Claude-StallTest，疑似挂死，请人确认是否释放。
- xmas-carnival-special：!7594 MR 还开着
- xmas-cannon-batch-1218：!7747 MR 还开着，活跃会话占用
- xmas-cannon-nikke-df-20261212：87 个未提交改动，未跟踪 10 项，3.88G，活跃会话占用，闲置 0.6 天
- xmas-accept-1217：13 个未提交改动，无 MR，闲置 1.9 天
- xmas-rise-stall-1217：8 个未提交改动，无 MR，闲置 2.1 天
- xmas-syh-ship-1217：干净，但没有对应 HEAD 的 MR（1 个提交不在远端），闲置 2.7 天
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，无 MR，闲置 13 天
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，无 MR，闲置 13 天

<sub>exit=0 用时 100s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 16:12（正式）
**三盘余量**：C 10.6G（黄）/ D 8.8G（黄）/ E 0.6G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 5.1 天）里有 11 个目录链接，不自动搬。
- 可直接删项只有 0.01G，归每小时的 ClaudeDiskCleanup 处理。

**待确认（6 条）**
1. `E:` 盘整体 ｜ 剩 0.6G，红灯 ｜ scan 里 E 盘「需确认」合计只有 2.72G，无法靠清理 worktree 解决 ｜ 建议：回收 `E:\pagefile.sys`（系统托管约 35G，峰值只用约 12G）。改成自定义上限 16~24G，重启后可回收 10~18G。另外 `E:\x3-lfs-store`（47G）和 `E:\CodexTemp`（5.3G）近 2 天有写入，先别动，请人确认能否瘦身。
2. 共享 Unity 占用 ｜ owner=XmasCannon-Claude-StallTest，已占用 70h29m，标记疑似挂死（>6h） ｜ Unity 进程 PID 201560 还在，isPlaying=True ｜ 建议：确认 StallTest 是否已结束；结束的话释放租约，并停掉 Play 模式。
3. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 未提交改动 591 个，无 MR，3 个提交不在任何远端分支，闲置 2.1 天 ｜ 建议：591 个改动多半是 ProtoGen 导表产物，先确认；是残骸的话，等闲置满 7 天会自动走备份后删除，也可人工备份后 remove。
4. `E:\X3Worktrees\xmas-syh-ship-1217` ｜ 1.06G ｜ 工作区干净，但 HEAD 没有对应 MR，1 个提交不在任何远端分支，闲置 2.8 天 ｜ 建议：确认是否要提 MR；要提就推分支，不要就可以 remove。
5. `D:\X3`（1.59G）和 `D:\X3_mainrepo_backup_20261217`（0.5G） ｜ 共 2.09G ｜ 过程目录，闲置 2.8 天和 3.1 天，后者名字像备份，不自动删 ｜ 建议：确认已无用后，删 `D:\X3`，备份目录视情况保留。
6. `C:\ADHD_agent\KB` 下的录屏、拆帧目录 ｜ 合计约 1.3G（`takes/57d094db35` 0.44G、`takes/f22cb09c2f` 0.43G、NIKKE 参考录屏 0.2G 等） ｜ C 盘剩 10.6G，黄灯 ｜ 建议：搬到 `D:\KB_录屏过程稿`。D 盘也只剩 8.8G，先解决 D 盘空间再搬。

**其余未满足条件的 worktree**：
- xmas-cannon-nikke-df-20261212（E，3.88G）：有未提交改动 87 个、未跟踪 10 项，HEAD 没有对应 MR，活跃会话 3d4e306c 在用
- xmas-cannon-batch-1218（E，1.82G）：!7747 还开着，活跃会话保护
- xmas-accept-1217（E，1.18G）：未提交改动 13 个，无 MR，闲置 1.9 天
- xmas-carnival-special（D，1.18G）：!7594 还开着
- xmas-rise-stall-1217（E，0.01G）：未提交改动 8 个，无 MR，闲置 2.2 天
- w1-wheel-layout-01a24e80（D）：detached HEAD，未提交改动 2 个，闲置 13 天
- xmas-w1-qa-text-20261207（D）：detached HEAD，未提交改动 4 个，闲置 13 天
- `C:\x3p-wt-4078-a2-runtime-1124` 和 `C:\x3p-wt-mecha-preview-l10n-6a7`：在 C 盘，不在监控范围，只在 scan 里列出

<sub>exit=0 用时 109s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 18:12（正式）
**三盘余量**：C 10.3G（黄）/ D 8.8G（黄）/ E 0.5G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates` 与 `wt_archive_eligible` 均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写` 0.55G，闲置 5.2 天，但里面有 11 个目录链接，不自动搬。

**待确认（5 条）**
1. E 盘整体 ｜ 剩 0.5G（红）｜ E 盘接近写满。C 盘 10.3G、D 盘 8.8G 也低于 15G。 ｜ 建议：先处理 E 盘。`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G。改成自定义上限 16~24G 并重启后，可回收 10~18G。
2. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动，3 个提交不在任何远端，无 MR，闲置 2.2 天。591 个改动大多是 ProtoGen 的 `.bytes`，像导表产物。 ｜ 建议：确认是否只是导表产物。是的话 `git checkout` 清掉后再 remove，否则先推分支。满 7 天闲置后会进入自动备份删除。
3. `E:\X3Worktrees\xmas-accept-1217`（1.18G）和 `E:\X3Worktrees\xmas-syh-ship-1217`（1.06G） ｜ 共 2.24G ｜ accept 有 13 个未提交改动，无 MR，闲置 2.0 天；syh-ship 干净，但有 1 个提交不在任何远端，无 MR，闲置 2.9 天 ｜ 建议：请 owner 决定。要保留就推分支，不要就确认后 remove。
4. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.88G ｜ 87 个未提交改动加 10 个未跟踪项，当前 HEAD 没有对应 MR。活跃会话 3d4e306c 在引用它，闲置 0.8 天，是 E 盘最大的 worktree。扫描显示分支曾有 !7210 merged（合入 dev_festival）。 ｜ 建议：请 owner 确认。没有要保留的改动，就在备份后 remove。
5. 共享 Unity 疑似挂死 ｜ owner=XmasCannon-Claude-StallTest，已占用 72h29m（起点 12-17 17:42）。Unity PID 201560 正在运行，主仓 git 改动 184 条，比基线多 126 条。 ｜ 建议：向 owner 确认是否释放。释放后清主仓改动，才好处理其余东西。

补充：`E:\wt_backup_*` 的几个旧备份目录合计只有约 0.05G，对腾空间没有帮助。`D:\X3` 1.59G 闲置 2.9 天，等满 3 天后再看。

**其余未满足条件的 worktree**：
- `w1-wheel-layout-01a24e80`（D）：2 个未提交改动，detached HEAD，无 MR，闲置 13 天，几乎不占空间
- `xmas-w1-qa-text-20261207`（D）：4 个未提交改动，detached HEAD，无 MR，闲置 13 天，几乎不占空间
- `xmas-carnival-special`（D，1.18G）：!7594 仍 opened
- `xmas-cannon-batch-1218`（E，1.82G）：!7747 仍 opened，活跃会话占用
- `xmas-rise-stall-1217`（E）：8 个未提交改动，无 MR，闲置 2.3 天，0.01G

<sub>exit=0 用时 105s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 20:12（正式）
**三盘余量**：C 10.3G（黄）/ D 8.8G（黄）/ E 0.5G（红）
**本次自动处理**：
- 删除 worktree：无（wt_eligible 为空）
- 备份：无（没有 wt_backup_candidates，也没有 wt_archive_eligible）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 5.2 天）里有 11 个目录链接，不自动搬。

**待确认（5 条）**：
1. E 盘 pagefile.sys ｜约 35G ｜E 盘只剩 0.5G，已到红灯。峰值只用约 12G ｜建议：把上限改成 16~24G，重启后回收 10~18G。这是最大的单项。
2. E:\X3Worktrees\xmas-elysia-skin11-1217 ｜1.6G ｜有 591 个未提交改动，3 个提交不在任何远端分支，没有 MR，闲置 2.3 天 ｜建议：先确认这些改动要不要。要就提 MR，不要就等闲置满 7 天，由自动备份删除处理。
3. E:\X3Worktrees\xmas-accept-1217 ｜1.18G ｜有 13 个未提交改动，没有 MR，闲置 2.1 天 ｜建议：同上，确认是不是临时验收分支。
4. E:\X3Worktrees\xmas-syh-ship-1217 ｜1.06G ｜工作区干净，但有 1 个提交不在任何远端分支，没有 MR，闲置 3 天 ｜建议：确认要不要提 MR。提了并合入后，下一轮会自动删除。
5. 共享 Unity ｜无 ｜登记在 XmasCannon-Claude-StallTest 名下，已占用 74h29m，疑似挂死（超过 6 小时） ｜建议：确认该窗口是否还在用，没在用就释放租约。
另外：E:\CodexTemp（5.3G）和 D:\CodexEvidence\CollectCard_20261204（5.31G）目前有活跃会话或进程在用，不能动。等它们收工后，可以清理这两处腾空间。

**其余未满足条件的 worktree**：
- D:\X3Worktrees\xmas-carnival-special：MR !7594 还开着
- E:\X3Worktrees\xmas-cannon-batch-1218：MR !7747 还开着，并且有活跃会话占用
- E:\X3Worktrees\xmas-cannon-nikke-df-20261212：有 87 个未提交改动和 10 项未跟踪，有活跃会话占用，闲置 0.8 天
- E:\X3Worktrees\xmas-rise-stall-1217：有 8 个未提交改动，没有 MR，闲置 2.3 天
- D:\X3Worktrees\w1-wheel-layout-01a24e80：detached HEAD，有 2 个未提交改动，闲置 13 天，体积约 0
- D:\X3Worktrees\xmas-w1-qa-text-20261207：detached HEAD，有 4 个未提交改动，闲置 13 天，体积约 0

<sub>exit=0 用时 93s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-20 22:12（正式）
**三盘余量**：C 10.3G（黄）/ D 10.4G（黄）/ E 0.5G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有 `wt_archive_eligible`）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 5.3 天）`move_ok=false`，原因是里面有 11 个目录链接，不自动搬。

**待确认（5 条）**
1. E 盘整体 ｜ 余量 0.5G ｜ 红灯，已接近写满，E 上的 worktree 和 Unity 写入随时可能失败 ｜ 建议：先处理下面第 2、3 条；pagefile 回收需要重启，可择时做。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的回收空间。
3. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动，3 个提交不在远端，无 MR，闲置 2.4 天 ｜ 建议：确认内容（多是 ProtoGen 的 .bytes）是否可丢。要留的先 push，不要的闲置满 7 天后会自动备份再删。
4. `E:\X3Worktrees\xmas-syh-ship-1217`（1.06G）、`E:\X3Worktrees\xmas-accept-1217`（1.18G） ｜ 共 2.24G ｜ 前者有 1 个提交不在远端且无 MR；后者是 tmp 分支，有 13 个未提交改动，无 MR ｜ 建议：确认是否还要。要留的 push 或提 MR，不要的人工拍板。
5. 共享 Unity 占用 ｜ XmasCannon-Claude-StallTest 已占用 76h29m，标记为疑似挂死（>6h），Unity 仍在 Play 状态 ｜ 建议：确认测试是否已结束，结束了就释放租约。
- 另：`D:\X3_mainrepo_backup_20261217`（0.5G，闲置 3.3 天）和 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 26 天，有 7 个未提交改动）按需确认。C 盘约 1.5G 的录屏拆帧图可搬到 D，但 D 也只剩 10G，收益有限。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：detached HEAD，2 个未提交改动，无 MR
- xmas-w1-qa-text-20261207（D）：detached HEAD，4 个未提交改动，无 MR
- xmas-carnival-special（D）：!7594 MR 还开着
- xmas-cannon-batch-1218（E）：!7747 MR 还开着，有活跃会话保护
- xmas-cannon-nikke-df-20261212（E）：87 个未提交改动，10 个未跟踪项，有活跃会话保护，闲置 0.9 天
- xmas-rise-stall-1217（E）：8 个未提交改动，无 MR，闲置 2.4 天

<sub>exit=0 用时 88s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
