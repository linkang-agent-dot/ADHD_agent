
---
# 磁盘监控 12-11 00:12（正式）
**三盘余量**：C 16.2G（绿）/ D 11.3G（黄）/ E 34.2G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选被拒，见待确认第 1 条）

**待确认（5 条）**
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9.2 天，但里面有 1 个目录链接，不能自动搬（`move_ok=false`）｜ 建议：人工看过链接指向后手动搬到 E 盘。E 现有 34.2G，搬完仍高于 15G。这是让 D 盘脱离黄灯最直接的一步。
2. `D:\CodexTemp` 7.20G ＋ `D:\CodexEvidence\*`（CollectCard_20261204 5.31G、AutoCleanupRecovery 2.30G、S1-R16 2.12G、s1_xmas_r17 1.01G）｜ 合计约 18G ｜ 都是近 2 天有写入，被判「保留」｜ 建议：各窗口收工后，把已验收的证据目录搬到 E 盘或清掉。
3. `D:\_claude_archive` ｜ 4.08G ｜ 旧会话归档，闲置 7.1 天 ｜ 建议：删了就查不回历史会话，如无需要可搬到 E 盘。
4. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.29G ｜ 有 94 个未提交改动。!7040、!6206 已合并，但 HEAD 没有对应 MR，闲置 3.8 小时，且被活跃会话 agent-ab 保护 ｜ 建议：等该会话收工后，确认改动是否还要。要的话走 `wt-backup`，不要的话再 `wt-archive-remove`。
5. 闲置 3.5 天的脏 worktree：`xmas-w1-qa-20261207`（21 个改动）、`xmas-w1-skin-qa-20261207`（8 个）、`xmas-uitape-optimization-20261207`（7 个）、`xmas-w1-qa-text-20261207`、`w1-wheel-layout-01a24e80`（均 detached）｜ 合计约 0.4G，占不了多少空间 ｜ 建议：这几个都没有 MR，满 7 天会自动进入备份后删除，现在不用处理。

**其余未满足条件的 worktree**（均在 D:\X3Worktrees）：
- card-expire-mail-df-20261207：!6722 还开着
- fletcher-ladder-20261210：!7044 还开着，近期有写入，会话 agent-a6 保护
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-monopoly-p2p3-20261210：!7038 还开着，近期有写入，会话 agent-a7 保护
- xmas-s1-collectcard-df-20261210：HEAD 没有对应 MR（!7022 已合并），闲置 6.5 小时
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- 另有非登记目录 `E:\X3Worktrees\mm-sim-20261201`（0.03G），不碰。
- 共享 Unity 当前空闲，桥接不通（环境提示异常，不影响本次判断）。

<sub>exit=0 用时 120s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 02:14（正式）
**三盘余量**：C 16.2G（绿）/ D 11.3G（黄）/ E 28.8G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates` 和 `wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 move_ok=false，原因见待确认第 1 条）

**待确认（5 条）**
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9.3 天，目录内有 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后搬到 E。E 现余 28.8G，搬完约 22G，仍高于 15G，是 D 盘回血最快的一项。
2. `D:\CodexTemp` ｜ 7.20G ｜ 近 2 天有写入，不能自动清 ｜ 建议：问各 Codex 窗口，没有在用的临时产物就清。
3. `D:\CodexEvidence\CollectCard_20261204`（5.31G）、`AutoCleanupRecovery`（2.30G）、`S1-R16-20261210`（2.12G）｜ 合计约 9.7G ｜ 近 2 天有写入 ｜ 建议：收口后把证据搬到 E 或删除。
4. `D:\_claude_archive` ｜ 4.08G ｜ 旧会话归档，闲置 7.2 天 ｜ 建议：搬到 E 盘，不要直接删，删了查不回历史会话。
5. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.29G ｜ 有 94 个未提交改动。!7040 和 !6206 已合并，但 HEAD 没有对应 MR，且 powershell(115872) 正在占用，最近 5.8 小时有写入 ｜ 建议：等占用结束并确认改动后，再走备份删除。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 还开着
- fletcher-ladder-20261210：!7044 还开着，5.4 小时前有写入，有活跃会话 agent-a6
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-monopoly-p2p3-20261210：!7038 还开着
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- xmas-s1-collectcard-df-20261210：HEAD 没有对应 MR，闲置 8.5 小时
- 以下 5 个有未提交改动、没有 MR、闲置 3.2~3.6 天，未满 7 天：
  - xmas-w1-qa-20261207：21 个改动
  - xmas-uitape-optimization-20261207：7 个改动
  - xmas-w1-skin-qa-20261207：8 个改动
  - w1-wheel-layout-01a24e80：2 个改动，detached HEAD
  - xmas-w1-qa-text-20261207：4 个改动，detached HEAD
- E:\X3Worktrees\checkin10-route-20261211：有改动，名字带今天日期，受保护
- 未登记目录 E:\X3Worktrees\mm-sim-20261201（0.03G）：不是本套工具建的，不碰

**备注**：共享 Unity 看板报环境异常（桥接不通，主仓 git 状态 128 条，基线 58 条）。Unity 空闲，没有编辑器进程，与磁盘无关。

<sub>exit=0 用时 144s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 04:15（正式）
**三盘余量**：C 15.9G（绿，贴线）/ D 11.3G（黄）/ E 4.0G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选均为空）
- 过程稿搬迁：无（唯一候选不满足搬迁条件，见待确认 3）

**待确认（5 条）**
1. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘已红灯（4.0G） ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。这是回收量最大的一项。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9.4 天，但里面有 1 个目录链接，不自动搬；E 盘只剩 4G，搬过去也会低于 15G ｜ 建议：先腾 E 盘，再人工拆链接后搬迁，或直接确认后删除。
3. `D:\X3Worktrees\checkin10-route-20261211` ｜ 9.23G ｜ 不是 git worktree 登记项（不是本套工具建的），大小和 E 盘登记的同名 worktree 完全一致（9.23G），可能是重复副本 ｜ 建议：确认 checkin10 窗口是否还在用，不用就手动清理。D 盘黄灯，这一项值得处理。
4. `E:\x3-lfs-store` ｜ 32.19G ｜ 近 2 天有写入，属保留项，但占了 E 盘大头 ｜ 建议：核对是否可 `git lfs prune`（先 dry-run）。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（0.00G） ｜ 在 C 盘闲置 16~17 天，有未提交改动，也没有 MR ｜ 建议：确认改动是否还要。要的话先备份，不要的话 remove。体积小，释放不了多少空间。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.29G）：未提交改动 94 个，有进程占用；!7040、!6206 已合，但 HEAD 没有对应的 MR
- xmas-s1-collectcard-df-20261210：HEAD 没有对应的 MR（!7022 已合），闲置 0.4 天
- xmas-w1-qa-20261207：未提交改动 21 个，无 MR，闲置 3.7 天
- xmas-w1-qa-text-20261207 / w1-wheel-layout-01a24e80 / xmas-w1-skin-qa-20261207：未提交改动 4/2/8 个，无 MR，闲置 3.7 天
- xmas-uitape-optimization-20261207：未提交改动 7 个，无 MR，闲置 3.3 天
- 备份后删除要求闲置满 7 天，这些都还不到
- MR 仍开着：card-expire-mail-df（!6722）、fletcher-ladder（!7044）、regatta-tc-dev（!6880）、regatta-tc-master（!6881）、xmas-coupon-packs-dev（!6976）、xmas-monopoly-p2p3（!7038）、xmas-w1-groupB-df（!6802）、xmas-w1-groupB-review-dev（!6829）
- E 盘的 checkin10-route-20261211（9.23G）：!7083 开着，名字带今天日期，正被共享 Unity 占用（codex-checkin10-r1，已占 1h05m）
- 另有 `E:\X3Worktrees\mm-sim-20261201`（0.03G）：非登记目录，只列出

**补充**：`x3_unity_lease status` 返回环境异常（桥接不通，主仓 git status 比基线多 70 条）。因为没有可执行的动作，本次没有受影响。

<sub>exit=0 用时 216s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 06:13（正式）
**三盘余量**：C 15.4G（绿，贴近 15G 线）/ D 9.2G（黄）/ E 25.5G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 9.5 天）里有 1 个目录链接，`move_ok=false`，不自动搬
- 补充：共享 Unity 看板返回 exit 3（桥接不通、主仓 git 行数 128 对基线 58），Unity 空闲。这不影响本次磁盘处理。

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ D 盘黄灯的最大可回收项，闲置 9.5 天，含 1 个目录链接所以工具拒搬 ｜ 建议：人工确认链接指向后，拆链接再搬到 E:\KB_录屏过程稿_fromD，或直接确认可删
2. `D:\CodexTemp` 7.20G ／ `D:\CodexEvidence\CollectCard_20261204` 5.31G ／ `D:\CodexEvidence\AutoCleanupRecovery` 2.30G ／ `D:\CodexEvidence\S1-R16-20261210` 2.12G ｜ 合计约 17G，都在 D 盘，近 2 天有写入所以自动清理没碰 ｜ 建议：相关任务收工后，把这几项搬到 E 盘（E 剩 25.5G，搬后需保持 ≥15G）或清掉
3. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.29G ｜ !7040 和 !6206 都已 merged，但仍有 94 个未提交改动，且 powershell(115872) 占用 ｜ 建议：确认改动无用后，在进程退出时走备份删除
4. `D:\_claude_archive` ｜ 4.08G ｜ 旧会话归档，删了就查不回历史会话 ｜ 建议：先搬到 E 盘，不要直接删
5. `D:\X3Worktrees` 下 4 个旧 worktree：xmas-w1-qa-20261207（0.37G，21 处改动）、xmas-uitape-optimization-20261207（7 处）、w1-wheel-layout-01a24e80（2 处）、xmas-w1-qa-text-20261207（4 处）、xmas-w1-skin-qa-20261207（8 处）｜ 合计约 0.4G，都无 MR、闲置 3.8 天 ｜ 建议：占空间很小，到 7 天后会自动进「备份后删除」，不用现在处理。C 盘 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 16.5 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 17.7 天）也有未提交改动，建议确认后 remove

另有只给建议的大项：`E:\pagefile.sys` 系统托管约 35G，可改上限回收 10~18G；`D:\UGit\x2client` 做 `git lfs prune` 约可回收 3~4G。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 opened
- fletcher-ladder-20261210：!7044 opened
- regatta-tc-dev-20261208：!6880 opened
- regatta-tc-master-20261208：!6881 opened
- xmas-coupon-packs-dev-20261209：!6976 opened
- xmas-monopoly-p2p3-20261210：!7038 opened
- xmas-w1-groupB-df-20261207：!6802 opened
- xmas-w1-groupB-review-dev-20261208：!6829 opened
- xmas-s1-collectcard-df-20261210：HEAD 没有对应 MR（工作区干净，闲置 0.5 天）
- E:\X3Worktrees\checkin10-route-20261211：8.81G，!7083 opened，649 个改动，带今天日期受保护
- 非登记目录（只列不碰）：`D:\X3Worktrees\checkin10-route-20261211`（8.81G）、`E:\X3Worktrees\mm-sim-20261201`（0.03G）

<sub>exit=0 用时 129s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 08:12（正式）
**三盘余量**：C 14.8G（黄）/ D 9.0G（黄）/ E 25.5G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选因含目录链接而不能自动搬）
**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9.5 天，目录里有 1 个目录链接，不能自动搬。D 盘只剩 9.0G，是 D 盘最大的可动项 ｜ 建议：人工确认链接指向后，搬到 E 盘 `KB_录屏过程稿_fromD`。搬完 E 盘约剩 18.7G（高于 15G 线）。
2. `D:\_claude_archive` ｜ 4.21G ｜ 旧会话归档，闲置 7 天 ｜ 建议：D 盘红线前可考虑搬到 E 盘。删了就查不回历史会话，不建议直接删。
3. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` ｜ 0.20G ｜ C 盘录屏，18 个视频 ｜ 建议：搬到 D 盘 `KB_录屏过程稿`。C 盘刚好在 15G 线下，可以缓一缓。但 D 盘也紧，更适合搬到 E 盘。
4. `D:\X3Worktrees\checkin10-route-20261211` ｜ 8.81G ｜ 不是登记的 worktree（非本套工具建的）。E 盘同名目录是登记 worktree，也是 8.81G，!7083 还开着，今天日期受保护 ｜ 建议：问一下 owner。D 盘这份是不是和 E 盘重复？如果是残留，删掉能给 D 盘腾约 8.8G。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 16.6 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（0.00G，闲置 17.8 天）｜ 都有未提交改动、没有 MR ｜ 建议：确认改动是否还要。不要就备份后 remove。体积小，对余量帮助不大。
**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 还开着
- fletcher-ladder-20261210：!7044 还开着
- monster-monopoly-df-20261125：有 94 个未提交改动，且被 powershell(115872) 占用
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，闲置 3.9 天
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-monopoly-p2p3-20261210：!7038 还开着
- xmas-s1-collectcard-df-20261210：没有 sha 等于 HEAD 的 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，闲置 3.5 天
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
（另有 xmas-w1-qa-20261207、xmas-w1-qa-text-20261207、xmas-w1-skin-qa-20261207、E 盘 checkin10-route-20261211，也都因未提交改动或 MR 未关而不满足）
**备注**：`E:\P2` 按用户要求不碰。非登记目录 `E:\X3Worktrees\mm-sim-20261201`（0.03G）只列出，不处理。共享 Unity 状态检查显示异常：桥接不通，登记状态为空闲，主仓 git 条目比基线多 70 条。

<sub>exit=0 用时 91s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 10:15（正式）
**三盘余量**：C 14.4G（黄）/ D 8.9G（黄）/ E 25.5G（绿）

**本次自动处理**：
- 删除 worktree：card-expire-mail-df-20261207（0.41G，!6722 closed，分支保留）。D 盘 8.5G→8.9G。
- 备份：无（`wt_backup_candidates` 和 `wt_archive_eligible` 都为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 9.6 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。

**待确认（6 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9.6 天，含目录链接，工具不搬 ｜ 建议：D 盘只剩 8.9G，这是回收最大的一项。确认不再用后，先手动拆掉那个链接，再搬到 E 盘（E 当前 25.5G，搬完仍高于 15G）。
2. `D:\CodexTemp` ｜ 7.20G ｜ 12-10 18:04 有写入，属 agent 过程目录 ｜ 建议：问清谁在用，没人用就清。D:\CodexEvidence 下还有约 13G（CollectCard_20261204 5.31G、AutoCleanupRecovery 2.30G、S1-R16 2.12G、Checkin10-spill 2.11G 等），也可以一起清。
3. `D:\_claude_archive` ｜ 4.21G ｜ 旧会话归档，只做了归档，没到 30 天 ｜ 建议：D 盘紧张时可搬到 E 盘，不要直接删，删了查不回历史会话。
4. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 16.7 天，无 MR，7 处未提交 + 2 个未跟踪，detached）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（17.8 天，无 MR，5 处未提交） ｜ 共约 0.3G ｜ 都不是 D/E 的 worktree，工具不自动处理 ｜ 建议：确认改动已无用后，再手动 `git worktree remove`。
5. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209` 下的 NIKKE参考录屏（0.20G）和 P2原版录屏（约 0.10G）；另有 3 个 `X3_节日持续付费含金量_r5a…` 下的 frames 目录，共约 0.04G ｜ 合计约 0.34G ｜ C 盘只剩 14.4G，已低于 15G ｜ 建议：搬到 `D:\KB_录屏过程稿\…` 同路径。
6. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后能回收 10~18G。

**其余未满足条件的 worktree**：
- fletcher-ladder-20261210：!7044 还开着，且活跃会话 agent-a6 在用
- monster-monopoly-df-20261125：HEAD 没有对应 MR，0.4h 前有写入，powershell(115872) 正在占用
- xmas-s1-collectcard-df-20261210：HEAD 没有对应 MR，16.5h 前有写入
- regatta-tc-dev-20261208（!6880）、regatta-tc-master-20261208（!6881）、xmas-coupon-packs-dev-20261209（!6976）、xmas-monopoly-p2p3-20261210（!7038）、xmas-w1-groupB-df-20261207（!6802）、xmas-w1-groupB-review-dev-20261208（!6829）：MR 都还开着
- xmas-w1-qa-20261207（21 处未提交）、xmas-uitape-optimization-20261207（7 处）、xmas-w1-skin-qa-20261207（8 处）、xmas-w1-qa-text-20261207（4 处，detached）、w1-wheel-layout-01a24e80（2 处，detached）：都有未提交改动，无 MR，闲置 3.6~3.9 天，没到 7 天，不能备份后删除
- E:\X3Worktrees\checkin10-route-20261211：649 处未提交，!7083 还开着，带今天日期，在保护期内
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（8.81G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

**补充**：共享 Unity 空闲，Unity 进程为 0，桥接不通，`status` 返回 environment anomaly，但不影响本次处理。

<sub>exit=0 用时 256s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 12:15（正式）
**三盘余量**：C 11.8G（黄）/ D 11.0G（黄）/ E 22.0G（绿）
**本次自动处理**：
- 删除 worktree：fletcher-ladder-20261210（0.94G，!7044 merged，分支保留）
- 删除 worktree：xmas-monopoly-p2p3-20261210（1.0G，!7038 closed，分支保留）
- 备份：无（没有备份候选）。备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 因含目录链接，没有自动搬）

**待确认（4 条）**：
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 9.7 天，目录里有 1 个目录链接，不能自动搬 ｜ 建议：D 盘只剩 11G，请确认链接指向后手动搬到 E 盘。搬完 E 会剩约 15G，刚好踩线。
2. D:\_claude_archive ｜ 4.21G ｜ 旧会话归档，闲置 7.1 天 ｜ 建议：删了就查不回历史会话。如果不需要回看，这是 D 盘最大的可腾空间项。
3. C:\x3p-wt-4078-a2-runtime-1124 和 C:\x3p-wt-mecha-preview-l10n-6a7 ｜ 0.27G / ~0G ｜ 闲置 16.7 / 17.9 天，有未提交改动，无 MR ｜ 建议：C 盘只有 11.8G，看改动还要不要，不要就备份后 remove。
4. C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏 等 C 盘录屏目录 ｜ 0.20G + 0.05G + 若干零碎 ｜ 录屏和拆帧放在 C 盘 ｜ 建议：按 scan 建议搬到 D:\KB_录屏过程稿 同路径（但 D 盘也偏紧，可考虑直接搬 E）。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.32G）：没有 sha=HEAD 的 MR，2.3h 内有写入，有 powershell 进程占用
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- xmas-hide-elysia-104010-20261211：MR !7118 还开着，今天日期保护，0.6h 内有写入
- xmas-s1-collectcard-df-20261210（1.83G）：!7115 已合，但 0.9h 内有写入，今天日期保护
- checkin10-route-20261211（E 盘，8.96G）：!7083 还开着，736 项未提交改动，0.1h 内有写入
- xmas-uitape-optimization-20261207：7 项未提交改动，无 MR，闲置 3.6 天，还没到 7 天
- xmas-w1-qa-20261207：21 项未提交改动，无 MR，有活跃会话占用
- xmas-w1-qa-text-20261207：detached HEAD，4 项未提交改动，无 MR
- w1-wheel-layout-01a24e80：detached HEAD，2 项未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 项未提交改动，无 MR，闲置 4.0 天
- 非登记目录（只列不碰）：D:\X3Worktrees\checkin10-route-20261211（8.96G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

<sub>exit=0 用时 177s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 14:15（正式）
**三盘余量**：C 10.6G（黄）/ D 10.1G（黄）/ E 14.8G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 9.8 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。
- 备注：共享 Unity 被 codex-checkin10-r4-recheck 占用，桥接不通，主仓 git 差 +71，不影响本次动作。

**待确认（5 条）**
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9.8 天，含目录链接，工具不敢自动搬 ｜ 建议：人工拆掉链接后搬到 E，或确认不要后删。注意 E 盘搬完会接近 15G 线。
2. `D:\X3Worktrees\checkin10-route-20261211` ｜ 8.97G ｜ 不是 git worktree 登记项，工具不碰 ｜ 建议：确认它和 `E:\X3Worktrees\checkin10-route-20261211`（8.96G，!7083 opened，746 个未提交改动）是否重复。若是重复副本，D 盘这份删掉可回收约 9G。
3. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（0.00G）｜ 无 MR，分别闲置 16.8 天和 18 天，有未提交改动 ｜ 建议：确认没用后做 wt-backup 再移除。占 C 盘空间小，主要为清理残留。
4. `D:\X3Worktrees` 下 4 个闲置约 4 天、有未提交改动、无 MR 的 worktree：`xmas-uitape-optimization-20261207`（7 个改动）、`xmas-w1-qa-text-20261207`（4 个，detached）、`w1-wheel-layout-01a24e80`（2 个，detached）、`xmas-w1-skin-qa-20261207`（8 个）｜ 都不到 7 天，目前不会自动处理 ｜ 建议：确认改动已保存或不要后手动处理。其中 detached 的两个，删前需确认提交没丢。
5. `E:\wt_backup_20261201`（0.05G）、`E:\wt_backup_20261202`（0.00G）｜ 旧备份，已闲置 9 天、8.8 天 ｜ 建议：确认 worktree 不再需要后删除。体积很小，优先级低。

**其余未满足条件的 worktree**
- monster-monopoly-df-20261125：无对应 MR 的 HEAD、4.4h 内有写入、有进程占用
- xmas-coupon-packs-dev-20261209：!6976 仍开着
- xmas-hide-elysia-104010-20261211：!7118 仍开着、今天日期保护
- xmas-liuliu-skin05-aurora-deer-df-20261211：无 MR、刚写入、今天日期保护
- xmas-s1-collectcard-df-20261210：!7115 已合，但 2.9h 内有写入、今天日期保护，等稍后再看
- xmas-w1-qa-20261207：21 个未提交改动、有活跃会话引用
- checkin10-route-20261211（E）：!7083 仍开着、746 个未提交改动、今天日期保护
- 非登记目录（只列不碰）：`E:\X3Worktrees\mm-sim-20261201`（0.03G）

<sub>exit=0 用时 187s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 16:20（正式）
**三盘余量**：C 5.3G（黄，贴近红线）/ D 5.8G（黄，贴近红线）/ E 8.5G（黄）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（backup 和 archive 候选均为空）
- 过程稿搬迁：无（唯一候选 `move_ok=false`）

**待确认（5 条）**：
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 已闲置 9.9 天，但目录里有 1 个目录链接，不能自动搬 ｜ 建议：人工确认后搬到 E，或直接清理。D 盘只剩 5.8G，这项收益最大。
2. D:\X3Worktrees\checkin10-route-20261211 ｜ 8.98G ｜ 不是 git worktree 登记项，和 E:\X3Worktrees\checkin10-route-20261211 同名（后者 8.98G，有 737 处未提交改动，MR !7083 还开着，今天仍在写入） ｜ 建议：问清 D 盘这份是不是重复副本。如果是，可以腾出约 9G。
3. E:\CodexEvidence 11.0G、D:\CodexTemp 7.2G、D:\CodexEvidence 合计约 13G、D:\X3Tmp 3.2G ｜ 都是近 2 天有写入的证据/临时目录，系统不自动删 ｜ 建议：让 codex 窗口收工后自行清理。Checkin10 一轮收尾后优先清 D 盘的证据目录。
4. C 盘 KB 下的录屏/拆帧目录（NIKKE参考录屏 0.20G，P2原版录屏 0.05G，acc_r*_frames 等合计约 0.1G）｜ 约 0.4G ｜ 建议搬到 D:\KB_录屏过程稿。C 盘只剩 5.3G，但 D 盘也很紧，搬过去收益有限，先别动。
5. 已闲置 3~4 天、有未提交改动、无 MR 的旧 worktree：
   - D:\X3Worktrees\xmas-w1-qa-20261207（0.37G，改动 21 个）
   - D:\X3Worktrees\xmas-uitape-optimization-20261207（改动 7 个）
   - D:\X3Worktrees\xmas-w1-skin-qa-20261207（改动 8 个）
   - D:\X3Worktrees\xmas-w1-qa-text-20261207（改动 4 个）
   - D:\X3Worktrees\w1-wheel-layout-01a24e80（改动 2 个）
   - C:\x3p-wt-4078-a2-runtime-1124（0.27G，闲置 16.9 天，改动 7 个）
   - C:\x3p-wt-mecha-preview-l10n-6a7（闲置 18.1 天）
   
   它们占用很小。建议确认是否还要。满 7 天后，没有 detached HEAD 的会被自动备份后删除。

**补充**：
- 共享 Unity 被 codex-checkin10-r5 占用 0h37m，桥接不通，Unity 编辑器 0 个。
- 主仓 git status 比基线多 71 条。
- 磁盘一直吃紧，主要原因是 checkin10 这一轮产生了大量证据和工作区。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：没有 sha=HEAD 的 MR，有 powershell 进程占用，闲置 6.4 小时
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- xmas-liuliu-skin05-aurora-deer-df-20261211：MR !7126 还开着，名字带今天日期
- xmas-s1-collectcard-df-20261210：MR !7137 还开着，名字带今天日期，2.63G
- xmas-fletcher-intimate-a2-df-20261211：MR !7139 已合并，但名字带今天日期，0.5 小时前有写入
- xmas-memorial-1088-story-df-20261211：MR !7138 已合并，但名字带今天日期，0.5 小时前有写入
- xmas-hide-elysia-104010-20261211：MR !7118 已合并，但名字带今天日期，4.7 小时前有写入
- E:\checkin10-route-20261211：737 处未提交改动，MR !7083 还开着，名字带今天日期，8.98G
- 未登记目录 E:\X3Worktrees\mm-sim-20261201（0.03G）：不碰

<sub>exit=0 用时 379s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

## 18:11（正式）运行失败：exit=1 timeout=False 用时 134s，没解析到 REPORT 块
低于15G：C:2.9G D:3.2G E:7.7G
```nYou've hit your 5-hour limit · resets 6:50pm (Asia/Shanghai)


```

---
# 磁盘监控 12-11 20:12（正式）
**三盘余量**：C 4.0G（红）/ D 3.3G（红）/ E 7.6G（黄）
**本次自动处理**：无。
- `wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 三个列表都是空的，没有 worktree 可删或可备份。
- 过程稿没有搬迁：唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 10 天）里有 1 个目录链接，工具不自动搬。
- 共享 Unity 空闲，`x3_unity_lease.py status` 报环境异常（exit 3）：桥接不通，主仓 git 比基线多 71 条。这个状态不影响本次监控。

**待确认（6 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 过程稿闲置 10 天，里面有 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后手动搬到 E。E 盘只剩 7.6G，搬完低于 15G 线，可能要先腾 E 盘。
2. D 盘和 C 盘同时红灯 ｜ D 3.3G，C 4.0G ｜ scan 显示「可直接删」只有 0.00G，「需确认」合计 1.13G，自动清理已经没有空间可挖 ｜ 建议：只能靠人工处理大项（见 3、4、5）。
3. `D:\_claude_archive` ｜ 4.21G ｜ 旧会话归档，闲置 7 天，scan 归在「保留」 ｜ 建议：不再需要回看历史会话就可以删，D 盘能回收 4.2G。
4. `D:\CodexTemp` 7.20G、`D:\CodexEvidence\CollectCard_20261204` 5.31G ｜ 合计 12.5G ｜ 闲置约 1 天，近 2 天有写入，所以没被清理 ｜ 建议：任务收尾后优先清理，这是 D 盘最大的回收来源。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：把上限改成 16~24G，重启后回收 10~18G，同时缓解 E 盘黄灯。
6. C 盘旧 worktree：`C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 17.1 天，7 个未提交改动 + 2 个未跟踪，无 MR）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（约 0G，闲置 18.3 天，5 个未提交改动，无 MR） ｜ 建议：确认改动不要了再 remove。这两个目录体积小，回收有限。

**其余未满足条件的 worktree**：
- master-12285-fix：2.0 小时前有写入；活跃会话 7a7f7581 在引用（!7168 已合并）
- monster-monopoly-df-20261125：没有 sha=HEAD 的 MR；powershell 进程在引用
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-fletcher-103005-alien-pass-df-20261211：名字带今天日期，2.0 小时前有写入（!7158 已合并）
- xmas-fletcher-intimate-a2-df-20261211：名字带今天日期，4.5 小时前有写入（!7139 已合并）
- xmas-hide-4-chroma-skins-df-20261211：名字带今天日期，3.0 小时前有写入（!7156 已合并）
- xmas-hide-elysia-104010-20261211：名字带今天日期（!7118 已合并）
- xmas-liuliu-skin05-aurora-deer-df-20261211：名字带今天日期，3.0 小时前有写入（!7126 已合并）
- xmas-memorial-1088-story-df-20261211：名字带今天日期，4.5 小时前有写入（!7138 已合并）
- xmas-s1-collectcard-df-20261210（2.52G）：分支带今天日期，2.8 小时前有写入（!7137 已合并）
- E:checkin10-route-20261211（9.02G）：有 736 个未提交改动，!7083 还开着，1.9 小时前有写入
- E:fix-df-atlas-20261211：!7181 还开着，0.4 小时前有写入
- 另有 4 个未提交改动的 D 盘 worktree，闲置约 4 天、无 MR，没到 7 天的备份删除线：xmas-w1-qa-20261207（21 个改动）、xmas-w1-skin-qa-20261207（8 个）、xmas-uitape-optimization-20261207（7 个）、xmas-w1-qa-text-20261207 / w1-wheel-layout-01a24e80（detached，4 个 / 2 个）
- 非登记目录（不碰）：`D:\X3Worktrees\checkin10-route-20261211`（9.02G，1.9 小时前有写入）、`E:\X3Worktrees\mm-sim-20261201`（0.03G）

<sub>exit=0 用时 114s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-11 22:13（正式）
**三盘余量**：C 1.6G（红）/ D 3.2G（红）/ E 8.4G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选均为空）
- 过程稿搬迁：无（唯一候选 `move_ok=false`）

**待确认（5 条）**：
1. C 盘整体 ｜ 余量 1.6G ｜ 红灯。自动可删为 0，需确认项合计只有 0.67G ｜ 建议：C 盘需要人工腾空间。可看 `C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run`（盘满时别跑 gc），或把 `~\.codex\sessions` 按月搬到 E 并建 junction
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 10.1 天，里面有 1 个目录链接，不能自动搬 ｜ 建议：先确认链接指向，再手动搬到 E 或删除（E 只剩 8.4G，搬后会低于 15G 线）
3. `E:\X3Worktrees\checkin10-route-20261211` ｜ 9.02G ｜ !7083 还开着，736 个未提交改动 + 4 个未跟踪项，3.9 小时前有写入。D 盘有同名非登记目录 `D:\X3Worktrees\checkin10-route-20261211`，也是 9.02G ｜ 建议：MR 合并后优先处理（D 盘红灯），确认 D 盘那份是否为重复拷贝
4. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G（E 盘最有效的一项）
5. D 盘 `D:\_claude_archive` 4.22G（旧会话归档，闲置 7 天）和 `D:\CodexTemp` 7.20G（闲置 1.2 天）｜ 合计约 11G ｜ 建议：CodexTemp 确认不用后可清；归档删了就查不回历史会话，需你拍板

**其余未满足条件的 worktree**：
- master-12285-fix：!7168 已合，但 4 小时前有写入，且有活跃会话引用
- monster-monopoly-df-20261125：HEAD 无对应 MR，且有 powershell 进程占用（3.32G）
- xmas-s1-collectcard-df-20261210：!7137 已合，但名字带今天日期受保护，4.9 小时前有写入（2.52G）
- xmas-liuliu-skin05 / xmas-fletcher-103005 / xmas-hide-4-chroma / xmas-hide-elysia / xmas-memorial-1088 / xmas-fletcher-intimate-a2：MR 均已合，因名字带今天日期受保护，要等到明天（各 0.16~0.91G）
- xmas-coupon-packs-dev-20261209：!6976 还开着
- fix-df-atlas-20261211（E）：!7181 还开着
- xmas-w1-qa / xmas-w1-skin-qa / xmas-w1-qa-text / w1-wheel-layout / xmas-uitape-optimization（D）：有未提交改动、无 MR，闲置 4.1~4.4 天，不足 7 天（xmas-w1-qa 0.37G，其余约 0G）
- 非登记目录（不碰）：`D:\X3Worktrees\checkin10-route-20261211` 9.02G、`E:\X3Worktrees\mm-sim-20261201` 0.03G
- 另：共享 Unity 状态检查返回 exit 3（桥接不通，主仓 git 状态比基线多 71 条），仅供参考

<sub>exit=0 用时 111s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
