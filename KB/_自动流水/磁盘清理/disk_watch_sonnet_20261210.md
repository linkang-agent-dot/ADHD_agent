
---
# 磁盘监控 12-10 00:14（正式）
**三盘余量**：C 9.6G（黄）/ D 4.4G（红）/ E 2.4G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.84G，因含 1 个目录链接，`move_ok=false`，不自动搬）

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 8.2 天，含目录链接，工具不自动搬 ｜ 建议：D 盘红灯，这是最大的可动项。人工确认链接指向后手动搬到 E，或直接清理。但 E 只剩 2.4G，需先在 E 腾空间
2. `D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80` ｜ 1.90G ｜ 过程稿目录，闲置 2.4 天，未满 3 天 ｜ 建议：QA 收尾后确认可删。同类还有 `D:\X3Export\card-expire-mail-20261207`（0.95G）和 `D:\CodexEvidence\X3_UITape_Optimization_20261207`（0.14G），合计约 3G
3. E 盘 2.4G 红灯：`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，是 E 盘最有效的办法
4. `D:\_claude_archive` ｜ 3.98G ｜ 旧会话归档，闲置 7.1 天，删了查不回历史会话 ｜ 建议：想保留历史就搬到 E，E 空间不够则先做第 3 条。想清理则人工确认后再删
5. D 盘 `D:\X3Worktrees\xmas-w1-qa-20261207` 等 5 个无 MR 的脏 worktree（含 21 个、8 个、7 个、4 个、2 个未提交改动）｜ 合计约 0.4G ｜ 闲置 2.1~2.5 天，没有 MR ｜ 建议：空间收益小，但在闲置满 7 天前不会被自动处理。确认改动是否有用，需要的话提 MR 或备份，其余手动 remove

另：共享 Unity 当前由 agy-monopoly-r9 占用，`x3_unity_lease` 状态检查报环境异常（桥接不通，主仓 git 差 +66）。这不影响磁盘动作，仅供参考。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：2.42G，有 18 个未提交改动加 2 个未跟踪，0.4h 内有写入，有进程引用，!6206 还开着
- regatta-ship-skin-df-20261208：!6858 已合，但被活跃会话 abb994b6 保护
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-df-20261208：detached HEAD，无对应 MR
- regatta-tc-master-20261208：MR !6881 还开着
- xmas-coupon-chariot-off-df-20261209：!6985 已合，但被会话保护且 3.7h 内有写入
- xmas-coupon-packs-dev-20261209：MR !6976 还开着，有会话保护
- xmas-coupon-packs-df-20261209：!6975 已合，但被会话保护且 3.9h 内有写入
- xmas-coupons-dev-20261209：!6962 已合，被会话保护
- xmas-coupons-p3-df-20261209：!6963 已合，被会话保护
- xmas-discount-df-20261209：!6957 已合，被会话保护
- 另有 xmas-w1-groupB-df、xmas-w1-groupB-review-dev（MR 开着）、w1-wheel-layout 等 4 个脏 worktree，见待确认第 5 条

<sub>exit=0 用时 147s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 02:17（正式）
**三盘余量**：C 7.2G（黄）/ D 3.3G（红）/ E 0.9G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有备份后删除候选）
- 过程稿搬迁：无。D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201（6.84G，闲置 8.3 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。
- 注意：`x3_unity_lease.py status` 返回 exit 3，环境异常（桥接 21891-21896 不通，主仓 git 差 +62）。共享 Unity 由 agy-s1-r16 占用，已占 0h07m。这只是只读看板，不影响本次规则。

**待确认（5 条）**：
1. E:\ 整盘 ｜ 余量 0.9G ｜ 红灯，已接近写满，备份和搬迁都做不了 ｜ 建议：E:\pagefile.sys 系统托管约 35G，峰值只用约 12G，改成自定义上限 16~24G，重启后可回收 10~18G。
2. D:\CodexTemp ｜ 17.46G ｜ 近 2 天有写入（0.1 天前），自动清理不会动 ｜ 建议：确认没有在跑的 Codex 任务后，人工清理旧内容，这是 D 盘最大的可腾空间。
3. D:\过程稿 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 8.3 天，含目录链接，不能自动搬 ｜ 建议：人工确认链接指向后手动搬到 E 或删除。注意 E 只剩 0.9G，搬过去不现实，先处理第 1 条。
4. D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80 ｜ 1.90G ｜ 闲置 2.5 天（还差半天到 3 天），同类 D:\X3Export\card-expire-mail-20261207 有 0.95G ｜ 建议：QA 已完结就删，约可回收 2.9G。
5. D:\_claude_archive ｜ 3.98G ｜ 旧会话归档，闲置 7.2 天 ｜ 建议：只有确认不需要查旧会话历史时才删。
- 其他可顺手处理的：D:\UGit\x2client 做 `git lfs prune`（预计回收 3~4G）。C:\x3p-wt-4078-a2-runtime-1124（0.27G，闲置 15.3 天，有未提交改动）由你确认后 remove。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：没有 MR，1.2 小时内有写入，有活跃会话保护（2.42G，最大）
- regatta-ship-skin-df-20261208：!6858 已合，被活跃会话 abb994b6 保护
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- regatta-tc-df-20261208：detached HEAD，没有 MR
- xmas-coupon-chariot-off-df-20261209：!6985 已合，5.7 小时前有写入，被会话 abb994b6 保护
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-coupon-packs-df-20261209：!6975 已合，被会话 abb994b6 保护
- xmas-coupons-dev-20261209：!6962 已合，被会话 abb994b6 保护
- xmas-coupons-p3-df-20261209：!6963 已合，被会话 abb994b6 保护
- xmas-discount-df-20261209：!6957 已合，被会话 abb994b6 保护
- 另有 5 个有未提交改动、没有 MR、闲置 2.2~2.6 天（不到 7 天）的 worktree：xmas-w1-qa-20261207（21 个改动）、xmas-uitape-optimization-20261207（7 个）、xmas-w1-skin-qa-20261207（8 个）、xmas-w1-qa-text-20261207（4 个）、w1-wheel-layout-01a24e80（2 个）。
- xmas-w1-groupB-df-20261207（!6802）和 xmas-w1-groupB-review-dev-20261208（!6829）的 MR 还开着。

<sub>exit=0 用时 378s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 04:15（正式）
**三盘余量**：C 6.0G（黄）/ D 4.7G（红）/ E 0.1G（红）
**本次自动处理**：
- 删除 worktree：xmas-coupons-dev-20261209（0.89G，!6962 merged）
- 删除 worktree：xmas-coupons-p3-df-20261209（0.89G，!6963 merged）
- 删除 worktree：xmas-discount-df-20261209（0.89G，!6957 merged）
- 以上分支均保留，D 盘由 2.0G 回升到 4.7G。
- 备份：无 / 过程稿搬迁：无（见待确认第 5 条）
**待确认（6 条）**：
1. E:\ 整盘 ｜ 余 0.1G ｜ E 盘已满，备份和搬迁都落不下 ｜ 建议：先腾 E 盘。E:\pagefile.sys 系统托管约 35G，峰值只用约 12G，改自定义上限 16~24G 重启后可回收 10~18G。
2. E:\wt_backup_20261201（0.05G）、E:\wt_backup_20261202（0.00G）｜名字像备份，不自动删 ｜ 已闲置 7 天以上，体量很小，对腾空间帮助不大 ｜ 建议：确认不需要回滚后删除。
3. D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80（1.90G）和 D:\X3Export\card-expire-mail-20261207（0.95G）｜过程目录，已闲置 2.6~2.7 天 ｜ 建议：到 3 天线后可清，共约 2.85G。
4. D:\_claude_archive ｜ 3.98G ｜ 旧会话归档，删了查不回历史会话 ｜ 建议：先搬到 E 盘（E 盘腾出空间之后）。
5. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 已闲置 8.4 天，但内含 1 个目录链接，不自动搬 ｜ 建议：人工确认链接指向后搬到 E 盘，或直接清理。
6. C 盘 ｜ 余 6.0G ｜ C:\x3p-wt-4078-a2-runtime-1124（0.27G，有改动、无 MR、闲置 15.4 天）和 C:\x3p-wt-mecha-preview-l10n-6a7（闲置 16.6 天，有 staged 改动）｜ 建议：确认改动不要后 remove。另外 C:\x3-project\.git\lfs 可先跑 `git lfs prune --verify-remote --dry-run` 看量。
**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 还开着
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- xmas-coupon-packs-dev-20261209：!6976 还开着，且有活跃会话占用
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- regatta-ship-skin-df-20261208、xmas-coupon-chariot-off-df-20261209、xmas-coupon-packs-df-20261209：MR 已合，但被活跃会话 abb994b6 保护
- monster-monopoly-df-20261125：11 个未提交改动，1.8 小时前有写入
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 2.7 天
- xmas-uitape-optimization-20261207、xmas-w1-skin-qa-20261207：有未提交改动，无 MR，闲置 2.3~2.7 天
- w1-wheel-layout-01a24e80、xmas-w1-qa-text-20261207、regatta-tc-df-20261208：detached HEAD，且有改动或无 MR

<sub>exit=0 用时 203s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 06:13（正式）
**三盘余量**：C 5.5G（黄）/ D 1.6G（红）/ E 0.9G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，14 个 worktree 都不满足五条件）
- 备份：无（无备份候选；`wt_archive_eligible` 也为空）
- 过程稿搬迁：无（唯一候选 `move_ok=false`，见待确认）

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 8.5 天，里面有 1 个目录链接，自动搬迁被拒；E 盘也只剩 0.9G ｜ 建议：人工确认链接指向后搬走或删除。E 盘余量不够，搬到 E 前要先腾 E 盘。
2. `D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80` ｜ 1.90G ｜ 闲置 2.7 天，还没到自动清理的 3 天线 ｜ 建议：QA 取证确认不再用后删除。另有 `D:\X3Export\card-expire-mail-20261207`（0.95G，闲置 2.8 天）、`D:\CodexEvidence\X3_UITape_Optimization_20261207`（0.14G）同理。
3. `D:\CodexTemp` 19.58G、`D:\CodexEvidence\CollectCard_20261204` 5.25G ｜ 都在持续写入 ｜ 建议：让对应 Codex 会话收工后清理。这是 D 盘最大的两块，D 盘释放空间主要靠它们。
4. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G。这是解 E 盘红灯最直接的办法。
5. `D:\_claude_archive` 3.98G（旧会话归档，闲置 7.4 天）｜ 删了就查不回历史会话 ｜ 建议：先确认是否需要，不需要就搬到别处或删除。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：有 10 个未提交改动，0.3 小时内有写入，没有对应 HEAD 的 MR
- regatta-ship-skin-df-20261208：!6858 已合，但被活跃会话 abb994b6 保护
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-df-20261208：detached HEAD，没有 MR
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：2 个未提交改动，detached，没有 MR
- xmas-coupon-chariot-off-df-20261209：!6985 已合，被活跃会话保护
- xmas-coupon-packs-dev-20261209：MR !6976 还开着，被活跃会话保护
- xmas-coupon-packs-df-20261209：!6975 已合，被活跃会话保护
- xmas-uitape-optimization-20261207：7 个未提交改动，没有 MR，闲置 2.4 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207 / xmas-w1-qa-text-20261207 / xmas-w1-skin-qa-20261207：各有 21/4/8 个未提交改动，没有 MR，闲置约 2.8 天

另：共享 Unity 当前被 agy-monopoly-r9 占用，桥接不通。

<sub>exit=0 用时 148s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 08:12（正式）
**三盘余量**：C 5.5G（黄）/ D 0.4G（红）/ E 0.9G（红）
**本次自动处理**：
- 无。`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 都是空，所以没有删除 worktree，也没有备份。
- 过程稿搬迁：无。唯一的候选没有搬，原因见下面待确认第 1 条。

**待确认（6 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 8.5 天，但里面有 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后手动搬到 E，或直接处理。D 盘已红灯，这是 D 上最大的可动项。
2. `D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80` ｜ 1.90G ｜ 过程证据，闲置 2.7 天，差 0.3 天满 3 天 ｜ 建议：QA 单子结了就删，或搬到 E。E 同样红灯，搬过去不解决问题。
3. `D:\X3Export\card-expire-mail-20261207` ｜ 0.95G ｜ 过程稿，闲置 2.9 天；对应 worktree 的 !6722 还开着 ｜ 建议：!6722 合并后删。
4. 重 worktree 的无 MR 脏改动：`D:\X3Worktrees\xmas-w1-qa-20261207`（21 个未提交，0.37G）、`xmas-uitape-optimization-20261207`（7 个）、`xmas-w1-qa-text-20261207`（4 个）、`w1-wheel-layout-01a24e80`（2 个）、`xmas-w1-skin-qa-20261207`（8 个）。这几个都闲置 2.5~2.9 天、都没提过 MR，体积基本是 0。 ｜ 建议：它们差 7 天才进自动备份删除，现在清不了盘。要腾空间就确认是否弃用，弃用的先 `wt-backup`。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 15.6 天，7 个未提交加 2 个未跟踪）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 16.8 天，5 个 staged 改动），都在 C 盘、无 MR ｜ 建议：确认已弃用后备份，再 remove。不在 D/E 的 worktree 根里，工具不自动处理。
6. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209` 下的 NIKKE参考录屏和 P2原版录屏 ｜ 合计约 0.2G ｜ C 盘上的录屏和拆帧 ｜ 建议：搬到 D:\KB_录屏过程稿，但 D 也红灯，所以只能等 D 腾出空间。

**系统级建议（不是删除项）**：
- E 盘 `pagefile.sys` 系统托管约 35G，峰值只用约 12G。建议把上限改成 16~24G，重启后能回收 10~18G，这是 E 盘最大的可回收项。
- `D:\_claude_archive` 3.98G，是旧会话归档，删了查不回历史会话。
- `C:\x3-project\.git\lfs` 建议先跑 `git lfs prune --verify-remote --dry-run` 看量。
- `~\.codex\sessions` 可以按月搬到 E。E 现在 0.9G，搬不动，要先腾 E。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 还开着
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- xmas-coupon-packs-dev-20261209：!6976 还开着，且有活跃会话保护
- regatta-ship-skin-df-20261208：!6858 已合，但有活跃会话 abb994b6 保护，闲置 1.5 天
- xmas-coupon-chariot-off-df-20261209：!6985 已合，有活跃会话保护
- xmas-coupon-packs-df-20261209：!6975 已合，有活跃会话保护
- regatta-tc-df-20261208：detached HEAD，没有对应 MR
- monster-monopoly-df-20261125（2.42G）：10 个未提交，1.5 小时前还在写入，是活跃工作
- 未登记的非本套工具目录：无

<sub>exit=0 用时 132s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 10:16（正式）
**三盘余量**：C 5.9G（黄）/ D 16.8G（绿）/ E 0.2G（**红**）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选不能自动搬，见待确认第 2 条）

**待确认（5 条）**
1. E:\pagefile.sys ｜ 系统托管约 35G ｜ E 盘只剩 0.2G，已红灯，有写满风险 ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G。这是 E 盘最快的出路。E:\x3-lfs-store 32G 昨晚 20:14 还有写入，别动。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 8.6 天，但里面有 1 个目录链接，工具不自动搬 ｜ 建议：人工确认后处理。E 盘已满，只能删或转存别处，不能往 E 搬。
3. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 闲置 15.7 天，无 MR，有 7 个未提交改动和 2 个未跟踪项，detached HEAD ｜ 建议：确认改动没用后 remove；有用就先备份。C:\x3p-wt-mecha-preview-l10n-6a7（闲置 16.8 天，无 MR，5 个 staged 改动）同理。两个加起来不到 0.3G，主要是清理。
4. C 盘 5.9G 接近红线 ｜ 可直接清的只有约 0.01G ｜ 建议：C:\x3-project\.git\lfs 先跑 `git lfs prune --verify-remote --dry-run` 看量，盘满时别跑 gc。KB 下 打飞艇_NIKKE版_策划案_20261209 的录屏和拆帧约 0.16G，可搬到 D:\KB_录屏过程稿。
5. D:\CodexEvidence 下已闲置 2.6~3 天的目录：X3_XmasW1_QABugs_20261207_01a24e80（1.90G）、X3_UITape_Optimization_20261207（0.14G）；D:\X3Export\card-expire-mail-20261207（0.95G，闲置 3.0 天）| 建议：确认对应任务收口后删，共约 3G。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 仍开着
- monster-monopoly-df-20261125：14 个改动加 6 个未跟踪项，0.2 小时前还有写入，!6206 仍开着，正在使用
- regatta-tc-dev-20261208：!6880 仍开着
- regatta-tc-master-20261208：!6881 仍开着
- regatta-tc-df-20261208：detached，无 MR，闲置 0.8 天
- xmas-coupon-packs-dev-20261209：!6976 仍开着，活跃会话占用
- xmas-w1-groupB-df-20261207：!6802 仍开着
- xmas-w1-groupB-review-dev-20261208：!6829 仍开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 2.9 天
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 2.6 天
- xmas-w1-qa-text-20261207、w1-wheel-layout-01a24e80、xmas-w1-skin-qa-20261207：均有未提交改动，无 MR，闲置 2.9 天；前两个 detached

共享 Unity 由 agy-monopoly-r9 占用中，本次没碰。

<sub>exit=0 用时 296s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 12:14（正式）
**三盘余量**：C 2.4G（红）/ D 19.4G（绿）/ E 17.2G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空；13 个 worktree 都有未满足的条件）
- 备份：无（没有备份候选；`wt_archive_eligible` 也为空）
- 过程稿搬迁：无（唯一候选 `move_ok=false`，原因见待确认第 3 条）

**待确认（4 条）**：
1. C 盘红灯（仅剩 2.4G） ｜ scan「需确认」C 盘合计 0.45G ｜ 能直接清的很少，C 盘自动清理杯水车薪 ｜ 建议：根治要靠 scan 底部的大项。优先看 `C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run`（盘满时别跑 gc），再把 `~\.codex\sessions` 按月搬到 E 并建 junction。
2. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）、`C:\x3p-wt-mecha-preview-l10n-6a7`（0.00G） ｜ 无 MR，分别闲置 15.7 天和 16.9 天，有未提交改动（7 个+2 个未跟踪 / 5 个） ｜ 建议：确认不要了就备份后 remove，可回收 C 盘约 0.27G。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 8.7 天，里面有 1 个目录链接，不自动搬 ｜ 建议：人工处理链接后再搬到 E。注意 E 只剩 17.2G，搬完会低于 15G 线，要先腾 E。
4. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\` 下的 NIKKE 参考录屏和 P2 原版录屏 ｜ 合计约 0.18G ｜ 位于 C 盘的录屏/拆帧，P2 原版录屏 04:08 起未写，NIKKE 参考录屏 11:41 仍有写入 ｜ 建议：等不再使用后搬到 D:\KB_录屏过程稿，可回收约 0.18G。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：14 个未提交改动 + 6 个未跟踪，1.6 小时前有写入，活跃会话占用
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-df-20261208：detached HEAD，没有对应 MR
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：2 个未提交改动，detached，闲置 3.0 天
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 2.6 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 3.0 天
- xmas-w1-qa-text-20261207：4 个未提交改动，detached，闲置 3.0 天
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 3.0 天

备注：共享 Unity 当前由 agy-s1-r17 占用 1h51m，桥接端口不通（status 报环境异常 exit 3），请留意。`unregistered_in_wt_roots` 为空。

<sub>exit=0 用时 153s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 14:12（正式）
**三盘余量**：C 0.9G（🔴红）/ D 16.6G（🟢）/ E 17.2G（🟢）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和「备份后删除」候选都是空）
- 过程稿搬迁：无（唯一候选被拒，见待确认第 4 条）

**待确认（5 条）**
1. C 盘整体 ｜ 剩 0.9G ｜ scan 里 C 盘「需确认」合计只有 0.46G，不够解危 ｜ 建议：先处理下面几个「只给建议」的大项：①`C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 看能收回多少，盘满时别跑 gc；②`~\.codex\sessions` 按月 robocopy 到 `E:\C盘搬迁\home\.codex\sessions` 并留 junction（11-02、11-04 做过）。
2. `C:\Users\linkang\AppData\Local\Temp\claude\s\666080045780` ｜ 4.49G ｜ 活跃会话临时目录，不碰 ｜ 建议：会话结束后让 ClaudeDiskCleanup 清理；若 C 盘继续降，可关闭该会话。
3. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（0 G） ｜ 都在 C 盘、无 MR、有未提交改动，闲置 15.8 天和 17.0 天 ｜ 建议：确认没用后手动备份再 remove。这两个不在 D/E 的 worktree 根目录，本任务不动。
4. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 8.8 天，但里面有 1 个目录链接，不自动搬（`move_ok=false`） ｜ 建议：人工检查链接后手动搬到 E。E 现在 17.2G，搬完会低于 15G，所以先别搬。
5. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\` 下的 `NIKKE参考录屏`（0.09G）和 `P2原版录屏`（0.05G，含 frames） ｜ 合计约 0.19G ｜ 录屏和拆帧在 C 盘 ｜ 建议：搬到 D:\KB_录屏过程稿。收益小，但 C 盘只剩 0.9G。

**其余未满足条件的 worktree**（均在 D:\X3Worktrees，共 13 个，全部保留）：
- card-expire-mail-df-20261207：!6722 opened
- monster-monopoly-df-20261125：有 14 项未提交改动、0.4h 内有写入、活跃会话在用
- regatta-tc-dev-20261208：!6880 opened
- regatta-tc-df-20261208：detached HEAD，没有对应 MR
- regatta-tc-master-20261208：!6881 opened
- w1-wheel-layout-01a24e80：有 2 项未提交改动，detached，闲置 3.1 天
- xmas-coupon-packs-dev-20261209：!6976 opened
- xmas-s1-collectcard-df-20261210：!7022 opened，名字带今天日期，0.9h 内有写入
- xmas-uitape-optimization-20261207：有 7 项未提交改动，无 MR，闲置 2.7 天
- xmas-w1-groupB-df-20261207：!6802 opened
- xmas-w1-groupB-review-dev-20261208：!6829 opened
- xmas-w1-qa-20261207：有 21 项未提交改动，无 MR，闲置 3.1 天（再过约 3.9 天满 7 天，到时可备份后自动删）
- xmas-w1-qa-text-20261207 / xmas-w1-skin-qa-20261207：有 4 / 8 项未提交改动，无 MR，闲置 3.1 天

共享 Unity：agy-monopoly-r9 占用中（已 0h20m），不动。

<sub>exit=0 用时 148s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 16:16（正式）
**三盘余量**：C 6.7G（黄）/ D 17.2G（绿）/ E 28.6G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选）；备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 8.9 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。

**待确认（5 条）**：
1. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\` 下的 NIKKE参考录屏、P2原版录屏 | 合计约 0.23G | C 盘上的录屏和拆帧 | 建议：C 盘 6.7G 偏紧，确认没人在用后搬到 D:\KB_录屏过程稿 同路径。NIKKE参考录屏 0.13G 的最后写入是今天 16:13，可能还在用。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` | 6.84G | 闲置 8.9 天，因含目录链接不能自动搬 | 建议：人工看一下链接指向。若成片已归档，可手动搬到 E 或清掉。搬走能让 D 盘从 17.2G 回到绿线以上。
3. `C:\x3p-wt-4078-a2-runtime-1124` | 0.27G | 闲置 15.9 天，detached HEAD，没有 MR，有 7 处改动和 2 个未跟踪文件，不在 worktree 自动处理范围内 | 建议：确认改动是否还要。要的话备份，不要的话 remove。
4. `C:\x3p-wt-mecha-preview-l10n-6a7` | 0.00G | 闲置 17.1 天，有 5 处 staged 改动，没有 MR | 建议：确认后 remove，分支 fix/mecha-preview-l10n-20261123-6a7 保留。
5. C 盘余量长期偏低：本次 C 盘可直接删只有 0.01G，没有自动清理空间 | 建议：看 scan 末尾的「只给建议的大项」。其中 `~\.codex\sessions` 搬到 E 并建 junction、`C:\x3-project\.git\lfs` 先跑 `lfs prune --dry-run`，是对 C 盘最有效的两项。另外 `E:\pagefile.sys` 改自定义上限可回收 10~18G，需重启。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：有 14 处改动，2.4 小时前有写入，活跃会话占用，MR 也没有
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-df-20261208：detached HEAD，没有对应 HEAD 的 MR
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：有 2 处改动，detached，闲置 3.2 天，没满 7 天
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- xmas-s1-collectcard-df-20261210：有 10 处改动，MR !7022 还开着，今天日期受保护
- xmas-uitape-optimization-20261207：有 7 处改动，闲置 2.8 天，没有 MR
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207 / xmas-w1-qa-text-20261207 / xmas-w1-skin-qa-20261207：各有 21、4、8 处改动，闲置 3.2 天，没有 MR，没满 7 天

<sub>exit=0 用时 301s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 18:15（正式）
**三盘余量**：C 0.4G（🔴红）/ D 13.2G（🟡黄）/ E 34.8G（🟢绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 9 天）不能自动搬，因为里面有 1 个目录链接。
- 注：共享 Unity 状态为空闲，桥接不通，没有 Unity 进程。

**待确认（5 条）**
1. C 盘整体 ｜ 余量 0.4G ｜ 红灯，scan 的「可直接删」为 0，C 盘「需确认」只有 0.57G，不够用 ｜ 建议：优先处理下面的大项建议。`C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 看量，盘满时别跑 gc。`~\.codex\sessions` 按月 robocopy 到 E 盘并建 junction。C 盘 Temp 下 `claude\s\666080045780` 占 7.54G，会话还活跃，会话结束后可清。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9 天，因含目录链接不自动搬 ｜ 建议：人工确认链接指向后手动搬到 E 盘，可让 D 盘回到约 20G，脱离黄灯。
3. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏`（0.20G）及同目录下 `P2原版录屏`（0.05G）、`frames` ｜ 合计约 0.3G ｜ C 盘上的录屏和拆帧，今天仍在写入 ｜ 建议：用完后搬到 D:\KB_录屏过程稿。
4. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 16 天，未提交改动 7 个加未跟踪 2 项，无 MR）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（17 天，未提交改动 5 个，无 MR）｜ 这两个不在 D/E 盘的 worktree 根目录，本工具不处理 ｜ 建议：确认没用后手动 `git worktree remove`，可回收约 0.3G。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。这是 E 盘余量，不能直接补 C 盘。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：HEAD 没有对应的 MR，写入 0.3h 前，有活跃会话保护
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：未提交改动 2 个，detached，无 MR，闲置 3.3 天
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- xmas-monopoly-p2p3-20261210：MR !7038 还开着，今天日期保护
- xmas-s1-collectcard-df-20261210：HEAD 没有对应的 MR，今天日期保护
- xmas-uitape-optimization-20261207：未提交改动 7 个，无 MR，闲置 2.9 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207：未提交改动 21 个，无 MR，闲置 3.3 天
- 另有两个也是闲置 3.3 天、有未提交改动、无 MR：xmas-w1-qa-text-20261207（4 个）、xmas-w1-skin-qa-20261207（8 个）。它们满 7 天后会进入备份后删除。

<sub>exit=0 用时 216s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 20:12（正式）
**三盘余量**：C 18.1G（绿）/ D 12.1G（黄）/ E 34.7G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选被拒，见待确认第 1 条）

**待确认（4 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9 天，目录里有 1 个目录链接，工具不自动搬 ｜ 建议：D 盘只剩 12.1G，这是回收空间最大的一项。请确认链接指向后手动搬到 E，或删掉链接后再让工具搬。
2. `D:\X3Worktrees\xmas-w1-qa-20261207`（及同批 xmas-w1-qa-text / w1-wheel-layout / xmas-w1-skin-qa，共 4 个） ｜ 0.37G + 三个约 0G ｜ 有未提交改动（21/4/2/8 个），无 MR，闲置 3.4 天；其中 3 个是 detached HEAD，HEAD 都是 73b89b2822c ｜ 建议：这一批是 w1-qa 同源。确认改动不需要后，用 wt-archive-remove 备份后清理。闲置满 7 天后会自动满足条件，其中 detached 的 3 个仍不满足。
3. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 16.1 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（约 0G，闲置 17.3 天） ｜ 有未提交改动，无 MR ｜ 建议：这两个在 C 盘，不在本工具管辖的 D/E 根目录。请确认后人工备份再 remove。
4. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` ｜ 0.20G ｜ C 盘的录屏文件，视频 18 个 ｜ 建议：搬到 D:\KB_录屏过程稿。D 盘已黄灯，搬过去会再占 D 的空间，不急。

**其余未满足条件的 worktree**（D:\X3Worktrees）：
- card-expire-mail-df-20261207：MR !6722 仍开着
- fletcher-ladder-20261210：MR !7044 仍开着，0.2 小时前有写入，带今天日期保护
- monster-monopoly-df-20261125：无 sha=HEAD 的 MR，0.1 小时前有写入，活跃会话 agent-ab 在用
- regatta-tc-dev-20261208：MR !6880 仍开着
- regatta-tc-master-20261208：MR !6881 仍开着
- xmas-coupon-packs-dev-20261209：MR !6976 仍开着
- xmas-monopoly-p2p3-20261210：MR !7038 仍开着，带今天日期保护
- xmas-s1-collectcard-df-20261210：无 sha=HEAD 的 MR，2.5 小时前有写入，带今天日期保护
- xmas-uitape-optimization-20261207：有未提交改动 7 个，无 MR，闲置 3.0 天
- xmas-w1-groupB-df-20261207：MR !6802 仍开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 仍开着

另：E:\X3Worktrees\mm-sim-20261201 不在 git 登记里，只列出不动。E:\P2 按规则不碰。

<sub>exit=0 用时 131s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-10 22:12（正式）
**三盘余量**：C 16.4G（绿）/ D 11.3G（黄）/ E 33.4G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空；没有一个同时满足五条件）
- 备份：无（`wt_backup_candidates` 和 `wt_archive_eligible` 都为空）
- 过程稿搬迁：无（唯一候选被拒，原因见待确认第 1 条）

**待确认（4 条）**
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 9.1 天，D 盘黄灯的最大可回收项。目录里有 1 个目录链接，`stage-move` 不自动搬 ｜ 建议：人工确认链接指向，再手动搬到 E（E 余 33.4G，搬完仍高于 15G）。
2. `D:\_claude_archive` ｜ 4.08G ｜ D 盘旧会话归档，闲置 7 天。scan 把它放在"保留"，没有进待清单 ｜ 建议：D 盘紧张时考虑迁到 E。迁走后查不到的是历史会话，请先确认能接受。
3. `D:\CodexTemp` 7.20G、`D:\CodexEvidence\*` 合计约 11G（`CollectCard_20261204` 5.31G、`AutoCleanupRecovery` 2.30G、`S1-R16-20261210` 2.12G 等） ｜ 近 2 天仍有写入，现在不能动 ｜ 建议：这些任务收尾后，把证据迁到 E 或清理。
4. `E:\wt_backup_20261201`、`E:\wt_backup_20261202` ｜ 各 0.05G ｜ 旧备份，闲置 8 天以上 ｜ 建议：确认用不上就删。量很小，不急。

**其余未满足条件的 worktree**（均在 D:\X3Worktrees）：
- card-expire-mail-df-20261207：MR !6722 还开着
- fletcher-ladder-20261210：MR !7044 还开着，最近 1.4 小时有写入，名字带今天日期
- monster-monopoly-df-20261125：有 94 个未提交改动，没有 sha=HEAD 的 MR，有活跃会话在用。MR !7040、!6206 已合，但 HEAD 之后又有提交
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：有 2 个未提交改动，detached HEAD，无 MR，闲置 3.4 天
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- xmas-monopoly-p2p3-20261210：MR !7038 还开着，最近 3.4 小时有写入，名字带今天日期
- xmas-s1-collectcard-df-20261210：没有 sha=HEAD 的 MR，最近 4.5 小时有写入，名字带今天日期
- xmas-uitape-optimization-20261207：有 7 个未提交改动，无 MR，闲置 3.1 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- 另有 xmas-w1-qa-20261207（21 个未提交改动）、xmas-w1-qa-text-20261207、xmas-w1-skin-qa-20261207：都无 MR，闲置 3.4 天，未到 7 天档
- 不是本套工具建的，不碰：E:\X3Worktrees\mm-sim-20261201

**备注**：共享 Unity 空闲，桥接不通。主仓 git 状态与基线对不上（128 条对 58 条），属环境提示，不影响本次判断。

<sub>exit=0 用时 118s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
