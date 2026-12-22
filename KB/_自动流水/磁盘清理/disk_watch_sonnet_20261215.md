
---
# 磁盘监控 12-15 00:13（正式）
**三盘余量**：C 8.2G（黄）/ D 12.4G（黄）/ E 11.2G（黄）。三盘都低于 15G，没有红灯。

**本次自动处理**：
- 删除 worktree：cardbook-reconnect-20261214（0.0G，!7382 merged）。分支保留，三盘余量没有变化。
- 备份：s1-i18n-1214 已备份到 `E:\wt_backup_20261214\s1-i18n-1214`（同内容已备份过，本次跳过）。只备份，没删。
- 过程稿搬迁：无（3 个候选都是 move_ok=false，原因见待确认）。
- `wt_archive_eligible` 为空，没有备份后删除的项。

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 3.6 天；里面有 1 个目录链接，不自动搬 ｜ 建议：人工拆掉链接后搬到 E，或确认后删除。注意 E 只剩 11.2G，搬完会低于 15G 线，所以治标不治本。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 闲置 3.6 天；有 24 个目录链接 ｜ 建议：同上，先确认是否还要用。
3. `E:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ !7083 还开着，有 736 个未提交改动，活跃会话占用 ｜ 建议：这是 E 盘最大的 worktree。等 MR 合并后再备份并删除。`D:\X3Worktrees\checkin10-route-20261211` 也是 9.47G，但它不在 git 登记里，不是本套工具建的，疑似同一份内容的拷贝，请确认后手动处理。
4. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：改成自定义上限 16~24G，重启后能回收 10~18G。这是回收 E 盘空间最大的一项。
5. C 盘只剩 8.2G。scan 里 C 盘可直接删的只有 0.17G，需确认 0.40G，主要是 KB 下的拆帧/录屏。 ｜ 建议：把 `产出-数值设计\...\NIKKE参考录屏`（0.20G）等 c_media 项搬到 D。同时检查 `C:\x3-project\.git\lfs` 的 prune（先 dry-run）和 `~\.codex\sessions`（搬到 E 并做 junction）。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.3G）：facts 判定没有 sha=HEAD 的 MR。scan 判可直接删，交给每小时的 ClaudeDiskCleanup 复核，我没动。
- oap-lottery-deliver-20261214：16 个未提交改动，5.7 小时前有写入，有活跃会话占用。
- w1-wheel-layout-01a24e80：2 个未提交改动，detached HEAD，无 MR。
- xmas-w1-qa-text-20261207：4 个未提交改动，detached HEAD，无 MR。
- export-xmasfix-1214：4 个未跟踪文件，detached HEAD，闲置 0.3 天。
- fix-df-atlas-20261211：干净，HEAD 没有对应的 MR（!7181 已关，但 sha 不匹配）。
- fix-df-s1-collectcard-20261214：!7445 还开着，2 小时前有写入。
- fix-master-w1-w2-20261214：没有 sha=HEAD 的 MR，1.9 小时前有写入。
- s1-i18n-1214：!7394 已合，但有 1 个未跟踪文件，已备份，闲置不到 2 天，暂不删。
- skin-reframe-20261214：没有 sha=HEAD 的 MR，闲置 0.5 天。
- xmas-cannon-nikke-df-20261212：!7210 还开着，有活跃会话占用。
- 非登记项：`D:\X3Worktrees\checkin10-route-20261211`（9.47G），不碰。

<sub>exit=0 用时 140s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 02:12（正式）
**三盘余量**：C 7.9G（黄）/ D 12.4G（黄）/ E 11.2G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：s1-i18n-1214（1.07G，!7394 merged）。这次跳过了，因为同样内容已备份过，位置 `E:\wt_backup_20261214\s1-i18n-1214`。只备份没删。
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 个候选的 `move_ok` 都是 false）
**待确认（5 条）**：
1. D:\X3Worktrees\monster-monopoly-df-20261125 ｜ 3.32G ｜ 干净，!7040 和 !6206 已合并，闲置 3.0 天。HEAD（fb2892ad503）没有对应的 MR，所以五条件没过 ｜ 建议：到 MR 页面确认 HEAD 的提交已经进了 dev_festival，没丢东西就 remove。这是 D 盘最大的一块可回收空间。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201 和 R2 ｜ 2.11G + 6.85G ｜ 闲置 3.7 天，里面有目录链接（R1 有 24 个，R2 有 1 个），不能自动搬 ｜ 建议：人工拆链接后搬到 E，或者确认不要了就删。合计约 9G，D 盘回收潜力最大。
3. E:\X3Worktrees\s1-i18n-1214 ｜ 1.07G ｜ !7394 已合并，只剩 1 个未跟踪的 `S1_i18n_清单.md`（已备份）。闲置 0.5 天，没到 2 天 ｜ 建议：用不着这份清单就 remove，可以等闲置满 2 天后自动处理。
4. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：自定义上限 16~24G，重启后能回收 10~18G。三盘都是黄灯，这条最值得做。
5. C 盘（7.9G，离红线 5G 不远）：`C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 20 天，detached、无 MR、有 7 个未提交改动）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（几乎为空，闲置 21 天，有 5 个未提交改动）。另有 `NIKKE参考录屏` 等录屏、拆帧目录约 0.35G ｜ 建议：确认不要了就 remove 这两个 worktree，录屏、拆帧目录按提示搬到 D:\KB_录屏过程稿。
**其余未满足条件的 worktree**：
- oap-lottery-deliver-20261214：16 个未提交改动加 2 个未跟踪，无 MR，闲置 7.7h
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，闲置 7.6 天
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR，闲置 7.6 天
- checkin10-route-20261211（E，9.47G）：!7083 还开着，736 个未提交改动，有活跃会话
- export-xmasfix-1214：detached，4 个未跟踪，闲置 10h
- fix-df-atlas-20261211：干净，有 !7181 closed，但 HEAD 没有对应 MR，闲置 1.6 天
- fix-df-s1-collectcard-20261214：!7445 还开着，4h 内有写入
- fix-master-w1-w2-20261214：HEAD 没有对应 MR，3.9h 内有写入
- skin-reframe-20261214：干净，无 MR，闲置 15h
- xmas-cannon-nikke-df-20261212：!7210 还开着，有活跃会话
- 非登记目录：D:\X3Worktrees\checkin10-route-20261211（9.47G），不是本套工具建的，不碰

<sub>exit=0 用时 83s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 04:13（正式）
**三盘余量**：C 8.0G（黄）/ D 9.5G（黄）/ E 7.6G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 和 `wt_archive_eligible` 均为空）
- 备份：`s1-i18n-1214`（!7394 merged，只有 1 个未跟踪文件 `S1_i18n_清单.md`）已备份过，内容相同，跳过。位置 `E:\wt_backup_20261214\s1-i18n-1214`，没有删除。
- 过程稿搬迁：无（3 项 `move_ok=false`，原因见待确认）

**待确认（5 条）**：
1. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 干净、闲置 3.1 天。scan 认为可删（!7040、!6206 已合），但 facts 里当前 HEAD fb2892ad 没有对应 MR，不满足五条件，我没动 ｜ 建议：确认 HEAD 提交已进 dev_festival 后 `git worktree remove`，可回收 3.3G（D 盘）
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 3.8 天，里面有 1 个目录链接，不自动搬 ｜ 建议：人工确认后搬 E 盘，或删已验收的录屏（D 盘 9.5G，最划算）
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 闲置 3.8 天，里面有 24 个目录链接 ｜ 建议：同上，先拆链接再搬或删
4. `E:\X3Worktrees\checkin10-route-20261211`（MR !7083 opened，9.47G，736 处未提交，有活跃会话）和 `D:\X3Worktrees\checkin10-route-20261211`（9.47G，非登记目录，同名）｜ 合计约 19G ｜ 建议：该任务收尾后，E 盘这个先备份再清；D 盘这个确认是不是重复副本，是就删（本工具不碰）
5. 系统层大项（已多次出现）｜ `E:\pagefile.sys` 约 35G，峰值约 12G，改自定义上限 16~24G 重启后回收 10~18G；`E:\x3-lfs-store` 33.65G 在写；`D:\_claude_archive` 4.4G 闲置 7 天；`D:\CodexEvidence\CollectCard_20261204` 5.31G ｜ 建议：优先处理分页文件，E 盘 7.6G 最紧

另：`D:\X3Worktrees\checkin10-route-20261211` 这类非登记目录只列不碰。C 盘 0.67G「需确认」大多是 c_media 小录屏/拆帧（建议搬 D，但 D 也紧），`C:\x3p-wt-4078-a2-runtime-1124` 等 worktree 有未提交改动且无 MR，需人看。

**其余未满足条件的 worktree**：
- oap-lottery-deliver-20261214：未提交 16 个，无 MR，闲置 0.4 天
- w1-wheel-layout-01a24e80：detached，未提交 2 个，无 MR
- xmas-w1-qa-text-20261207：detached，未提交 4 个，无 MR
- export-xmasfix-1214：detached，未跟踪 4 项（export.log）
- fix-df-atlas-20261211：干净，HEAD 无对应 MR（scan 显示 !7181 closed），闲置 1.7 天
- fix-df-s1-collectcard-20261214：MR !7445 还开着
- fix-master-w1-w2-20261214：MR 还开着，5.9 小时前有写入
- s1-i18n-1214：有 1 个未跟踪文件，已备份，闲置不足 2 天，暂不删
- skin-reframe-20261214：干净，无 MR，闲置 0.7 天
- xmas-cannon-nikke-df-20261212：MR !7210 还开着，刚有写入，有活跃会话
- checkin10-route-20261211（E）：MR 还开着，736 处未提交，有活跃会话保护

<sub>exit=0 用时 122s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 06:12（正式）
**三盘余量**：C 7.6G（黄）/ D 12.1G（黄）/ E 9.9G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`E:\X3Worktrees\s1-i18n-1214`（1.07G，!7394 merged，仅有 1 个未跟踪文件 S1_i18n_清单.md）已在 `E:\wt_backup_20261214\s1-i18n-1214` 备份过，内容相同，本次跳过。只备份没删。
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无，三项 `move_ok` 均为 false（见下）
- 共享 Unity：空闲，桥接不通。`x3_unity_lease status` 返回 exit 3（环境异常），原因是主仓 git status 比基线多 71 条。

**待确认（5 条）**
1. `E:\X3Worktrees\s1-i18n-1214` ｜ 1.07G ｜ MR !7394 已合并，仅剩未跟踪的 S1_i18n_清单.md，已备份 ｜ 建议：确认清单文件不要了就 remove。闲置满 2 天后会自动处理。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 3.8 天，内含 1 个目录链接，不自动搬 ｜ 建议：人工确认链接指向后搬到 E，或直接清理。搬 E 前要注意 E 只剩 9.9G。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 闲置 3.8 天，内含 24 个目录链接 ｜ 建议：同上，人工确认。
4. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached、无 MR、闲置 20.5 天，有 7 个未提交改动 ｜ 建议：C 盘 7.6G 已是黄灯。确认改动不要后 remove。`C:\x3p-wt-mecha-preview-l10n-6a7`（0.00G，闲置 21.7 天，无 MR，有 5 个暂存改动）可一并处理。
5. `E:\pagefile.sys`（约 35G，峰值只用约 12G） ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。这是三盘同黄的根本解法。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.32G）：HEAD 没有对应的 MR。其他 4 条件满足，闲置 3.1 天，不到 7 天。
- oap-lottery-deliver-20261214（1.55G）：16 个未提交改动 + 2 个未跟踪，没有 MR，闲置 0.5 天。
- w1-wheel-layout-01a24e80、xmas-w1-qa-text-20261207：detached，有未提交改动，没有 MR。
- checkin10-route-20261211（9.47G）：736 个未提交改动，!7083 还开着，有活跃会话占用。
- export-xmasfix-1214：detached，有 4 个未跟踪文件，没有 MR。
- fix-df-atlas-20261211：干净，闲置 1.8 天。facts 里没有匹配 HEAD 的 MR（scan 显示 !7181 已关，但 HEAD 对不上）。
- fix-df-s1-collectcard-20261214：!7445 还开着。
- fix-master-w1-w2-20261214：HEAD 没有对应的 MR（scan 显示有开着的 !7446）。
- skin-reframe-20261214：HEAD 没有对应的 MR，闲置 0.8 天。
- xmas-cannon-nikke-df-20261212：!7210 还开着，0.3 小时前有写入，有活跃会话占用。
- 非登记目录（不碰）：`D:\X3Worktrees\checkin10-route-20261211`（9.47G）。

<sub>exit=0 用时 116s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 08:13（正式）
**三盘余量**：C 7.4G（黄）/ D 11.9G（黄）/ E 9.3G（黄）。三盘都低于 15G，没有红灯。

**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，五条件全满足的一个都没有。
- 备份：`s1-i18n-1214`（1.07G，!7394 merged）。只有 1 个未跟踪文件 `S1_i18n_清单.md`，之前已备份过（`E:\wt_backup_20261214\s1-i18n-1214`），内容相同所以跳过。只备份不删。
- 备份后删除：无，`wt_archive_eligible` 为空。
- 过程稿搬迁：无，3 个候选都是 `move_ok=false`（见待确认 3、4）。

**待确认（5 条）**：
1. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached，没提过 MR，7 个未提交改动 + 2 个未跟踪，闲置 20.6 天 ｜ 建议：确认改动没用后 remove。同类还有 `C:\x3p-wt-mecha-preview-l10n-6a7`（几乎 0G，没提过 MR，5 个已暂存改动，闲置 21.8 天）。
2. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ !7040、!6206 都已合并，但 HEAD `fb2892a` 不是任何 MR 的 sha，可能有 MR 之后的提交。工作区干净，闲置 3.2 天 ｜ 建议：确认这些提交已推送或已无用后 remove，D 盘能回收 3.3G。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201`（2.11G）和 `_R2_20261201`（6.85G）｜共 8.96G ｜ 闲置 3.9 天，里面有目录链接（R1 有 24 个，R2 有 1 个），不能自动搬 ｜ 建议：人工拆链接后搬到 E，或确认不要后删，这是 D 盘最大的可回收项。
4. `D:\KB_录屏过程稿\checkin10_20261211` ｜ 0.46G ｜ 活跃会话 1dd299a2 提到它，不能搬 ｜ 建议：该会话结束后再搬。
5. 系统层：`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G ｜ 建议：改成自定义上限 16~24G 并重启，可回收 10~18G。C 盘的 KB 录屏/拆帧目录合计约 0.4G，可搬到 D，但量小。

另外，`E:\wt_backup_20261201`、`E:\wt_backup_20261202`、`E:\wt_backup_20261208` 都在 0.05G 以下，不用处理。

**其余未满足条件的 worktree**：
- `oap-lottery-deliver-20261214`：16 个未提交改动 + 2 个未跟踪，没有 MR，闲置 0.6 天
- `w1-wheel-layout-01a24e80`：detached，2 个改动，没有 MR，闲置 7.9 天
- `xmas-w1-qa-text-20261207`：detached，4 个改动，没有 MR，闲置 7.9 天
- `checkin10-route-20261211`（E，9.47G）：!7083 还开着，736 个改动，有活跃会话保护
- `export-xmasfix-1214`：detached，4 个未跟踪，闲置 0.7 天
- `fix-df-atlas-20261211`：干净，HEAD 没有对应 MR，闲置 1.8 天
- `fix-df-s1-collectcard-20261214`：!7445 还开着
- `fix-master-w1-w2-20261214`：HEAD 没有对应 MR（scan 里看到 !7446 还开着）
- `skin-reframe-20261214`：干净，没提过 MR，闲置 0.9 天
- `xmas-cannon-nikke-df-20261212`：!7210 还开着，1.6 小时前有写入，有活跃会话保护
- 非登记目录：`D:\X3Worktrees\checkin10-route-20261211`（9.47G），不是本套工具建的，不碰
- 共享 Unity 被 XmasCannon-AgyR4 占用 1h20m，正在运行，不动

<sub>exit=0 用时 118s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 10:13（正式）
**三盘余量**：C 7.1G（黄）/ D 11.9G（黄）/ E 9.3G（黄）。三盘都低于 15G，没有红灯。

**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，没有同时满足五条件的。
- 备份：`s1-i18n-1214`（1.07G，!7394 已合并，仅 1 个未跟踪文件）。内容之前已备份过，本次跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。按规则只备份不删，已列入待确认。
- 备份后删除：无。`wt_archive_eligible` 为空。
- 过程稿搬迁：无。3 个候选 `move_ok` 都是 false，原因见待确认第 4 条。

**待确认（5 条）**：
1. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 后重启，可回收 10~18G。这是 E 盘最大的一块回收空间。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` 和 `…_R1_20261201` ｜ 6.85G 和 2.11G ｜ 已闲置 4 天，但里面有目录链接（R2 有 1 个，R1 有 24 个），不能自动搬 ｜ 建议：人工确认链接后搬到 E 盘。搬完 D 盘约多 9G，但 E 盘只剩 9.3G，会低于 15G 保留线，需要先腾 E 盘或选择性搬。
3. `D:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ 不是 git worktree 登记项，不是本套工具建的，我不碰。它与 E 盘同名 worktree（!7083 仍开着）疑似重复 ｜ 建议：确认是不是旧副本，是的话手动清理。
4. `C:\x3p-wt-4078-a2-runtime-1124` 和 `C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 0.27G 和约 0G ｜ 都闲置 20 天以上、无 MR。前者 detached，有 7 个未提交和 2 个未跟踪；后者有 5 个暂存文件 ｜ 建议：确认没用后备份并 remove，C 盘只剩 7.1G，释放一点是一点。
5. `E:\wt_backup_20261201`、`E:\wt_backup_20261202`、`E:\wt_backup_20261208` ｜ 合计约 0.05G ｜ 旧备份，闲置 6.7~13 天，我不自动删 ｜ 建议：确认已无需回查后删除。体积小，优先级低。

另外，扫描「可直接删」里有 `D:\X3Worktrees\monster-monopoly-df-20261125`（3.32G，!7040、!6206 已合并，闲置 3.3 天）。facts 的五条件要求 HEAD 等于某个已合 MR 的 sha，它不满足，所以我没动，交给每小时的 ClaudeDiskCleanup。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：HEAD 没有对应 MR（见上）
- oap-lottery-deliver-20261214：16 个未提交、2 个未跟踪，无 MR
- w1-wheel-layout-01a24e80：detached，2 个未提交，无 MR
- xmas-w1-qa-text-20261207：detached，4 个未提交，无 MR
- checkin10-route-20261211（E）：736 个未提交，!7083 仍开着，有活跃会话保护
- export-xmasfix-1214：detached，4 个未跟踪，无 MR
- fix-df-atlas-20261211：干净，HEAD 无对应 MR，闲置 1.9 天
- fix-df-s1-collectcard-20261214：!7445 仍开着
- fix-master-w1-w2-20261214：HEAD 无对应 MR，闲置 0.5 天
- s1-i18n-1214：有 1 个未跟踪文件，闲置 0.8 天，不满足 2 天
- skin-reframe-20261214：干净，无 MR，闲置 1 天
- xmas-cannon-nikke-df-20261212：!7210 仍开着，3.6 小时内有写入，有活跃会话保护

<sub>exit=0 用时 116s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 12:12（正式）
**三盘余量**：C 4.3G（红）/ D 3.5G（红）/ E 9.3G（黄）

**本次自动处理**：
- 删除 worktree：fix-df-s1-collectcard-20261214（0.17G，!7445 merged，分支保留）
- 备份：s1-i18n-1214 此前已备份，本次跳过，位置 E:\wt_backup_20261214\s1-i18n-1214（只备份不删）
- 过程稿搬迁：无（3 个候选全部不可搬，见待确认）
- 备份后删除：无符合条件的

**待确认（5 条）**：
1. D:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ 不是 git 登记目录，非本工具建，闲置 25h。E 盘另有同名登记 worktree（9.47G，!7083 仍 opened，有 736 项未提交，活跃会话占用）｜ 建议：确认 D 盘这份是否为废弃副本，是则人工删除，D 盘能释放约 9.5G
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.85G ｜ 闲置 4.1 天，内含 1 个目录链接，不自动搬 ｜ 建议：人工确认链接指向后搬到 E 或删除（D 红灯，收益最大）
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201 ｜ 2.11G ｜ 闲置 4.1 天，内含 24 个目录链接，不自动搬 ｜ 建议：同上，先确认链接
4. D:\KB_录屏过程稿\checkin10_20261211 ｜ 0.46G ｜ 搬后 E 会低于 15G，未搬 ｜ 建议：E 盘先腾空间或直接确认删除
5. C 盘 4.3G、D 盘 3.5G 均红灯 ｜ 共享 Unity（XmasCannon-AgyR4）已占用 5h20m，主仓 git 状态 196 条 ｜ 建议：看 scan_latest.md 里 C 盘「需确认」大项；Unity 占用期间不要动主仓 Library

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：没有 HEAD 对应的 MR，闲置 3.4 天（3.32G）
- oap-lottery-deliver-20261214：!7508 已合并，但 0.5h 内有写入且活跃会话占用，下次再看（2.28G）
- w1-wheel-layout-01a24e80：detached，2 项未提交，无 MR
- xmas-w1-qa-text-20261207：detached，4 项未提交，无 MR
- checkin10-route-20261211（E）：!7083 opened，736 项未提交，活跃会话占用
- export-xmasfix-1214：detached，4 项未跟踪，无 MR（0.99G）
- fix-df-atlas-20261211：干净但无 HEAD 对应 MR，闲置 2 天
- fix-master-w1-w2-20261214：干净，无 HEAD 对应 MR
- s1-i18n-1214：!7394 已合并，有 1 个未跟踪文件（S1_i18n_清单.md），已备份，等人拍板（1.07G）
- skin-reframe-20261214：干净，无 HEAD 对应 MR，闲置 1 天
- xmas-cannon-nikke-df-20261212：!7210 opened，活跃会话占用（1.51G）

<sub>exit=0 用时 84s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 14:13（正式）
**三盘余量**：C 4.5G（红）/ D 3.5G（红）/ E 8.7G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，五条件无一项全满足）
- 备份：s1-i18n-1214（1.07G，!7394 merged，有 1 个未跟踪文件 S1_i18n_清单.md）。内容与上次相同，已备份在 `E:\wt_backup_20261214\s1-i18n-1214`，本次跳过重复备份，没有删除
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 个候选都 `move_ok=false`）
**待确认（6 条）**：
1. D:\X3Worktrees\monster-monopoly-df-20261125 ｜ 3.32G ｜ 干净，!7040 和 !6206 已合并，闲置 3.5 天。但 HEAD fb2892ad503 没有对应的 MR sha，所以没通过条件 2。scan 把它列为「可直接删」 ｜ 建议：确认没有 HEAD 之后的未合提交，然后 remove。D 盘红灯，这项最立竿见影
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201（另有 R1_20261201） ｜ R2 6.85G，R1 2.11G ｜ 闲置 4.2 天。目录里有目录链接（R2 有 1 个，R1 有 24 个），不能自动搬 ｜ 建议：人工拆链接后搬到 E，或确认不要后删。合计约 9G，D 盘红灯，值得处理
3. E:\pagefile.sys ｜ 系统托管约 35G ｜ 峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。这是 E 盘黄灯最大的可回收项
4. C:\x3p-wt-4078-a2-runtime-1124（0.27G）、C:\x3p-wt-mecha-preview-l10n-6a7（0.00G）、D:\X3Worktrees\xmas-w1-qa-text-20261207 和 D:\X3Worktrees\w1-wheel-layout-01a24e80（均 0.00G） ｜ 都有未提交改动，且无 MR，闲置 8~22 天。其中三个是 detached HEAD（C:\x3p-wt-4078-a2-runtime-1124、xmas-w1-qa-text、w1-wheel-layout） ｜ 建议：确认改动不要后 remove，体积很小。C 盘的两个有未提交改动，先确认再处理
5. C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏 ｜ 0.20G ｜ C 盘上的录屏和拆帧，另有几个 frames 目录 ｜ 建议：用 scan 给的 move_dir 搬到 D:\KB_录屏过程稿。C 盘红灯，但可回收量合计只有约 0.4G
6. 共享 Unity：XmasCannon-AgyR4 占用 7h20m，疑似挂死（超过 6h） ｜ 建议：问问 leader 该会话是否还在用，否则释放。PID 118152 的 Unity 仍在运行，桥接探活正常，`isPlaying=True`
7. 大项备查：E:\x3-lfs-store 33.8G、E:\CodexTemp 6.99G（含 12 个链接）、E:\wt_backup_20261201（0.05G）。前两项近 2 天有写入，不动，只备查

**其余未满足条件的 worktree**：
- oap-lottery-deliver-20261214：!7508 已合并，但 2.5h 前有写入，且有活跃会话引用
- checkin10-route-20261211（E，9.47G）：!7083 还开着，736 个未提交改动，有活跃会话引用
- xmas-cannon-nikke-df-20261212：!7210 还开着，GameServer.exe 在引用
- fix-master-w1-w2-20261214：干净，但没有 sha=HEAD 的 MR，闲置只有 0.7 天
- skin-reframe-20261214：干净，无 MR，闲置 1.1 天，不满足 7 天
- export-xmasfix-1214：detached HEAD，4 个未跟踪项（export.log 等）
- s1-i18n-1214：有 1 个未跟踪文件，已备份。MR 已合并，闲置满 2 天后可走备份后删除
- D:\X3Worktrees\checkin10-route-20261211（9.47G）：不是 git worktree 登记项，不碰，只列出

<sub>exit=0 用时 122s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 16:15（正式）
**三盘余量**：C 3.5G（红）/ D 3.4G（红）/ E 10.4G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 和 `wt_archive_eligible` 都是空）
- 备份：`E:\X3Worktrees\s1-i18n-1214`（1.07G，!7394 merged，只有 1 个未跟踪文件 S1_i18n_清单.md）。内容之前已备份过，本次跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`，worktree 没删。
- 过程稿搬迁：无。3 个候选 `move_ok` 都是 false，原因见待确认第 3 条。

**待确认（5 条）**
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 4.3 天；里面有 1 个目录链接，不自动搬 ｜ 建议：人工确认链接指向后搬到 E，或直接删。R1（2.11G，24 个链接）同理。D 盘红灯，这是 D 盘最大的可动项。
2. `D:\_claude_archive` ｜ 4.60G ｜ 旧会话归档，删了查不回历史会话 ｜ 建议：确认不需要历史会话后再清，或整体搬到 E。
3. `D:\CodexEvidence\CollectCard_20261204` ｜ 5.31G ｜ Unity Hub 进程正在引用，闲置 5.1 天 ｜ 建议：关掉 Unity Hub 或确认证据已归档后清理。E 盘剩 10.4G，低于 15G 线，搬过去不行。`D:\KB_录屏过程稿\checkin10_20261211`（0.46G）因为 E 盘余量不足，也搬不了。
4. **C 盘**（3.5G，红灯）｜ 能清的零散项加起来约 0.7G：`C:\x3p-wt-4078-a2-runtime-1124` 0.27G，没提过 MR，有未提交改动，闲置 20.9 天；`C:\x3p-wt-mecha-preview-l10n-6a7` 闲置 22 天，有 staged 改动；KB 下的录屏/拆帧约 0.4G。｜ 建议：两个旧 worktree 确认改动不要后 remove；录屏/拆帧搬到 D（D 也红，所以收益有限）。C 盘根本上要靠只给建议的大项：`C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 看量；`~\.codex\sessions` 按月搬到 E。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：把上限改成 16~24G 并重启，可回收 10~18G，这是 E 盘回到绿灯最有效的办法。
- **共享 Unity**：owner=XmasCannon-AgyR4 已占用 9h20m，疑似挂死（>6h）。编辑器还在 isPlaying，不是我能动的，请确认是否释放。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（D，3.32G）：没有 MR 的 sha 等于当前 HEAD。scan 判它可直接删，由每小时的 cleanup 处理。
- oap-lottery-deliver-20261214（D，2.28G）：MR !7508 已合，但最近写入 4.5 小时前，且有活跃会话提到它。
- w1-wheel-layout-01a24e80（D）：detached，有 2 个未提交改动，没有 MR。
- xmas-w1-qa-text-20261207（D）：detached，有 4 个未提交改动，没有 MR。
- checkin10-route-20261211（E，9.47G）：!7083 还开着，736 处改动，有活跃会话提到它。
- export-xmasfix-1214（E）：detached，4 个未跟踪文件，闲置 1 天。
- fix-master-w1-w2-20261214（E）：没有 MR 的 sha 等于 HEAD，闲置 0.7 天。
- s1-i18n-1214（E）：有 1 个未跟踪文件，已备份，闲置不足 2 天，暂不删。
- skin-reframe-20261214（E）：没提过 MR，闲置 1.2 天。
- xmas-cannon-nikke-df-20261212（E）：!7210 还开着，有活跃会话提到它。
- 非登记目录（只列，不碰）：`D:\X3Worktrees\checkin10-route-20261211`，9.47G。

<sub>exit=0 用时 219s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 18:13（正式）
**三盘余量**：C 6.9G（黄）/ D 3.3G（红）/ E 4.9G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，`wt_archive_eligible` 为空）
- 备份：`E:\X3Worktrees\s1-i18n-1214`（1.07G，!7394 merged，只有 1 个未跟踪文件 S1_i18n_清单.md）。内容与上次备份相同，已跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。本次没删 worktree，等人拍板。
- 过程稿搬迁：无。3 个候选的 `move_ok` 都是 false，原因见下。

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 4.3 天，含 1 个目录链接，不自动搬 ｜ 建议：人工确认链接指向后搬到 E。但 E 只剩 4.9G，搬不了。建议同时在 E 腾空间，或确认该录屏是否已用完，用完就直接清。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201` ｜ 2.11G ｜ 闲置 4.3 天，含 24 个目录链接，不自动搬 ｜ 建议：同上，先确认链接再处理。
3. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 干净，闲置 3.6 天，分支 feature/monster-monopoly-df-20261125。MR !7040 和 !6206 已合并，但 HEAD fb2892ad503 不等于这两个 MR 的 sha，五条件第 2 条不满足，我没删。scan 把它列为「可直接删」，ClaudeDiskCleanup 的规则可能会处理它 ｜ 建议：确认 HEAD 后没有新提交后，手动 `wt-remove`，D 盘可回收 3.3G。
4. `E:\X3Worktrees\s1-i18n-1214` ｜ 1.07G ｜ MR 已合并，已有备份，只多 1 个未跟踪清单文件 ｜ 建议：确认该清单不再需要后 remove，可回收 1G。
5. E 盘大项：`E:\x3-lfs-store` 33.8G、`E:\CodexTemp` 7.9G（含 8 个 junction）、`E:\pagefile.sys` 约 35G，系统托管，峰值只用约 12G ｜ 建议：改分页文件上限为 16~24G 后重启，可回收 10~18G。这是 E 盘最大的一块可回收空间。

**其余未满足条件的 worktree**：
- oap-lottery-deliver-20261214（2.28G）：MR !7508 已合并，但活跃会话 30a2a85f 在使用，被保护
- checkin10-route-20261211（E，9.47G）：736 个未提交改动，!7083 还开着，有活跃会话
- xmas-cannon-nikke-df-20261212：!7210 还开着，刚写入，有活跃会话
- export-xmasfix-1214：游离 HEAD（detached），有 4 个未跟踪文件，闲置 1.1 天
- skin-reframe-20261214：无 MR，闲置 1.3 天
- fix-master-w1-w2-20261214：HEAD 没有对应的 MR sha，闲置 0.8 天
- w1-wheel-layout-01a24e80 / xmas-w1-qa-text-20261207（D）：游离 HEAD，有未提交改动，闲置 8 天，不满足备份后删除条件
- 非登记目录 `D:\X3Worktrees\checkin10-route-20261211`（9.47G）：不是本套工具建的，不碰

**其他**：共享 Unity 被 XmasCannon-AgyR4 占用 1h09m，桥接端口不通，Unity 编辑器进程还在。

<sub>exit=0 用时 135s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 20:15（正式）
**三盘余量**：C 3.4G（红）/ D 3.3G（红）/ E 5.9G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：s1-i18n-1214（1.07G，!7394 merged，仅 1 个未跟踪文件 S1_i18n_清单.md）。内容与之前的备份相同，已跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。只备份没删。
- 带备份删除：无。`wt_archive_eligible` 为空。
- 过程稿搬迁：无。3 个候选的 `move_ok` 都是 false。

**待确认（6 条）**：
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.85G ｜ 闲置 4.4 天，含 1 个目录链接，不自动搬 ｜ 建议：人工拆链接后搬到 E，或直接删。D 盘红灯，这是最大一项。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201 ｜ 2.11G ｜ 闲置 4.4 天，含 24 个目录链接，不自动搬 ｜ 建议：同上，确认链接指向后处理。
3. D:\X3Worktrees\monster-monopoly-df-20261125 ｜ 3.32G ｜ 干净，闲置 3.7 天。scan 判「可直接删」，但 facts 里没有 sha=HEAD 的 MR（!7040、!6206 已合，HEAD 为后续提交）｜ 建议：确认 fb2892ad503 的提交已推或已合后 remove。这一项能直接把 D 盘提到约 6.6G。
4. E 盘余量 5.9G ｜ 过程稿 checkin10_20261211（0.46G）搬 E 后会低于 15G，所以没搬 ｜ 建议：E 盘需要先腾空间。E:\pagefile.sys 系统托管约 35G，峰值只用约 12G，改自定义上限 16~24G 并重启，可回收 10~18G。
5. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 7 个未提交改动，无 MR，闲置 21 天，detached ｜ 建议：确认无用后备份并 remove。C:\x3p-wt-mecha-preview-l10n-6a7（0.00G，5 个暂存改动，闲置 22 天）同理。
6. C 盘 KB 下的录屏和拆帧目录，合计约 0.4G ｜ 主要是 `打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏`（0.20G）和 `P2原版录屏`（0.05G）｜ 建议：按 scan 建议搬到 D:\KB_录屏过程稿。但 D 盘也是红灯，要等第 1、3 项处理后再搬。

另外，E:\wt_backup_20261201、E:\wt_backup_20261202、E:\wt_backup_20261208 三个旧备份目录合计约 0.05G，没有释放空间的意义。

**其余未满足条件的 worktree**：
- oap-lottery-deliver-20261214：!7508 已合，被活跃会话 30a2a85f 保护
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR
- checkin10-route-20261211（E，9.47G）：!7083 还开着，736 个改动，会话 1dd299a2 保护
- export-xmasfix-1214：detached，4 个未跟踪文件（export.log 等）
- fix-master-w1-w2-20261214：干净，但没有 sha=HEAD 的 MR（!7446 已合 master），闲置 0.9 天
- s1-i18n-1214：!7394 已合，有 1 个未跟踪文件，已备份，闲置 1.2 天，不满足 5 条件
- skin-reframe-20261214：干净，无 MR，闲置 1.4 天
- xmas-cannon-nikke-df-20261212：!7210 还开着，0.4 小时前有写入，会话 1dd299a2 保护

非登记目录：D:\X3Worktrees\checkin10-route-20261211（9.47G），不是本套工具建的，不碰。

<sub>exit=0 用时 244s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-15 22:15（正式）
**三盘余量**：C 4.4G（红）/ D 5.6G（黄，刚从 3.3G 回升）/ E 4.0G（红）
**本次自动处理**：
- 删除 worktree：oap-lottery-deliver-20261214（2.28G，!7508 merged，分支保留）。D 盘 3.3G → 5.6G。
- 备份：s1-i18n-1214 的备份已存在（E:\wt_backup_20261214\s1-i18n-1214），本次跳过。该 worktree 只有 1 个未跟踪文件 S1_i18n_清单.md，没有删。
- 过程稿搬迁：无。3 项都 move_ok=false。
- 自动归档删除：无符合条件的。

**待确认（5 条）**：
1. D:\X3Worktrees\monster-monopoly-df-20261125 ｜ 3.32G ｜ scan 判定可直接删：!7040 和 !6206 已合，工作区干净，闲置 3.8 天。但 facts 里 HEAD 没有对应 MR，所以五条件不过，我没删。 ｜ 建议：确认 HEAD 没有未推提交后手动 remove。这是 D 盘最大的一块可回收空间。
2. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘 4.0G 已是红灯。 ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。这是 E 盘最快的解法。
3. E:\wt_backup_20261201 / 20261202 / 20261208 ｜ 合计约 0.05G ｜ 旧备份，闲置 7~13 天。 ｜ 建议：体量很小，不是解法，保留即可。
4. C 盘录屏/拆帧（P2_节日有效ARPC takes、打飞艇 NIKKE参考录屏 等）｜ 约 1.2G ｜ 在 C 盘上的录屏和拆帧图。 ｜ 建议：搬到 D:\KB_录屏过程稿。注意 takes 目录正在写入，要等任务结束再搬。
5. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1/R2_20261201 ｜ 2.11G + 6.85G ｜ 闲置 4.5 天，里面有目录链接，不能自动搬。 ｜ 建议：确认已无用后，由人手动拆链接并删除或搬走。R2 一项就有 6.85G。

**其余未满足条件的 worktree**：
- checkin10-route-20261211（E，9.47G）：未提交改动 736 个，!7083 还开着，有会话在用。
- D:\X3Worktrees\checkin10-route-20261211（9.47G）：未登记的目录，不是本套工具建的，不碰。
- xmas-cannon-nikke-df-20261212：!7210 还开着，0.1 小时前有写入。
- xmas-cannon-numeric-20261215：无 MR，今天的日期，在保护期内。
- s1-i18n-1214：有 1 个未跟踪文件，MR 已合，闲置 1.3 天，没到 2 天。
- export-xmasfix-1214：detached HEAD，有未跟踪文件 export.log，无 MR。
- skin-reframe-20261214 / fix-master-w1-w2-20261214：干净，但 HEAD 没有对应 MR，闲置 1.0~1.5 天。
- w1-wheel-layout-01a24e80 / xmas-w1-qa-text-20261207：detached HEAD，有未提交改动，无 MR。

注：共享 Unity 目前被 HRMar-2215-f83c 占用，没有动它。

<sub>exit=0 用时 190s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
