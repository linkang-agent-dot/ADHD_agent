
---
# 磁盘监控 12-16 00:12（正式）
**三盘余量**：C 4.0G（红）/ D 6.3G（黄）/ E 6.0G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：s1-i18n-1214（!7394 merged，1.07G，有 1 个未跟踪文件）。相同内容已备份过，本次跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。只备份不删。
- 备后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无。3 项都是 `move_ok=false`，原因见待确认第 5 条。

**待确认（6 条）**
1. C 盘整体 ｜ 仅剩 4.0G（红）｜scan 里 C 盘「需确认」共 1.55G，没有可直接删的项 ｜ 建议：先处理下面第 2 条，再做 `~\.codex\sessions` 搬迁（robocopy 到 E 并建 junction），或看 `C:\x3-project\.git\lfs` 的 `lfs prune --dry-run`。
2. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\{57d094db35, f22cb09c2f}` ｜ 0.44G + 0.43G ｜ 拆帧图各约 3000 张 ｜ 建议：搬到 D:\KB_录屏过程稿（scan 已给目标路径）。D 盘只剩 6.3G，搬完约 0.9G 可以放下。另有 NIKKE 参考录屏 0.20G，也可以一起搬。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 7 个未提交改动 + 2 个未跟踪，detached，无 MR，闲置 21 天 ｜ 建议：确认没用后 remove。`C:\x3p-wt-mecha-preview-l10n-6a7`（几乎 0G，5 个已 staged 改动，无 MR，闲置 22 天）同理。
4. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ facts 判「没有 sha=HEAD 的 MR」不满足五条件，但 scan 标为「可直接删」（!7040、!6206 均 merged，干净，闲置 3.9 天）｜ 建议：两边判断不一致，人工确认后可 remove，能腾 D 盘 3.3G。每小时的 ClaudeDiskCleanup 可能会自动处理。
5. 过程稿（D:\KB_录屏过程稿）搬不动 ｜ 异族大富翁 R2 6.85G、R1 2.11G、checkin10 0.46G ｜ R1、R2 里有目录链接（24 个和 1 个）不自动搬；checkin10 搬完 E 会低于 15G ｜ 建议：人工拆链接后搬到 E，但 E 也只剩 6.0G，更现实的做法是确认 R1、R2 的原始素材是否还要，不要的删掉。
6. 只给建议的大项 ｜ `E:\pagefile.sys` 约 35G，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G，这是最大的单项空间。`D:\UGit\x2client` 做 `git lfs prune` 估计 3~4G。

**其余未满足条件的 worktree**：
- D\w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，闲置 8.5 天
- D\xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR，闲置 8.5 天
- E\checkin10-route-20261211（9.47G）：736 个未提交改动，!7083 还开着，有活跃会话
- E\export-xmasfix-1214：detached，4 个未跟踪，无 MR
- E\fix-master-w1-w2-20261214：干净，但 HEAD 没有对应 MR（!7446 merged→master 的 sha 不等于 HEAD）
- E\s1-i18n-1214：MR 已合，有 1 个未跟踪，闲置不足 2 天，已备份
- E\skin-reframe-20261214：干净，无 MR，闲置 1.5 天
- E\xmas-cannon-nikke-df-20261212：!7210 还开着，刚写入，有活跃会话
- E\xmas-cannon-numeric-20261215：无 MR，2.7 小时内有写入，有活跃会话
- 非登记目录（不碰）：D\X3Worktrees\checkin10-route-20261211（9.47G）

<sub>exit=0 用时 115s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 02:12（正式）
**三盘余量**：C 3.6G（红）/ D 6.2G（黄）/ E 5.9G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：s1-i18n-1214（!7394 merged，只有 1 个未跟踪文件 S1_i18n_清单.md）已备份过，内容没变，所以跳过。备份在 E:\wt_backup_20261214\s1-i18n-1214
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 个候选都是 move_ok=false）
**待确认（6 条）**：
1. D:\X3Worktrees\monster-monopoly-df-20261125 ｜ 3.32G ｜ 干净，分支 feature/monster-monopoly-df-20261125 的 !7040、!6206 已合并，闲置 4 天。但当前 HEAD fb2892ad503 没有对应的 MR，所以五条件没过 ｜ 建议：确认 HEAD 的提交都已在分支上或已合并，再手动 remove，可回收 3.3G（D 盘）
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.85G ｜ 闲置 4.7 天，含 1 个目录链接，不自动搬 ｜ 建议：人工检查链接后搬到 E 或删除，D 盘可回收约 6.9G
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201 ｜ 2.11G ｜ 闲置 4.7 天，含 24 个目录链接，不自动搬 ｜ 建议：同上，人工处理
4. C 盘 3.6G 红灯。KB 下有约 1.4G 录屏拆帧，最大的是 `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\` 下的 57d094db35（0.44G）和 f22cb09c2f（0.43G），另有 NIKKE 参考录屏 0.20G ｜ 约 1.55G ｜ 这些都是「需确认」项，我没动 ｜ 建议：确认不再使用后，按 scan 的建议搬到 D:\KB_录屏过程稿。注意 D 盘也只剩 6.2G，搬 D 盘不能根治，建议考虑删除帧图
5. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 无 MR，闲置 21 天，有 7 个未提交改动和 2 个未跟踪文件，detached 状态 ｜ 建议：看一眼有没有用，没用就先备份再 remove。C:\x3p-wt-mecha-preview-l10n-6a7（0.00G，闲置 22 天，有 5 个 staged 改动、无 MR）同理
6. E 盘：`pagefile.sys` 约 35G，历史峰值只用约 12G ｜ 约 35G ｜ 建议：把 pagefile 改成自定义上限 16~24G，重启后可回收 10~18G。这是根治 E 盘紧张的最大一项。另外 E:\x3-lfs-store 34G、E:\CodexTemp 7.4G 近期都有写入，暂不动
**其余未满足条件的 worktree**：
- D:\X3Worktrees\w1-wheel-layout-01a24e80：detached、2 个未提交改动、无 MR，闲置 8.6 天
- D:\X3Worktrees\xmas-w1-qa-text-20261207：detached、4 个未提交改动、无 MR，闲置 8.6 天
- E:\X3Worktrees\checkin10-route-20261211：9.47G，MR !7083 还开着，有 736 个未提交改动，有活跃会话占用
- E:\X3Worktrees\export-xmasfix-1214：detached、有 4 个未跟踪文件（export.log 等），无 MR，闲置 1.4 天
- E:\X3Worktrees\fix-master-w1-w2-20261214：干净，HEAD 没有 MR，闲置 1.2 天
- E:\X3Worktrees\s1-i18n-1214：有 1 个未跟踪文件，闲置 1.5 天，不足 2 天，满 2 天后可走备份后删除
- E:\X3Worktrees\skin-reframe-20261214：干净，无 MR，闲置 1.6 天
- E:\X3Worktrees\xmas-cannon-nikke-df-20261212：MR !7210 还开着，2.1 小时前有写入，有活跃会话
- E:\X3Worktrees\xmas-cannon-numeric-20261215：无 MR，4.7 小时前有写入，有活跃会话
- D:\X3Worktrees\checkin10-route-20261211：9.47G，不是 git worktree 登记项，不碰，只列出

<sub>exit=0 用时 123s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 04:12（正式）
**三盘余量**：C 3.9G（红）/ D 6.2G（黄）/ E 5.9G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`E:\X3Worktrees\s1-i18n-1214`（1.07G，!7394 merged，仅 1 个未跟踪文件 S1_i18n_清单.md）已备份过，内容相同所以跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。没有删。
- 备份后删除：无符合条件的
- 过程稿搬迁：无。3 个候选都 `move_ok=false`，原因见待确认第 2 条。

**待确认（6 条）**
1. `C:` 盘 ｜ 红灯 3.9G ｜ C 上有录屏拆帧：`C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\57d094db35` 和 `...\takes\f22cb09c2f`（各约 0.44G，各约 3000 张图）。KB 下还有一批更小的拆帧目录，合计约 1.2G。 ｜ 建议：先确认这些拆帧不再需要，再搬走或删。D 也只剩 6.2G，搬到 D 只是挪位置，建议优先清 D。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 4.8 天，内含 1 个目录链接，不自动搬。同目录 R1 为 2.11G，含 24 个链接。`checkin10_20261211` 为 0.46G，闲置 4.4 天，但 E 只剩 5.9G，搬完会低于 15G，也不搬。 ｜ 建议：确认录屏已用完后，人工拆链接再搬或删。R2 的 6.85G 是最大的单项收益。
3. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ scan 把它列为「可直接删」（!7040、!6206 均 merged），但 HEAD fb2892ad503 不是任何 MR 的 sha，五条件不满足，我没动。 ｜ 建议：确认 HEAD 之后的提交已推走或已合，再 `wt-remove`，约回收 3.3G。
4. `D:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ 不是登记的 worktree，和 E 盘 `E:\X3Worktrees\checkin10-route-20261211` 大小相同（可能是旧副本）。E 盘那个有 736 个改动，!7083 还开着，且有活跃会话占用。 ｜ 建议：确认 D 盘这份是不是残留副本。若是，可回收约 9.5G。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G。 ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G，能同时缓解 E 的黄灯。
6. `C:\x3p-wt-4078-a2-runtime-1124`、`C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 0.27G / 约 0G ｜ 分别闲置 21、22 天，无 MR，有未提交改动。 ｜ 建议：确认改动没用后再清；体积小，收益有限。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80（D）：detached，有 2 个未提交改动，无 MR
- xmas-w1-qa-text-20261207（D）：detached，有 4 个未提交改动，无 MR
- checkin10-route-20261211（E，9.47G）：!7083 还开着，有 736 个改动，有活跃会话占用
- export-xmasfix-1214（E）：detached，有 4 个未跟踪文件，无 MR
- fix-master-w1-w2-20261214（E）：干净，但 HEAD 无对应 MR，闲置 1.2 天
- s1-i18n-1214（E）：!7394 merged，有 1 个未跟踪文件，已备份，闲置 1.5 天，不满足备份后删除所需的 2 天
- skin-reframe-20261214（E）：干净，无 MR，闲置 1.7 天
- xmas-cannon-nikke-df-20261212（E）：!7210 还开着，4.1 小时内有写入，有活跃会话占用
- xmas-cannon-numeric-20261215（E）：无 MR，6.7 小时前有写入，有活跃会话占用

<sub>exit=0 用时 106s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 06:12（正式）
**三盘余量**：C 3.2G（红）/ D 6.2G（黄）/ E 5.9G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`E:\X3Worktrees\s1-i18n-1214`（!7394 已合并，只有 1 个未跟踪文件）此前已备份过，本次跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。只备份没删，闲置 1.6 天，不满足备后删的 2 天线。
- 备后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无。3 项 `move_ok=false`：两项含目录链接，一项是 E 搬完会低于 15G。

**待确认（5 条）**：
1. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\{57d094db35, f22cb09c2f}` ｜ 0.87G ｜ 拆帧图约 6000 张，视频 0 个 ｜ 建议：C 盘红灯，搬到 `D:\KB_录屏过程稿`，或确认不要就删。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached，7 个未提交改动，无 MR，闲置 21.5 天 ｜ 建议：先看改动要不要留，不要就 remove。`C:\x3p-wt-mecha-preview-l10n-6a7` 同类，未提交 5 个，闲置 22.7 天，无 MR。
3. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 工作区干净，闲置 4.1 天。scan 判可直接删（!7040、!6206 已合并），但 HEAD fb2892ad503 对不上任何 MR，所以五条件没过，自动删被拒 ｜ 建议：确认 HEAD 提交已在 dev_festival 后手动 remove，D 盘可回收 3.3G。
4. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\{NIKKE参考录屏, P2原版录屏}` ｜ 约 0.3G ｜ 录屏和拆帧 ｜ 建议：搬到 D 盘过程稿目录。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的一笔。

**其余未满足条件的 worktree**：
- `D:\w1-wheel-layout-01a24e80`：detached，2 个未提交改动，无 MR
- `D:\xmas-w1-qa-text-20261207`：detached，4 个未提交改动，无 MR
- `E:\checkin10-route-20261211`（9.47G）：!7083 还开着，736 个未提交改动，有活跃会话保护
- `E:\export-xmasfix-1214`：detached，4 个未跟踪，闲置 1.6 天
- `E:\fix-master-w1-w2-20261214`：HEAD 无对应 MR，闲置 1.3 天
- `E:\s1-i18n-1214`：有 1 个未跟踪文件，已备份
- `E:\skin-reframe-20261214`：HEAD 无对应 MR
- `E:\xmas-cannon-nikke-df-20261212`：!7210 还开着，有活跃会话保护
- `E:\xmas-cannon-numeric-20261215`：无 MR，有活跃会话保护
- `D:\X3Worktrees\checkin10-route-20261211`（9.47G）：未登记的非本套工具目录，不碰，只列

<sub>exit=0 用时 100s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 08:12（正式）
**三盘余量**：C 3.2G（🔴红）/ D 6.1G（🟡黄）/ E 5.9G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：s1-i18n-1214（1.07G，!7394 merged，有 1 个未跟踪文件）已有同内容备份，跳过。位置 E:\wt_backup_20261214\s1-i18n-1214，只备份未删
- 备备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 项 `move_ok=false`）
**待确认（5 条）**：
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.85G ｜ 闲置 4.9 天，内有 1 个目录链接，不自动搬 ｜ 建议：人工确认后拆链接，搬到 E 或删。这是 D 盘最大的可回收项
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201 ｜ 2.11G ｜ 闲置 4.9 天，内有 24 个目录链接 ｜ 建议：同上。另 checkin10_20261211（0.46G）因 E 余量不足也无法搬
3. C 盘 KB 下的录屏/拆帧 ｜ 约 1.5G ｜ 主要是 P2_节日有效ARPC…\takes\57d094db35（0.44G）、f22cb09c2f（0.43G），NIKKE参考录屏（0.20G），以及若干 acc_r*_frames ｜ 建议：C 是红灯，确认不再用后搬到 D:\KB_录屏过程稿。但 D 也只剩 6.1G，更适合先清 D
4. D:\X3Worktrees\monster-monopoly-df-20261125 ｜ 3.32G ｜ scan 标为「可直接删」（!7040、!6206 已合），但 HEAD fb2892ad503 没有对应的 MR sha，五条件不满足，我没有删 ｜ 建议：人工确认该分支没有未推提交后再 `wt-remove`，可回收 3.3G（D）
5. E:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ !7083 opened，736 个改动，有活跃会话占用 ｜ 建议：MR 合并后优先处理。另 D:\X3Worktrees\checkin10-route-20261211（9.47G）不在 worktree 登记里，不是本套工具建的，只列出
**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，闲置 8.9 天
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR，闲置 8.9 天
- export-xmasfix-1214：detached，4 个未跟踪（export.log 等），闲置 1.7 天
- fix-master-w1-w2-20261214：干净，HEAD 无 MR sha（!7446 merged→master 但 sha 不符），闲置 1.4 天
- skin-reframe-20261214：干净，无 MR，闲置 1.9 天
- xmas-cannon-nikke-df-20261212：!7210 opened，有活跃会话
- xmas-cannon-numeric-20261215：无 MR，有活跃会话，闲置 0.4 天
- s1-i18n-1214：MR 已合，但有 1 个未跟踪文件，已备份，闲置 1.7 天（满 2 天后可进自动备份后删除）
- C:\x3p-wt-4078-a2-runtime-1124 / C:\x3p-wt-mecha-preview-l10n-6a7：有未提交改动，无 MR，闲置 22 天以上，不在 D/E 根目录，仅列出
**说明**：E:\P2 不碰。E 盘 pagefile.sys 约 35G，用户已定「只给建议」，见 scan_latest.md。

<sub>exit=0 用时 113s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 10:12（正式）
**三盘余量**：C 3.1G（🔴红）/ D 6.1G（🟡黄）/ E 5.7G（🟡黄）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足五条件的）
- 备份：`s1-i18n-1214`（1.07G，!7394 merged，只有 1 个未跟踪文件 S1_i18n_清单.md）。已有同内容备份，跳过。位置 `E:\wt_backup_20261214\s1-i18n-1214`，worktree 未删。
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 项都 `move_ok=false`）

**待确认（5 条）**：
1. C 盘 3.1G 红灯，C 上可清理的东西很少 ｜ 需确认共 1.55G ｜ C 盘仅剩 3.1G ｜ 建议：把 `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\57d094db35`（0.44G）和 `...\takes\f22cb09c2f`（0.43G）搬到 `D:\KB_录屏过程稿`。这是 scan 里 C 盘最大的两项，都是拆帧图（约 2900~3000 张）。另有 NIKKE参考录屏 0.20G。D 盘也只有 6.1G，搬完后 D 会更紧。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached HEAD，有 7 个未提交改动和 2 个未跟踪项，没有 MR，已闲置 21.7 天 ｜ 建议：问负责人要不要保留改动。要的话先备份，再 remove。
3. `E:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ !7083 还开着，有 736 个未提交改动（疑似 ProtoGen 导出残骸），被活跃会话 1dd299a2 占用 ｜ 建议：该会话结束后，确认改动是不是导出产物。如果是，就清掉改动，MR 合并后 remove。它是 E 盘最大的 worktree。
4. `E:\CodexTemp` 7.39G ｜ 有 79 个 junction，今天还在写入 ｜ 建议：等会话结束后，由人确认能不能清。清的时候要先拆 junction 再删。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。E 盘只剩 5.7G，这是最大的回收来源。
（另一个可选项：`E:\wt_backup_20261201/1202/1208` 合计约 0.05G，已闲置 8~14 天，量很小，可顺手删。）

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（D，3.32G）：没有 sha=HEAD 的 MR，闲置 4.3 天。scan 说「可直接删」，但 facts 判定不满足，以 facts 为准，未删。
- w1-wheel-layout-01a24e80（D）：detached，有 2 个未提交改动，没有 MR
- xmas-w1-qa-text-20261207（D）：detached，有 4 个未提交改动，没有 MR
- export-xmasfix-1214（E，0.99G）：detached，有 4 个未跟踪项（export.log），闲置 1.8 天
- fix-master-w1-w2-20261214（E，0.13G）：干净，!7446 merged→master，但 HEAD 之后又有提交，没有 sha=HEAD 的 MR
- skin-reframe-20261214（E，0.41G）：干净，没有 MR，闲置 2.0 天
- xmas-cannon-nikke-df-20261212（E，1.76G）：!7210 还开着，活跃会话占用
- xmas-cannon-numeric-20261215（E，1.17G）：没有 MR，活跃会话 3d4e306c 占用
- s1-i18n-1214（E）：有 1 个未跟踪文件，已备份，闲置 1.8 天（要满 2 天才会进入备份后删除）

**非登记目录**：`D:\X3Worktrees\checkin10-route-20261211`（9.47G）不是 git worktree 登记项，不是本套工具建的，不碰。它和 E 盘同名 worktree 内容看着重复，建议人工看一眼。
**共享 Unity**：XmasDoor-Claude 占用 0h24m，状态正常。

<sub>exit=0 用时 172s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 12:12（正式）
**三盘余量**：C 4.9G（红）/ D 2.8G（红）/ E 10.7G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有满足五条件的）
- 备份：`s1-i18n-1214`（1.07G，!7394 merged，只有 1 个未跟踪文件 S1_i18n_清单.md）已备份过，本次跳过。备份在 `E:\wt_backup_20261214\s1-i18n-1214`，worktree 没删。
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 个候选都不能自动搬，原因见待确认第 5 条）

**待确认（6 条）**：
1. `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\homerun\UnityNight\takes\*` ｜ 约 0.9G（57d094db35 0.44G、f22cb09c2f 0.43G，另有 1 个 0.01G）｜ 录屏拆帧，每个目录约 3000 张图 ｜ 建议：确认不再用后搬到 D，但 D 也是红灯，更好的做法是搬到 E 或直接删。
2. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\{NIKKE参考录屏,P2原版录屏}` ｜ 约 0.3G ｜ 录屏和拆帧 ｜ 建议：确认后搬走或删掉拆帧。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 21.7 天，无 MR，detached HEAD，有 7 个未提交改动和 2 个未跟踪文件 ｜ 建议：看改动有没有价值，没有就 remove。
4. `E:\wt_backup_20261201`、`E:\wt_backup_20261202`、`E:\wt_backup_20261208` ｜ 合计约 0.05G ｜ 旧备份，闲置 8~14 天 ｜ 建议：确认对应 worktree 都已处理后清掉。量很小，优先级低。
5. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1/R2_20261201` ｜ 2.11G + 6.85G，共约 9G ｜ 闲置 5.1 天，目录里有目录链接（R1 24 个、R2 1 个），所以不自动搬 ｜ 建议：这是 D 盘红灯最大的可动项。人工确认后搬到 E 并重建链接，或删掉拆帧。E 只剩 10.7G，搬之前先腾 E。
6. 盘级建议：`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G。把上限改成 16~24G 并重启，可回收 10~18G。此外 `D:\_claude_archive`（4.9G）和 `D:\CodexEvidence\CollectCard_20261204`（5.3G，被 Unity Hub 占用）也可以考虑。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.3G）：没有 sha=HEAD 的 MR，且有活跃会话引用
- w1-wheel-layout-01a24e80（D，约 0G）：detached HEAD，2 个未提交改动，闲置 9 天
- xmas-w1-qa-text-20261207（D，约 0G）：detached HEAD，4 个未提交改动，闲置 9 天
- checkin10-route-20261211（E，9.5G）：!7083 还开着，736 个未提交改动，有活跃会话
- export-xmasfix-1214（E，1G）：detached HEAD，4 个未跟踪文件，闲置 1.8 天
- fix-master-w1-w2-20261214（E，0.13G）：HEAD 没有对应的 MR，闲置 1.6 天
- s1-i18n-1214（E，1.07G）：有 1 个未跟踪文件，闲置 1.9 天，不足 2 天
- xmas-cannon-nikke-df-20261212（E，2G）：!7210 还开着，655 个未提交改动，0.1 小时内有写入
- xmas-cannon-numeric-20261215（E，1.2G）：没有 MR，0.4 小时内有写入，有活跃会话
- xmas26-door-df（E，1.1G）：!7569 已合，但最近 1.4 小时有写入，且名字带今天日期
- 另：`D:\X3Worktrees\checkin10-route-20261211`（9.5G）不是登记的 worktree，不碰。
- 另：共享 Unity 被 XmasCannon-R8-Final 占用，已占 0h38m。

<sub>exit=0 用时 142s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 14:13（正式）
**三盘余量**：C 4.0G（红）/ D 2.8G（红）/ E 6.9G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：s1-i18n-1214（1.07G，!7394 merged，只有 1 个未跟踪文件）。`wt-backup` 返回"同样内容已备份过"，位置 `E:\wt_backup_20261214\s1-i18n-1214`。没有删除。
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 项都 `move_ok=false`）

**待确认（6 条）**
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.85G ｜ 闲置 5.2 天。里面有 1 个目录链接，不能自动搬。 ｜ 建议：D 盘只剩 2.8G，这是最大的一块。请人工看一下链接指向，确认后手动处理。R1（2.11G，24 个链接）同理。
2. C 盘 KB 下的录屏和拆帧图，合计约 1.4G ｜ 其中 `P2_节日有效ARPC_20261214\homerun\UnityNight\takes\57d094db35` 0.44G、`f22cb09c2f` 0.43G，另有 `NIKKE参考录屏` 0.20G 等 ｜ 建议：C 盘 4.0G 是红灯，建议按 scan 提示搬到 D:\KB_录屏过程稿。D 盘也是红灯，所以更建议搬到 E，或者先清 D。
3. E:\pagefile.sys ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：改成自定义上限 16~24G，重启后可回收 10~18G。这是缓解 E 盘黄灯最有效的办法。
4. D:\X3Worktrees\monster-monopoly-df-20261125 ｜ 3.32G ｜ 干净，MR !7040 和 !6206 均已 merged，闲置 4.5 天。但 HEAD 没有对应 MR，活跃会话还提到了它，所以按规则不删。 ｜ 建议：确认会话已结束、HEAD 上没有未推送的提交后，人工 remove。
5. 非登记目录 D:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ 不是本套工具建的，闲置 51 小时。E 盘上有同名的登记 worktree（!7083 还开着）。 ｜ 建议：D 盘红灯，请确认它是不是遗留副本。如果是，手动处理。
6. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 无 MR，闲置 21.8 天，有 7 个未提交改动 ｜ 建议：价值不大，确认没用后 remove。`C:\x3p-wt-mecha-preview-l10n-6a7` 同理（闲置 23 天，有 5 个未提交改动）。

**其余未满足条件的 worktree**：
- checkin10-route-20261211（E，9.47G）：!7083 还开着；有 736 个未提交改动；活跃会话在用
- xmas-cannon-nikke-df-20261212：!7210 还开着；刚写入过；活跃会话在用
- xmas-cannon-numeric-20261215：无 MR；刚写入过；活跃会话在用
- xmas26-door-df：MR 已合，但名字带今天的日期，且 3.4 小时内有写入
- fix-master-w1-w2-20261214：干净，但 HEAD 没有对应 MR（!7446 已合）；闲置 1.7 天
- export-xmasfix-1214：detached HEAD；有 4 个未跟踪文件；无 MR
- s1-i18n-1214：有未跟踪文件，已备份；闲置 2.0 天，差一点够备份后删除的条件
- w1-wheel-layout-01a24e80 / xmas-w1-qa-text-20261207：detached HEAD；有未提交改动；无 MR；闲置 9 天
- 共享 Unity 当前由 agy-u73-verify 占用 0h09m

<sub>exit=0 用时 136s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 16:13（正式）
**三盘余量**：C 5.3G（黄）/ D 2.8G（红）/ E 3.2G（红）
**本次自动处理**：
- 删除 worktree：无五条件全满足项
- 备份后删除：s1-i18n-1214（1.07G，!7394 merged，仅 1 个未跟踪文件）。备份在 `E:\wt_backup_20261214\s1-i18n-1214`，分支 `fix/xmas-s1-collectcard-i18n-20261214` 保留。E 盘余量由 2.1G 回到 3.2G。
- 过程稿搬迁：无。3 项都是 `move_ok=false`，原因见待确认第 5 条。
**待确认（6 条）**：
1. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G。这是 E 盘最大的一块可回收空间。
2. `E:\x3-lfs-store` 36.56G、`E:\CodexTemp` 4.76G、`D:\_claude_archive` 4.91G、`D:\CodexEvidence\CollectCard_20261204` 5.31G ｜ 合计约 51G ｜ 都被扫描挡住了（近期有写入、占用或归档规则）｜ 建议：由人判断哪些可停。其中 CodexTemp 含 4 个 junction，先拆链接再删。
3. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 干净，!7040 / !6206 均已合并，闲置 4.6 天。HEAD 之后另有提交，且有活跃会话提到它 ｜ 建议：确认会话已结束后 remove。
4. `E:\X3Worktrees\export-xmasfix-1214` ｜ 0.99G ｜ detached，无 MR，有未跟踪 `export.log`，闲置 2.0 天 ｜ 建议：确认 export.log 无用后 remove。
5. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` 6.85G 和 `…_R1_…` 2.11G ｜ 闲置 5.3 天，里面分别有 1 个、24 个目录链接，不能自动搬 ｜ 建议：人工清理或搬迁，是 D 盘最大的一块。`checkin10_20261211` 0.46G 因搬完 E 会低于 15G，只报告。
6. `D:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ 不是 git worktree 登记项（不是本套工具建的）。`E:\` 下同名目录是登记的，MR !7083 还开着 ｜ 建议：确认 D 盘这份是否为残骸，是的话人工删除。
**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached，未提交 2 个，无 MR
- xmas-w1-qa-text-20261207：detached，未提交 4 个，无 MR
- checkin10-route-20261211（E）：9.47G，未提交 736 个，!7083 opened，有会话占用
- xmas-cannon-nikke-df-20261212：未提交 26 个，!7210 opened，有会话占用，刚写入
- xmas-cannon-numeric-20261215：干净但无 MR，有会话占用，刚写入
- xmas26-door-df：!7569 merged，但名字带今天日期受保护，闲置 5.4h
- fix-master-w1-w2-20261214：干净，HEAD 无对应 MR，闲置 1.7 天
- C 盘 `x3p-wt-4078-a2-runtime-1124`（0.27G，未提交 7 个）、`x3p-wt-mecha-preview-l10n-6a7`（未提交 5 个）：都闲置 20 天以上，无 MR，需人确认
- 共享 Unity：agy-r10 占用中（0h29m），`x3_unity_lease status` 返回环境异常（git 条目 227 对基线 58），本次未动 Unity 相关内容。

<sub>exit=0 用时 129s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 18:12（正式）
**三盘余量**：C 4.5G（红）/ D 1.6G（红）/ E 3.0G（红）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（3 项 `move_ok=false`，原因见待确认第 5 条）

**待确认（6 条）**
1. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘已红灯 ｜ 建议：改成自定义上限 16~24G，重启后可回收 10~18G。这是现在最大的一块可回收空间。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1` 和 `_R2`（20261201） ｜ 2.11G + 6.85G ｜ 闲置 5.3 天。里面有目录链接（R1 有 24 个，R2 有 1 个），工具不自动搬。 ｜ 建议：人工确认链接指向后，把 R2（6.85G）搬到 E 或删掉。E 只剩 3.0G，搬过去会让 E 更紧，所以优先删或搬到别处。
3. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 干净，闲置 4.6 天。scan 把它列为「可直接删」（!7040、!6206 已合并）。但五条件复核没通过：当前 HEAD fb2892ad503 没有对应的 MR。 ｜ 建议：确认 HEAD 的提交已经在 dev_festival 里，或者没有未推送的提交，然后手动 remove，分支保留。
4. `D:\_claude_archive` ｜ 4.91G ｜ 旧会话归档，闲置 7.1 天。删了就查不回历史会话。 ｜ 建议：可以搬到有空间的盘，或者只删最老的几批。
5. `D:\CodexEvidence\CollectCard_20261204` ｜ 5.31G ｜ 闲置 6.1 天，Unity Hub 正在引用它。 ｜ 建议：确认验收证据已经用完，关掉 Unity Hub 后再处理。
6. C 盘 `C:\ADHD_agent\KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\` 下的录屏拆帧 ｜ 约 0.9G，C 盘的 c_media 项合计约 1.2G ｜ 建议：搬到 D 盘过程稿目录。D 盘也是红灯，所以最好搬到 E 或直接清掉。
另：`E:\wt_backup_20261201` 和 `E:\wt_backup_20261202`、`E:\wt_backup_20261208` 都很小（合计不到 0.1G），不急着处理。

**其余未满足条件的 worktree**：
- D\w1-wheel-layout-01a24e80：detached HEAD，有 2 个未提交改动，没有 MR，大小约 0G
- D\xmas-w1-qa-text-20261207：detached HEAD，有 4 个未提交改动，没有 MR，大小约 0G
- D\xmas-carnival-special：!7594 还开着，今天有写入，名字带今天日期
- E\checkin10-route-20261211（9.47G）：736 个未提交改动，!7083 还开着，有活跃会话在用
- E\export-xmasfix-1214（0.99G）：detached HEAD，有 4 个未跟踪文件，闲置 2.1 天，没有 MR
- E\fix-master-w1-w2-20261214：干净，但 HEAD 没有对应的 MR，闲置 1.8 天
- E\xmas-cannon-nikke-df-20261212（3.61G）：33 个未提交改动，有活跃会话在用，刚写入
- E\xmas-cannon-numeric-20261215：干净，没有 MR，有活跃会话在用，刚写入
- E\xmas26-door-df：!7569 已合并，干净，但分支名带今天日期，受保护（闲置 7.4 小时）
- D\X3Worktrees\checkin10-route-20261211（9.47G）：不是 git worktree 登记项，工具不碰，只列出

**补充**：
- 共享 Unity 被 agy-r12 占用了 35 分钟，状态检查返回 code 3（环境异常），主仓 git 改动比基线多 169 条。这和磁盘无关，仅供参考。
- `E:\x3-lfs-store`（37G）和 `E:\CodexTemp`（5.9G）近期都有写入，已保留。

<sub>exit=0 用时 139s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 20:13（正式）
**三盘余量**：C 3.4G（红）/ D 1.6G（红）/ E 5.5G（黄）
**本次自动处理**：无。`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 全是空，没有 worktree 可删或可备份。过程稿搬迁也都 `move_ok=false`。
- 说明：`monster-monopoly-df-20261125`（D，3.32G）在 scan 里列为可直接删（!7040、!6206 已合）。我这边核出它的 HEAD 没有对应 MR，五条件不满足，所以没动。它归每小时的 ClaudeDiskCleanup 判。

**待确认（5 条）**
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 5.4 天，里面有 1 个目录链接，不能自动搬 ｜ 建议：D 盘只剩 1.6G，人工确认链接指向后搬 E 或删。R1（2.11G，24 个链接，同样闲置 5.4 天）一并处理。
2. `D:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ 不是 git 登记的 worktree，不是本套工具建的，闲置 57h ｜ 建议：E 盘有同名登记 worktree（!7083 还开着），确认这个 D 盘副本是不是残留。是的话手动删，能回收约 9.5G。
3. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：把上限改成 16~24G，重启后回收 10~18G。这是 E 盘最大的回收点。
4. C 盘：KB 下 c_media 录屏/拆帧约 1.3G，主要是 `P2_节日有效ARPC_20261214\...\takes` 下的 57d094db35（0.44G）和 f22cb09c2f（0.43G）｜ 建议：搬到 D 盘过程稿目录。但 D 只有 1.6G，要先腾 D。
5. 旧 worktree 残骸：`C:\x3p-wt-4078-a2-runtime-1124`（0.27G，有 7 个未提交改动，detached，无 MR，闲置 22 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（有 5 个未提交改动，无 MR，闲置 23 天）｜ 建议：确认改动不要后 remove，量小，主要是清理。
- 另外：`E:\wt_backup_20261201`、`20261202`、`20261208` 是备份目录，共约 0.1G，不用急。

**其余未满足条件的 worktree**
- monster-monopoly-df-20261125（D）：没有 sha=HEAD 的 MR
- w1-wheel-layout-01a24e80（D）：2 个未提交改动，detached，无 MR
- xmas-w1-qa-text-20261207（D）：4 个未提交改动，detached，无 MR
- xmas-carnival-special（D）：!7594 还开着，今天日期保护，2.8h 内有写入
- checkin10-route-20261211（E）：736 个未提交改动，!7083 还开着，有活跃会话
- export-xmasfix-1214（E）：4 个未跟踪项，detached，无 MR，闲置 2.2 天
- fix-master-w1-w2-20261214（E）：无 sha=HEAD 的 MR，闲置 1.9 天
- xmas-cannon-nikke-df-20261212（E）：9 个未提交改动，活跃会话，刚写入
- xmas-cannon-numeric-20261215（E）：!7210 还开着，活跃会话
- xmas26-door-df（E）：!7569 已合，今天日期保护，闲置 0.4 天（明天可删）

<sub>exit=0 用时 125s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-16 22:12（正式）
**三盘余量**：C 3.9G（红）/ D 1.6G（红）/ E 5.2G（黄，刚过红线）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 归档删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（3 个候选的 `move_ok` 都是 false，原因见待确认 4、5）

**待确认（6 条）**
1. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ scan 判「可直接删」（!7040、!6206 已合并，闲置 4.8 天），但 facts 里它没有 sha=HEAD 的 MR，五条件不满足，工具不会删 ｜ 建议：人工确认 HEAD 提交已进 dev_festival 后执行 remove。这是 D 盘最快能腾出的空间。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 5.5 天，内含 1 个目录链接，不自动搬 ｜ 建议：人工拆链接后搬到 E。注意 E 自己只剩 5.2G，要先给 E 腾地方。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 内含 24 个目录链接，不自动搬 ｜ 建议：同上，确认可舍弃后人工处理。
4. `D:\KB_录屏过程稿\checkin10_20261211` ｜ 0.46G ｜ 搬后 E 会低于 15G，只报告 ｜ 建议：在 E 腾出空间前保持现状。
5. **C 盘（红灯）**：scan 的「需确认」里有 C 盘录屏拆帧，如 `KB\产出-数据分析\P2_节日有效ARPC_20261214\...\takes\57d094db35`（0.44G）和 `f22cb09c2f`（0.43G），合计约 1.5G。另有 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，7 个未提交改动、无 MR、闲置 22 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 23 天，有 5 个已暂存改动）。｜ 建议：拆帧搬到 D 盘前要先确认 D 有空间。D 现在只剩 1.6G，所以先处理第 1 条。两个旧 worktree 确认后可备份再删。
6. **E 盘**：`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 后重启，可回收 10~18G，这是 E 盘最大的一块可回收空间。另有 `E:\wt_backup_20261202`、`E:\wt_backup_20261208`（各约 0G，已闲置 8 天以上），确认不需要后可删。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，有 2 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：detached HEAD，有 4 个未提交改动，无 MR
- export-xmasfix-1214：detached HEAD，有 4 个未跟踪项，闲置 2.3 天
- fix-master-w1-w2-20261214：干净，但没有 sha=HEAD 的 MR，闲置 2.0 天
- xmas-carnival-special：!7594 还开着，名字带今天日期
- checkin10-route-20261211（E 盘，9.47G）：!7083 还开着，736 个未提交改动，有活跃会话占用
- xmas-cannon-nikke-df-20261212：1.8 小时前有写入，有活跃会话，没有 sha=HEAD 的 MR
- xmas-cannon-numeric-20261215：2.2 小时前有写入，有活跃会话
- xmas26-door-df：!7569 已合并，但名字带今天日期受保护，明天可处理
- 非登记目录 `D:\X3Worktrees\checkin10-route-20261211`（9.47G）：不是本套工具建的，不碰
- 另：共享 Unity 状态空闲，但桥接不通（环境异常 exit 3），与磁盘处理无关。

<sub>exit=0 用时 96s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
