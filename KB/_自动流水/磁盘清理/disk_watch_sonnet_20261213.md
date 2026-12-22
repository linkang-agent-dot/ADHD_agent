
---
# 磁盘监控 12-13 00:12（正式）
**三盘余量**：C 1.5G（红）/ D 10.2G（黄）/ E 14.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有可备份后删除的 worktree）
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`，6.84G，闲置 11.2 天，`move_ok=false`，原因：里面有 1 个目录链接，不自动搬）

**待确认（5 条）**：
1. C 盘整体 ｜ 剩 1.5G（红）｜扫描里 C 盘可清项合计只有约 0.7G，清理很难凑够 15G ｜ 建议：用户优先处理 C 盘。一是把 `~\.codex\sessions` 搬到 E 盘并留 junction。二是看 `C:\x3-project\.git\lfs` 能不能先 `lfs prune --dry-run`（盘满时别跑 gc）。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 18 天，7 处未提交改动、2 个未跟踪文件，HEAD 是 detached，无 MR ｜ 建议：确认没用后备份再删。`C:\x3p-wt-mecha-preview-l10n-6a7` 闲置 19 天，也是未提交、无 MR，建议同样处理。
3. `D:\CodexEvidence`（`S1-R16-20261210` 2.12G、`s1_xmas_r17` 1.01G 等 9 个目录，合计约 3.7G）｜闲置 2.3~2.8 天，快满 3 天 ｜ 建议：过 3 天后由每小时清理或人工确认删除，可回收约 3.7G 到 D 盘。
4. `E:\pagefile.sys` ｜ 系统托管约 35G，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，E 盘直接转绿。
5. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 11 天，含 1 个目录链接，自动搬迁被拒 ｜ 建议：人工拆链接后搬到 E，或确认后删除。注意 E 搬完会逼近 15G 线，要先配合第 4 条。

另有 D 盘 `_claude_archive` 4.34G（旧会话归档，删了查不回历史会话）和 E 盘 `wt_backup_20261201` 等旧备份约 0.05G，不建议动。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：有活跃会话引用，且 HEAD 之后又有提交
- xmas-s1-collectcard-df-20261210：MR!7137 已合并，但有活跃会话引用，闲置 1.3 天
- xmas-coupon-packs-dev-20261209：MR!6976 还开着
- fix-df-atlas-20261211：MR!7181 还开着
- xmas-cannon-nikke-df-20261212：MR!7210 还开着，有活跃会话
- checkin10-route-20261211（E）：9.21G，736 处未提交，MR!7083 还开着，0.2 小时前刚写入，有活跃会话
- xmas-w1-qa-20261207：21 处未提交，无 MR，闲置 5.5 天（满 7 天后可自动备份再删）
- xmas-w1-skin-qa-20261207：8 处未提交，无 MR，闲置 5.5 天
- xmas-w1-qa-text-20261207：4 处未提交，detached，无 MR，闲置 5.5 天
- w1-wheel-layout-01a24e80：2 处未提交，detached，无 MR，闲置 5.5 天
- xmas-uitape-optimization-20261207：7 处未提交，无 MR，闲置 5.1 天
- 非登记目录（不碰）：`D:\X3Worktrees\checkin10-route-20261211` 9.21G、`E:\X3Worktrees\mm-sim-20261201` 0.03G

<sub>exit=0 用时 92s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 02:12（正式）
**三盘余量**：C 1.5G（红）/ D 10.2G（黄）/ E 14.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足五条件的）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`，6.84G、闲置 11.3 天，`move_ok=false`：里面有 1 个目录链接，不自动搬）

**待确认（5 条）**
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 过程稿已闲置 11 天，但含目录链接，工具不搬 ｜ 建议：人工确认链接指向后，手动搬到 E，或删掉。D 盘只剩 10.2G，E 也只剩 14.3G，搬过去 E 会低于 15G，所以优先考虑直接删。
2. C 盘 1.5G（红灯）｜ C 盘的「需确认」只有 0.67G，清不出多少 ｜ 建议：C 盘空间不是靠这里的清理能解决的。按 scan「只给建议」处理：看 `C:\x3-project\.git\lfs` 的 `git lfs prune --verify-remote --dry-run`，并把 `~\.codex\sessions` 按月搬到 E 并建 junction。另外 C 盘有 3 个录屏/拆帧目录（NIKKE 参考录屏 0.2G、`acc_r5_frames` 等）可搬到 D。
3. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）、`C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 闲置 18~19 天、无 MR，有未提交改动（前者 7 个改动加 2 个未跟踪，后者 5 个 staged） ｜ 建议：确认没用后 remove。这两个在 C 盘，不在 D/E 的 worktree 根目录，不归本套工具管，需要人来处理。
4. `D:\CodexEvidence\*`（S1-R16 2.12G、s1_xmas_r17 1.01G，另有 r18/demo 系列约 0.6G）｜ 合计约 4G，都已闲置 2.4~2.9 天，下一轮（满 3 天）即可自动清 ｜ 建议：等自动清理，不用人工处理。
5. `E:\X3Worktrees\checkin10-route-20261211` ｜ 9.21G ｜ !7083 还开着，有 736 个改动、4 个未跟踪，2.2 小时前还在写入，有活跃会话 ｜ 建议：别动。MR 合并后再看，改动数量异常多（疑似 index 或 meta 变动），提醒负责人核对。同名目录 `D:\X3Worktrees\checkin10-route-20261211`（9.21G）不是登记的 worktree，不归本套工具管。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：没有 sha=HEAD 的 MR，且有活跃会话占用
- w1-wheel-layout-01a24e80：有 2 个未提交改动，是 detached HEAD，无 MR
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-s1-collectcard-df-20261210：!7137 已合并，但有活跃会话占用；闲置 1.4 天，不满 2 天
- xmas-uitape-optimization-20261207：有 7 个未提交改动，无 MR，闲置 5.2 天
- xmas-w1-qa-20261207：有 21 个未提交改动，无 MR，闲置 5.6 天
- xmas-w1-qa-text-20261207：有 4 个未提交改动，是 detached HEAD，无 MR
- xmas-w1-skin-qa-20261207：有 8 个未提交改动，无 MR，闲置 5.6 天
- checkin10-route-20261211（E）：见待确认第 5 条
- fix-df-atlas-20261211：!7181 还开着
- xmas-cannon-nikke-df-20261212：!7210 还开着，有活跃会话占用
- 另外 `E:\X3Worktrees\mm-sim-20261201`（0.03G）不是登记的 worktree，不碰

<sub>exit=0 用时 101s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 04:12（正式）
**三盘余量**：C 1.4G（🔴红）/ D 10.2G（🟡黄）/ E 14.3G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / `wt-archive-remove`：无（备份候选和备份后删除候选均为空）
- 过程稿搬迁：无（唯一候选不能自动搬，原因见待确认第 5 条）
- 共享 Unity：空闲，没有进程。桥接不通，主仓 git 比基线多 71 条，status 返回 exit 3（环境异常），但不影响本次动作。

**待确认（6 条）**
1. C 盘只剩 1.4G，是最紧的一项。扫描里 C 盘可直接删的只有 0.03G，需确认合计 0.67G，都是小项。大头在保留项和 KB 里的素材：KB `产出-数据分析\…r5a_三节对比_20261210\overnight\acc_r*_frames` 等拆帧，共约 0.1G（图 2000 多张）｜建议：让每小时的 cleanup 先把这批拆帧搬到 D 盘（`move_dir`）。
2. `C:\ADHD_agent\KB\产出-数值设计\…打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` ｜ 0.20G ｜ 18 个视频在 C 盘 ｜ 建议：搬到 D:\KB_录屏过程稿 同路径。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 没提过 MR，闲置 18.4 天，7 个未提交改动 + 2 个未跟踪，detached HEAD ｜ 建议：确认没用后 remove。`C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 约 0G ｜ 没提过 MR，闲置 19.6 天，5 个 staged 改动 ｜ 建议：同上。
4. `C:\x3-wt\mm-newskins-client` 3.12G（!7129 merged，闲置 1.5 天）和 `C:\x3-wt\mm-newskins` 0.21G（!7130 merged）｜ 建议：MR 已合并，满 2 天且不再使用后可 remove，能立刻给 C 盘腾 3.3G。这两个不在 D/E 的 worktree 根目录，不归本工具管。`C:\x3-wt\monopoly-privdice` 0.06G（!7071 merged）同理。
5. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 11.4 天 ｜ 目录里有 1 个目录链接，不能自动搬 ｜ 建议：人工确认后搬到 E，但 E 现在只有 14.3G，搬完低于 15G 线，所以先别搬；也可以确认后直接删。
6. D 盘 `D:\CodexEvidence` 下 S1-R16-20261210 2.12G、s1_xmas_r17 1.01G 以及几个 0.1G 左右的目录，合计约 3.7G，闲置 2.4~3.0 天 ｜ 建议：确认不用后清理。`D:\_claude_archive` 4.34G 闲置 7.3 天，删了就查不回旧会话历史，别随手删。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.32G）：没有 sha=HEAD 的 MR；被活跃会话 8a8f5b9d 保护
- xmas-s1-collectcard-df-20261210（2.52G）：MR !7137 已合并，但被活跃会话 7a7f7581 保护，闲置 1.5 天，不足 2 天
- xmas-coupon-packs-dev-20261209（0.88G）：!6976 还开着
- checkin10-route-20261211（E，9.21G）：736 个未提交改动，!7083 还开着，4.2 小时前有写入，有活跃会话保护
- xmas-cannon-nikke-df-20261212（E，1.36G）：!7210 还开着；有活跃会话保护
- fix-df-atlas-20261211（E，0.07G）：!7181 还开着
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 5.3 天，不足 7 天
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 5.7 天
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 5.7 天
- xmas-w1-qa-text-20261207：4 个未提交改动，detached HEAD，闲置 5.7 天
- w1-wheel-layout-01a24e80：2 个未提交改动，detached HEAD，闲置 5.7 天
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（9.21G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

<sub>exit=0 用时 109s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 06:12（正式）
**三盘余量**：C 1.4G（红）/ D 12.5G（黄）/ E 14.4G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有符合"备份后删除"条件的）
- 过程稿搬迁：无。唯一的候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 11.5 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。

**待确认（6 条）**
1. C 盘整体 ｜ 剩 1.4G（红）｜scan 里 C 盘"可直接删"只有 0.03G，"需确认"共 0.67G，靠清单救不了 ｜ 建议：优先处理下面第 2、3 条，再看 `C:\x3-project\.git\lfs` 的 `git lfs prune --verify-remote --dry-run` 和 `~\.codex\sessions` 搬到 E 盘（11-02/11-04 做过同样的搬法）。盘满时不要跑 gc。
2. `C:\ADHD_agent\KB\产出-数值设计\...\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏`、`P2原版录屏` 和 `产出-数据分析\...\acc_r*_frames` ｜ 共约 0.4G ｜ C 盘上的录屏和拆帧 ｜ 建议：搬到 D:\KB_录屏过程稿（scan 已给出目标路径）。其中 NIKKE 参考录屏 0.20G、P2 原版录屏 0.05G，其余是几十 MB 的拆帧目录。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 18.5 天，无 MR，detached HEAD，有 7 处未提交改动和 2 个未跟踪项 ｜ 建议：确认没用后做备份再 remove。`C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 19.7 天，有 5 处未提交改动）同理。两者都在 C 盘，不在本工具的管辖范围内。
4. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：把上限改成 16~24G 并重启，可回收 10~18G，是 E 盘最大的一笔。
5. `D:\CodexEvidence` 下的 r17/r18 一批目录（共约 1.4G，闲置 2.5~2.8 天）、`E:\CodexEvidence`（13.6G）、`D:\CodexTemp`（7.2G）、`D:\_claude_archive`（4.3G，旧会话归档） ｜ 合计 D/E 盘最大的可回收块 ｜ 建议：等闲置满 3 天后让自动清理处理，或由你确认 `D:\_claude_archive` 是否可以删。
6. `D:\UGit\x2client` ｜ 约 3~4G ｜ `git lfs prune --dry-run` 估算值 ｜ 建议：先 dry-run，再确认是否执行 prune。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：没有对应 HEAD 的 MR；活跃会话 8a8f5b9d 在用
- xmas-s1-collectcard-df-20261210：!7137 已合并，但活跃会话 7a7f7581 在用（闲置 1.5 天，不到 2 天）
- xmas-coupon-packs-dev-20261209：!6976 还开着
- fix-df-atlas-20261211：!7181 还开着
- xmas-cannon-nikke-df-20261212：!7210 还开着；活跃会话在用
- checkin10-route-20261211（E 盘，9.21G）：!7083 还开着；有 736 处未提交改动；活跃会话在用
- xmas-w1-qa-20261207：21 处未提交改动，无 MR，闲置 5.8 天（还差 1.2 天到 7 天）
- xmas-w1-skin-qa-20261207：8 处未提交改动，无 MR，闲置 5.8 天
- xmas-w1-qa-text-20261207：4 处未提交改动，detached HEAD，闲置 5.8 天
- w1-wheel-layout-01a24e80：2 处未提交改动，detached HEAD，闲置 5.8 天
- xmas-uitape-optimization-20261207：7 处未提交改动，无 MR，闲置 5.4 天
- 非登记目录（只列不碰）：D:\X3Worktrees\checkin10-route-20261211（9.21G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

<sub>exit=0 用时 107s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 08:12（正式）
**三盘余量**：C 1.8G（🔴红）/ D 12.5G（🟡黄）/ E 14.3G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（备份候选、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 move_ok=false，见下）

**待确认（5 条）**：
1. C 盘整体 ｜ 仅余 1.8G ｜ scan 里 C 盘可直接删只有 0.03G，需确认 0.67G，自动清理救不了 ｜ 建议：优先处理下方大项：`C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 看量（盘满时别跑 gc）；`~\.codex\sessions` 按月 robocopy 到 E 并建 junction
2. `C:\ADHD_agent\KB\产出-数值设计\...\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` ｜ 0.20G ｜ C 盘上的录屏，18 个视频 ｜ 建议：搬到 D:\KB_录屏过程稿 同路径。C 盘另有几个拆帧目录（P2原版录屏、acc_r2~r6_frames），各 0.01~0.05G，合计很小
3. `D:\KB_录屏过程稿\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 11.5 天，但里面有 1 个目录链接，不会自动搬 ｜ 建议：人工看一下链接指向哪里；确认没问题后手动搬到 E。注意 E 只有 14.3G，搬完会低于 15G 线
4. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，对 E 盘最有效
5. `D:\_claude_archive` ｜ 4.35G ｜ D 盘旧会话归档，闲置 7 天 ｜ 建议：确认是否还需要查旧会话历史，不需要可清。另外 `D:\CodexEvidence\*` 的 r17/r18 等小目录合计约 1.5G，闲置约 2.7 天，满 3 天后可清

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：有活跃会话引用，且没有 sha=HEAD 的 MR（3.32G）
- xmas-s1-collectcard-df-20261210：!7137 已合并，但有活跃会话引用，闲置 1.6 天（2.52G）。会话结束后可删
- checkin10-route-20261211（E）：未提交改动 736 个，!7083 还开着，有活跃会话引用（9.21G）
- D:\X3Worktrees\checkin10-route-20261211：非登记目录，9.21G，闲置 8.2h，不碰，只列出
- xmas-cannon-nikke-df-20261212：!7210 还开着，有活跃会话引用
- xmas-coupon-packs-dev-20261209：!6976 还开着
- fix-df-atlas-20261211：!7181 还开着
- xmas-w1-qa-20261207：未提交改动 21 个，无 MR，闲置 5.9 天（满 7 天后可备份后删）
- xmas-uitape-optimization-20261207：未提交改动 7 个，无 MR，闲置 5.5 天
- xmas-w1-skin-qa-20261207：未提交改动 8 个，无 MR，闲置 5.9 天
- xmas-w1-qa-text-20261207 / w1-wheel-layout-01a24e80：detached HEAD 且有未提交改动，无 MR，闲置 5.9 天
- 另有 E:\X3Worktrees\mm-sim-20261201：非登记目录，0.03G，不碰

<sub>exit=0 用时 111s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 10:12（正式）
**三盘余量**：C 0.7G（🔴红）/ D 12.5G（🟡黄）/ E 14.2G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（没有符合条件的候选）
- 过程稿搬迁：无（唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201，6.84G，`move_ok=false`，里面有 1 个目录链接，不自动搬）

**待确认（5 条）**：
1. C 盘整体 ｜ 仅剩 0.7G ｜ 红灯，可直接删只有 0.04G，需确认项合计 0.67G，远不够 ｜ 建议：优先处理下面 2、3、5 条，并考虑 `C:\x3-project\.git\lfs` 的 `git lfs prune --verify-remote --dry-run`（盘满时别跑 gc）；`~\.codex\sessions` 可按月搬到 E 并做 junction
2. C:\ADHD_agent\KB\产出-数值设计\…\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏 ｜ 0.20G（另有 P2原版录屏 0.05G）｜ C 盘上的录屏，视频 18 个 ｜ 建议：确认没人在用后搬到 D:\KB_录屏过程稿（同路径）。另外 KB\产出-数据分析\…\overnight 下 acc_r2~r6 拆帧约 0.1G 也可一并搬
3. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached、无 MR、闲置 18.7 天，有 7 个未提交改动和 2 个未跟踪项 ｜ 建议：确认无用后 backup 再 remove（另有 C:\x3p-wt-mecha-preview-l10n-6a7 约 0G，闲置 19.8 天，5 个暂存改动，无 MR，同样处理）
4. D:\CodexEvidence\s1_xmas_r17 ｜ 1.01G（同目录 r18_*、demo_v*_r1x 另有约 0.45G）｜ 闲置 2.7~3.0 天，到 3 天后会自动可清 ｜ 建议：D 盘黄灯，确认证据已归档就可提前删
5. E:\pagefile.sys ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，三盘都受益（用户已知，仅提示）

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：HEAD 无对应 MR，且有活跃会话引用
- xmas-s1-collectcard-df-20261210：MR !7137 已合并，但有活跃会话引用，等会话结束
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- fix-df-atlas-20261211：MR !7181 还开着
- xmas-cannon-nikke-df-20261212：MR !7210 还开着，有活跃会话
- checkin10-route-20261211（E，9.21G）：MR !7083 还开着，736 个未提交改动，有活跃会话
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 5.9 天（满 7 天后进入备份后删除）
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 5.9 天
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，闲置 5.9 天
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，闲置 5.9 天
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 5.6 天
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（9.21G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

另：共享 Unity 状态检查返回异常（桥接不通、主仓 git 状态比基线多 71 条），但 Unity 空闲，不影响本次判断。

<sub>exit=0 用时 96s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 12:15（正式）
**三盘余量**：C 5.8G（黄，离红线 5G 只差 0.8G）/ D 15.0G（绿，刚过线）/ E 14.1G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和「备份后删除」候选都为空）
- 过程稿搬迁：无（唯一候选 `move_ok=false`，见待确认第 3 条）

**待确认（5 条）**：
1. C 盘整体 ｜ 余 5.8G ｜ scan 在 C 盘只找到 0.67G 需确认项，直接清理腾不出多少 ｜ 建议：用「只给建议的大项」腾空间。一是 `~\.codex\sessions` 按月搬到 E 盘并建 junction（11-02、11-04 做过）。二是在 `C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 看量，别跑 gc。
2. `E:\pagefile.sys` ｜ 约 35G ｜ E 盘黄灯（14.1G）｜ 建议：峰值只用约 12G，改自定义上限 16~24G，重启后可回收 10~18G。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 11.7 天，目录里有 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后手动搬到 E，或在 D 盘紧张时直接清理。搬到 E 会让 E 低于 15G，建议先做第 2 条。
4. `C:\x3-wt\mm-newskins-client`（3.12G，!7129 merged，闲置 1.8 天）、`C:\x3-wt\mm-newskins`（0.21G，!7130 merged，闲置 1.9 天）｜ 共约 3.3G ｜ MR 都已合，但不在 D/E 的 X3Worktrees 下，不归本任务删 ｜ 建议：满 2 天后确认没人用，就 `git worktree remove` 回收 C 盘。
5. `D:\CodexEvidence\s1_xmas_r17`（1.01G）及同目录 r18/demo 等小项（合计约 1.4G）｜ 闲置 2.8~3.0 天，快过 3 天线 ｜ 建议：确认 r17、r18 轮次已收口后删除。

**其余未满足条件的 worktree**：
- D:monster-monopoly-df-20261125（3.32G）：HEAD 没有对应 MR，活跃会话 8a8f5b9d 在用
- D:w1-wheel-layout-01a24e80（0G）：有 2 个未提交改动，detached，闲置 6.0 天，无 MR
- D:xmas-coupon-packs-dev-20261209（0.88G）：!6976 还开着
- D:xmas-uitape-optimization-20261207（0G）：有 7 个未提交改动，闲置 5.6 天，无 MR
- D:xmas-w1-qa-20261207（0.37G）：有 21 个未提交改动，闲置 6.0 天，无 MR
- D:xmas-w1-qa-text-20261207（0G）：有 4 个未提交改动，detached，闲置 6.0 天，无 MR
- D:xmas-w1-skin-qa-20261207（0G）：有 8 个未提交改动，闲置 6.0 天，无 MR
- E:checkin10-route-20261211（9.21G）：有 736 个未提交改动，!7083 还开着，活跃会话在用
- E:fix-df-atlas-20261211（0.07G）：HEAD 没有对应 MR，0.2 小时前刚写入
- E:fix-master-skinpack-pop-20261213（0G）：!7307 还开着，今天新建，0.2 小时前刚写入
- E:xmas-cannon-nikke-df-20261212（1.36G）：!7210 还开着，活跃会话在用
- 另有 2 个非登记目录，不碰：D:checkin10-route-20261211（9.21G）、E:mm-sim-20261201（0.03G）

补充：D 上 5 个有未提交改动的 worktree 闲置 5.6~6.0 天，明天起会满 7 天，到时进「备份后删除」候选。共享 Unity 状态：空闲，但桥接不通，主仓 git 改动比基线多 71 条，lease 脚本报环境异常（exit 3）。

<sub>exit=0 用时 167s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 14:13（正式）
**三盘余量**：C 5.6G（黄）/ D 14.9G（黄）/ E 4.8G（红）
**本次自动处理**：无。`wt_eligible`、备份候选、备份后删除候选、过程稿可搬迁项全为空，没有执行任何删除、备份或搬迁。
**待确认（6 条）**：
1. E:\pagefile.sys ｜ 约 35G（峰值只用约 12G）｜ E 盘红灯的最大可回收项 ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 11.8 天，但里面有 1 个目录链接，不自动搬 ｜ 建议：人工拆链接后搬到 E，或确认不要后删除。注意 E 本身也红灯，搬过去不解决问题
3. E:\CodexEvidence ｜ 13.63G ｜ 含 38 个 junction，1.8 天内有写入 ｜ 建议：Checkin10 验收做完后先拆链接再清理，E 盘最大的可腾挪项
4. D:\_claude_archive ｜ 4.35G ｜ 旧会话归档，闲置 7.2 天 ｜ 建议：删了查不回历史会话，可先搬到空间更大的盘
5. D:\CodexEvidence\CollectCard_20261204 ｜ 5.31G ｜ 闲置 3.0 天，Unity Hub 正在引用 ｜ 建议：确认 CollectCard 已收尾后再清
6. C 盘 0.67G 需确认项 ｜ C:\x3p-wt-4078-a2-runtime-1124（0.27G，闲置 18.8 天，有 7 个未提交改动、无 MR）、`NIKKE参考录屏` 0.20G ｜ C 只剩 5.6G，贴近红线 ｜ 建议：先确认 worktree 里的改动还要不要，录屏搬到 D。D 只剩 14.9G，搬完要留意
**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：没有 sha=HEAD 的 MR，且活跃会话 8a8f5b9d 在用（3.32G）
- w1-wheel-layout-01a24e80：脏 2 个，detached，闲置 6.1 天
- xmas-w1-qa-text-20261207：脏 4 个，detached，闲置 6.1 天
- xmas-w1-qa-20261207：脏 21 个，无 MR，闲置 6.1 天（0.37G）
- xmas-w1-skin-qa-20261207：脏 8 个，无 MR，闲置 6.1 天
- xmas-uitape-optimization-20261207：脏 7 个，无 MR，闲置 5.7 天。以上几个再过约 1 天就够 7 天，届时可自动备份后删除
- xmas-coupon-packs-dev-20261209：!6976 还开着（0.88G）
- checkin10-route-20261211：!7083 还开着，脏 736 个，活跃会话在用（9.21G）
- xmas-cannon-nikke-df-20261212：!7210 还开着，活跃会话在用（1.5G）
- fix-master-skinpack-pop-20261213：!7307 还开着，名字带今天日期，2.3 小时内有写入
- fix-df-atlas-20261211：HEAD 没有对应 MR，2.2 小时内有写入
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（9.21G）、E:\X3Worktrees\mm-sim-20261201（0.03G）
**补充**：共享 Unity 被 XmasCannon-Stage2 占用 1h40m，状态正常。scan 的「可直接删」只有 0.03G，对三盘余量没有实质帮助。

<sub>exit=0 用时 132s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 16:12（正式）
**三盘余量**：C 5.7G（黄，贴近红线）/ D 15.0G（绿，刚过线）/ E 4.7G（🔴红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible`、`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 备份：无 / 过程稿搬迁：无（唯一候选 `move_ok=false`）

**待确认（5 条）**：
1. E:\pagefile.sys ｜约 35G ｜E 盘已红，峰值只用约 12G ｜建议：改自定义上限 16~24G，重启后可回收 10~18G，是 E 盘最大的单项。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜6.84G ｜闲置 11.9 天，但内含 1 个目录链接，不自动搬 ｜建议：人工拆链接后搬到 E，或确认不要后处理。注意 E 盘只剩 4.7G，搬过去会更红，优先考虑别搬 E。
3. E:\CodexEvidence ｜13.63G ｜闲置 1.9 天，含 38 个 junction ｜建议：E 盘红灯，请确认哪些 Checkin10 证据可以归档或删除。删除前先拆链接。
4. D:\CodexEvidence\s1_xmas_r17 ｜1.01G ｜闲置 3.0 天，scan 判「可直接删」，每小时清理任务会处理 ｜建议：无需人工操作。D 盘只有 15.0G，另有 D:\tmp_acc_r5_export 0.99G，已闲置 2.0 天，明天可删。
5. E:\X3Worktrees\checkin10-route-20261211 ｜9.21G ｜736 项未提交改动，MR !7083 还开着 ｜建议：E 盘红灯时它是最大的 worktree。请确认 MR 进度，合并后清理。D:\X3Worktrees\checkin10-route-20261211（9.21G，非登记目录）也在，疑似同一份内容，请确认是否重复。

**其余未满足条件的 worktree**：
- D:monster-monopoly-df-20261125（3.32G）：没有 sha=HEAD 的 MR，且有活跃会话保护
- D:xmas-coupon-packs-dev-20261209（0.88G）：MR !6976 还开着
- D:xmas-w1-qa-20261207（0.37G）：21 项未提交改动，无 MR，闲置 6.2 天，差不到 1 天满 7 天，明天起可进备份后删除
- D:w1-wheel-layout-01a24e80：2 项改动，detached，闲置 6.2 天
- D:xmas-w1-qa-text-20261207：4 项改动，detached，闲置 6.2 天
- D:xmas-w1-skin-qa-20261207：8 项改动，无 MR，闲置 6.2 天
- D:xmas-uitape-optimization-20261207：7 项改动，无 MR，闲置 5.8 天
- E:fix-df-atlas-20261211（0.07G）：HEAD 无对应 MR，4.2 小时内有写入
- E:fix-master-skinpack-pop-20261213：MR !7307 还开着，名字带今天日期，4.2 小时内有写入
- E:xmas-cannon-nikke-df-20261212（1.5G）：MR !7210 还开着，有活跃会话保护
- 非登记目录（不碰）：E:\X3Worktrees\mm-sim-20261201（0.03G）
- 共享 Unity：XmasCannon-Stage2 占用 3h39m，不动

<sub>exit=0 用时 118s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 18:11（正式）
**三盘余量**：C 8.9G（黄）/ D 16.2G（绿）/ E 4.7G（🔴红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201（6.84G，闲置 12 天）里有 1 个目录链接，工具不自动搬。
- 共享 Unity：XmasCannon-Stage2 占用 5h39m，桥接正常，没有疑似卡死。

**待确认（5 条）**
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘只剩 4.7G，是红灯。这个文件是系统托管的，峰值只用了约 12G ｜ 建议：把上限改成 16~24G 并重启，可回收 10~18G。这是 E 盘最有效的办法。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 12 天，里面有目录链接，自动搬迁被拒 ｜ 建议：人工拆掉链接后搬到 E，或者确认不要了就删。注意 E 本身已红，搬过去会更紧，更合适的做法是先腾 E 再搬。
3. D:\X3Tmp 3.34G、D:\CodexEvidence\Checkin10_20261211-spill 2.11G、D:\tmp_acc_r5_export 0.99G ｜ 合计约 6.4G ｜ 都是过程目录，闲置约 2 天，还没到 3 天线 ｜ 建议：Checkin10 这批收工后确认可删；D 盘现在不紧，不急。
4. E:\X3Worktrees\checkin10-route-20261211 ｜ 9.21G ｜ !7083 还开着，有 736 个未提交改动和 4 个未跟踪项，有会话在用。同名目录 D:\X3Worktrees\checkin10-route-20261211 也有 9.21G，不是登记的 worktree，不碰 ｜ 建议：!7083 合并后，让负责的窗口收尾，再用备份后删除。这是 E 盘第一大 worktree。
5. C 盘 8.9G（黄灯）｜ 可直接删的只有约 0.03G（会话临时目录，由整点清理处理）；C 盘 NIKKE参考录屏 0.20G 加上 acc_r*_frames 等约 0.4G 的拆帧图 ｜ 建议：把这些 c_media 搬到 D:\KB_录屏过程稿。量不大，C 盘要根治得看 `C:\x3-project\.git\lfs`（先跑 `git lfs prune --verify-remote --dry-run` 看量）。

**其余未满足条件的 worktree**：
- D:monster-monopoly-df-20261125（3.32G）：没有对应 HEAD 的 MR，有活跃会话在用
- D:xmas-coupon-packs-dev-20261209（0.88G）：!6976 还开着
- D:xmas-uitape-optimization-20261207：7 个未提交改动，闲置 5.9 天（还不到 7 天线）
- D:xmas-w1-qa-20261207（0.37G）：21 个未提交改动，闲置 6.3 天，不到 7 天线，快到了
- D:xmas-w1-qa-text-20261207：4 个未提交改动，detached HEAD，闲置 6.3 天
- D:xmas-w1-skin-qa-20261207：8 个未提交改动，闲置 6.3 天
- D:w1-wheel-layout-01a24e80：2 个未提交改动，detached HEAD，闲置 6.3 天
- E:checkin10-route-20261211（9.21G）：见待确认第 4 条
- E:fix-df-atlas-20261211（0.07G）：git 干净，但没有对应 HEAD 的 MR，闲置 6.2 小时
- E:fix-master-skinpack-pop-20261213：!7307 还开着，分支名带今天的日期
- E:xmas-cannon-nikke-df-20261212（1.5G）：!7210 还开着，5.5 小时前有写入，有会话在用
- 不是登记 worktree、不碰：D:checkin10-route-20261211（9.21G）、E:mm-sim-20261201（0.03G）

<sub>exit=0 用时 100s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 20:12（正式）
**三盘余量**：C 8.9G（黄）/ D 16.2G（绿）/ E 4.7G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选都为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 12 天）里有 1 个目录链接，不自动搬。

**待确认（6 条）**：
1. `E:\pagefile.sys` ｜ 约 35G ｜ E 盘已红灯（4.7G）。这是 scan 的「只给建议」项，峰值只用约 12G。 ｜ 建议：把分页文件上限改成 16~24G，重启后可回收 10~18G。这是最有效的一步。
2. `D:\X3Worktrees\checkin10-route-20261211` ｜ 9.21G ｜ 不是 git worktree 登记项，不归本工具管。它和 `E:\X3Worktrees\checkin10-route-20261211`（也是 9.21G，有 736 个未提交改动，!7083 还开着，活跃会话占用）同名。 ｜ 建议：由你确认 D 盘这份是不是旧副本，如果是，人工清掉可释放 9.2G。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 12 天，内含目录链接，不能自动搬。 ｜ 建议：人工检查链接目标后搬到 E 盘，或确认不要后删。注意 E 盘现在只有 4.7G，搬过去装不下，要先腾 E 盘。
4. `D:\X3Tmp` 3.34G、`D:\CodexEvidence\Checkin10_20261211-spill` 2.11G、`D:\tmp_acc_r5_export` 0.99G ｜ 合计约 6.4G ｜ 过程目录，闲置约 2.1 天，还没到 3 天线。 ｜ 建议：确认这些不用后可以手动删。D 盘现在是绿灯，这条不急。
5. `C:\x3p-wt-4078-a2-runtime-1124` 0.27G、`C:\x3p-wt-mecha-preview-l10n-6a7` ｜ C 盘 worktree，分别闲置 19 天和 20 天，没有 MR，都有未提交改动。 ｜ 建议：确认改动没用后 remove。C 盘黄灯（8.9G），这两个占的空间很小。
6. 共享 Unity：XmasCannon-Stage2 已占用 7h39m，状态是「疑似挂死」（>6h）。Unity 进程 PID 70292 还在，桥接正常。 ｜ 建议：向该窗口确认是否已经完成，完成后释放租约。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：HEAD 之后又有提交，且有活跃会话保护
- w1-wheel-layout-01a24e80：有 2 个未提交改动，detached HEAD，闲置 6.4 天（差 0.6 天到 7 天线）
- xmas-w1-qa-text-20261207：有 4 个未提交改动，detached HEAD，闲置 6.4 天
- xmas-w1-qa-20261207：有 21 个未提交改动，无 MR，闲置 6.4 天
- xmas-w1-skin-qa-20261207：有 8 个未提交改动，无 MR，闲置 6.4 天
- xmas-uitape-optimization-20261207：有 7 个未提交改动，无 MR，闲置 6.0 天
- xmas-coupon-packs-dev-20261209：!6976 还开着，闲置 4.0 天
- checkin10-route-20261211（E）：有 736 个未提交改动，!7083 还开着，活跃会话保护
- fix-df-atlas-20261211：干净，但 HEAD 没有对应的 MR，闲置 0.3 天
- fix-master-skinpack-pop-20261213：!7307 还开着，名字带今天的日期
- xmas-cannon-nikke-df-20261212：!7210 还开着，活跃会话保护
- 以上 6.0~6.4 天的 4 个 worktree 在 1 天内会到 7 天线，到时可走「备份后删除」。
- 非登记目录（只列不碰）：E:\X3Worktrees\mm-sim-20261201（0.03G）、D:\X3Worktrees\checkin10-route-20261211（见待确认第 2 条）

<sub>exit=0 用时 103s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-13 22:12（正式）
**三盘余量**：C 8.0G（黄）/ D 16.2G（绿）/ E 4.7G（🔴红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `move_ok=false`）

**待确认（5 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘红灯（4.7G），系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的一笔
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 12.1 天，但里面有 1 个目录链接，所以不自动搬 ｜ 建议：人工确认链接指向后，再搬到 E 盘或删除（E 盘本身只剩 4.7G，搬过去会更紧，更适合清理）
3. D:\X3Tmp 3.34G、D:\CodexEvidence\Checkin10_20261211-spill 2.11G、D:\tmp_acc_r5_export 0.99G ｜ 共约 6.4G ｜ 过程目录，闲置约 2.2 天，不满 3 天 ｜ 建议：满 3 天后确认无用，可删，能给 D 盘腾出空间
4. E:\CodexEvidence（13.63G，含 38 个链接，闲置 2.2 天）、E:\x3-lfs-store（33G，近期有写入）｜ 红灯盘上的大头 ｜ 建议：先问负责会话是否还要用 CodexEvidence，用完后拆链接再清；x3-lfs-store 属于 LFS 缓存，只能 prune，不能手删
5. D:\X3Worktrees\xmas-w1-qa / xmas-w1-skin-qa / xmas-w1-qa-text / w1-wheel-layout / xmas-uitape-optimization ｜ 合计约 0.4G，都有未提交改动，且无 MR ｜ 闲置 6.1~6.4 天，明天满 7 天后可走备份后删除 ｜ 建议：先确认这些改动还要不要（后三个是 detached HEAD，系统不会自动删）

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：HEAD 之后有新提交且没有对应 MR，有活跃会话保护
- xmas-coupon-packs-dev-20261209：!6976 仍开着
- checkin10-route-20261211（E）：!7083 仍开着，736 处未提交改动，有会话保护；D 盘下的同名目录是非登记目录，不碰
- fix-df-atlas-20261211：干净，但 HEAD 没有对应 MR，闲置 10 小时
- fix-master-skinpack-pop-20261213：!7307 仍开着，名字带今天日期
- xmas-cannon-nikke-df-20261212：!7210 仍开着，有会话保护
- 共享 Unity 被 XmasCannon-Stage2 占用 9h39m，疑似挂死（>6h），建议 leader 确认
- 另有 E:\X3Worktrees\mm-sim-20261201（非登记目录，0.03G，不碰）

<sub>exit=0 用时 92s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
