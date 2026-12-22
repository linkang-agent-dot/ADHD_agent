
---
# 磁盘监控 12-22 00:12（正式）
**三盘余量**：C 6.7G（黄）/ D 6.3G（黄）/ E 10.5G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写` 0.55G 里有 11 个目录链接，不自动搬）

**待确认（6 条）**：
1. C:\ADHD_agent\KB\…\T0024\rec_raw（A/B/C/C2/E/F/F2 共 7 个目录）｜约 1.4G｜拆帧图，12-21 生成｜建议：用完后搬到 D:\KB_录屏过程稿。D 盘只剩 6.3G，更建议确认不要后直接删帧。
2. C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\…\takes（57d094db35、f22cb09c2f）｜0.87G｜12-15 的拆帧｜建议：确认分析已完成后删除。
3. 主仓 .git｜零散对象 15.5G，818 个包，包 44.3G｜`alert=true`，`last_maint` 为空，查不到夜间整理（ClaudeRepoMaint）的运行记录｜建议：检查 ClaudeRepoMaint 计划任务是否在跑、有没有成功。这是 C 盘空间的最大隐患。
4. E:\pagefile.sys｜约 35G，峰值只用约 12G｜建议：把上限改为 16~24G，重启后可回收 10~18G。E 盘目前最有效的办法。
5. D:\X3_mainrepo_backup_20261217｜0.50G｜12-17 的主仓备份，闲置 4.4 天｜建议：确认不再需要后删除。D:\X3_wt_backup_checkin10_20261217 和 E:\wt_backup_20261202/1208/1214 几乎为空，可顺手清理。
6. C:\x3p-wt-4078-a2-runtime-1124（0.27G）和 C:\x3p-wt-mecha-preview-l10n-6a7｜都无 MR、闲置 27~28 天｜建议：确认改动已不要，或备份后 remove。

**其余未满足条件的 worktree**：
- qa-xmas1221-shop（1.09G）：卡在 MERGE_HEAD，有 12540 个未提交改动，无 MR，闲置 13.3 小时。建议人工看一下，是不是坏 index 残骸。
- xmas-cannon-batch-1218（1.83G）：MR !7900 已合并，但有活跃会话 3d4e306c 占用，等会话结束后可删。
- xmas-cannon-nikke-df-20261212（4.0G）：有 310 个改动，0.2 小时前刚写入，有活跃会话 1f1853fc。
- 非登记目录（不碰）：D:\X3Worktrees\local1221bak（0.02G）、D:\X3Worktrees\xmas-lfs-1221（0.47G）。
- 共享 Unity 由「本人查看-C042」占用 5h08m，Play 中。

<sub>exit=0 用时 98s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 02:12（正式）
**三盘余量**：C 4.5G（红）/ D 6.3G（黄）/ E 10.5G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除 / 过程稿搬迁：无（候选为空；`D:\KB_录屏过程稿\_D盘直写` 内有 11 个目录链接，不自动搬）

**待确认（6 条）**
1. 主仓 `C:\x3-project\.git` ｜ 零散对象 15.5G，包 819 个（共 45.5G）｜ 已超告警线（零散 >5G 或包 >300），`last_maint` 为空，没有夜间整理记录 ｜ 建议：查 ClaudeRepoMaint（03:30）是否在跑、是否被锁跳过。盘满时别手动 gc。
2. C 盘 KB 里的录屏拆帧，合计约 2.5G ｜ 主要是 `项目工作台\pipeline\runs\T0024\rec_raw\*`（约 1.4G，12-21 产出）和 `P2_节日有效ARPC_20261214\...\takes\57d094db35` 与 `f22cb09c2f`（约 0.87G）｜ 建议：T0024 的用完后，按 scan 建议搬到 `D:\KB_录屏过程稿`。注意 D 只剩 6.3G，搬完需留意。
3. `C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 0.00G ｜ 无 MR，闲置 28.5 天，有 5 个暂存改动 ｜ 建议：确认不要后 remove。
4. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached，无 MR，闲置 27.3 天，有 7 项改动，仍被活跃会话 9387fb93 提到 ｜ 建议：先问会话 9387fb93 是否还用，再决定。
5. 共享 Unity ｜ 被「本人查看-C042」占用 7h08m，系统标注疑似挂死（>6h）｜ 建议：确认是否还要用，不用就释放。
6. 旧备份目录：`D:\X3_mainrepo_backup_20261217`（0.50G，闲置 4.5 天）、`E:\wt_backup_20261202/1208/1214`（均约 0G）、`D:\X3_wt_backup_checkin10_20261217`（约 0G）｜ 建议：确认不用后只删 D 盘的 0.5G。E 盘那几个几乎不占空间，可以放着。
（C 盘可直接删 0.05G，只有拆帧残留，由每小时自动清理处理。）

**其余未满足条件的 worktree**：
- qa-xmas1221-shop（D，1.09G）：卡在 MERGE_HEAD，有 12540 个未提交改动，无 MR，闲置 15.3h
- xmas-cannon-batch-1218（E，1.83G）：!7900 已合并，但被活跃会话 3d4e306c 保护
- xmas-cannon-nikke-df-20261212（E，4.0G）：310 项改动加 10 个未跟踪，2.2h 前有写入，CenterServer.exe(200028) 占用中
- 非登记目录（不碰）：`D:\X3Worktrees\local1221bak`（0.02G）、`D:\X3Worktrees\xmas-lfs-1221`（0.47G）

<sub>exit=0 用时 91s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 04:11（正式）
**三盘余量**：C 4.2G（红）/ D 6.2G（黄）/ E 10.5G（黄）
**本次自动处理**：
- 删除 worktree：无
- 备份：无
- 过程稿搬迁：无（D:\KB_录屏过程稿\_D盘直写 0.55G 内含 11 个目录链接，不自动搬）

**待确认（6 条）**：
1. C:\x3-project\.git ｜ 零散对象 15.5G，包 819 个（包 45.5G）｜ 12-22 03:30 夜间整理跳过：10 分钟内有 fetch ｜ 建议：安排一个无 fetch 的窗口让 ClaudeRepoMaint 跑；C 只剩 4.2G，先腾空间并估好整理所需余量
2. C:\ADHD_agent\KB 录屏/拆帧 ｜ T0024\rec_raw 约 1.36G、P2 ARPC takes 约 0.88G ｜ C 盘红灯 ｜ 建议：确认不再使用后搬走；D 只剩 6.2G，全搬过去可能跌破 5G，可考虑搬 E
3. D:\_claude_archive ｜ 6.64G ｜ 超过 30 天的旧会话归档，闲置 7.3 天 ｜ 建议：不需要查历史会话再删，删后查不回
4. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 11.6 天，但 Unity Hub 进程仍在引用 ｜ 建议：确认证据不再需要并解除引用后清理
5. E:\pagefile.sys ｜ 扫描估约 35G ｜ 系统托管 ｜ 建议：改自定义上限 16~24G 并重启，预计回收 10~18G
6. D:\X3Worktrees\qa-xmas1221-shop ｜ 1.09G ｜ 卡在 MERGE_HEAD，12540 个未提交改动，无 MR ｜ 建议：向建它的会话确认这次合并是否已废弃

**其余未满足条件的 worktree**：
qa-xmas1221-shop：合并中间态、有未提交改动
xmas-cannon-batch-1218（1.83G）：!7900 已合，但活跃会话仍提到它
xmas-cannon-nikke-df-20261212（4.00G）：310 个改动 + 10 项未跟踪，CenterServer 正在引用

**另**：共享 Unity 由「本人查看-C042」占用 9h08m，疑似挂死（仍在 Play，本地服开着），看完请释放。

<sub>exit=0 用时 111s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 06:11（正式）
**三盘余量**：C 4.0G（红）/ D 6.2G（黄）/ E 10.5G（黄）
**本次自动处理**：
- 删除 worktree：无（没有五条件全满足的）
- 备份 / 备份后删除：无
- 过程稿搬迁：无（唯一候选含目录链接，不自动搬）

**待确认（6 条）**：
1. C:\x3-project\.git ｜ 零散 15.5G、819 个包（包 45.5G）｜ 超阈值；12-22 03:30 整理跳过：10 分钟内有 fetch ｜ 建议：先给 C 腾空间，再找无 fetch 的时段让 ClaudeRepoMaint 重跑
2. C 盘 KB 内录屏/拆帧 ｜ 需确认共 2.64G（T0024 rec_raw 约 1.4G、P2 ARPC takes 约 0.9G）｜ C 红灯 ｜ 建议：确认不再使用后搬走；D 只剩 6.2G，全搬过去会跌到 5G 以下，优先搬 E
3. E:\pagefile.sys ｜ 系统托管约 35G，峰值只用约 12G ｜ 建议：上限改为 16~24G，重启后可回收 10~18G
4. D:\_claude_archive ｜ 6.64G ｜ 超 30 天的旧会话归档，删后查不回历史 ｜ 建议：不需要回查就删，或只删最老部分
5. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 11.6 天，但 Unity Hub(29448) 仍在引用 ｜ 建议：确认验收证据已不需要，解除引用后清理
6. 共享 Unity（本人查看-C042）｜ 已占用 11h08m，疑似挂死；Play 中、本地服 3080 在跑 ｜ 建议：看完后释放

**其余未满足条件的 worktree**：
- qa-xmas1221-shop（1.09G）：卡在 MERGE_HEAD，未提交 12540 个，闲置 19.3h
- xmas-cannon-batch-1218（1.83G，!7900 merged）：干净，但有活跃会话引用
- xmas-cannon-nikke-df-20261212（4.0G）：未提交 310 个、未跟踪 10 项，CenterServer.exe 占用
- 非登记目录（不碰）：D:\X3Worktrees\local1221bak 0.02G、xmas-lfs-1221 0.47G

<sub>exit=0 用时 86s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 08:11（正式）
**三盘余量**：C 2.1G（红）/ D 6.2G（黄）/ E 10.5G（黄）
**本次自动处理**：
- 删除 worktree：无
- 备份：无
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写` 0.55G，内有 11 个目录链接，不自动搬）

**待确认（5 条）**：
1. `C:\x3-project\.git` ｜ 零散对象 15.5G，包 819 个（45.5G）｜ 超过告警线；12-22 03:30 整理跳过（10 分钟内有 fetch）｜ 建议：先给 C 盘腾空间，再安排无 fetch 的时段让 ClaudeRepoMaint 整理；盘满时不要手动 gc
2. `C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0024\rec_raw` ｜ 约 1.36G ｜ C 盘录屏帧，12-21 写入 ｜ 建议：确认流水线用完后搬到 E（搬到 D 会让 D 低于 5G）
3. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes` ｜ 约 0.88G ｜ C 盘拆帧，12-15 后未写 ｜ 建议：确认后搬离 C（优先 E）
4. `D:\_claude_archive` ｜ 6.70G ｜ 超过 30 天的旧会话归档 ｜ 建议：不再查历史会话就删，删后无法找回
5. `E:\pagefile.sys` ｜ 约 35G（峰值只用约 12G）｜ 系统托管 ｜ 建议：上限改为 16~24G 并重启，可回收 10~18G

**其余未满足条件的 worktree**：
- qa-xmas1221-shop（1.09G）：卡在 MERGE_HEAD，未提交 12540 个，闲置 21 小时
- xmas-cannon-batch-1218（1.83G）：!7900 已合且干净，但有活跃会话引用
- xmas-cannon-nikke-df-20261212（4.00G）：未提交 310 个、未跟踪 10 项，CenterServer.exe 正在引用

**非登记目录（不碰）**：D:\X3Worktrees\local1221bak（0.02G）、xmas-lfs-1221（0.47G）
**另**：共享 Unity 被「本人查看-C042」占用 13 小时，疑似挂死

<sub>exit=0 用时 91s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 10:14（正式）
**三盘余量**：C 2.2G（红）/ D 6.1G（黄）/ E 11.1G（黄）
**本次自动处理**：
- 删除 worktree：无
- 备份后删除：无
- 备份：无
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（0.55G，闲置 6.8 天）内有 11 个目录链接，不自动搬

**待确认（6 条）**：
1. C:\x3-project\.git ｜ 零散对象 15.5G、包 820 个 ｜ 告警；12-22 03:30 夜间整理跳过，原因“10 分钟内有 fetch” ｜ 建议：安排一个没有 fetch 的时段让 ClaudeRepoMaint 补跑；C 只剩 2.2G，先腾空间再整理
2. C:\ADHD_agent\KB 下录屏/拆帧 ｜ 需确认项合计约 2.6G ｜ C 红灯 ｜ 建议：确认不在用后搬到 E（E 仍是黄灯）；扫描建议的是 D，但全搬过去 D 会跌破 5G
3. 共享 Unity（本人查看-C042） ｜ 已占 15h09m ｜ 疑似挂死，桥接端口无响应，主仓状态比基线多 12 条 ｜ 建议：看完后释放占用，或确认 Unity 和本地服是否还需要
4. E:\pagefile.sys ｜ 约 35G，峰值只用约 12G ｜ E 黄灯 ｜ 建议：上限改为 16~24G，重启后回收 10~18G
5. D:\_claude_archive ｜ 6.70G ｜ D 黄灯；删了查不回历史会话 ｜ 建议：确认不再回查后清理，或继续保留
6. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 11.8 天，但 Unity Hub（PID 29448）仍在引用 ｜ 建议：确认证据不再需要、解除引用后再清

**其余未满足条件的 worktree**：
- qa-xmas1221-shop（1.09G）：卡在 MERGE_HEAD，未提交 12540 项，闲置 23.3 小时
- xmas-cannon-batch-1218（1.83G）：!7900 已合且干净，但有活跃会话引用
- xmas-cannon-nikke-df-20261212（4.04G）：正在写入，CenterServer.exe 占用，有未提交改动
- local1221bak（0.02G）：非登记目录，不碰
- xmas-lfs-1221（0.47G）：非登记目录，不碰

<sub>exit=0 用时 200s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 12:11（正式）
**三盘余量**：C 19.2G（绿）/ D 6.1G（黄）/ E 7.4G（黄）
**本次自动处理**：
- 删除 worktree：无
- 备份 / 备份后删除：无
- 过程稿搬迁：无（`_D盘直写` 0.55G 内含 11 个目录链接，不自动搬）

**待确认（6 条）**：
1. C:\x3-project\.git ｜ 零散 15.3G，822 个包（45.6G）｜ 体检告警；12-22 03:30 整理跳过（10 分钟内有 fetch）｜ 建议：找无 fetch 的时段让 ClaudeRepoMaint 补跑
2. E:\pagefile.sys ｜ 约 35G（峰值约用 12G）｜ 系统托管 ｜ 建议：上限改为 16~24G，重启后可回收 10~18G
3. D:\_claude_archive ｜ 6.70G ｜ 超 30 天的旧会话归档 ｜ 建议：不再查这些历史会话就删
4. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 11.9 天，但 Unity Hub（PID 29448）仍在引用 ｜ 建议：确认证据不再用、解除占用后清理
5. E:\CodexTemp ｜ 6.39G ｜ 今天仍有写入，含 9 个链接 ｜ 建议：任务结束后先拆链接再清
6. D:\X3Worktrees\qa-xmas1221-shop ｜ 1.09G ｜ 卡在 MERGE_HEAD，12540 个未提交改动，无 MR ｜ 建议：确认验证合并是否还要，不要就人工中止后 remove

**其余未满足条件的 worktree**：
- xmas-cannon-nikke-df-20261212（4.04G）：310 个改动、10 项未跟踪，CenterServer 占用
- xmas-cannon-batch-1218（1.83G）：!7900 已合，活跃会话保护
- c045-tab-icons：!7946 已合，1.4 小时前有写入，会话保护
- fix-buyall-dev / master：!7949、!7948 已关，刚写入，会话保护
- fix-xmasmarket-dev / master：!7951、!7950 已关，刚写入，会话保护
- xmas-integ-dev / master：!7953、!7952 还开着

**顺带提醒**：共享 Unity 被“本人查看-C042”占用 17h08m，看板标记疑似挂死；看完请释放。

<sub>exit=0 用时 195s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 14:11（正式）
**三盘余量**：C 19.0G（绿）/ D 6.1G（黄）/ E 7.4G（黄）。14:19 复扫 E 为 6.6G，离 5G 红线很近。

**本次自动处理**：
- 删除 worktree：无
- 备份及备份后删除：无
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G）含 11 个目录链接，不自动搬

**待确认（6 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：上限改为 16~24G，重启后可回收 10~18G
2. C:\x3-project\.git ｜ 零散 15.3G、822 个包 ｜ 超告警线；12-22 03:30 整理跳过（10 分钟内有 fetch）｜ 建议：今晚 03:30 前后避开 fetch，让 ClaudeRepoMaint 跑成
3. D:\_claude_archive ｜ 6.70G ｜ 超 30 天的旧会话归档，删后查不回历史 ｜ 建议：确认不需要再删
4. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 12 天，但 Unity Hub（PID 29448）在引用 ｜ 建议：确认证据不要了，关掉 Hub 后删
5. E:\CodexTemp ｜ 6.39G ｜ 今天仍有写入，含 9 个目录链接 ｜ 建议：相关任务结束后，先拆链接再清
6. D:\X3Worktrees\qa-xmas1221-shop ｜ 1.09G ｜ 卡在 MERGE_HEAD，未提交 12540 个，无 MR ｜ 建议：负责人确认放弃合并后清掉

**另需留意**：共享 Unity 被“本人查看-C042”占用 19 小时，看板标记疑似挂死。

**其余未满足条件的 worktree**：
- xmas-cannon-nikke-df-20261212：310 个改动，CenterServer 在引用
- xmas-cannon-batch-1218：活跃会话保护（!7900 已合）
- c045-tab-icons：3.4 小时前有写入（!7946 已合）
- fix-buyall-dev / master：3.3 小时前有写入（!7949、!7948 已关）
- fix-xmasmarket-dev / master：3.2 小时前有写入（!7951、!7950 已关）
- xmas-integ-dev：刚有写入，活跃会话保护
- xmas-integ-master：刚有写入，活跃会话保护
- 未登记目录（不碰）：D 盘 local1221bak、xmas-lfs-1221；E 盘 coupon-occupy-release-1222、xmas-piggy-anchor

<sub>exit=0 用时 486s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 16:36（正式）
**三盘余量**：C 15.7G（绿，贴线）/ D 2.5G（红）/ E 21.1G（绿，本轮最低 1.7G）
**本次自动处理**：
- 删除 worktree：xmas-cannon-batch-1218（1.83G，!7900 merged，分支保留）
- 备份后删除：无
- 过程稿搬迁：无（_D盘直写 0.55G 内有 11 个目录链接，不自动搬）

**待确认（6 条）**：
1. D 盘红灯 ｜ 余 2.5G ｜ 可腾项都需人定 ｜ 建议：先对 D:\UGit\x2client 做 lfs prune（先 dry-run，估 3~4G）；D:\X3_mainrepo_backup_20261217（0.50G）确认无用后删
2. D:\_claude_archive、D:\CodexEvidence\CollectCard_20261204 ｜ 6.71G、5.31G ｜ 前者删了查不回历史会话；后者被 Unity Hub 进程引用，闲置 12 天 ｜ 建议：归档确认后处理；证据目录先确认引用再决定删或搬
3. C:\x3-project\.git ｜ 零散对象 15.4G、包 825 个 ｜ 今天 03:30 夜间整理跳过（10 分钟内有 fetch）｜ 建议：找无 fetch 的时段补跑 ClaudeRepoMaint
4. E:\pagefile.sys ｜ 系统托管约 35G ｜ E 余量 20 分钟内从 1.7G 到 19.3G，是否分页文件引起未核 ｜ 建议：查提交量；考虑上限设 16~24G（重启生效）
5. D:\X3Worktrees\qa-xmas1221-shop ｜ 1.09G ｜ 卡在 MERGE_HEAD，未提交 12540 个，闲置 29.5 小时 ｜ 建议：归属人确认放弃合并后清理
6. 共享 Unity（本人查看-C042）｜ 占用 21 小时，疑似挂死 ｜ 仍在 Play，留给本人查看 ｜ 建议：看完就释放

**其余未满足条件的 worktree**：
- c061-hunt-icon-df / -master：今天新建，提交只在本地
- xmas-cannon-nikke-df-20261212（4.08G）：310 个改动，CenterServer 正在引用
- c045-tab-icons：5.6 小时前有写入
- fix-buyall-dev / -master：5.5 小时前有写入
- fix-xmasmarket-dev / -master：5.4 小时前有写入
- coupon-occupy-release-1222：2.1 小时前有写入，活跃会话占用
- xmas-piggy-anchor：1.8 小时前有写入，活跃会话占用
- xmas-integ-dev / -master：刚有写入，活跃会话占用
- 非登记目录（不碰）：D:\X3Worktrees\local1221bak 0.02G、xmas-lfs-1221 0.47G

<sub>exit=0 用时 1546s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 18:11（正式）
**三盘余量**：C 14.8G（黄）/ D 2.3G（红）/ E 31.7G（绿）

**本次自动处理**：
- 删除 worktree 5 个（分支保留，合计约 0.02G）：
  - c045-tab-icons（0.02G，!7946 merged）
  - fix-buyall-dev（<0.01G，!7949 closed）
  - fix-buyall-master（<0.01G，!7948 closed）
  - fix-xmasmarket-dev（<0.01G，!7951 closed）
  - fix-xmasmarket-master（<0.01G，!7950 closed）
- 备份及备份后删除：无
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写（0.55G）内含 11 个目录链接，不自动搬

**待确认（6 条）**：
1. D:\_claude_archive ｜6.71G｜30 天以上的旧会话归档｜建议：搬到 E，不要直接删（删了查不回历史会话）
2. D:\CodexEvidence\CollectCard_20261204 ｜5.31G｜闲置 12 天，但活跃会话 8a8af225 仍提到它｜建议：向该会话确认后搬到 E（与第 1 项都搬，E 约剩 19.7G）
3. D:\UGit\x2client ｜预计可回收 3~4G｜LFS 缓存｜建议：先跑 `git lfs prune --dry-run` 核对，再决定清理
4. C:\x3-project\.git ｜零散对象 15.5G，825 个包（包 45.8G）｜超过告警线；今天 03:30 整理跳过，原因“10 分钟内有 fetch”｜建议：安排无 fetch 的时段让 ClaudeRepoMaint 跑成，C 盘紧张，先看余量
5. C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\pipeline\runs\T0024\rec_raw ｜约 1.36G｜C 盘黄灯，录屏帧占用｜建议：确认不再用后搬到 E（扫描建议的是 D，但 D 已红灯），C 可回到 15G 以上
6. D:\X3Worktrees\qa-xmas1221-shop ｜1.09G｜卡在 MERGE_HEAD，12540 个未提交改动｜建议：向会话 8a8af225 确认这次合并是否还要，不要则由人处理

**其余未满足条件的 worktree**：
- c061-hunt-icon-df（1.19G）：提交只在本地，今天的任务
- c061-hunt-icon-master（1.18G）：提交只在本地，今天的任务
- qa-xmas1221-shop：合并中间态，活跃会话占用
- coupon-occupy-release-1222：3.9 小时前有写入，活跃会话占用
- xmas-cannon-nikke-df-20261212（4.08G）：有未提交改动，CenterServer 进程占用
- xmas-integ-dev：!7953 未合，正在写入
- xmas-integ-master：!7952 未合，正在写入
- xmas-piggy-anchor：3.6 小时前有写入，活跃会话占用
- 非登记目录（不碰）：D:\X3Worktrees 下 local1221bak（0.02G）、xmas-lfs-1221（0.47G）

<sub>exit=0 用时 339s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 20:11（正式）
**三盘余量**：C 15.0G（绿，贴黄线）/ D 2.3G（**红**）/ E 31.5G（绿）
**本次自动处理**：
- 删除 worktree：无
- 备份 / 备份后删除：无
- 过程稿搬迁：无（`D:\KB_录屏过程稿\_D盘直写` 0.55G 内有 11 个目录链接，不自动搬）

**待确认（6 条）**：
1. C:\x3-project\.git ｜ 零散 15.6G、827 个包（pack 46.1G）｜ 超告警线；今天 03:30 整理跳过（10 分钟内有 fetch）｜ 建议：确认今晚 ClaudeRepoMaint 在无 fetch 时段跑成
2. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 12 天，但活跃会话 8a8af225 仍提到它 ｜ 建议：确认该会话用完后清理或挪到 E
3. D:\_claude_archive ｜ 6.71G ｜ 旧会话归档，删了查不回历史会话 ｜ 建议：整体挪到 E，不直接删
4. D:\UGit\x2client ｜ 预计可回收 3~4G ｜ LFS 缓存 ｜ 建议：先跑 `git lfs prune --dry-run` 看量再决定
5. D:\X3Worktrees\qa-xmas1221-shop ｜ 1.09G ｜ 卡在 MERGE_HEAD，未提交 12540 项，活跃会话仍引用 ｜ 建议：让会话 8a8af225 收掉合并，确认不要后再删
6. 共享 Unity（本人查看-C042）｜ 占用 25h，Play 中，疑似挂死 ｜ 主仓改动 297 条（基线 128）｜ 建议：看完后释放

**其余未满足条件的 worktree**：
- c061-hunt-icon-df：提交只在本地，今天的分支
- c061-hunt-icon-master：提交只在本地，今天的分支
- coupon-occupy-release-1222：!7963 已合，写入未满 6h，活跃会话引用
- xmas-cannon-nikke-df-20261212：有未提交改动，进程占用
- xmas-integ-dev：!7953 还开着
- xmas-integ-master：!7952 还开着
- xmas-piggy-anchor：!7964 已关，写入未满 6h，活跃会话引用

<sub>exit=0 用时 192s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-22 22:11（正式）
**三盘余量**：C 15.0G（绿，正压在 15G 线上）/ D 2.3G（**红**）/ E 31.5G（绿）
**本次自动处理**：
- 删除 worktree：无
- 备份：无 / 过程稿搬迁：无
**待确认（6 条）**：
1. D:\_claude_archive ｜ 6.71G ｜ D 红灯，旧会话归档，闲置 7 天 ｜ 建议：搬到 E（删了就查不回历史会话）
2. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 12.3 天，但活跃会话 8a8af225 提到它 ｜ 建议：确认该会话不用后搬 E。连同第 1 项搬完，E 约剩 19.5G
3. D:\UGit\x2client ｜ 估可回收 3~4G ｜ LFS 旧对象 ｜ 建议：先跑 `git lfs prune --dry-run` 看量，确认后清
4. C:\x3-project\.git ｜ 零散 15.6G、包 827 个（另有包体 46.1G） ｜ 超过告警线；12-22 03:30 整理被跳过（10 分钟内有 fetch） ｜ 建议：查凌晨的 fetch 来源，或安排一个无 fetch 的窗口让 ClaudeRepoMaint 跑成
5. D:\X3Worktrees\qa-xmas1221-shop ｜ 1.09G ｜ 卡在 MERGE_HEAD，12540 个未提交改动，活跃会话 8a8af225 提到 ｜ 建议：确认这次合并不要了再清
6. 共享 Unity（本人查看-C042） ｜ 占用 27h08m ｜ 疑似挂死，仍在 Play、本地服 3080 在跑 ｜ 建议：看完就释放
**其余未满足条件的 worktree**：
- c061-hunt-icon-df：提交只在本地，今天的分支
- c061-hunt-icon-master：提交只在本地，今天的分支
- coupon-occupy-release-1222：!7963 已合，活跃会话占用
- xmas-piggy-anchor：!7964 已关，活跃会话占用
- xmas-cannon-nikke-df-20261212：310 个改动 + 10 项未跟踪，CenterServer 进程占用
- xmas-integ-dev：!7953 开着
- xmas-integ-master：!7952 开着，活跃会话占用

<sub>exit=0 用时 133s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
