
---
# 磁盘监控 12-19 00:12（正式）
**三盘余量**：C 5.6G（黄）/ D 8.7G（黄）/ E 1.0G（红）
**本次自动处理**：
- 删除 worktree：fix-card-none-wish-20261218（0.1G，!7729 merged，分支保留）
- 备份：无
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写` 0.55G 内有 11 个目录链接，不自动搬，且 E 盘只剩 1.0G，也搬不进去
**待确认（5 条）**：
1. E 盘整体 ｜ 余量 1.0G（红） ｜ E 盘上最大的两项正在用：`E:\x3-lfs-store` 47.2G，`E:\CodexTemp` 5.3G，近 2 天都有写入，不能自动清 ｜ 建议：`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G。改成自定义 16~24G 并重启，可回收 10~18G。这是回收 E 盘空间最大的一项
2. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.75G ｜ 87 处未提交改动加 10 个未跟踪项；!7210 已合，但 HEAD 没有对应 MR，且 0.2 小时前还有写入、活跃会话在用 ｜ 建议：会话结束后先提交或备份，再 remove
3. 共享 Unity ｜ XmasCannon-Claude-StallTest 占用 30h29m，疑似挂死（超过 6h）；主仓 git status 184 条，基线 58，多出 126 条 ｜ 建议：向占用方确认是否已完成，已完成就释放租约
4. C 盘过程稿 ｜ 约 1.6G ｜ `KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\57d094db35` 0.44G、`f22cb09c2f` 0.43G，另有 NIKKE 参考录屏 0.20G ｜ 建议：确认不用后搬到 D:\KB_录屏过程稿。D 盘只剩 8.7G，建议先清 D
5. `C:\x3p-wt-4078-a2-runtime-1124` 0.27G 和 `C:\x3p-wt-mecha-preview-l10n-6a7`（几乎 0G） ｜ 闲置 24~25 天，有未提交改动，没有 MR ｜ 建议：确认没用后备份再 remove。`E:\wt_backup_20261201/1202/1208/1214` 合计 0.05G，名字像备份，不自动删，可顺手确认
**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80、xmas-w1-qa-text-20261207：HEAD 是 detached，有 2 个和 4 个未提交改动，没有 MR，闲置 11.5 天
- xmas-carnival-special：!7594 还开着
- xmas-cannon-batch-1218：!7747 还开着，5.5h 内有写入，活跃会话在用
- xmas-accept-1217：13 处未提交改动，没有 MR，闲置 6.7h
- xmas-elysia-skin11-1217：591 处未提交改动，没有 MR，3 个提交不在任何远端分支
- xmas-rise-stall-1217：8 处未提交改动，没有 MR
- xmas-syh-ship-1217：干净，但没有 MR，有 1 个提交不在任何远端分支，闲置 1.1 天

<sub>exit=0 用时 86s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 02:12（正式）
**三盘余量**：C 3.7G（红）/ D 8.7G（黄）/ E 0.9G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 3.5 天）里有 11 个目录链接，`move_ok=false`，不自动搬。

**待确认（6 条）**：
1. E 盘整体 ｜ 余量 0.9G ｜ 红灯。scan 里 E 盘没有可直接删的项，需要人处理大项 ｜ 建议：①`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G，改自定义上限 16~24G 重启后可回收 10~18G；②`E:\x3-lfs-store`（47.2G）近 2 天有写入，先别动，确认是否能 prune。
2. `E:\CodexTemp` ｜ 5.30G ｜ 近 2 天有写入，含 9 个 junction，被保护 ｜ 建议：xmas_cannon 相关工作结束后，先拆链接再清理。
3. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\*`（共约 0.9G）和 `...\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏`（0.20G）｜ C 盘录屏拆帧 ｜ 建议：搬到 `D:\KB_录屏过程稿`。注意 D 只剩 8.7G，搬完要看余量。C 盘此类项合计约 1.5G。
4. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 24 天，无 MR，有 7 个未提交改动和 2 个未跟踪项，detached HEAD ｜ 建议：先确认改动是否还要，不要的话 remove。
5. `E:\wt_backup_20261201`、`E:\wt_backup_20261202`、`E:\wt_backup_20261208`、`E:\wt_backup_20261214` ｜ 共约 0.05G ｜ 旧备份，闲置 4~17 天 ｜ 建议：确认对应 worktree 已无用后再删，回收量很小。
6. 共享 Unity ｜ 占用 32h29m，疑似挂死（>6h），owner=XmasCannon-Claude-StallTest，PID 201560，Unity 的 `isPlaying=True` ｜ 建议：确认是否释放；仅提示，不处理。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD、2 个未提交改动、无 MR（闲置 11.6 天）
- xmas-w1-qa-text-20261207：detached HEAD、4 个未提交改动、无 MR（闲置 11.6 天）
- xmas-carnival-special：!7594 还开着（1.18G）
- xmas-cannon-batch-1218：!7747 还开着，有活跃会话保护（1.82G）
- xmas-cannon-nikke-df-20261212：87 个未提交改动、10 个未跟踪项、2.2 小时前有写入，有活跃会话保护（3.75G）
- xmas-accept-1217：13 个未提交改动，无 MR（1.18G）
- xmas-elysia-skin11-1217：591 个未提交改动，无 MR（1.6G）
- xmas-rise-stall-1217：8 个未提交改动，无 MR
- xmas-syh-ship-1217：干净，但没有 sha=HEAD 的 MR（1.06G）

<sub>exit=0 用时 79s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 04:12（正式）
**三盘余量**：C 3.6G（红）/ D 8.7G（黄）/ E 0.9G（红）
**本次自动处理**：
- 无。wt_eligible、wt_backup_candidates、wt_archive_eligible 三个列表都是空的，没有符合删除或备份条件的 worktree。
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 3.6 天）里有 11 个目录链接，不自动搬（move_ok=false）。

**待确认（5 条）**
1. E 盘仅剩 0.9G ｜ 红灯 ｜ scan 里 E 盘「可直接删」为 0，自动清理没东西可清 ｜ 建议：先看 `E:\pagefile.sys`（系统托管约 35G，峰值只用约 12G）。改自定义上限 16~24G 并重启，可回收 10~18G。
2. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.75G ｜ 87 个未提交改动 + 10 个未跟踪项；!7210 已合并，但 HEAD 没有对应 MR，4.2 小时前还有写入，活跃会话 3d4e306c 在用 ｜ 建议：等会话收工后确认，再决定备份后 remove。
3. `E:\X3Worktrees\xmas-elysia-skin11-1217` ｜ 1.6G ｜ 591 个未提交改动 + 3 个提交不在任何远端分支，无 MR ｜ 建议：先确认是否要提 MR 或推送，否则删了会丢提交。
4. `C:\ADHD_agent\KB` 下的录屏/拆帧 ｜ 约 1.3G（`P2_节日有效ARPC_20261214\homerun\UnityNight\takes` 下 0.44G + 0.43G，另有 NIKKE 参考录屏 0.20G 等）｜ scan 判为需确认，建议搬到 D 盘 ｜ 建议：确认不用后搬到 `D:\KB_录屏过程稿`，C 盘能回收约 1.5G。D 盘本身也只剩 8.7G，搬过去后 D 盘会更紧。
5. 共享 Unity ｜ 登记 owner=XmasCannon-Claude-StallTest 已占用 34h29m，疑似挂死（超过 6 小时）｜ 建议：确认该会话是否还在用，不在就释放。

**其余未满足条件的 worktree**：
- C:\x3p-wt-4078-a2-runtime-1124（0.27G）：7 个未提交改动，无 MR，闲置 24 天（scan 需确认项，不在 facts 范围）
- C:\x3p-wt-mecha-preview-l10n-6a7：5 个未提交改动，无 MR，闲置 25 天（scan 需确认项，不在 facts 范围）
- w1-wheel-layout-01a24e80：2 个未提交改动，detached HEAD，无 MR
- xmas-w1-qa-text-20261207：4 个未提交改动，detached HEAD，无 MR
- xmas-carnival-special（1.18G）：!7594 还开着
- xmas-cannon-batch-1218（1.82G）：!7747 还开着，且有活跃会话占用
- xmas-accept-1217（1.18G）：13 个未提交改动，无 MR，闲置 0.4 天
- xmas-rise-stall-1217：8 个未提交改动，无 MR，闲置 0.7 天
- xmas-syh-ship-1217（1.06G）：干净，但 HEAD 没有对应 MR（有 1 个提交不在远端），闲置 1.3 天

<sub>exit=0 用时 77s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 06:12（正式）
**三盘余量**：C 2.8G（红）/ D 8.7G（黄）/ E 0.8G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 全空）
- 备份：无
- 过程稿搬迁：无（`D:\KB_录屏过程稿\_D盘直写` 0.55G 里有 11 个目录链接，不自动搬）
- scan 的「可直接删」只有 0.00G，交给每小时的 ClaudeDiskCleanup。

**待确认（6 条）**
1. E 盘整体 ｜ 余量 0.8G ｜ 红灯，`E:\x3-lfs-store` 47G、`E:\CodexTemp` 5.3G 近 2 天有写入，自动清理动不了 ｜ 建议：尽快人工腾空间，否则 E 盘写满会拖垮 worktree 和备份。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改成自定义上限 16~24G 并重启，可回收 10~18G，是 E 盘最大的一块。
3. C 盘 KB 录屏/拆帧 ｜ 约 1.3G ｜ `P2_节日有效ARPC…\takes\57d094db35`（0.44G）、`takes\f22cb09c2f`（0.43G）、`NIKKE参考录屏`（0.20G）等，都是 3 天以上没写的图和视频 ｜ 建议：确认已用完后搬到 `D:\KB_录屏过程稿`。注意 D 盘只剩 8.7G，搬过去也会占用。
4. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 无 MR，闲置 24.5 天，有 7 项未提交改动和 2 项未跟踪文件，detached HEAD ｜ 建议：确认没用后先备份再 remove。`C:\x3p-wt-mecha-preview-l10n-6a7` 情况类似（5 项未提交，闲置 25.7 天，无 MR）。
5. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.75G ｜ 87 项未提交加 10 项未跟踪文件。scan 显示 !7210 已合并，但 HEAD 没有对应 MR。活跃会话 3d4e306c 在用 ｜ 建议：会话结束后，把改动提交或备份，再 remove。
6. 共享 Unity 占用 ｜ 无大小 ｜ 登记归属 XmasCannon-Claude-StallTest 已占用 36h29m，疑似挂死（超过 6h）；Unity 的 isPlaying=True ｜ 建议：向持有者确认是否释放。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：detached HEAD，2 项未提交改动，无 MR，闲置 11.8 天（需 ≥7 天，但 detached 不自动清）
- xmas-w1-qa-text-20261207（D）：detached HEAD，4 项未提交改动，无 MR，闲置 11.8 天
- xmas-carnival-special（D，1.18G）：!7594 还开着
- xmas-accept-1217（E，1.18G）：13 项未提交改动，无 MR，闲置 0.5 天
- xmas-cannon-batch-1218（E，1.82G）：!7747 还开着，且被活跃会话保护
- xmas-elysia-skin11-1217（E，1.6G）：591 项未提交改动，无 MR，3 个提交不在远端
- xmas-rise-stall-1217（E）：8 项未提交改动，无 MR，闲置 0.8 天
- xmas-syh-ship-1217（E，1.06G）：工作区干净，但无 MR，1 个提交不在远端，闲置 1.4 天

<sub>exit=0 用时 84s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 08:12（正式）
**三盘余量**：C 2.7G（红）/ D 8.6G（黄）/ E 0.7G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有符合"备份后删除"的项）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 3.7 天）里有 11 个目录链接，不自动搬。
**待确认（5 条）**：
1. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\（57d094db35、f22cb09c2f） ｜ 约 0.87G ｜ 拆帧图 6000 多张，12-15 后没写入 ｜ 建议：确认没人用后搬到 D:\KB_录屏过程稿。D 盘也只剩 8.6G，要同时腾 D。
2. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached，无 MR，闲置 24.6 天，有 7 个未提交改动和 2 个未跟踪项 ｜ 建议：确认没用后走备份再 remove。
3. E 盘红灯（0.7G）｜ `E:\x3-lfs-store` 47.2G，`E:\CodexTemp` 5.3G，近 2 天都有写入 ｜ 建议：`E:\pagefile.sys` 约 35G，峰值只用约 12G。改成自定义上限 16~24G 后重启，可回收 10~18G。这是目前最有效的办法。
4. C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\（NIKKE参考录屏 0.20G，P2原版录屏及其帧 约 0.10G） ｜ 约 0.3G ｜ 视频和拆帧，12-10 后没写入 ｜ 建议：搬到 D（D 也紧，可以先搬到 E 之外的位置，或者确认后删除拆帧）。
5. 共享 Unity：登记占用者 XmasCannon-Claude-StallTest 已占 38h29m，疑似挂死（超过 6 小时）｜ Unity PID 201560，桥接正常，isPlaying=True ｜ 建议：联系占用者确认，没人在用就释放租约。
**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached、2 个未提交改动、无 MR，闲置 11.9 天（detached，不自动处理）
- xmas-w1-qa-text-20261207：detached、4 个未提交改动、无 MR，闲置 11.9 天
- xmas-carnival-special：!7594 还开着
- xmas-cannon-batch-1218：!7747 还开着，且有活跃会话占用
- xmas-cannon-nikke-df-20261212：87 个未提交改动，有活跃会话占用，闲置 0.3 天
- xmas-accept-1217：13 个未提交改动、无 MR，闲置 0.6 天
- xmas-elysia-skin11-1217：591 个未提交改动、无 MR，闲置 0.8 天
- xmas-rise-stall-1217：8 个未提交改动，闲置 0.8 天
- xmas-syh-ship-1217：干净，但 HEAD 没有对应 MR，闲置 1.5 天

<sub>exit=0 用时 81s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 10:12（正式）
**三盘余量**：C 2.7G（红）/ D 8.5G（黄）/ E 0.7G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 3.8 天）里有 11 个目录链接，工具不自动搬，所以 `move_ok=false`。

**待确认（5 条）**
1. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\（57d094db35 和 f22cb09c2f） ｜ 共约 0.87G ｜ 约 6000 张拆帧图，C 盘红灯 ｜ 建议：确认不再需要后搬到 D:\KB_录屏过程稿。注意 D 盘只剩 8.5G，也是黄灯，搬完 D 盘会更紧。更好的做法是直接删除这些拆帧。
2. C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\（NIKKE参考录屏 0.20G、P2原版录屏 0.05G 及其 frames） ｜ 约 0.30G ｜ 录屏和拆帧 ｜ 建议：只留要用的几段，其余搬走或删除。
3. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 未提交改动 7 个、未跟踪 2 项，detached，无 MR，闲置 24.7 天。C:\x3p-wt-mecha-preview-l10n-6a7 ｜ 约 0G ｜ 未提交改动 5 个，无 MR，闲置 25.8 天 ｜ 建议：先看改动是否还要，不要就备份后 remove。两个都不满足自动删除条件。
4. E:\wt_backup_20261201 / 20261202 / 20261208 / 20261214 ｜ 合计约 0.05G ｜ 旧的 worktree 备份，其中 20261201 闲置 17 天 ｜ 建议：确认对应 worktree 的改动已不需要后，清掉 12-01、12-02 和 12-08 这三个。E 盘红灯，但只能回收约 0.05G。
5. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改成自定义上限 16~24G，重启后可回收约 10~18G。这是 E 盘最大的回收项。

另需注意：共享 Unity 已被 XmasCannon-Claude-StallTest 占用 40h29m（疑似挂死，>6h），请确认是否释放。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached、未提交 2 个、无 MR
- xmas-w1-qa-text-20261207：detached、未提交 4 个、无 MR
- xmas-carnival-special：!7594 MR 还开着
- xmas-accept-1217：未提交 13 个、无 MR、闲置 0.7 天
- xmas-cannon-batch-1218：!7747 MR 还开着，有活跃会话保护
- xmas-cannon-nikke-df-20261212：未提交 87 个、未跟踪 10 项，有活跃会话保护
- xmas-elysia-skin11-1217：未提交 591 个、无 MR、闲置 0.9 天
- xmas-rise-stall-1217：未提交 8 个、无 MR、闲置 0.9 天
- xmas-syh-ship-1217：干净，但没有对应 HEAD 的 MR，闲置 1.5 天

<sub>exit=0 用时 91s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 12:11（正式）
**三盘余量**：C 2.7G（红）/ D 8.6G（黄）/ E 0.6G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（备份候选、可备份删除均为空）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 3.9 天）里有 11 个目录链接，工具不自动搬（`move_ok=false`）。

**待确认（5 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘只剩 0.6G，系统托管的分页文件峰值只用到约 12G ｜ 建议：改成自定义上限 16~24G，重启后能回收 10~18G。这是 E 盘最大的单项。
2. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\（57d094db35 和 f22cb09c2f） ｜ 0.87G ｜ 拆帧图 5000 多张，12-15 以后没写过 ｜ 建议：确认不再用后搬到 D:\KB_录屏过程稿。D 盘只剩 8.6G，搬过去会让 D 更紧，要先腾 D。
3. C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏 ｜ 0.20G ｜ 18 个视频，12-10 以后没写过 ｜ 建议：同上，确认后搬走。
4. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 未提交改动 7 个，未跟踪 2 项，detached HEAD，没有 MR，闲置 24.7 天 ｜ 建议：先确认改动是否还要。要的话备份，不要就 remove。同类的还有 C:\x3p-wt-mecha-preview-l10n-6a7（约 0G，未提交改动 5 个，无 MR，闲置 25.9 天）。
5. E:\wt_backup_20261201 / 1202 / 1208 / 1214 ｜ 合计约 0.05G ｜ 旧的 worktree 备份目录，闲置 4.6~17 天 ｜ 建议：确认对应改动已处理，再删。能回收的空间很小。

另外：共享 Unity 登记状态是「占用 42h」，属 XmasCannon-Claude-StallTest，疑似挂死（>6h）。登记状态已显示 isPlaying=True，建议确认是否释放。主仓 local/df-20261217 的 git status 有 184 条，基线 58。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：detached HEAD，未提交改动 2 个，无 MR，闲置 12 天
- xmas-w1-qa-text-20261207（D）：detached HEAD，未提交改动 4 个，无 MR，闲置 12 天
- xmas-carnival-special（D，1.18G）：!7594 还开着
- xmas-accept-1217（E，1.18G）：未提交改动 13 个，无 MR，闲置 0.8 天
- xmas-cannon-batch-1218（E，1.82G）：!7747 还开着，且有活跃会话在用
- xmas-cannon-nikke-df-20261212（E，3.75G）：未提交改动 87 个，未跟踪 10 项，有活跃会话在用，闲置 0.5 天。scan 显示 !7210 已合并，但 HEAD 之后还有新改动。
- xmas-elysia-skin11-1217（E，1.6G）：未提交改动 591 个，无 MR，闲置 1.0 天
- xmas-rise-stall-1217（E，约 0G）：未提交改动 8 个，无 MR，闲置 1.0 天
- xmas-syh-ship-1217（E，1.06G）：工作区干净，但 HEAD 没有对应 MR，闲置 1.6 天

可直接删的 scan 项只有 0.00G，由每小时的 ClaudeDiskCleanup 处理。

<sub>exit=0 用时 90s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 14:12（正式）
**三盘余量**：C 2.5G（红）/ D 9.1G（黄）/ E 1.3G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 4 天）里有 11 个目录链接，`move_ok=false`，不自动搬。

**待确认（5 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘只剩 1.3G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。这是 E 盘红灯最大的出路。
2. E:\x3-lfs-store ｜ 47.2G ｜ 12-18 仍有写入，所以不动 ｜ 建议：确认它是否可压缩，或能否把一部分搬到有空间的盘。E 盘红灯，这一项占的量最大。
3. C:\ADHD_agent\KB 下的录屏/拆帧 ｜ 合计约 1.3G（`scan` 的 `c_media` 类，共 14 项） ｜ C 盘只剩 2.5G ｜ 建议：确认后 `move_dir` 到 D:\KB_录屏过程稿。大头是：
   - P2_节日有效ARPC…\takes\57d094db35（0.44G）
   - P2_节日有效ARPC…\takes\f22cb09c2f（0.43G）
   - 打飞艇_NIKKE版…\NIKKE参考录屏（0.20G）
   
   注意 D 盘本身只有 9.1G，搬过去只是转移，不是真释放。
4. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached，无 MR，闲置 24.8 天；有 7 个未提交改动和 2 个未跟踪项 ｜ 建议：确认没用后走 `wt-archive-remove`；detached 目前被工具拒绝，需要人工拍板。C:\x3p-wt-mecha-preview-l10n-6a7（约 0G，5 个已暂存改动，无 MR，闲置 26 天）同理。
5. E:\wt_backup_20261201（0.05G）、E:\wt_backup_20261202、E:\wt_backup_20261208、E:\wt_backup_20261214 ｜ 合计约 0.05G ｜ 旧备份，闲置 4.7~17 天 ｜ 建议：确认不再需要后人工删。能回收的空间很小。

**另需关注**：共享 Unity 被 XmasCannon-Claude-StallTest 占用 44h29m，疑似挂死（>6h），占用起点是 12-17 17:42。主仓 `git status` 有 184 条，比基线 58 多 126。建议人工确认是否释放。

**其余未满足条件的 worktree**：
- xmas-carnival-special：MR !7594 还开着
- xmas-cannon-batch-1218：MR !7747 还开着，且被活跃会话保护
- xmas-cannon-nikke-df-20261212（3.75G）：87 个未提交改动 + 10 个未跟踪项，HEAD 无对应 MR（!7210 已合但 sha 不一致），被活跃会话保护
- xmas-elysia-skin11-1217（1.6G）：591 个未提交改动，无 MR
- xmas-accept-1217（1.18G）：13 个未提交改动，无 MR
- xmas-syh-ship-1217（1.06G）：干净，但无 sha=HEAD 的 MR，闲置 1.7 天
- xmas-rise-stall-1217：8 个未提交改动，无 MR
- w1-wheel-layout-01a24e80：2 个未提交改动，detached，无 MR
- xmas-w1-qa-text-20261207：4 个未提交改动，detached，无 MR

<sub>exit=0 用时 80s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 16:11（正式）
**三盘余量**：C 2.4G（红）/ D 9.1G（黄）/ E 1.2G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（备份候选和 `wt_archive_eligible` 都为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 4.1 天）里有 11 个目录链接，不自动搬。

**待确认（5 条）**：
1. C 盘整体 ｜ 剩 2.4G ｜ 红灯。scan 里 C 盘可直接删的只有 0.01G，需确认的共 1.55G。 ｜ 建议：先处理第 2、3 条，再看 `~\.codex\sessions` 搬到 E 盘（要等 E 盘腾出空间）和 `C:\x3-project\.git\lfs` 的 `git lfs prune --dry-run`。盘满时别跑 gc。
2. C 盘录屏/拆帧（KB 下的 c_media 项） ｜ 约 1.3G ｜ 其中 P2_节日有效ARPC 的 takes 有 0.44G、0.43G 两个目录（各约 3000 张图），打飞艇 NIKKE 参考录屏 0.20G，其余是几个小的拆帧目录。 ｜ 建议：搬到 `D:\KB_录屏过程稿`。注意 D 盘只剩 9.1G，搬完会更紧，最好先把 D 盘腾出来。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 无 MR、detached、闲置 24.9 天、有 7 项改动和 2 项未跟踪。`C:\x3p-wt-mecha-preview-l10n-6a7` 也是无 MR、闲置 26 天，另有 5 项改动。 ｜ 建议：确认没用后 remove。这两个在 C 盘，不在自动清理范围内。
4. E 盘 1.2G（红灯） ｜ 可腾出的有限：`E:\x3-lfs-store` 47G（昨天还有写入）、`E:\CodexTemp` 5.3G（含 9 个 junction，要先拆链接）、`E:\pagefile.sys` 约 35G。 ｜ 建议：把分页文件上限改成 16~24G，重启后能回收 10~18G，这是最大的一笔。同时看一下 `E:\wt_backup_20261201/1202/1208/1214`，合计约 0.05G，不是主要来源。
5. D 盘 9.1G（黄灯） ｜ `D:\X3_mainrepo_backup_20261217` 0.50G，闲置 2.1 天，未满 3 天不自动删。另有 `D:\_claude_archive` 5.48G，是旧会话归档，删了查不回历史会话。 ｜ 建议：确认主仓备份不再需要后删除（0.5G）；归档放着不动，要不要清由你定。

另外：共享 Unity 被 `XmasCannon-Claude-StallTest` 占用 46h29m（登记 12-17 17:42），工具标为疑似挂死（>6h），Unity 编辑器还在运行。建议确认这个占用是否该释放。

**其余未满足条件的 worktree**：
- xmas-carnival-special（D，1.18G）：!7594 还开着
- xmas-cannon-batch-1218（E，1.82G）：!7747 还开着，有活跃会话占用
- xmas-cannon-nikke-df-20261212（E，3.75G）：87 项改动和 10 项未跟踪，有活跃会话占用，HEAD 没有对应 MR（`MR !7210 merged` 是分支上更早的 MR）。闲置 0.7 天，达不到备份后删除的 7 天门槛。
- xmas-elysia-skin11-1217（E，1.6G）：591 项改动，无 MR，闲置 1.2 天
- xmas-accept-1217（E，1.18G）：13 项改动，无 MR，闲置 0.9 天
- xmas-rise-stall-1217（E，0.01G）：8 项改动，无 MR，闲置 1.2 天
- xmas-syh-ship-1217（E，1.06G）：干净，但 HEAD 没有对应 MR，闲置 1.8 天
- w1-wheel-layout-01a24e80（D）：2 项改动，detached，无 MR，闲置 12 天
- xmas-w1-qa-text-20261207（D）：4 项改动，detached，无 MR，闲置 12 天

<sub>exit=0 用时 88s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 18:12（正式）
**三盘余量**：C 2.4G（红）/ D 9.1G（黄）/ E 1.2G（红）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible`、`wt_archive_eligible` 均为空）
- 备份：无 / 过程稿搬迁：无（`D:\KB_录屏过程稿\_D盘直写` 0.55G 内有 11 个目录链接，`move_ok=false`，不自动搬）

**待确认（6 条）**
1. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G。E 盘只剩 1.2G，是最大的回收来源 ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G
2. `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` ｜ 3.75G ｜ 未提交改动 87 个、未跟踪 10 项，活跃会话占用。!7210 已合并，但当前 HEAD 没有对应的 MR ｜ 建议：先确认改动是否要提交或丢弃；会话结束后可走备份删除
3. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）、`C:\x3p-wt-mecha-preview-l10n-6a7`（0.00G） ｜ C 盘残留 worktree，无 MR，已闲置 25 天和 26 天，各有未提交改动（7 个和 5 个）｜ 建议：确认不要后，移到 D 或 E 备份，再 remove
4. C 盘录屏/拆帧（`C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\57d094db35` 和 `...\takes\f22cb09c2f`，各约 0.44G；另有 `...\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` 0.20G）｜ 合计约 1.5G ｜ 建议：搬到 `D:\KB_录屏过程稿`。D 也只剩 9.1G，搬完要盯 D 盘
5. 共享 Unity 疑似挂死：`XmasCannon-Claude-StallTest` 已占用 48h29m，超过 6h 阈值。主仓 `local/df-20261217` 的 git status 比基线多 126 条 ｜ 建议：确认这个租约是否还要，已无用就释放
6. `D:\X3_mainrepo_backup_20261217`（0.50G）、`D:\X3_wt_backup_checkin10_20261217`、`E:\wt_backup_20261201/08/14`（合计约 0.05G）｜ 过程稿或备份目录 ｜ 建议：`D:\X3_mainrepo_backup_20261217` 闲置满 3 天后再清；E 盘的备份目录很小，不解决 E 盘问题

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，改动 2 个，无 MR，闲置 12 天
- xmas-w1-qa-text-20261207：detached HEAD，改动 4 个，无 MR，闲置 12 天
- xmas-carnival-special：!7594 还开着（1.18G）
- xmas-cannon-batch-1218：!7747 还开着，活跃会话占用（1.82G）
- xmas-accept-1217：改动 13 个，无 MR，闲置 1.0 天（1.18G）
- xmas-elysia-skin11-1217：改动 591 个，无 MR，闲置 1.2 天（1.6G）
- xmas-rise-stall-1217：改动 8 个，无 MR，闲置 1.3 天
- xmas-syh-ship-1217：干净，但没有 sha 等于 HEAD 的 MR，且有 1 个提交不在任何远端分支（1.06G）

<sub>exit=0 用时 89s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 20:12（正式）
**三盘余量**：C 1.3G（红）/ D 9.1G（黄）/ E 1.2G（红）
**本次自动处理**：
- 删除 worktree：无（wt_eligible 为空）
- 备份：无（备份候选、备份后删除候选均为空）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G，闲置 4.2 天）含 11 个目录链接，工具不自动搬
- 可直接删的 0.15G 临时文件（Temp\claude\s\...）由每小时的 ClaudeDiskCleanup 处理，本次不碰

**待确认（6 条）**：
1. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\{57d094db35, f22cb09c2f} ｜ 共 0.87G ｜ 约 6000 张拆帧图，12-15 后没动过 ｜ 建议：搬到 D:\KB_录屏过程稿。这是 C 盘最大的可挪项，但 D 盘只剩 9.1G，搬完仍需留意
2. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 闲置 25 天，无 MR，有 7 个未提交改动和 2 个未跟踪文件，HEAD 是 detached 58a3eb22553 ｜ 建议：先确认改动是否还要，不要再留。这是 C 盘上的残留 worktree
3. E:\X3Worktrees\xmas-cannon-nikke-df-20261212 ｜ 3.75G ｜ 87 个未提交改动加 10 个未跟踪文件。!7210 已合并，但当前 HEAD 对不上，且活跃会话 3d4e306c 在用 ｜ 建议：E 盘红灯，问清该会话是否收工，确认后手动备份再删，这是 E 盘最大的 worktree
4. E:\X3Worktrees\xmas-elysia-skin11-1217 ｜ 1.6G ｜ 591 个未提交改动（主要是 ProtoGen 导出物），有 3 个提交不在任何远端分支，无 MR ｜ 建议：确认提交已推送，再考虑丢掉导出物后删
5. 共享 Unity 占用 50h29m，疑似挂死 ｜ owner=XmasCannon-Claude-StallTest，Unity 仍在 isPlaying 状态 ｜ 建议：确认是否释放。主仓 git status 184 条，比基线多 126 条
6. D:\X3_mainrepo_backup_20261217 ｜ 0.5G ｜ 闲置 2.2 天，不到 3 天线 ｜ 建议：确认不需要后删。另有 E:\wt_backup_20261201/1202/1208/1214 共约 0.05G，E 盘红灯时可一并清掉。E 盘大头是 x3-lfs-store 47G（近 2 天有写入，保留）和 pagefile.sys（约 35G，峰值只用约 12G；改自定义上限 16~24G 并重启，可回收 10~18G）

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，无 MR
- xmas-carnival-special：!7594 仍开着
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，无 MR
- xmas-accept-1217：13 个未提交改动，无 MR，闲置 1.1 天
- xmas-cannon-batch-1218：!7747 仍开着，活跃会话在用
- xmas-rise-stall-1217：8 个未提交改动，无 MR，闲置 1.3 天
- xmas-syh-ship-1217：工作区干净，但无 MR 对应当前 HEAD，闲置 2.0 天

<sub>exit=0 用时 89s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-19 22:12（正式）
**三盘余量**：C 0.5G（红）/ D 9.1G（黄）/ E 1.1G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，9 个 worktree 都不满足五条件）
- 备份 / 备份后删除：无（没有候选）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 4.3 天）里有 11 个目录链接，不自动搬。

**待确认（6 条）**：
1. C 盘和 E 盘都已红灯（C 0.5G、E 1.1G），可直接删的只有 0.01G，自动清理救不了。｜ 建议：先处理下面几项，其中 E 盘分页文件的回收量最大。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 后重启，可回收 10~18G。这是 E 盘最大的空间来源。
3. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\` 下的 `57d094db35` 和 `f22cb09c2f` ｜ 各约 0.44G，合计约 0.87G ｜ 已存在 2 天以上，全是拆帧图（约 2950~3000 张）｜ 建议：确认不用后搬到 D:\KB_录屏过程稿。C 盘另有约 0.3G 的零散拆帧和录屏也可一并搬。
4. `D:\X3`（1.59G，闲置 2.0 天）、`D:\X3_mainrepo_backup_20261217`（0.50G，闲置 2.3 天）｜ 过程稿目录 ｜ 建议：确认没人用后删除，可给 D 盘腾约 2.1G。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 25 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 26 天）｜ 都没有 MR，有未提交改动 ｜ 建议：先确认改动要不要保留，不要就 remove。这两个不在 D/E 的 worktree 根目录下，我不能自动处理。
6. `E:\wt_backup_20261202`、`E:\wt_backup_20261208`、`E:\wt_backup_20261201`、`E:\wt_backup_20261214` ｜ 合计约 0.05G ｜ 旧备份，闲置 5~17 天 ｜ 建议：确认对应 worktree 都已处理完后删除，可腾出的空间很小。

**其他提醒**：
- 共享 Unity 被 `XmasCannon-Claude-StallTest` 占用 52 小时，疑似挂死。
- `E:\x3-lfs-store` 占 47.2G，近两天有写入，不要动。
- `E:\X3Worktrees\xmas-cannon-nikke-df-20261212` 占 3.75G，MR !7210 已合，但有 87 个未提交改动，且有活跃会话在用，所以现在不能删。该会话结束后可以考虑 `wt-archive-remove`。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，没有 MR
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，没有 MR
- xmas-carnival-special：MR !7594 还开着
- xmas-accept-1217：13 个未提交改动，没有 MR，闲置 1.2 天
- xmas-cannon-batch-1218：MR !7747 还开着，且有活跃会话在用
- xmas-cannon-nikke-df-20261212：87 个未提交改动 + 10 项未跟踪，有活跃会话在用，没有 sha=HEAD 的 MR
- xmas-elysia-skin11-1217：591 个未提交改动，没有 MR，闲置 1.4 天
- xmas-rise-stall-1217：8 个未提交改动，没有 MR，闲置 1.4 天
- xmas-syh-ship-1217：干净，但没有 sha=HEAD 的 MR，闲置 2.0 天

<sub>exit=0 用时 100s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
