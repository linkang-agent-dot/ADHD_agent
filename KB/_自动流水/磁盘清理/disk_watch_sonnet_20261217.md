
---
# 磁盘监控 12-17 00:12（正式）
**三盘余量**：C 3.9G（红）/ D 1.6G（红）/ E 5.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（3 个候选的 `move_ok` 都是 false，原因见待确认）
- 共享 Unity：空闲，桥接不通，无进程。
**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 5.6 天，内含 1 个目录链接，不能自动搬 ｜ 建议：D 盘只剩 1.6G，这条最值得处理。确认链接后手动搬 E 或删。E 只剩 5.3G，搬前要先腾 E。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 闲置 5.6 天，内含 24 个目录链接 ｜ 建议：同上，先看链接指向再处理。
3. `D:\KB_录屏过程稿\checkin10_20261211` ｜ 0.46G ｜ 闲置 5.3 天，搬后 E 会低于 15G，被拒 ｜ 建议：E 腾出空间后再搬。
4. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。这是 E 盘最大的一块。
5. `C:\x3-project\.git\lfs` / `D:\UGit\x2client`（LFS）｜ 估 3~4G（x2client）｜ 只给建议项 ｜ 建议：C 红灯，先跑 `git lfs prune --verify-remote --dry-run` 看量，盘满时别跑 gc。
- 另有 `D:\X3Worktrees\monster-monopoly-df-20261125`（3.32G，scan 标"可直接删"）：facts 判它没有 sha=HEAD 的 MR，按我的五条件不动，等每小时清理任务处理或人工确认。
- `D:\X3Worktrees\checkin10-route-20261211`（9.47G）不是登记 worktree，不碰，只列。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：无 sha=HEAD 的 MR（闲置 4.9 天）
- w1-wheel-layout-01a24e80：未提交 2 个，detached HEAD，无 MR
- xmas-w1-qa-text-20261207：未提交 4 个，detached HEAD，无 MR
- xmas-carnival-special：!7594 仍开着，有活跃会话
- checkin10-route-20261211（E，9.47G）：未提交 736 个，!7083 开着，有活跃会话
- export-xmasfix-1214：未跟踪 4 项，detached HEAD，闲置 2.3 天
- xmas-cannon-nikke-df-20261212：刚有写入，有活跃会话
- xmas-cannon-numeric-20261215：4.2 小时内有写入，有活跃会话
- xmas26-door-df：!7569 已合并，但有活跃会话 4c7cb672 保护，会话结束后可删

<sub>exit=0 用时 91s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 02:12（正式）
**三盘余量**：C 3.3G（红）/ D 1.6G（红）/ E 5.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（`stage` 7 项 `move_ok` 都是 false）。5 项是因为搬完 E 会低于 15G，另外 2 项含目录链接。
- 共享 Unity 空闲（owner=leader），桥接不通，主仓 git 状态比基线多 165 条（环境异常 exit 3，只读，没动）。

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 5.7 天，含 1 个目录链接，工具不自动搬 ｜ 建议：D 盘只剩 1.6G，人工确认后搬到 E 或删掉。注意 E 也只剩 5.3G。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 闲置 5.7 天，含 24 个目录链接 ｜ 建议：同上，先拆链接再处理。
3. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。这是 E 盘最大的一块可回收空间。
4. `C:\ADHD_agent\KB` 下的录屏和拆帧 ｜ 合计约 1.5G ｜ scan 里 15 项，最大的是 `P2_节日有效ARPC_20261214\...\takes` 下的 57d094db35（0.44G）和 f22cb09c2f（0.43G） ｜ 建议：搬到 D 盘 KB_录屏过程稿。但 D 盘现在只剩 1.6G，要先给 D 腾空间。
5. `D:\CodexEvidence\CollectCard_20261204` 5.31G 和 `D:\_claude_archive` 4.92G ｜ 合计 10.2G ｜ 前者有 Unity Hub 进程引用，后者是 7.2 天前的旧会话归档（删了查不回历史会话） ｜ 建议：确认不再需要后，先处理这两项来给 D 盘腾空间。

scan 另外给了 D 盘「可直接删」3.58G：4 个 frames 目录共约 0.26G，加上 monster-monopoly worktree 3.32G。该 worktree 我没动，原因见下一节。frames 目录由每小时的 ClaudeDiskCleanup 处理。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（D，3.32G）：HEAD fb2892ad503 没有对应的 MR。scan 说 !7040 和 !6206 已合并，但 facts 的五条件没通过，我按 facts 不删。建议人工核对：分支上是否有 MR 合并之后的新提交。若没有，可手动 remove，能回收 3.3G。
- w1-wheel-layout-01a24e80（D）：detached，有 2 个未提交改动，无 MR。
- xmas-w1-qa-text-20261207（D）：detached，有 4 个未提交改动，无 MR。
- xmas-carnival-special（D，1.18G）：!7594 还开着，有活跃会话占用。
- checkin10-route-20261211（E，9.47G）：!7083 还开着，736 个未提交改动，有活跃会话占用。D:\X3Worktrees 下还有一份同名目录，不是登记的 worktree，不碰，只列出。
- export-xmasfix-1214（E，0.99G）：detached，有 4 个未跟踪项，无 MR，闲置 2.4 天。
- xmas-cannon-nikke-df-20261212（E，4.17G）：没有 sha=HEAD 的 MR，2.2 小时前有写入，有活跃会话占用。
- xmas-cannon-numeric-20261215（E，1.18G）：没有 MR，有活跃会话占用，闲置 6.2 小时。
- xmas26-door-df（E，1.07G）：!7569 已合并，但有活跃会话 4c7cb672 占用。该会话停止后下一轮可删。

<sub>exit=0 用时 89s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 04:16（正式）
**三盘余量**：C 3.0G（红）/ D 2.8G（红）/ E 5.3G（黄）
**本次自动处理**：无。`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 都是空的，过程稿也没有 `move_ok=true` 的，所以没跑任何删除、备份或搬迁。
**待确认（5 条）**：
1. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 干净，闲置 5.1 天。scan 把它列为可直接删（!7040、!6206 已合并），但 facts 显示 HEAD fb2892ad503 没有对应的 MR，五条件不满足，工具不会删 ｜ 建议：确认 HEAD 的提交已经在 dev_festival 里（没有未推提交）。确认后人工 remove，D 盘能回收 3.3G。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 5.8 天，里面有 1 个目录链接，不能自动搬 ｜ 建议：人工确认后搬到 E，或直接清理。D 盘红灯，这项最大。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 闲置 5.8 天，里面有 24 个目录链接 ｜ 建议：同上，先拆链接再处理。
4. `E:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ 未提交改动 736 个，!7083 还开着，有活跃会话占用 ｜ 建议：和会话 1dd299a2 确认。提交或推送后，E 盘还能再腾出空间。D 盘还有一个同名的非登记目录，也是 9.47G，见下。
5. 系统层：`E:\pagefile.sys` 约 35G，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 后重启，可回收 10~18G。三盘都红或黄，这是最大的一块。
**C 盘**：3.0G 红灯，可直接删为 0。可以搬的是 `C:\ADHD_agent\KB` 下的录屏和拆帧，约 1.5G，主要是 `P2_节日有效ARPC_20261214\homerun\UnityNight\takes\57d094db35` 和 `f22cb09c2f`（各约 0.44G）。建议搬到 D，但 D 也是红灯，要先腾出 D 盘。
**其余未满足条件的 worktree**：
- xmas-carnival-special：!7594 还开着，有活跃会话
- checkin10-route-20261211（E）：见待确认第 4 条
- xmas-cannon-nikke-df-20261212：4.3 小时前有写入，有活跃会话，没有 sha=HEAD 的 MR
- xmas-cannon-numeric-20261215：有活跃会话，没有 sha=HEAD 的 MR
- xmas26-door-df：MR !7569 已合并，但有活跃会话 4c7cb672 占用
- export-xmasfix-1214：detached HEAD，有 4 项未跟踪，闲置 2.5 天
- w1-wheel-layout-01a24e80：detached，有 2 个未提交改动，闲置 9.7 天
- xmas-w1-qa-text-20261207：detached，有 4 个未提交改动，闲置 9.7 天
- 非登记目录 `D:\X3Worktrees\checkin10-route-20261211`（9.47G）：不是本套工具建的，不碰，只列出
- 另有 `E:\wt_backup_20261201`、`E:\wt_backup_20261202`、`E:\wt_backup_20261208`：备份目录，不自动删
**说明**：共享 Unity 空闲，桥接不通（`x3_unity_lease.py status` 返回 exit 3，原因是环境异常，不影响本次操作）。

<sub>exit=0 用时 299s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 06:11（正式）
**三盘余量**：C 3.0G（红）/ D 2.8G（红）/ E 5.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（4 个候选 `move_ok` 都是 false，原因见待确认第 4 条）

**待确认（5 条）**：
1. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ scan 判「可直接删」（!7040、!6206 已合），但 facts 里它的 HEAD fb2892ad503 没有对应 MR，五条件第 2 条不满足，所以我没动 ｜ 建议：人工确认 HEAD 提交都已在 dev_festival 后再 remove，这是 D 盘最快能腾出的 3.3G
2. `E:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ !7083 还开着，有 736 个未提交改动和 4 个未跟踪项，闲置 2.8 天，有活跃会话占用 ｜ 建议：问负责人，MR 合入后改动能备份就备份，再 remove。D 盘还有一个同名非登记目录 `D:\X3Worktrees\checkin10-route-20261211`（9.47G，不是本套工具建的，我没碰），建议确认它是否为残留
3. `E:\wt_backup_20261201` / `20261202` / `20261208` ｜ 共约 0.05G ｜ 旧备份目录，闲置 8~15 天，体积很小 ｜ 建议：没有回滚需求就删，腾不出多少空间，优先级低
4. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.85G）和 `R1_20261201`（2.11G）｜ 共 8.96G ｜ 闲置 5.8 天。目录里有目录链接（R1 有 24 个，R2 有 1 个），所以不能自动搬；E 盘只剩 5.3G，也搬不下 ｜ 建议：确认成片已导出后，手动清理中间帧或搬走，这是 D 盘最大的可释放项
5. 系统层面：C 盘 3.0G、D 盘 2.8G 都在红线以下。`E:\pagefile.sys` 约 35G，峰值只用约 12G，改自定义上限 16~24G 并重启后可回收 10~18G。`C:\ADHD_agent\KB` 下还有约 1.3G 录屏拆帧，scan 建议搬到 D 盘，但 D 盘也紧 ｜ 建议：先处理第 1、4 条给 D 盘腾空间，再搬 C 盘拆帧

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，有 2 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：detached HEAD，有 4 个未提交改动，无 MR
- export-xmasfix-1214：detached HEAD，有 4 个未跟踪项（export.log 等），无 MR，闲置 2.6 天
- xmas-carnival-special：!7594 还开着，有活跃会话占用
- xmas-cannon-nikke-df-20261212：HEAD 没有对应 MR，有活跃会话占用，闲置 6.2 小时
- xmas-cannon-numeric-20261215：HEAD 没有对应 MR，有活跃会话占用
- xmas26-door-df：!7569 已合，但有活跃会话 4c7cb672 占用，闲置 0.8 天，不满足归档的 2 天门槛

<sub>exit=0 用时 97s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 08:12（正式）
**三盘余量**：C 2.7G（红）/ D 2.7G（红）/ E 5.3G（黄，贴近红线）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（4 个候选 `move_ok` 都是 false，原因见下）

**待确认（5 条）**
1. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G，E 盘只剩 5.3G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。这是 E 盘最大的一块可回收空间。
2. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ scan 把它列为「可直接删」（!7040、!6206 已合）。facts 里它的 HEAD 没有对应 MR，所以我没删 ｜ 建议：核对 HEAD fb2892ad503 的提交是否已在已合 MR 里，确认后再 remove。每小时的自动清理可能会按 scan 规则处理它。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` 和 `_R1_20261201` ｜ 6.85G + 2.11G ｜ 闲置 5.9 天，含目录链接（R2 里 1 个，R1 里 24 个），不能自动搬 ｜ 建议：人工确认后搬到 E，或删除已用完的过程帧。E 盘本身只剩 5.3G，搬过去之前要先腾出空间。
4. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\*` ｜ 约 0.9G（57d094db35 0.44G、f22cb09c2f 0.43G，另有一个 0.01G）｜ C 盘上的拆帧图，约 3000 张 ｜ 建议：搬到 D:\KB_录屏过程稿。D 盘也是红灯，实际更适合删除已用完的帧。C 盘同类还有 NIKKE参考录屏 0.20G。
5. 备份 / 旧 worktree：`E:\wt_backup_20261201`、`E:\wt_backup_20261202`、`E:\wt_backup_20261208`（合计约 0.05G）；`C:\x3p-wt-4078-a2-runtime-1124`（0.27G，7 处未提交改动，闲置 22.6 天）；`C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 23.8 天，有 staged 改动）｜ 建议：先确认没有价值，再决定是否 remove。这几项都很小，对余量帮助有限。

另外，`D:\_claude_archive`（4.95G）在 scan 的「保留」里，不是我能处理的，仅供参考。

**其余未满足条件的 worktree**：
- xmas-cannon-nikke-df-20261212（E，4.17G）：HEAD 没有对应 MR，活跃会话 1dd299a2 在用
- xmas-cannon-numeric-20261215（E，1.18G）：HEAD 没有对应 MR，活跃会话 3d4e306c 在用
- xmas26-door-df（E，1.07G）：!7569 已合，但活跃会话 4c7cb672 在用。闲置 0.9 天，不到 2 天
- xmas-carnival-special（D，1.18G）：!7594 还开着，有活跃会话
- checkin10-route-20261211（E，9.47G）：!7083 还开着，736 处未提交改动，有活跃会话
- 同名的 `D:\X3Worktrees\checkin10-route-20261211`（9.47G）不是登记的 worktree，不是本工具建的，不碰，只列出
- export-xmasfix-1214（E，0.99G）：detached HEAD，有 4 个未跟踪文件，无 MR
- w1-wheel-layout-01a24e80（D）：detached HEAD，有 2 处未提交改动，无 MR
- xmas-w1-qa-text-20261207（D）：detached HEAD，有 4 处未提交改动，无 MR
- 过程稿 `圣诞打飞艇_Stage2_20261214`（0.13G）和 `checkin10_20261211`（0.46G）：E 搬完会低于 15G，只报告

**补充**：共享 Unity 空闲，owner=leader。看板报「环境异常」是因为桥接端口不通，主仓 git 状态比基线多 165 条。这不影响本次磁盘判断。

<sub>exit=0 用时 98s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 10:13（正式）
**三盘余量**：C 7.4G（黄）/ D 2.7G（红）/ E 8.4G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足五条件的）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（4 个候选的 `move_ok` 都是 false，原因见待确认）
- 共享 Unity 目前被 user-live-1217 占用（约 17 分钟），我没动它用到的东西。

**待确认（5 条）**
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.85G ｜ 闲置 6 天，内含 1 个目录链接，自动搬迁不处理 ｜ 建议：D 盘只剩 2.7G，这是最大的一项。人工确认链接指向后搬到 E，或删掉可重生成的拆帧。注意 E 也只剩 8.4G，搬过去会低于 15G 线。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201 ｜ 2.11G ｜ 闲置 6 天，内含 24 个目录链接 ｜ 建议：同上，人工处理。
3. D:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ 不是 git worktree 登记项（非本套工具建的），闲置 71 小时 ｜ 建议：E 盘上有同名的已登记 worktree，MR !7083 仍开着。确认这份 D 盘的是不是旧副本，不是就清掉，可回收约 9.5G。
4. E:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ 有 736 个未提交改动和 4 个未跟踪项，MR !7083 开着，有活跃会话引用 ｜ 建议：先 commit 或推送，别删。MR 合并后再清。
5. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：把上限改到 16~24G，重启后可回收 10~18G，E 盘、C 盘都会缓解。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（D）：有活跃会话，0.1 小时前有写入，没有 sha=HEAD 的 MR
- xmas-carnival-special（D）：MR !7594 开着，有活跃会话
- xmas-w1-qa-text-20261207（D）：detached，有 4 个未提交改动，无 MR，闲置 9.9 天（不满足自动备份条件）
- w1-wheel-layout-01a24e80（D）：detached，有 2 个未提交改动，无 MR，闲置 9.9 天
- export-xmasfix-1214（E）：detached，4 个未跟踪项，无 MR，闲置 2.8 天
- xmas-cannon-nikke-df-20261212（E）：有活跃会话，0.2 小时前有写入，没有 sha=HEAD 的 MR
- xmas-cannon-numeric-20261215（E）：有活跃会话，没有 sha=HEAD 的 MR
- xmas26-door-df（E）：MR !7627 已合并，但今天刚写入，名字带今天日期，受保护

另外，`scan` 里「可直接删」共 4 项，都是 0.00G 的 claude 会话文件，由每小时的自动清理任务处理。

<sub>exit=0 用时 110s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 12:12（正式）
**三盘余量**：C 6.3G（黄）/ D 2.7G（红）/ E 2.6G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选均为空）
- 过程稿搬迁：无（4 个候选 `move_ok` 都是 false，E 盘只剩 2.6G，低于搬后 15G 的线，或目录里有链接）

**待确认（5 条）**：
1. E:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ 736 项未提交改动，!7083 仍开着，闲置 3 天。D:\X3Worktrees 下还有一个同名非登记目录，也是 9.47G | 建议：先问该 MR 的负责人。MR 合并或放弃后走备份再删。D 盘那份不是本套工具建的，建议人工确认后手删。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1/R2_20261201 ｜ 2.11G + 6.85G ｜ 闲置 6.1 天，内含目录链接，不自动搬 | 建议：人工确认成片已落盘后，拆链接再搬到 E。E 只剩 2.6G，要先给 E 腾地方，D 红灯可回收约 9G。
3. E:\pagefile.sys ｜ 约 35G ｜ 峰值只用约 12G | 建议：改自定义上限 16~24G 并重启，可回收 10~18G。这是 E 盘红灯最大的出路。
4. C 盘 KB 下的录屏/拆帧（scan 的 `c_media`）｜ 合计约 1.5G，其中 P2_节日有效ARPC 的 takes 三个目录共约 0.88G | 建议：搬到 D:\KB_录屏过程稿。但 D 也是红灯，要先给 D 腾地方。
5. 闲置的旧 worktree ｜ C:\x3p-wt-4078-a2-runtime-1124（0.27G，闲置 22.7 天，7 项未提交）、E:\X3Worktrees\export-xmasfix-1214（0.99G，detached，无 MR）、E:\wt_backup_20261201/1202/1208 | 建议：确认没用后让人 remove。detached 的先看有没有未推提交。其中 export-xmasfix 的 4 个未跟踪项里有 export.log。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：无 sha 等于 HEAD 的 MR，2.1 小时前有写入，有活跃会话
- w1-wheel-layout-01a24e80：2 项未提交，detached
- xmas-w1-qa-text-20261207：4 项未提交，detached
- xmas-carnival-special：!7594 还开着，有活跃会话
- xmas-cannon-nikke-df-20261212：24 项未提交，0.4 小时前有写入，有活跃会话（4.22G）
- xmas-cannon-numeric-20261215：无 MR，有活跃会话
- xmas26-door-df：!7627 已合并，但 2 小时前有写入，且名字带今天日期
- 共享 Unity 被 user-live-1217 占用 2h17m，只作参考

<sub>exit=0 用时 116s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 14:13（正式）
**三盘余量**：C 6.1G（黄）/ D 4.0G（红）/ E 1.5G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有备份后删除的候选）
- 过程稿搬迁：无。5 个候选都是 `move_ok=false`，其中 3 个是 E 盘搬完会低于 15G，2 个含目录链接，不自动搬。

**待确认（5 条）**：
1. E:\pagefile.sys ｜ 系统托管约 35G ｜ E 盘只剩 1.5G，是最大的回收点 ｜ 建议：把分页文件上限改成 16~24G，重启后能回收 10~18G。
2. E:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ !7083 还开着，有 736 个未提交改动，会话 1dd299a2 在引用。闲置 3.1 天。 ｜ 建议：先确认这个 MR 还要不要。MR 收尾后，用 `wt-archive-remove` 先备份再删。D 盘同名目录 `D:\X3Worktrees\checkin10-route-20261211`（9.47G）不是登记的 worktree，我不碰，请你确认能否人工处理。
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201（2.11G）和 R2（6.85G） ｜ 共 8.96G，已闲置 6.2 天，含目录链接，不能自动搬 ｜ 建议：人工确认后搬走或删。E 盘没空间，只能考虑别处。
4. E:\wt_backup_20261201 / 1202 / 1208（合计约 0.05G）和 `D:\_claude_archive`（5.07G，旧会话归档，删了查不回历史会话） ｜ 备份现场，不自动删 ｜ 建议：确认没用后清掉前者。D 盘急需空间时，把 `D:\_claude_archive` 搬到别处。
5. C 盘的录屏拆帧，主要在 C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\ 下，其中 57d094db35 为 0.44G，f22cb09c2f 为 0.43G。另有 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，有未提交改动，无 MR，闲置 22.8 天）。 ｜ 共约 1.5G ｜ 建议：把拆帧搬到 D 盘。D 盘只剩 4G，要先腾出空间。worktree 要先确认改动能丢再 remove。
另外，E 盘的 `E:\X3Worktrees\export-xmasfix-1214`（0.99G，detached，有 4 个未跟踪文件，如 export.log）闲置 2.9 天，到 7 天后才满足自动备份后删除的条件。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：近 4.1 小时有写入；会话 1dd299a2 保护；HEAD 没有对应的 MR
- xmas-carnival-special：!7594 还开着；会话保护
- xmas-cannon-nikke-df-20261212：0.1 小时前有写入；会话保护；HEAD 没有对应的 MR
- xmas-cannon-numeric-20261215：会话保护；HEAD 没有对应的 MR
- xmas26-door-df：!7627 已合并，但 4.0 小时前有写入，且分支名带今天日期，受保护
- w1-wheel-layout-01a24e80：detached，有 2 个未提交改动
- xmas-w1-qa-text-20261207：detached，有 4 个未提交改动
- export-xmasfix-1214：detached，有 4 个未跟踪文件，闲置 2.9 天
- 共享 Unity 目前被 user-live-1217 占用 4h17m，没有卡住的迹象。

<sub>exit=0 用时 144s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 16:15（正式）
**三盘余量**：C 11.3G（黄）/ D 8.7G（黄）/ E 18.2G（绿）
（开跑时 C 只有 4.3G，是红灯。scan 复测回到 11.3G，说明 C 盘数字波动大，需要盯。）

**本次自动处理**：
- 删除 worktree：无。facts 里 `wt_eligible`、`wt_archive_eligible` 都是空的。
- 备份：无。
- 过程稿搬迁：5 个目录从 D 搬到 `E:\KB_录屏过程稿_fromD\`，原位置留了链接，SHA256 校验都通过：
  - 圣诞打飞艇_Stage2_20261214（0.11G）
  - 圣诞打飞艇_Stage3_20261214（0.33G）
  - 异族大富翁实机录屏_R1_20261201（0.08G）
  - 异族大富翁实机录屏_R2_20261201（0.01G）
  - checkin10_20261211（0.46G）
  - 合计约 0.99G。
- 每次 `stage-move` 都带了一条 `UnicodeDecodeError`（0xc6）读输出线程异常，但搬迁本身返回 ok=true，不影响结果。

**待确认（5 条）**：
1. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\{57d094db35, f22cb09c2f}` ｜ 0.44G + 0.43G ｜ 录屏拆帧图，每个 3000 张左右 ｜ 建议：确认不再用后搬到 D:\KB_录屏过程稿。D 也只剩 8.7G，所以更建议搬 E，或者直接删帧。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 7 个未提交改动 + 2 个未跟踪项，detached，没提过 MR，已闲置 22.9 天 ｜ 建议：确认没用后先备份再 remove。
3. `C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 0.00G ｜ 5 个 staged 改动，没提过 MR，闲置 24.1 天 ｜ 建议：确认分支内容已保存后 remove。
4. `E:\wt_backup_20261201`、`20261202`、`20261208` ｜ 合计约 0.05G ｜ 旧备份，闲置 9~15 天 ｜ 建议：确认后删，释放量很小。
5. 大项只给建议：`E:\pagefile.sys` 约 35G，峰值只用到约 12G，建议改自定义上限 16~24G，重启后能回收 10~18G。这是 D、E 回血的主要来源。`D:\_claude_archive` 5.08G 是旧会话归档，删了就查不回历史会话。

另外：共享 Unity 登记的 owner 是 user-live-1217，已占用 6h17m，被标为疑似挂死。当前没有 Unity 进程，桥接也不通。这是环境异常，请确认是否该释放租约。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，没有 MR，闲置 10 天。
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，没有 MR，闲置 10 天。
- xmas-carnival-special：!7594 MR 还开着，且活跃会话占用。
- xmas-cannon-nikke-df-20261212：没有 sha=HEAD 的 MR，1 小时内有写入，活跃会话占用。
- xmas26-door-df：!7627 已合并，但分支带今天日期被保护，闲置约 6 小时。明天起可以走自动删除。

<sub>exit=0 用时 192s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 18:14（正式）
**三盘余量**：C 3.4G（红）/ D 9.4G（黄）/ E 6.0G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。2 个候选的 `move_ok=false`，原因是 E 搬完会低于 15G：
  - `D:\KB_录屏过程稿\_D盘直写\圣诞打飞艇_Stage4_20261214\采集`（0.15G）
  - `D:\KB_录屏过程稿\_D盘直写\打飞艇三方对比页`（0.25G）

**待确认（5 条）**：
1. C 盘录屏/拆帧（`C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\` 下的 `57d094db35`、`f22cb09c2f`）｜合计约 0.87G｜`c_media`，只有图片、没有视频｜建议：搬到 D:\KB_录屏过程稿（D 只剩 9.4G，搬完仍偏紧）。另有 `…\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏`（0.20G，18 个视频），建议一并搬。
2. `C:\x3p-wt-xmasvisit` ｜ 0.98G ｜ !7451 已关闭，干净，无未推提交，闲置 2.8 天；因活跃会话 4c7cb672 提到而被保护｜建议：确认该会话不再用后 remove，分支保留。它在 C 盘，不在本工具的 worktree 管辖目录内。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 7 个未提交改动 + 2 个未跟踪，detached，无 MR，闲置 23 天｜建议：先备份 diff，再 remove。`C:\x3p-wt-mecha-preview-l10n-6a7`（5 个 staged 改动，无 MR，闲置 24 天，约 0G）同理。
4. `E:\pagefile.sys` ｜ 系统托管约 35G，峰值只用约 12G｜建议：改自定义上限 16~24G，重启后可回收 10~18G。这是缓解 E 盘黄灯最大的一项。
5. `D:\CodexTemp` ｜ 0.44G ｜ 闲置 2.0 天，差 1 天到 3 天线｜建议：明天再看，没人用就删。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：2 个未提交改动，detached，无 MR，闲置 10 天（detached HEAD 不走备份后删除）
- xmas-w1-qa-text-20261207：4 个未提交改动，detached，无 MR，闲置 10 天
- xmas-carnival-special：!7594 还开着，有活跃会话保护
- xmas-cannon-nikke-df-20261212（2.84G）：HEAD 无对应 MR，最近 0 小时有写入，有活跃会话保护
- xmas-rise-stall-1217：4 个未提交改动，0 小时内有写入，有活跃会话保护
- xmas26-door-df：!7627 已合并，但名字带今天日期 20261217，受保护，约 8 小时后可复查

**备注**：
- `x3_unity_lease.py status` 返回 exit 3（环境异常）。共享 Unity 被 XmasCannon-Claude-StallTest 占用 0h29m，桥接端口不通，主仓 git 状态比基线多 25 条。本次未动 Unity 相关内容。
- 没有「可直接删」的大项（16 项合计 0.16G），由每小时的自动清理处理。

<sub>exit=0 用时 147s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 20:13（正式）
**三盘余量**：C 5.7G（黄，离红线 5G 只差 0.7G）/ D 10.0G（黄）/ E 11.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有 `wt_backup_candidates`，也没有 `wt_archive_eligible`）
- 过程稿搬迁：无。D 盘有 2 个过程稿超过 3 天，但 `move_ok=false`，原因是 E 搬完会低于 15G（E 现 11.3G）：
  - `圣诞打飞艇_Stage4_20261214\采集`，0.03G
  - `打飞艇三方对比页`，0.25G

**待确认（5 条）**：
1. C 盘整体 ｜ 剩 5.7G ｜ 离红线只差 0.7G。scan 里 C 盘「需确认」共 1.55G，里面全是小项 ｜ 建议：先处理下面第 2、3 条，再看 `C:\x3-project\.git\lfs` 的 `git lfs prune --verify-remote --dry-run`。盘满时别跑 gc。
2. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\` 下的 57d094db35 和 f22cb09c2f ｜ 共约 0.87G（0.44+0.43），都是拆帧图，12-15 写入 ｜ 建议：搬到 `D:\KB_录屏过程稿\…`。D 盘只剩 10G，搬完以后 D 也要盯着。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 23 天，无 MR，有 7 个未提交改动和 2 个未跟踪文件，detached HEAD ｜ 建议：确认这些改动还要不要。不要就备份后 remove；要就先提交。
4. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：把上限改成 16~24G 后重启，可回收 10~18G。三盘都黄灯，这是最大的一块空间。
5. `D:\CodexTemp` ｜ 0.44G ｜ 闲置 2.1 天，明天满 3 天 ｜ 建议：明天由自动清理判断。另外 `E:\wt_backup_20261202` 和 `E:\wt_backup_20261208` 是备份现场，共 0.05G，闲置 9~15 天，建议你确认后删。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：有 2 个未提交改动；detached HEAD；没有对应的 MR；活跃会话在引用
- xmas-w1-qa-text-20261207（D）：有 4 个未提交改动；detached HEAD；没有对应的 MR；活跃会话在引用
- xmas-carnival-special（D）：!7594 还开着；活跃会话在引用
- xmas-cannon-nikke-df-20261212（E）：HEAD 没有对应的 MR；0.1 小时前有写入；CenterServer.exe 在引用
- xmas-rise-stall-1217（E）：有 4 个未提交改动；没有 MR；刚有写入；活跃会话在引用
- xmas26-door-df（E）：!7627 已合并，但名字带今天日期 20261217，受保护
- 备注：共享 Unity 被 XmasCannon-Claude-StallTest 占用了 2h29m，没有疑似卡死。

<sub>exit=0 用时 152s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-17 22:15（正式）
**三盘余量**：C 2.3G（🔴红）/ D 9.8G（🟡黄）/ E 10.0G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选都为空）
- 过程稿搬迁：无（4 个候选都 `move_ok=false`。E 搬完会低于 15G，只报告）

**待确认（5 条）**：
1. C 盘 `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\*` ｜ 约 0.88G（57d094db35 为 0.44G，f22cb09c2f 为 0.43G，另有 1 个 0.01G）｜ C 盘红灯，这是录屏拆帧（图 2953、3009、64 张，视频 0 个）｜ 建议：确认后搬到 D:\KB_录屏过程稿。D 也只剩 9.8G，搬后 D 会更紧，要同时腾 D。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 23.2 天，detached，无 MR，有 7 个未提交改动和 2 个未跟踪文件 ｜ 建议：确认没用后，先备份再 remove。`C:\x3p-wt-mecha-preview-l10n-6a7` 同理，闲置 24.3 天，无 MR，有 5 个暂存改动，大小约 0。
3. `C:\...\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` 和 `P2原版录屏` ｜ 共约 0.25G（含 frames 子目录约 0.05G）｜ C 盘录屏素材 ｜ 建议：搬到 D:\KB_录屏过程稿。
4. `E:\pagefile.sys` ｜ 系统托管约 35G，峰值只用约 12G ｜ 这是 E 盘最大的可回收项 ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G。
5. `D:\_claude_archive` 5.08G 和 `D:\CodexEvidence\CollectCard_20261204` 5.31G ｜ 都闲置 7 天以上 ｜ 前者是旧会话归档，删了查不回历史会话；后者有 Unity Hub 在引用 ｜ 建议：把它们搬到 E 或外置盘。E 也只有 10G，需先处理第 4 条。

补充：`D:\CodexTemp` 0.44G 闲置 2.2 天，不满 3 天，暂不动。`E:\wt_backup_20261201`、`20261202`、`20261208` 合计约 0.05G，闲置 9~15 天，名字像备份，需人确认。
另有 E:\x3-lfs-store 46.7G 近 2 天有写入，被保留。

**其余未满足条件的 worktree**：
- D:w1-wheel-layout-01a24e80：detached，有 2 个未提交改动，无 MR，活跃会话占用
- D:xmas-carnival-special：!7594 MR 还开着，活跃会话占用
- D:xmas-w1-qa-text-20261207：detached，有 4 个未提交改动，无 MR，活跃会话占用
- E:xmas-accept-1217：有 10 个未提交改动，无 MR，0.5 小时前有写入
- E:xmas-cannon-nikke-df-20261212：HEAD 无对应 MR，2.1 小时前有写入，活跃会话占用
- E:xmas-elysia-skin11-1217：有 591 个未提交改动，无 MR，1 小时前有写入，活跃会话占用
- E:xmas-rise-stall-1217：有 6 个未提交改动，无 MR，0.6 小时前有写入
- E:xmas-syh-ship-1217：HEAD 无对应 MR，1.1 小时前有写入，活跃会话占用
- E:xmas26-door-df：!7627 已合并，但名字带今天日期 20261217，受保护。这是今天的限制，明天可清（约 1.07G）

另：共享 Unity 状态异常，`x3_unity_lease.py status` 返回 exit 3，桥接不通且没有 Unity 进程。登记显示 XmasCannon-Claude-StallTest 已占用 4h29m。

<sub>exit=0 用时 131s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
