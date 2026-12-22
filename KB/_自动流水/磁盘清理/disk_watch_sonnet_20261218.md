
---
# 磁盘监控 12-18 00:12（正式）
**三盘余量**：C 12.1G（黄）/ D 9.8G（黄）/ E 0.5G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有符合"备份后删除"的项）
- 过程稿搬迁：无。6 个目录闲置满 3 天，但 E 盘只剩 0.5G，搬完会低于 15G，全部被拒（`move_ok=false`），共约 0.45G，位于 `D:\KB_录屏过程稿\_D盘直写\`。
**待确认（5 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘红灯 0.5G，分页文件峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的一笔
2. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\（57d094db35 + f22cb09c2f）｜0.87G ｜ 录屏拆帧图共约 6000 张，在 C 盘（12.1G 黄）｜ 建议：确认后搬到 D:\KB_录屏过程稿，但 D 也只剩 9.8G，最好先腾 D
3. D:\CodexTemp ｜ 0.44G ｜ 闲置 2.3 天，再过 0.7 天满 3 天可自动清理 ｜ 建议：可等，或现在确认后删
4. C:\x3p-wt-4078-a2-runtime-1124（0.27G）｜ 无 MR，闲置 23 天，有 7 个未提交改动和 2 个未跟踪 ｜ 建议：先确认改动是否还要，不要就备份后 remove。C:\x3p-wt-mecha-preview-l10n-6a7（0.00G）同类，闲置 24 天、无 MR、5 个 staged 改动
5. E:\wt_backup_20261201 / 20261202 / 20261208 / 20261214 ｜ 合计约 0.05G ｜ 旧备份，闲置 3~16 天 ｜ 建议：确认后删，只能腾出约 0.05G，对 E 盘红灯作用很小
- 另见：共享 Unity 被 XmasCannon-Claude-StallTest 占用 6h29m，疑似挂死（>6h），桥接端口仍可用，Unity 正在 isPlaying。建议人工确认是否释放。
- 大项建议（不执行）：D:\UGit\x2client 做 `git lfs prune`，预计 3~4G；C:\x3-project\.git\lfs 先 `--dry-run`。
**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached，有 2 个未提交改动，无 MR，活跃会话占用
- xmas-carnival-special：!7594 仍开着，活跃会话占用
- xmas-w1-qa-text-20261207：detached，有 4 个未提交改动，无 MR，活跃会话占用
- xmas-accept-1217：有 11 个未提交改动，无 MR，1.8 小时前有写入
- xmas-cannon-nikke-df-20261212：有 80 个未提交改动，0.2 小时前有写入，活跃会话占用
- xmas-elysia-skin11-1217：有 591 个未提交改动，无 MR，3 小时前有写入，活跃会话占用
- xmas-rise-stall-1217：有 6 个未提交改动，无 MR，2.6 小时前有写入
- xmas-syh-ship-1217：干净，无 MR，3.1 小时前有写入，活跃会话占用
- xmas26-door-df：!7627 已合并，干净，但活跃会话 1dd299a2 占用（闲置 14 小时）。会话结束后可自动删除

<sub>exit=0 用时 99s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 02:12（正式）
**三盘余量**：C 11.0G（黄）/ D 9.8G（黄）/ E 0.4G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有符合备份后删除条件的）
- 过程稿搬迁：无。6 个目录闲置超过 3 天，但 E 盘只剩 0.4G，搬完会低于 15G，都被拒。

**待确认（6 条）**：
1. `E:` 盘整体 ｜ 余量 0.4G ｜ 红灯，随时可能写满。E 盘上 x3-lfs-store 46.7G、CodexTemp 6.56G 近期都有写入，不能动 ｜ 建议：优先处理 `E:\pagefile.sys`。它由系统托管，约 35G，峰值只用约 12G。改成自定义上限 16~24G 并重启，可回收 10~18G。
2. `E:\CodexTemp` ｜ 6.56G ｜ 刚写入（今天 00:06），里面有 9 个 junction，如 `xmas_cannon_stage4\local-tables`。这次不删 ｜ 建议：圣诞节收尾后确认，先拆链接再删。
3. `D:\_claude_archive` ｜ 5.08G ｜ D 盘旧会话归档，闲置 7.2 天。删了就查不回历史会话 ｜ 建议：确认不需要历史会话后，搬到 E 盘以外的地方或删除。D 盘也是黄灯。
4. `D:\CodexEvidence\CollectCard_20261204` ｜ 5.31G ｜ 闲置 7.5 天，但 Unity Hub 正在引用 ｜ 建议：关掉 Unity Hub 后看是否可以删除或搬走。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（约 0G） ｜ 都有未提交改动、没有 MR，已闲置 23~24 天 ｜ 建议：确认改动不要后 remove。它们不在 D/E 的 worktree 根目录，所以这次没自动处理。
6. C 盘录屏/拆帧（`P2_节日有效ARPC_20261214\...\takes\` 下 57d094db35 和 f22cb09c2f，合计约 0.87G；NIKKE 参考录屏 0.2G）｜ 约 1.1G ｜ 建议：搬到 `D:\KB_录屏过程稿`，注意 D 盘也只剩 9.8G。另外 `D:\CodexTemp`（0.44G）闲置 2.4 天，满 3 天后可清。

**其他情况**：
- 共享 Unity 被 `XmasCannon-Claude-StallTest` 占用 8h29m，状态标为疑似挂死（超过 6 小时）。Unity 进程和桥接仍然正常。建议确认是否忘了释放。
- E 盘备份目录 `wt_backup_20261201/1202/1208/1214` 合计约 0.05G，名字像备份，不自动删，占的空间很小。
- `E:\pagefile.sys`、`E:\P2` 等按规则不列入处理。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：有 2 个未提交改动，detached HEAD，没有 MR，有活跃会话引用
- xmas-carnival-special：!7594 还开着，有活跃会话引用
- xmas-w1-qa-text-20261207：有 4 个未提交改动，detached HEAD，没有 MR，有活跃会话引用
- xmas-accept-1217：有 11 个未提交改动，没有 MR，3.8 小时前有写入
- xmas-cannon-nikke-df-20261212：有 80 个未提交改动，没有 MR，2.2 小时前有写入，有活跃会话引用
- xmas-elysia-skin11-1217：有 591 个未提交改动，没有 MR，5.0 小时前有写入，有活跃会话引用
- xmas-rise-stall-1217：有 6 个未提交改动，没有 MR，4.6 小时前有写入
- xmas-syh-ship-1217：没有对应 HEAD 的 MR，5.1 小时前有写入，有活跃会话引用
- xmas26-door-df：!7627 已合并，但有活跃会话引用，闲置 16 小时，所以不删

<sub>exit=0 用时 97s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 04:12（正式）
**三盘余量**：C 10.8G（黄）/ D 9.8G（黄）/ E 0.6G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。6 个候选的 `move_ok` 全是 false，原因是 E 盘只剩 0.6G，搬完会低于 15G。涉及 `D:\KB_录屏过程稿\_D盘直写\` 下的打飞艇三方对比页 0.25G、圣诞打飞艇_Stage4 的 R1_验收交付 0.12G 等。
- `disk_cleanup` scan 里「可直接删」只有 3 个 claude 临时会话目录，合计 0.00G，由每小时的自动清理任务处理。

**待确认（5 条）**：
1. `E:\`（整盘） ｜ 余量 0.6G，红灯 ｜ E 盘几乎满，过程稿搬不过去，备份也落不下 ｜ 建议：优先处理下面 2~3 条回收空间
2. `E:\pagefile.sys` ｜ 系统托管约 35G，峰值只用约 12G ｜ scan 的大项建议 ｜ 建议：改自定义上限 16~24G 后重启，可回收 10~18G
3. `E:\CodexTemp` ｜ 6.56G ｜ 12-18 00:06 有写入（闲置 0.2 天），含 9 个 junction ｜ 建议：确认没有在跑的任务后，先拆链接再清。目前不能自动删
4. `D:\CodexEvidence\CollectCard_20261204` 5.31G 和 `D:\_claude_archive` 5.08G ｜ 前者闲置 7.6 天，Unity Hub 正在引用；后者是旧会话归档 ｜ 建议：CollectCard 证据确认不用了就删。归档删了会查不回历史会话，要不要删由你定
5. 共享 Unity 租约 ｜ `XmasCannon-Claude-StallTest` 已占用 10h29m，被判疑似挂死（超过 6h）｜ 租约一直占着，别的窗口用不了 ｜ 建议：确认该会话是否还在，没在就释放租约
另：`E:\x3-lfs-store` 46.7G 近期有写入，保留；`C:\x3-project\.git\lfs` 可先 `git lfs prune --verify-remote --dry-run` 看能省多少。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：2 处未提交改动、detached HEAD、活跃会话引用
- xmas-w1-qa-text-20261207（D）：4 处未提交改动、detached HEAD、活跃会话引用
- xmas-carnival-special（D，1.18G）：!7594 MR 还开着
- xmas-accept-1217（E，1.18G）：11 处未提交改动，无 MR，5.8h 前有写入
- xmas-cannon-nikke-df-20261212（E，2.94G）：80 处未提交改动，CenterServer.exe 正在引用，4.2h 前有写入
- xmas-elysia-skin11-1217（E，1.09G）：591 处未提交改动，无 MR，7.0h 前有写入
- xmas-rise-stall-1217（E）：6 处未提交改动，无 MR，6.6h 前有写入
- xmas-syh-ship-1217（E，1.06G）：已干净，但 HEAD 没有对应 MR
- xmas26-door-df（E，1.07G）：!7627 已合并，但活跃会话 1dd299a2 在引用，闲置不足 2 天

<sub>exit=0 用时 103s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 06:21（正式）
**三盘余量**：C 10.7G（黄）/ D 9.7G（黄）/ E 0.5G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份、备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。10 个目录都 `move_ok=false`，原因是 E 盘只剩 0.5G，搬完会低于 15G。

**待确认（5 条）**：
1. E 盘整体 ｜ 余量 0.5G（红）｜ `E:\x3-lfs-store` 46.7G、`E:\CodexTemp` 6.64G 在 2 天内有写入，不能动 ｜ 建议：先处理 `E:\pagefile.sys`（系统托管约 35G，峰值只用约 12G）。改自定义上限 16~24G 并重启后，可回收 10~18G。另外 `E:\CodexTemp` 里有 9 个 junction，要拆链接后再清理。
2. 共享 Unity ｜ - ｜ 登记人 XmasCannon-Claude-StallTest 已占用 12h31m，状态为疑似挂死（超过 6h）。Unity 进程 PID 201560 在运行，桥接正常，主仓 git 改动比基线多 85 条 ｜ 建议：先确认该测试是否还在跑；没在跑就释放共享 Unity。
3. `E:\wt_backup_20261201`、`20261202`、`20261208`、`20261214` ｜ 合计约 0.05G ｜ 旧的 worktree 备份，闲置 3~16 天 ｜ 建议：确认备份已无用后再删。体量小，对释放空间帮助不大。
4. `C:\x3p-wt-4078-a2-runtime-1124` 和 `C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 0.27G / 0.00G ｜ 无 MR，闲置 23~25 天。前者有 7 个未提交改动和 2 个未跟踪项，后者有 5 个未提交改动 ｜ 建议：确认不要后用 `wt-archive-remove`（先备份再删）。这两个在 C 盘，目前的 `facts` 没把它们列为候选。
5. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes` 下 `57d094db35`、`f22cb09c2f` ｜ 各约 0.44G ｜ C 盘上的拆帧图，每个约 3000 张 ｜ 建议：搬到 `D:\KB_录屏过程稿`（scan 建议的目的地）。但 D 盘也只剩 9.7G，搬迁只是挪地方，要先看 D 盘空间怎么腾。

另外，`D:\CodexTemp` 约 0.44G，闲置 2.5 天，没到 3 天，下一轮可能转为可清理。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：有 2 个未提交改动，detached，无 MR，被活跃会话 1dd299a2 保护
- xmas-carnival-special：MR !7594 还开着
- xmas-w1-qa-text-20261207：有 4 个未提交改动，detached，无 MR，被活跃会话 1dd299a2 保护
- xmas-accept-1217：有 11 个未提交改动，无 MR，被会话 3d4e306c 保护，闲置 7.9h
- xmas-cannon-nikke-df-20261212：有 80 个未提交改动，无匹配 HEAD 的 MR，被会话 3d4e306c 保护，闲置 6.3h
- xmas-elysia-skin11-1217：有 591 个未提交改动，无 MR，闲置 9h
- xmas-rise-stall-1217：有 6 个未提交改动，无 MR，闲置 8.7h
- xmas-syh-ship-1217：干净，但没有 sha=HEAD 的 MR，闲置 9.1h
- xmas26-door-df：干净，MR !7627 已合并，被会话 1dd299a2 保护。保护解除后可删（约 1.07G）

<sub>exit=0 用时 1091s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 08:13（正式）
**三盘余量**：C 10.6G（黄）/ D 9.6G（黄）/ E 0.5G（🔴红）
**本次自动处理**：
- 无。`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 全为空，没有 worktree 可删或备份。
- 过程稿搬迁：11 个目录（圣诞打飞艇_Stage4 和三方对比页，合计约 0.7G）闲置已超 3 天，但 `move_ok=false`。原因是 E 盘只剩 0.5G，搬完会低于 15G，所以只报告。

**待确认（5 条）**
1. E 盘整体 ｜ 剩 0.5G ｜ 红灯，E 上 x3-lfs-store 46.7G、CodexTemp 6.64G，另有 pagefile.sys 约 35G ｜ 建议：优先把 pagefile 改成自定义上限 16~24G 并重启，可回收 10~18G。其次看 E:\CodexTemp（含 9 个 junction，要先拆链接）。
2. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.09G ｜ 591 个未提交改动，有 1 个提交不在任何远端分支，无 MR，且 11h 内有写入 ｜ 建议：先确认是不是 ProtoGen 导表产物。是产物就 checkout 还原；有提交的话先推分支再处理。
3. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 2.94G ｜ !7210 已合到 dev_festival，但还有 80 个未提交改动（多为 ProtoGen bytes），且被活跃会话 3d4e306c 占用 ｜ 建议：会话结束后备份并删除。
4. `C:\x3p-wt-4078-a2-runtime-1124` 和 `C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 0.27G / 0.00G ｜ 闲置 23.6 天和 24.8 天，无 MR，有未提交改动，其中前者还有未跟踪文件，且 detached ｜ 建议：先确认没用，再备份后 remove。这两个在 C 盘，不在 D/E 的自动清理范围内。
5. 共享 Unity ｜ 登记占用 14h29m，☠疑似挂死 ｜ owner=XmasCannon-Claude-StallTest，主仓 git 比基线多 85 项，Unity 仍在 isPlaying ｜ 建议：确认测试是否已结束并释放租约。

C/D 黄灯可顺手处理 C 盘 `...\homerun\UnityNight\takes\` 下的录屏拆帧，约 0.9G，搬到 D。D:\CodexTemp 0.44G 的闲置要到 12-18 17:36 才满 3 天。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：有 2 个未提交改动，detached，有活跃会话保护
- xmas-w1-qa-text-20261207：有 4 个未提交改动，detached，有活跃会话保护
- xmas-carnival-special：MR !7594 仍开着
- xmas-accept-1217：有 11 个未提交改动，无 MR，有活跃会话保护
- xmas-rise-stall-1217：有 6 个未提交改动，无 MR，10.6h 前有写入
- xmas-syh-ship-1217：干净，但无与 HEAD 对应的 MR
- xmas26-door-df：!7627 已合并且干净，但有活跃会话 1dd299a2 保护，闲置 0.9 天

<sub>exit=0 用时 112s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 10:12（正式）
**三盘余量**：C 10.6G（黄）/ D 9.6G（黄）/ E 0.4G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。11 个候选目录全部 `move_ok=false`，原因是 E 只剩 0.4G，搬完会低于 15G。

**待确认（5 条）**
1. `E:\pagefile.sys` ｜ 约 35G ｜ E 盘红灯 0.4G，系统托管的分页文件占了大头，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G。这是 E 盘最有效的一步。
2. `E:\CodexTemp` ｜ 6.64G ｜ 今天 04:13 还有写入，含 9 个 junction（如 `xmas_cannon_stage4\local-tables`）｜ 建议：Codex 任务结束后先拆链接再清。拆链接前别删。
3. `E:\x3-lfs-store` ｜ 46.7G ｜ 昨晚 21:48 还有写入，是 LFS 存储 ｜ 建议：不能手删，可评估 `git lfs prune --verify-remote --dry-run`。
4. `D:\_claude_archive` ｜ 5.2G ｜ D 盘黄灯 9.6G，旧会话归档闲置 7 天 ｜ 建议：确认不再需要回查历史会话后，再决定搬到别处或清理。
5. `D:\CodexTemp` ｜ 0.44G ｜ 闲置 2.7 天，快到 3 天线 ｜ 建议：明天再看，自动清理可能会处理。
另外两项不进编号：
- 共享 Unity 被 XmasCannon-Claude-StallTest 占用 16h29m，疑似挂死（>6h）。建议让 leader 确认是否释放。
- `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）有 7 处未提交改动和 2 个未跟踪项，没有 MR，已闲置 23.7 天。它在 C 盘，不在 D/E 的 worktree 根目录下，所以我没有处理。建议确认后手动处理。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：有 2 处未提交改动，HEAD 没有对应 MR，有活跃会话保护，detached HEAD
- xmas-carnival-special：MR !7594 还开着
- xmas-w1-qa-text-20261207：有 4 处未提交改动，HEAD 没有对应 MR，有活跃会话保护，detached HEAD
- xmas-accept-1217：有 11 处未提交改动，HEAD 没有对应 MR，有活跃会话保护
- xmas-cannon-nikke-df-20261212：有 80 处未提交改动，HEAD 没有对应 MR，有活跃会话保护
- xmas-elysia-skin11-1217：有 591 处未提交改动，HEAD 没有对应 MR
- xmas-rise-stall-1217：有 6 处未提交改动，HEAD 没有对应 MR
- xmas-syh-ship-1217：干净，但 HEAD 没有对应 MR
- xmas26-door-df：干净，MR !7627 已合并，但有活跃会话保护，且闲置只有 1 天（需满 2 天）

<sub>exit=0 用时 109s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 12:11（正式）
**三盘余量**：C 9.2G（黄）/ D 9.5G（黄）/ E 3.5G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（无备份候选，`wt_archive_eligible` 也为空）
- 过程稿搬迁：无。11 个目录闲置已超 3 天，但搬到 E 后会低于 15G，被拒，只报告。

**待确认（6 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘红灯，系统分页文件占用最大 ｜ 建议：改成自定义上限 16~24G 后重启，可回收 10~18G。这是 E 盘最有效的一步。
2. E:\wt_backup_20261201 / 20261202 / 20261208 / 20261214 ｜ 合计约 0.05G ｜ 旧 worktree 备份，闲置 3.6 到 16 天 ｜ 建议：确认不再需要后手删。回收量很小，主要是清目录。
3. D:\_claude_archive ｜ 5.2G ｜ 旧会话归档，闲置 7.1 天 ｜ 建议：D 盘黄灯，确认不需要回查历史会话后，可搬到 E 以外的空间或删除。注意删了就查不回历史会话。
4. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 没有 MR，闲置 23.7 天，detached，有 7 个未提交改动和 2 个未跟踪项 ｜ 建议：先确认改动是否还要，不要就 remove。同类的 C:\x3p-wt-mecha-preview-l10n-6a7 约 0G，闲置 24.9 天，有 5 个未提交改动，无 MR ｜ 建议：同样先确认再清。
5. C 盘 KB 下的录屏拆帧（`takes\57d094db35`、`takes\f22cb09c2f` 等） ｜ 合计约 1.3G ｜ C 盘黄灯，已有搬迁建议 ｜ 建议：搬到 D:\KB_录屏过程稿。D 也只有 9.5G，搬完后 D 会更紧，需要一起考虑。
6. D:\CodexTemp ｜ 0.44G ｜ 闲置 2.8 天，明天满 3 天 ｜ 建议：明天再看，届时可能进入自动清理。

另外：共享 Unity 登记人 XmasCannon-Claude-StallTest 已占用 18h29m，被标为疑似挂死。Unity 进程和桥接仍在线，isPlaying=True。建议确认是否该释放。

**其余未满足条件的 worktree**：
- D:fix-card-none-wish-20261218：MR !7729 已合，但名字带今天日期受保护，且 0.7h 前有写入
- D:w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，有活跃会话引用
- D:xmas-carnival-special（1.18G）：MR !7594 还开着
- D:xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR，有活跃会话引用
- E:xmas-accept-1217（1.18G）：11 个未提交改动，无 MR，有活跃会话引用，刚有写入
- E:xmas-cannon-nikke-df-20261212（2.98G）：81 个未提交改动，CenterServer 进程占用，刚有写入
- E:xmas-elysia-skin11-1217（1.5G）：595 个未提交改动，2 个未跟踪项，无 MR，有活跃会话引用
- E:xmas-rise-stall-1217：8 个未提交改动，无 MR，0.2h 前有写入
- E:xmas-syh-ship-1217（1.06G）：工作区干净，但没有对应 HEAD 的 MR

<sub>exit=0 用时 121s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 14:14（正式）
**三盘余量**：C 8.7G（黄）/ D 9.6G（黄）/ E 0.0G（红，已写满）
**本次自动处理**：
- 无。`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 都是空的，没有可删或可备份的 worktree。
- 过程稿搬迁：无。11 个候选的 `move_ok` 全是 false，原因是 E 盘已满，搬完会低于 15G。它们都在 `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214` 和 `打飞艇三方对比页` 下，合计约 0.5G。

**待确认（5 条）**：
1. E 盘整体 ｜ 剩 0.0G ｜ `E:\x3-lfs-store`（47.2G）和主仓 git LFS 写入已报 "not enough space"。`E:\CodexTemp`（6.8G）近期有写入。⚠主仓 `git status` 在 LFS 写入时失败，Unity 工作可能受影响。 ｜ 建议：立刻人工腾 E 盘。优先看 `E:\pagefile.sys` 改自定义上限 16~24G，重启后可回收 10~18G。其次对 `E:\CodexTemp` 清理，里面有 9 个 junction，要先拆链接再删。
2. 共享 Unity 占用 ｜ 登记在 XmasCannon-Claude-StallTest 名下，已占 20h29m，标为疑似挂死（>6h），Unity 仍在 isPlaying ｜ 建议：确认测试是否已结束，结束就释放租约。
3. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.63G ｜ `git status` 失败，!7210 已合并，但 HEAD 没有对应 MR，且有活跃会话占用 ｜ 建议：先修好 E 盘空间，再查 git 状态（可能是 LFS 写入失败造成的）。这个 worktree 修好之前不要删。
4. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动，3 个提交不在任何远端分支，也没有 MR ｜ 建议：别删，请负责人尽快提交或推送，避免丢提交。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，23.8 天、无 MR、7 个改动、detached）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（约 0G，25 天、无 MR、5 个改动） ｜ 在 C 盘，不在本工具管辖的 worktree 根目录下 ｜ 建议：确认没用后手动备份并 remove。
- 另有 C 盘录屏拆帧目录约 1.2G，是 scan 里的 move_dir 项，主要在 `P2_节日有效ARPC_20261214\homerun\UnityNight\takes` 下，共 0.44G、0.43G 等几个。建议搬到 D 盘（D 只剩 9.6G，搬完仍偏紧）。

**其余未满足条件的 worktree**：
- `fix-card-none-wish-20261218`（D）：!7729 已合并，但名字带今天日期受保护，且 2.7 小时内有写入。明天可自动删。
- `w1-wheel-layout-01a24e80`（D）：detached，2 个改动，有活跃会话。
- `xmas-carnival-special`（D）：!7594 还开着。
- `xmas-w1-qa-text-20261207`（D）：detached，4 个改动，有活跃会话。
- `xmas-accept-1217`（E）：14 个改动，无 MR，0.1 小时内有写入。
- `xmas-cannon-batch-1218`（E）：!7747 还开着，有活跃会话。
- `xmas-rise-stall-1217`（E）：8 个改动，无 MR，有活跃会话。
- `xmas-syh-ship-1217`（E）：无 MR，1 个提交不在远端，有活跃会话。

<sub>exit=0 用时 169s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 16:12（正式）
**三盘余量**：C 9.2G（黄）/ D 9.6G（黄）/ E 0.8G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有备份后删除候选）
- 过程稿搬迁：无（`D:\KB_录屏过程稿\_D盘直写` 0.55G，里面有 11 个目录链接，不自动搬）

**待确认（5 条）**：
1. E 盘整体 ｜ 剩 0.8G（红）｜ E:\x3-lfs-store 47.18G 在持续写入，E:\CodexTemp 4.85G（含 9 个 junction，近期有写入），pagefile 系统托管约 35G ｜ 建议：把 pagefile 上限改成 16~24G 后重启，可回收约 10~18G。这是最大的一笔。再看 x3-lfs-store 能不能 prune 或搬到别的盘。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 23.9 天，没有 MR，是 detached HEAD（58a3eb22553），有 7 个未提交改动和 2 个未跟踪项 ｜ 建议：确认不要后再处理，先备份 diff。
3. C 盘录屏/拆帧，约 1.3G（`KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\57d094db35` 0.44G、`...\takes\f22cb09c2f` 0.43G，另有 `NIKKE参考录屏` 0.20G 和若干 frames 目录）｜ 建议：搬到 D:\KB_录屏过程稿。D 盘也只剩 9.6G，更适合搬到 E，但 E 目前是红灯。要先腾出 E 的空间。
4. `D:\CodexTemp` ｜ 0.44G ｜ 闲置 2.9 天，明天满 3 天 ｜ 建议：下一轮再看，到期后可清。
5. `E:\wt_backup_20261201`、`_20261202`、`_20261208`、`_20261214`（共约 0.05G）｜ 名字像备份，闲置 4~17 天 ｜ 建议：确认没用后手动删。体积很小，对空间帮助不大。

**共享 Unity 异常**：登记在 XmasCannon-Claude-StallTest 名下，已占用 22h29m，疑似挂死（超过 6 小时）。Unity 进程 PID 201560 仍在，处于 isPlaying 状态。建议找该窗口的 leader 确认后释放。

**其余未满足条件的 worktree**：
- fix-card-none-wish-20261218：!7729 已合并，但名字带今天日期受保护，最近 4.7 小时有写入。明天起可进入自动删除。
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，没有 MR，活跃会话 1dd299a2 占用（闲置 268 小时）
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，没有 MR，活跃会话 1dd299a2 占用（闲置 268 小时）
- xmas-carnival-special：!7594 MR 还开着（1.18G）
- xmas-accept-1217：14 个未提交改动，没有 MR，活跃会话占用，0.2 小时前有写入（1.18G）
- xmas-cannon-batch-1218：!7747 MR 还开着，活跃会话占用（1.82G）
- xmas-cannon-nikke-df-20261212：86 个未提交改动和 10 个未跟踪项，没有对应 HEAD 的 MR，活跃会话占用（3.65G）
- xmas-elysia-skin11-1217：591 个未提交改动，没有 MR，活跃会话占用（1.6G）
- xmas-rise-stall-1217：8 个未提交改动，没有 MR，4.2 小时前有写入
- xmas-syh-ship-1217：干净，但没有 sha=HEAD 的 MR（1.06G）

<sub>exit=0 用时 115s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 18:12（正式）
**三盘余量**：C 8.1G（黄）/ D 8.6G（黄）/ E 1.7G（🔴红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 3.2 天）里有 11 个目录链接，不自动搬。

**待确认（6 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘红灯 1.7G。分页文件由系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G。这是 E 盘最快的解法。
2. E:\X3Worktrees\xmas-cannon-nikke-df-20261212 ｜ 3.69G ｜ !7210 已合并到 dev_festival，但有 87 个未提交改动和 10 项未跟踪文件，0.3 小时前还有写入，活跃会话 3d4e306c 在用 ｜ 建议：会话收工后用 wt-backup 备份再 remove，可回收 3.7G。
3. E:\x3-lfs-store ｜ 47.19G ｜ 最近 0.0 天有写入，工具列为保留 ｜ 建议：E 盘红灯主因。先跑 `git lfs prune --dry-run` 看能回收多少，不要手删。
4. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\57d094db35 和 f22cb09c2f ｜ 共 0.87G ｜ 5962 张拆帧图 ｜ 建议：搬到 D:\KB_录屏过程稿。C 盘黄灯 8.1G，这是 C 盘最大的可搬项。C 盘另有约 0.7G 的小录屏和拆帧目录，见 scan_latest.md。
5. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 未登记的老 worktree，detached，无 MR，闲置 24 天，有 7 个未提交改动和 2 项未跟踪文件 ｜ 建议：确认无用后备份再删。
6. 共享 Unity 占用 ｜ owner=XmasCannon-Claude-StallTest，已占 24h29m，疑似挂死（>6h） ｜ 桥接正常，isPlaying=True ｜ 建议：确认该会话是否还在用，不在用就释放租约。主仓有 183 条改动，比基线多 125 条。

**其余未满足条件的 worktree**：
- D:fix-card-none-wish-20261218（0.1G）：!7729 已合并，但名字带今天日期，受保护。明天可删。
- D:w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，有活跃会话引用。
- D:xmas-carnival-special（1.18G）：!7594 还开着。
- D:xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR，有活跃会话引用。
- E:xmas-accept-1217（1.18G）：13 个未提交改动，无 MR，0.7 小时前有写入，有活跃会话。
- E:xmas-cannon-batch-1218（1.82G）：!7747 还开着，刚写入，有活跃会话。
- E:xmas-cannon-nikke-df-20261212（3.69G）：见待确认第 2 条。
- E:xmas-elysia-skin11-1217（1.6G）：591 个未提交改动，无 MR，5.6 小时前有写入，有活跃会话。scan 提示有 3 个提交不在任何远端分支，别删。
- E:xmas-rise-stall-1217：8 个未提交改动，无 MR，闲置 6.2 小时，不满足备份后删除条件（需闲置 ≥7 天）。
- E:xmas-syh-ship-1217（1.06G）：无 MR，有 1 个提交不在任何远端分支，闲置 0.9 天。
- E:\wt_backup_20261202、1208、1214、1201 都很小（合计约 0.1G），回收意义不大。

<sub>exit=0 用时 108s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 20:12（正式）
**三盘余量**：C 5.6G（黄）/ D 8.6G（黄）/ E 2.2G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（无备份候选）；备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G）里有 11 个目录链接，工具不自动搬
**待确认（5 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘只剩 2.2G，红灯。这个文件占了很大一块，峰值只用约 12G ｜ 建议：把分页文件改成自定义上限 16~24G，重启后回收 10~18G。这是最大的单项收益
2. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\（57d094db35、f22cb09c2f 两个目录） ｜ 0.87G ｜ 约 6000 张拆帧图，12-15 后没有再写入 ｜ 建议：确认不再需要后，搬到 D:\KB_录屏过程稿。D 盘只剩 8.6G，搬过去要同时盯 D 盘余量，必要时直接删
3. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached worktree，没有 MR，闲置 24 天，有 7 处未提交改动和 2 个未跟踪项 ｜ 建议：先确认改动是否要留，再备份并 remove
4. E:\wt_backup_20261201 / 20261202 / 20261208 / 20261214 ｜ 合计约 0.05G ｜ 旧备份，闲置 4~16 天 ｜ 建议：确认对应改动已落地后可以删。体积很小，不急
5. E:\X3Worktrees\xmas-cannon-nikke-df-20261212 ｜ 3.71G ｜ 87 处未提交改动 + 10 个未跟踪项，!7210 已合并，但 0.9 小时前还有写入，有活跃会话占用 ｜ 建议：现在不动。等会话结束后再看是否走备份后删除
另：共享 Unity 登记占用 26h29m（owner=XmasCannon-Claude-StallTest），已被判定为疑似挂死（>6h）。Unity 进程和桥接仍在线（PID 201560）。建议人工确认是否要释放租约。E 盘 `x3-lfs-store`（47G）和 `CodexTemp`（5.3G）近期都有写入，被保留，不碰。
**其余未满足条件的 worktree**：
- fix-card-none-wish-20261218：MR !7729 已合并，但名字带今天日期，属于保护项
- w1-wheel-layout-01a24e80：detached，2 处未提交，没有 MR，有活跃会话引用
- xmas-carnival-special：MR !7594 还开着
- xmas-w1-qa-text-20261207：detached，4 处未提交，没有 MR，有活跃会话引用
- xmas-accept-1217：13 处未提交，没有 MR，2.7 小时前有写入，有活跃会话引用
- xmas-cannon-batch-1218：MR !7747 还开着，1.5 小时前有写入，有活跃会话引用
- xmas-elysia-skin11-1217：591 处未提交，没有 MR，闲置 0.3 天
- xmas-rise-stall-1217：8 处未提交，没有 MR，闲置 0.3 天
- xmas-syh-ship-1217：已干净，但 HEAD 没有对应 MR，闲置 1 天

<sub>exit=0 用时 98s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-18 22:12（正式）
**三盘余量**：C 5.8G（黄）/ D 8.6G（黄）/ E 2.1G（红）
**本次自动处理**：
- 无。没有满足五条件的 worktree，没有备份候选，没有备份后删除的候选（`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 均为空）。
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写` 闲置 3.3 天，0.55G，但里面有 11 个目录链接，不自动搬。

**待确认（5 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘红灯（2.1G），分页文件峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G，这是回收 E 盘空间最大的一项
2. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\（57d094db35 和 f22cb09c2f） ｜ 0.44G + 0.43G，共约 0.87G ｜ 拆帧图 5000 多张，已闲置 3 天 ｜ 建议：确认不再用后搬到 D:\KB_录屏过程稿。C 盘只剩 5.8G，这是 C 盘需确认项里最大的
3. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached HEAD，无 MR，闲置 24 天，有 7 个未提交改动和 2 个未跟踪项 ｜ 建议：确认是废弃工作区后先备份再 remove
4. E:\wt_backup_20261201、20261202、20261208、20261214 ｜ 合计约 0.05G ｜ 旧备份，闲置 4~16 天 ｜ 建议：已确认用不到的可删，释放量很小
5. 共享 Unity ｜ 占用 28h29m，owner=XmasCannon-Claude-StallTest，状态是疑似挂死（超过 6h） ｜ 建议：确认该任务是否已结束，需要的话释放租约
- 另：E 盘可删的东西极少。`E:\x3-lfs-store` 47G 近期有写入，`E:\CodexTemp` 5.3G 含 9 个链接且近期有写入，都应保留。E 盘红灯主要靠第 1 项解决。

**其余未满足条件的 worktree**：
- fix-card-none-wish-20261218：!7729 已合并，但名字带今天日期受保护，明天可删
- xmas-carnival-special：!7594 仍开着，1.18G
- xmas-cannon-batch-1218：!7747 仍开着，近期有写入，会话占用
- xmas-cannon-nikke-df-20261212：87 个未提交改动，近期有写入，会话占用，3.71G
- xmas-elysia-skin11-1217：591 个未提交改动，无 MR，闲置 0.4 天，1.6G
- xmas-accept-1217：13 个未提交改动，无 MR，近期有写入，会话占用，1.18G
- xmas-rise-stall-1217：8 个未提交改动，无 MR，闲置 0.4 天
- xmas-syh-ship-1217：干净，但 HEAD 没有对应的 MR，闲置 1 天，1.06G
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，会话占用，闲置 11 天
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，会话占用，闲置 11 天

<sub>exit=0 用时 82s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
