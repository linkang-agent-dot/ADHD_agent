
---
# 磁盘监控 12-21 00:12（正式）
**三盘余量**：C 9.7G（黄）/ D 10.4G（黄）/ E 0.0G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / archive-remove：无（备份候选、archive 候选均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 5.4 天）里有 11 个目录链接，工具不自动搬。

**待确认（5 条）**
1. E 盘剩余 0.0G，已经写满 ｜ 红灯 ｜ 建议：现在最急。`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G，可改自定义上限 16~24G，重启后回收 10~18G。同时注意 E 盘上的 `E:\x3-lfs-store`（47G）和 `E:\CodexTemp`（5.3G）。两处近期有活动，我没动。
2. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.60G ｜ 未提交改动 591 个（多是 ProtoGen 导出物），3 个提交不在远端，没有 MR，闲置 2.5 天 ｜ 建议：确认是否为坏导出残骸。有价值的提交先推远端或开 MR，之后再 remove。
3. `E:\X3Worktrees\xmas-accept-1217` 1.18G，`xmas-syh-ship-1217` 1.06G，`xmas-rise-stall-1217` 0.01G ｜ 都没有 MR，各有未推送提交或未提交改动 ｜ 建议：确认这些分支是否已废弃或已被别的 MR 取代。废弃的备份后 remove，能腾约 2.2G。
4. 备份和回滚现场目录：`D:\X3_mainrepo_backup_20261217` 0.50G，`E:\wt_backup_20261201/1202/1208/1214` 共约 0.05G，`D:\X3_wt_backup_checkin10_20261217` ｜ 名字像备份，工具不自动删 ｜ 建议：确认不再需要后，删除 D 盘的 0.5G 主仓备份。E 盘的几个很小，释放不了多少。
5. C 盘录屏和拆帧：`KB\产出-数据分析\P2_节日有效ARPC…\takes\57d094db35` 0.44G、`f22cb09c2f` 0.43G，另有 `打飞艇_NIKKE版…\NIKKE参考录屏` 0.20G，合计约 1.5G ｜ 建议：搬到 D:\KB_录屏过程稿。D 盘现在只有 10.4G，搬完 D 也会很紧，所以要先解决 E 盘。

**另一项提醒**：共享 Unity 被 `XmasCannon-Claude-StallTest` 占用 78 小时，已标疑似挂死（超过 6 小时）。Unity 进程 PID 201560 还在运行。建议人工确认能不能释放。

**其余未满足条件的 worktree**：
- D:w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，没有 MR，闲置 13.5 天
- D:xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，没有 MR，闲置 13.5 天
- D:xmas-carnival-special：MR !7594 还开着（opened）
- E:xmas-cannon-batch-1218：MR !7747 还开着，另有活跃会话保护
- E:xmas-cannon-nikke-df-20261212：87 个未提交改动加 10 个未跟踪项，0.2 小时前有写入，活跃会话保护
- E:xmas-syh-ship-1217：干净，但没有 sha 等于 HEAD 的 MR，闲置 3.1 天
- E:xmas-accept-1217 / xmas-elysia-skin11-1217 / xmas-rise-stall-1217：见待确认第 2、3 条

<sub>exit=0 用时 94s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 02:12（正式）
**三盘余量**：C 8.7G（黄）/ D 10.4G（黄）/ E 0.0G（红，已满）
**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，8 个 worktree 都没有同时满足五条件。
- 备份：无。`wt_backup_candidates` 和 `wt_archive_eligible` 都为空。
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 5.5 天）含 11 个目录链接，不自动搬。
**待确认（5 条）**：
1. E 盘整体 ｜ 0.0G 剩余 ｜ E 已写满，备份和搬迁都做不了，自动清理也受阻 ｜ 建议：优先腾 E。`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G，改上限 16~24G 并重启可回收 10~18G。`E:\x3-lfs-store`（47G）属保护项，不动。
2. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动，3 个提交不在远端，无 MR，闲置 2.6 天 ｜ 建议：先 push 分支或确认改动是 ProtoGen 生成物，再决定 remove。闲置满 7 天后会自动走「备份后删除」，但 E 满了备份会失败。
3. `E:\X3Worktrees\xmas-accept-1217` ｜ 1.18G ｜ 13 个未提交改动，无 MR，闲置 2.4 天 ｜ 建议：确认 tmp 分支是否还要，不要就 remove。
4. `E:\X3Worktrees\xmas-syh-ship-1217` ｜ 1.06G ｜ 工作区干净，但有 1 个提交不在任何远端分支，无 MR，闲置 3.2 天 ｜ 建议：先 push 或提 MR，再 remove。
5. 共享 Unity 疑似挂死 ｜ — ｜ 占用者 XmasCannon-Claude-StallTest 已占 80 小时，超过 6 小时阈值，Unity 的 isPlaying=True ｜ 建议：人工确认是否释放。
另有两项可顺手处理：
- `D:\X3_mainrepo_backup_20261217`（0.5G）和 `E:\wt_backup_20261201/1202/1208/1214`（合计约 0.05G）是备份残骸，确认不需要后可删。
- C 盘有约 1.5G 的录屏拆帧在 KB 下，如 `P2_节日有效ARPC…\takes\57d094db35`（0.44G）和 `f22cb09c2f`（0.43G）。建议搬到 D，但 D 也只剩 10.4G，要先腾 D。
**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：detached HEAD，2 个未提交改动，无 MR
- xmas-carnival-special（D）：MR !7594 还开着
- xmas-w1-qa-text-20261207（D）：detached HEAD，4 个未提交改动，无 MR
- xmas-cannon-batch-1218（E）：MR !7747 还开着，活跃会话占用
- xmas-cannon-nikke-df-20261212（E，3.97G）：87 个未提交改动，10 个未跟踪项，2.2 小时前有写入，活跃会话占用。MR !7210 已合，但正在使用，不碰
- xmas-rise-stall-1217（E）：8 个未提交改动，1 个提交不在远端，无 MR
- C 盘的 `x3p-wt-4078-a2-runtime-1124`（0.27G）和 `x3p-wt-mecha-preview-l10n-6a7`：不在本任务的 worktree 范围内（只看 D/E 的 X3Worktrees），只在 scan 里出现，闲置 26~27 天且有未提交改动，建议人工看一眼

<sub>exit=0 用时 79s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 04:12（正式）
**三盘余量**：C 8.7G（黄）/ D 10.4G（黄）/ E 0.0G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 都为空）
- 备份：无
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写` 0.55G，闲置 5.6 天，里面有 11 个目录链接，不自动搬，所以没搬。

**待确认（5 条）**
1. E 盘 `E:\pagefile.sys` ｜ 约 35G ｜ E 盘只剩 0.0G，红灯 ｜ 建议：把分页文件改成自定义上限 16~24G，重启后能回收 10~18G。这是回收空间最快的办法。
2. 共享 Unity（XmasCannon-Claude-StallTest）｜ 占用 82h ｜ 疑似挂死（超过 6h）。这次的 worktree 保护判断没有用到它，但它同时影响盘空间和 Unity 归属 ｜ 建议：确认是否释放。
3. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动，3 个提交不在远端，没有 MR，闲置 2.6 天 ｜ 建议：先确认是否要保留这些改动；没用的话备份后 remove。
4. `E:\X3Worktrees\xmas-accept-1217`（1.18G，13 个改动，无 MR）和 `E:\X3Worktrees\xmas-syh-ship-1217`（1.06G，干净，有 1 个提交不在远端，无 MR）｜ 合计约 2.2G ｜ 闲置 2.4 天和 3.3 天 ｜ 建议：确认要不要提 MR 或推送，不要的话处理掉。到 7 天闲置线后可能被自动备份删除，到时不用再列。
5. 备份目录：`D:\X3_mainrepo_backup_20261217`（0.5G）、`E:\wt_backup_20261201`、`E:\wt_backup_20261202`、`E:\wt_backup_20261208`（都很小）｜ 名字像备份，工具不自动删 ｜ 建议：确认不再需要后手动清理。E 盘上的这几个目录合计不到 0.1G，主要回收 D 的 0.5G。另外 C 盘有约 1.1G 的录屏拆帧（`P2_节日有效ARPC_20261214\...\takes`），建议搬到 D 盘，但 D 也在黄灯。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：有 2 个未提交改动，detached HEAD，无 MR，闲置 13.7 天
- xmas-w1-qa-text-20261207：有 4 个未提交改动，detached HEAD，无 MR，闲置 13.7 天
- xmas-carnival-special：!7594 MR 还开着
- xmas-cannon-batch-1218：!7747 MR 还开着，有活跃会话保护
- xmas-cannon-nikke-df-20261212：有 87 个改动加 10 个未跟踪，最近 4.2 小时内写入，有会话保护（!7210 已合，但 HEAD 不等于 MR 的 sha）
- xmas-rise-stall-1217：有 8 个改动，无 MR，闲置 2.7 天

<sub>exit=0 用时 82s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 06:12（正式）
**三盘余量**：C 8.7G（黄）/ D 10.4G（黄）/ E 0.1G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 5.7 天）`move_ok=false`，原因是里面有 11 个目录链接，不自动搬。

**待确认（5 条）**
1. E 盘 ｜ 余量 0.1G ｜ 红灯，随时可能写盘失败 ｜ 建议：优先处理 E:\pagefile.sys。它由系统托管约 35G，峰值只用约 12G。改成自定义上限 16~24G 并重启，可回收 10~18G。这件事要人来做。
2. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动，3 个提交不在任何远端分支，无 MR，闲置 2.7 天 ｜ 建议：591 个改动多半是 ProtoGen 的 .bytes 导表产物，坏 index 的可能性大。先确认 3 个提交是否已推送。推送后可 remove（分支保留），能回收 1.6G。
3. `E:\X3Worktrees\xmas-syh-ship-1217` ｜ 1.06G ｜ 干净，但有 1 个提交不在任何远端分支，无 MR，闲置 3.4 天 ｜ 建议：先推分支或提 MR，之后 remove。
4. `E:\X3Worktrees\xmas-accept-1217` ｜ 1.18G ｜ 13 个未提交改动，无 MR，闲置 2.5 天 ｜ 建议：确认是临时验收用的 tmp 分支后备份并 remove。再闲置 4.5 天会进入自动备份删除。
5. `D:\X3_mainrepo_backup_20261217` ｜ 0.5G ｜ 名字像备份，闲置 3.6 天 ｜ 建议：确认主仓已稳定后删除。D 盘只剩 10.4G，C 盘有 1.55G 录屏拆帧可搬（见下方说明）。

补充：
- 共享 Unity 被 XmasCannon-Claude-StallTest 占用 84h，已超过 6h，疑似挂死。建议确认后释放。
- C 盘需确认项里有约 1.0G 的录屏拆帧，主要在 P2_节日有效ARPC…\takes。建议搬到 D:\KB_录屏过程稿。D 盘也偏紧，搬前先看 D 盘余量。
- E:\wt_backup_20261201/1202/1208/1214 加起来只有约 0.05G，对 E 盘空间没有帮助。

**其余未满足条件的 worktree**：
- xmas-carnival-special（D，1.18G）：!7594 MR 还开着
- xmas-cannon-batch-1218（E，1.82G）：!7747 MR 还开着，且有活跃会话占用
- xmas-cannon-nikke-df-20261212（E，3.97G）：87 个未提交改动加 10 个未跟踪，HEAD 没有对应 MR，闲置仅 6.2h，且有活跃会话占用
- xmas-rise-stall-1217（E，0.01G）：8 个未提交改动，无 MR，闲置 2.8 天
- w1-wheel-layout-01a24e80（D）：detached HEAD，2 个未提交改动，无 MR
- xmas-w1-qa-text-20261207（D）：detached HEAD，4 个未提交改动，无 MR
- 非登记目录：无

<sub>exit=0 用时 88s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 08:12（正式）
**三盘余量**：C 8.6G（黄）/ D 10.4G（黄）/ E 0.1G（红，几乎写满）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / archive-remove：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 5.7 天）里有 11 个目录链接，不自动搬。

**待确认（6 条）**
1. E 盘整体 ｜ 剩 0.1G ｜ 红灯，随时可能写不进东西，会影响 git、Unity 和备份 ｜ 建议：今天优先腾空间。最大的一项是 `E:\pagefile.sys`，系统托管约 35G，峰值只用约 12G。改成自定义上限 16~24G 并重启，可回收 10~18G。
2. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.60G ｜ 未提交改动 591 个，多为 ProtoGen 生成物。有 3 个提交不在任何远端分支，没有 MR，闲置 2.8 天 ｜ 建议：先确认提交是否要推远端，再清掉改动。满 7 天后会进自动备份删除。
3. `E:\X3Worktrees\xmas-accept-1217` ｜ 1.18G ｜ 未提交改动 13 个，没有 MR，闲置 2.6 天 ｜ 建议：确认是临时验收分支后可备份并删除。
4. `E:\X3Worktrees\xmas-syh-ship-1217` ｜ 1.06G ｜ 工作区干净，但有 1 个提交不在任何远端分支，也没有 MR ｜ 建议：先推分支或提 MR，之后就能自动清掉。
5. `D:\X3_mainrepo_backup_20261217` ｜ 0.50G ｜ 主仓备份，闲置 3.7 天 ｜ 建议：确认不再需要回滚现场后手动删。
6. C 盘 `KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\57d094db35` 和 `...\takes\f22cb09c2f` ｜ 各约 0.44G ｜ 约 3000 张拆帧图 ｜ 建议：搬到 `D:\KB_录屏过程稿`。但 D 盘本身只剩 10.4G（黄灯），要搬就先在 D 盘腾位置。

**其他情况**
- 共享 Unity 被 `XmasCannon-Claude-StallTest` 占用 86 小时，已标疑似挂死（超过 6 小时）。Unity 编辑器还在运行，处于 isPlaying 状态。建议确认后释放。
- `E:\x3-lfs-store`（47G）在保护清单里，不动。

**其余未满足条件的 worktree**：
- `xmas-carnival-special`（D）：MR !7594 还开着
- `xmas-cannon-batch-1218`（E）：MR !7747 还开着，且有活跃会话在引用
- `xmas-cannon-nikke-df-20261212`（E）：未提交改动 87 个，有活跃会话在引用，闲置 8 小时，HEAD 没有对应的 MR
- `w1-wheel-layout-01a24e80`（D）：detached HEAD，未提交改动 2 个，没有 MR
- `xmas-w1-qa-text-20261207`（D）：detached HEAD，未提交改动 4 个，没有 MR
- `xmas-rise-stall-1217`（E）：未提交改动 8 个，没有 MR，闲置 2.8 天

<sub>exit=0 用时 90s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 10:13（正式）
**三盘余量**：C 7.9G（黄）/ D 10.3G（黄）/ E 0.1G（红，几乎满）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G）里有 11 个目录链接，工具不自动搬。
- 共享 Unity 空闲，无占用。

**待确认（5 条）**
1. `E:\pagefile.sys` ｜约 35G ｜E 盘只剩 0.1G，分页文件是最大的可回收项 ｜建议：把上限改成 16~24G，重启后可回收 10~18G。这是 E 盘最快见效的办法。
2. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜3.97G ｜MR !7210 已合入 dev_festival，但有 87 个未提交改动和 10 个未跟踪项，且有活跃会话 3d4e306c 在用，闲置 0.4 天 ｜建议：等该会话结束后，让工具备份再 remove。现在不能动。
3. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\` 下 57d094db35 和 f22cb09c2f ｜各约 0.44G，共 0.87G ｜C 盘上的拆帧图，约 3000 张一个目录 ｜建议：确认不再用后搬到 D:\KB_录屏过程稿。C 盘共有 1.28G 可搬，这是大头。
4. `C:\Users\linkang\AppData\Local\Temp\claude\s\392546827123` ｜2.33G ｜会话闲置 63h，但会话 3d4e306c 还引用着里面的 scratchpad ｜建议：该会话结束后清掉，可给 C 盘腾出 2.3G。
5. `E:\wt_backup_20261202` / `20261208` / `20261214` ｜合计约 0.05G ｜都是旧备份，闲置 6~19 天 ｜建议：确认 MR 都已合入后手动删。体量很小，对 E 盘帮助有限。

另：`D:\UGit\x2client` 做 `git lfs prune` 估计可回收 3~4G，对 D 盘有用，只是建议，没有执行。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，有 2 个未提交改动，无 MR，闲置 13.9 天
- xmas-w1-qa-text-20261207：detached HEAD，有 4 个未提交改动，无 MR，闲置 13.9 天
- xmas-carnival-special：MR !7594 还开着
- xmas-cannon-batch-1218：MR !7747 还开着，有活跃会话在用
- xmas-accept-1217：13 个未提交改动，无 MR，活跃会话在用
- xmas-elysia-skin11-1217：591 个未提交改动，无 MR，活跃会话在用
- xmas-rise-stall-1217：8 个未提交改动，无 MR，闲置 2.9 天，未满 7 天
- xmas-syh-ship-1217：无 MR，活跃会话在用
- xmas-cannon-nikke-df-20261212：见待确认第 2 条

<sub>exit=0 用时 118s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 12:12（正式）
**三盘余量**：C 6.6G（黄）/ D 2.3G（红）/ E 0.5G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（备份候选和 `wt_archive_eligible` 均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写` 0.55G，已闲置 5.9 天，但里面有 11 个目录链接，工具不自动搬（`move_ok=false`）

**待确认（5 条）**：
1. `E:\pagefile.sys` ｜约 35G ｜系统托管，峰值只用约 12G，E 盘只剩 0.5G ｜建议：改自定义上限 16~24G，重启后可回收 10~18G，这是最大的一笔
2. `D:\X3Worktrees\qa-xmas1221-shop` ｜1.09G ｜卡在 MERGE_HEAD，12540 个未提交改动（疑似坏 index 残骸），无 MR ｜建议：确认没有价值后 remove；它仍在写入，先问清是谁在用
3. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜3.94G ｜310 个未提交改动 + 10 个未跟踪项，活跃会话占用，!7210 已合 ｜建议：会话收工后用 wt-archive-remove 做备份后删除，这是 worktree 里最大的
4. C 盘 KB 录屏/拆帧 ｜约 1.2G，共 13 项 ｜`产出-数据分析\P2_节日有效ARPC_20261214\...\takes\57d094db35` 0.44G 和 `f22cb09c2f` 0.43G 最大，另有 NIKKE 参考录屏 0.20G ｜建议：搬到 D 盘过程稿目录。但 D 盘只剩 2.3G，更适合搬 E，两边都紧，需你拍板去向
5. `D:\_claude_archive` ｜5.98G ｜旧会话归档，闲置 7 天 ｜建议：删除后查不回历史会话。确认不需要后，把它挪到有空间的盘，或者留着。扫描把它标为「保留」，要不要动由你定

另有两项可以顺手清理，都只有几 KB：
- `D:\X3Worktrees\xmas-w1-qa-text-20261207` 和 `w1-wheel-layout-01a24e80`：detached HEAD，各有 2~4 个未提交改动，已闲置 14 天，无 MR。可由你确认后 remove，先看一眼改动有没有价值
- `C:\x3p-wt-mecha-preview-l10n-6a7`：5 个已 staged 的改动，无 MR，闲置 27.9 天

**其余未满足条件的 worktree**：
- fix-4244-master：!7899 还开着，0.6h 前有写入，有活跃会话
- qa-xmas1221：!7747 已合，但 1.3h 前有写入，且有活跃会话在用
- qa-xmas1221-final：!7594 已合，但 1.0h 前有写入
- xmas-wl-fix-df-20261221：!7878 已合，但 1.8h 前有写入，名字带今天日期受保护
- xmas-wl-fix-master-20261221：!7884 已合，但 1.5h 前有写入，名字带今天日期受保护
- xmas-cannon-batch-1218：!7900 还开着，0.3h 前有写入，有活跃会话
- xmas-accept-1217：13 个未提交改动，无 MR，闲置 2.8 天，有活跃会话
- xmas-elysia-skin11-1217：591 个未提交改动，无 MR，闲置 3.0 天，有活跃会话
- xmas-rise-stall-1217：8 个未提交改动，无 MR，闲置 3.0 天，有活跃会话
- xmas-syh-ship-1217：干净，无 MR，闲置 3.6 天，有活跃会话
- 非登记目录，不碰：`D:\X3Worktrees\local1221bak` 0.02G，`D:\X3Worktrees\xmas-lfs-1221` 0.47G

<sub>exit=0 用时 106s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 14:15（正式）
**三盘余量**：C 5.8G（黄）/ D 2.7G（红）/ E 0.2G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，12 个登记 worktree 全部不满足五条件）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 6 天）不能自动搬，因为里面有 11 个目录链接。

**待确认（5 条）**：
1. E 盘（只剩 0.2G）｜E:\pagefile.sys 约 35G｜系统托管，峰值只用约 12G｜建议：把分页文件上限改成 16~24G，重启后能回收 10~18G。这是回收空间最大的一项。
2. E:\x3-lfs-store 47.4G、E:\CodexTemp 6.2G｜两处今天都在写入，所以不碰｜建议：E 盘 0.2G 随时可能写满，请确认这两处有没有可以停写或收缩的部分。CodexTemp 里有 9 个链接。
3. D:\CodexEvidence\CollectCard_20261204 5.3G、D:\_claude_archive 6.0G｜D 盘只剩 2.7G｜前者闲置 11 天，后者闲置 7 天｜建议：确认证据已归档后，把前者搬到别处或删除。后者删了就查不回旧会话历史，建议先搬到 E 盘以外的位置，不要直接删。
4. C 盘录屏/拆帧约 1.2G｜P2_节日有效ARPC 的 takes/57d094db35 和 takes/f22cb09c2f 各约 0.44G，另有 NIKKE参考录屏 0.2G｜都是图片和视频，C 盘只剩 5.8G｜建议：搬到 D:\KB_录屏过程稿，但 D 盘也紧张，所以应该先清 D 盘。
5. D:\X3Worktrees\qa-xmas1221-shop（1.09G）｜卡在 MERGE_HEAD，有 12540 个 staged 改动，是坏 index 残骸，没有 MR，会话 2e58c4a7 仍在引用｜建议：问清会话是否还要用，不用就 remove。

**其余未满足条件的 worktree**：
- fix-4244-master：最近 0.5 小时有写入，有活跃会话引用（!7912 已合）
- qa-xmas1221：最近 3.3 小时有写入，有活跃会话引用（!7747 已合）
- qa-xmas1221-final：最近 3.0 小时有写入，不到 6 小时（!7594 已合）
- xmas-wl-fix-df-20261221：名字带今天日期，受保护（!7878 已合）
- xmas-wl-fix-master-20261221：名字带今天日期，受保护（!7884 已合）
- xmas-cannon-batch-1218：!7900 还开着，有活跃会话引用
- xmas-cannon-nikke-df-20261212（3.94G）：310 个未提交改动加 10 个未跟踪，0.8 小时前有写入，无 MR
- xmas-accept-1217：13 个未提交改动，有活跃会话引用，无 MR，闲置 2.9 天，不到 7 天
- xmas-elysia-skin11-1217：591 个未提交改动，有活跃会话引用，无 MR，闲置 3.1 天
- xmas-rise-stall-1217：8 个未提交改动，有活跃会话引用，无 MR
- xmas-syh-ship-1217：有活跃会话引用，无 MR，闲置 3.7 天
- w1-wheel-layout-01a24e80、xmas-w1-qa-text-20261207：detached HEAD，有未提交改动，闲置 14 天，几乎不占空间，不自动删

非登记目录（只列不碰）：D:\X3Worktrees\local1221bak（0.02G）、xmas-lfs-1221（0.47G）。

<sub>exit=0 用时 222s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 16:13（正式）
**三盘余量**：C 8.5G（黄）/ D 7.5G（黄）/ E 6.8G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（`D:\KB_录屏过程稿\_D盘直写` 0.55G 里有 11 个目录链接，`move_ok=false`，不自动搬）

**待确认（5 条）**
1. 主仓 `C:\x3-project\.git` ｜ 零散对象 16.0G、包 816 个（包体 44G） ｜ `alert=true`，`last_maint=null`（没有夜间整理记录） ｜ 建议：查 ClaudeRepoMaint（每晚 03:30）为什么没有记录；这是 C 盘空间的最大一块
2. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\` 下的 57d094db35、f22cb09c2f ｜ 共约 0.87G ｜ 约 6000 张拆帧图，没有视频 ｜ 建议：确认不再需要后，搬到 `D:\KB_录屏过程稿`（但 D 盘也只剩 7.5G，不如直接删拆帧）
3. `D:\X3_mainrepo_backup_20261217` ｜ 0.50G ｜ 主仓备份现场，已闲置 4.1 天 ｜ 建议：确认主仓状态正常后 delete_tree（同批还有 `D:\X3_wt_backup_checkin10_20261217`，几乎为 0）
4. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` ｜ 0.20G ｜ 18 个视频 ｜ 建议：确认后搬到 D 盘或删除
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，此前观察峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G（三盘都在黄灯，这是最大的单项回收）

**其余未满足条件的 worktree**：
- D:qa-xmas1221-shop：处于 MERGE_HEAD 中间态，12540 个未提交改动，5.3h 内有写入，活跃会话保护
- D:w1-wheel-layout-01a24e80：2 个未提交改动，活跃会话 5b488ebf 保护
- D:xmas-w1-qa-text-20261207：4 个未提交改动，活跃会话 5b488ebf 保护
- E:xmas-cannon-batch-1218：干净，!7900 已合并，但 1.4h 内有写入，活跃会话 ac6d3a4a 保护
- E:xmas-cannon-nikke-df-20261212：3.95G，310 个未提交改动 + 10 个未跟踪项，1.5h 内有写入，活跃会话保护
- 非登记目录（不碰）：D:\X3Worktrees\local1221bak 0.02G，D:\X3Worktrees\xmas-lfs-1221 0.47G

<sub>exit=0 用时 134s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

## 18:11（正式）运行失败：exit=1 timeout=False 用时 29s，没解析到 REPORT 块
低于15G：D:7.2G E:1.2G
```nAPI Error: Unable to connect to API: SSL certificate hostname mismatch

Warning: this sign-in ends between 2026-12-22 and 2026-12-25 (in 1 day at the earliest). Renewing it does not move those dates. Run claude auth login before then, or use claude setup-token for unattended jobs.

```

---
# 磁盘监控 12-21 20:14（正式）
**三盘余量**：C 11.8G（黄）/ D 7.0G（黄）/ E 1.1G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates` 和 `wt_archive_eligible` 都为空）
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写` 0.55G，里面有 11 个目录链接，工具不自动搬）

**待确认（5 条）**：
1. `E:` 盘 ｜ 余量 1.1G（红） ｜ `E:\x3-lfs-store` 48.6G 和 `E:\CodexTemp` 6.4G 近期都有写入，自动清理动不了 ｜ 建议：①把 `E:\pagefile.sys` 改自定义上限 16~24G，重启后回收 10~18G；②确认 `E:\CodexTemp`（含 9 个 junction，先拆链接再删）和 `x3-lfs-store` 能否瘦身。
2. `C:\x3-project\.git` 主仓对象库 ｜ 零散对象 15.5G，包 816 个（44.0G） ｜ 超过告警线（零散 >5G 或包 >300 个）；`last_maint` 为空，ClaudeRepoMaint 没有留下任何夜间整理结果 ｜ 建议：检查 ClaudeRepoMaint（每晚 03:30）是否在跑，是否被主仓锁或 Unity 占用挡住；我不跑 git 命令。
3. `D:\X3Worktrees\qa-xmas1221-shop` ｜ 1.09G ｜ 卡在 MERGE_HEAD，12540 个未提交改动，无 MR，提交已在远端，闲置 9.3 小时 ｜ 建议：确认这是不是坏 index 残骸；若是，人工 abort merge 后再 remove。
4. C 盘录屏/拆帧 ｜ 约 2.6G ｜ `pipeline\runs\T0024\rec_raw\*`（约 1.4G，今天 18:25~18:53 写入）、`P2_节日有效ARPC…\takes\*` 约 0.9G、`NIKKE参考录屏` 0.2G 等，都是图片拆帧 ｜ 建议：T0024 跑完后搬到 `D:\KB_录屏过程稿`；注意 D 盘也只剩 7.0G，最好直接搬 E 或删除已用完的帧。
5. D 盘 ｜ 7.0G（黄） ｜ `D:\CodexEvidence\CollectCard_20261204` 5.31G（闲置 11 天，Unity Hub 引用中）、`D:\_claude_archive` 6.03G ｜ 建议：确认 CollectCard 证据是否还要，不要就删。

**其余未满足条件的 worktree**：
- `w1-wheel-layout-01a24e80`（detached，已推远端，闲置 344 小时）：有 2 个未提交改动，会话 5b488ebf 在保护中
- `xmas-w1-qa-text-20261207`（detached，已推远端，闲置 344 小时）：有 4 个未提交改动，会话 5b488ebf 在保护中
- `xmas-cannon-batch-1218`（1.83G，!7900 已合并，干净）：最近写入 5.4 小时前，且会话 3d4e306c 在保护中
- `xmas-cannon-nikke-df-20261212`（3.97G，已推远端，无 MR）：310 个未提交改动、10 个未跟踪项，闲置 2.3 小时，会话 1f1853fc 在保护中
- 非登记目录（不碰）：`D:\X3Worktrees\local1221bak` 0.02G、`D:\X3Worktrees\xmas-lfs-1221` 0.47G

<sub>exit=0 用时 178s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-21 22:13（正式）
**三盘余量**：C 8.4G（黄）/ D 6.3G（黄）/ E 10.4G（黄）。三盘都低于 15G，D 已接近红线 5G。
**本次自动处理**：
- 备份后删除 worktree：`w1-wheel-layout-01a24e80`（约 0G，detached 73b89b2822c，2 处改动）。已备份到 `E:\wt_backup_20261221\w1-wheel-layout-01a24e80`。
- 备份后删除 worktree：`xmas-w1-qa-text-20261207`（约 0G，detached 73b89b2822c，4 处改动）。已备份到 `E:\wt_backup_20261221\xmas-w1-qa-text-20261207`。
- 两项都是 detached HEAD、提交已在远端、闲置约 346 小时，备份回读校验通过，分支引用保留。
- 本次五条件全满足的 worktree 为 0 个，没有备份项和过程稿搬迁。
- 两项自动清理释放空间都在 0.1G 以内，三盘余量基本没变。
**待确认（5 条）**：
1. 主仓 `C:\x3-project\.git` ｜ 零散对象 15.5G，pack 818 个（44.3G）｜ 超过告警线（零散 >5G 或包 >300 个），`last_maint` 为空，没有夜间整理记录 ｜ 建议：查 ClaudeRepoMaint（03:30）是否在跑、为什么没留结果；我没有动 git。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：自定义上限 16~24G 并重启，可回收 10~18G，这是缓解 E 盘最大的一项。
3. `D:\X3Worktrees\qa-xmas1221-shop` ｜ 1.09G ｜ 卡在 MERGE_HEAD，12540 个未提交改动，无 MR，闲置 11.3h ｜ 建议：确认是否为坏 index 残骸，是的话 abort merge 后 remove。
4. C 盘录屏/拆帧 ｜ 约 2.6G ｜ T0024 `rec_raw` 各目录和 P2_节日有效ARPC 的 `takes` 等，共 26 项「需确认」 ｜ 建议：确认录屏已用完后搬到 D:\KB_录屏过程稿，但 D 也只剩 6.3G，更合适搬 E 或直接删拆帧图。
5. `E:\wt_backup_*` 旧备份（1201/1202/1208/1214）和 `D:\X3_wt_backup_checkin10_20261217` ｜ 合计约 0.05G ｜ 体积小，不解决空间问题 ｜ 建议：保留或随手清理。
**其余未满足条件的 worktree**：
- `qa-xmas1221-shop`：MERGE_HEAD 中间态、12540 个改动、已推远端但闲置不足 24h
- `xmas-cannon-batch-1218`：干净且 !7900 已合并，但活跃会话 3d4e306c 占用保护
- `xmas-cannon-nikke-df-20261212`：310 处改动加 10 个未跟踪项，闲置 4.3h，活跃会话 1f1853fc 占用保护，无 MR
- 非登记目录（不碰）：`D:\X3Worktrees\local1221bak`（0.02G）、`D:\X3Worktrees\xmas-lfs-1221`（0.47G）
- 过程稿：`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 6.3 天），里面有 11 个目录链接，不自动搬。
- 共享 Unity 被「本人查看-C042」占用 3h08m，Play 中。

<sub>exit=0 用时 140s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
