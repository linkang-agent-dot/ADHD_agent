
---
# 磁盘监控 12-04 00:15（正式）
**三盘余量**：C 9.0G（黄）/ D 9.1G（黄）/ E 10.0G（黄）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 的备份已存在（E:\wt_backup_20261202\…），本次跳过，原目录没删
- 过程稿搬迁：无。D:\KB_广告过程稿 的 S32/S33/S34（共 0.75G）搬完会让 E 低于 15G，被拒

**待确认（6 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭（不是已合并），75 个未提交改动，已有备份 ｜ 建议：确认这些改动不要了就 remove，这样 D 盘能回收约 4.9G
2. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。三盘都是黄灯，这项收益最大
3. E:\X3Export 和 D:\X3Export 下 12-01 的 `xmas-*` 导出目录 ｜ 合计约 4.7G（十几个目录，每个约 0.46G）｜ 闲置约 2 天，未满 3 天线 ｜ 建议：确认不再用后批量删。到 3 天线后会自动进清理
4. D:\CodexEvidence\HeroSkinChroma_20261126 ｜ 2.34G ｜ 闲置 2.3 天 ｜ 建议：确认证据已归档后删除
5. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.60G ｜ 无 MR，588 个未提交改动，闲置 2.5 天 ｜ 建议：先问负责人是否还要，再决定备份或 remove
6. C 盘遗留 worktree：C:\x3p-wt-4078-a2-runtime-1124（0.27G，7 个未提交改动，无 MR，闲置 9.2 天）；C:\x3p-wt-mecha-preview-l10n-6a7（约 0G，5 个未提交改动，无 MR，闲置 10.4 天）｜ 建议：确认后 remove
- 补充：C:\x3-project\.git\lfs 可先跑 `git lfs prune --verify-remote --dry-run` 看量。D:\UGit\x2client 估计能回收 3~4G。这两项由你定。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，无 MR，闲置 242h
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无 MR
- monster-monopoly-df-20261125：git 干净，但 !6206 仍是 opened，没有 sha=HEAD 的 MR
- xmas-w1-art-fixes-20261202：有 75 个未提交改动，已备份（见待确认 1）
- mm-mainline-20261201：有 588 个未提交改动，无 MR
- 非登记目录 E:\X3Worktrees\mm-sim-20261201（0.12G）：只列出，不动

<sub>exit=0 用时 263s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 02:15（正式）
**三盘余量**：C 8.5G（黄）/ D 9.1G（黄）/ E 8.7G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，五条件无一项全满足）
- 备份：xmas-w1-art-fixes-20261202 已在 `E:\wt_backup_20261202\` 备份过，内容相同，本次跳过
- 过程稿搬迁：无。`D:\KB_广告过程稿` 的 S32、S33、S34 共 0.75G 搬完会让 E 低于 15G，`move_ok=false`

**待确认（6 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，但有 75 个未提交改动，已备份到 E ｜ 建议：确认备份可用且这批改动不要了，再 remove，可回收约 4.9G（D 盘）
2. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.6G ｜ 无 MR，588 个未提交改动（ProtoGen 产物居多），闲置 62 小时 ｜ 建议：确认是不是生成物残骸，是就 remove
3. `D:\CodexEvidence\HeroSkinChroma_20261126` ｜ 2.34G ｜ 过程目录，闲置 2.4 天 ｜ 建议：证据用完后删除，是 D 盘最大的单项
4. `E:\X3Export\*` 约 10 个，各约 0.46G，另有 `E:\X3Worktrees\_logs` 0.92G ｜ 共约 5.5G ｜ 圣诞 12-01 的导表过程目录，闲置约 2.2 天，未满 3 天 ｜ 建议：到 12-04 满 3 天后统一清理，也可以现在确认后提前清
5. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 无 MR，1 个 tsv 改动，闲置 244 小时 ｜ 建议：确认改动是否已落到别处，再 remove
6. C 盘 `x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 无 MR，闲置 9.3 天 ｜ 建议：同样确认改动是否已落到别处，再 remove

C 盘只有 1.14G「需确认」项，主要是 `ADHD_agent\KB` 下的录屏拆帧，建议搬到 D，但 D 也是黄灯。C 盘 worktree 很多（`x3p-wt-*`、`X3NEW4108` 等），MR 都已合并，但都在 2 天内有写入，暂时是保留项。

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有对应 MR，闲置 71.8 小时
- monster-monopoly-df-20261125：工作区干净，但 !6206 仍是 opened，且没有 sha 等于 HEAD 的 MR
- 非登记目录 `E:\X3Worktrees\mm-sim-20261201`（0.12G）：不是本套工具建的，不碰

<sub>exit=0 用时 196s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 04:14（正式）
**三盘余量**：C 7.6G（黄）/ D 10.6G（黄）/ E 8.7G（黄）。三盘都低于 15G，没有低于 5G 的。

**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空。
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed）。`wt-backup` 返回「同样内容已备份过」，已有备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`。这次没有新增写入，也没有删除。
- 过程稿搬迁：无。6 项候选都是 `move_ok=false`，原因都是搬完 E 会低于 15G，E 现在只有 8.7G。最大一项是 `圣诞双至尊实机录屏_20261201`，2.37G。

**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭（closed），有 75 个未提交改动，E 盘已有备份 ｜ 建议：确认备份完整、改动不要了，再 `wt-remove` 回收约 4.9G。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用到约 12G ｜ 建议：自定义上限 16~24G，重启后可回收 10~18G。这是 E 盘最大的回收空间。
3. `E:\X3Export\*` 和 `D:\X3Export\*`（xmas、small-wheel 系列，各约 0.46~0.51G，D 盘 2 个 + E 盘 7 个，共约 4G）｜ 12-01 的过程稿，已闲置 2.2~2.3 天，快到 3 天线 ｜ 建议：到线后由 cleanup 处理；如需马上腾空间，确认后手动删。
4. `D:\X3Rec_XmasW1_20261201`（3.59G）和 `D:\CodexEvidence\HeroSkinChroma_20261126`（2.34G）｜ 闲置 2.1 天、2.5 天 ｜ 建议：确认已交付后可删，共约 5.9G，D 盘最大的两项。
5. `E:\P2`（约 220G，10-22 后没动）和 `C:\x3-project\.git\lfs` ｜ 只给建议的大项 ｜ 建议：由你定，P2 仓整仓删或 `git lfs prune`；C 盘先跑 `git lfs prune --verify-remote --dry-run` 看量。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（D，0.84G）：有 1 个未提交改动，没有 sha=HEAD 的 MR，闲置 246h
- fishing-early-d16b-df-20261130（D，0.62G）：有 12 个未提交改动，没有 MR，闲置 74h
- monster-monopoly-df-20261125（D，2.32G）：git 干净，但没有 sha=HEAD 的 MR（!6206 还开着），闲置 12h
- mm-mainline-20261201（E，1.6G）：有 588 个未提交改动，没有 MR，闲置 64h
- 非登记目录 `E:\X3Worktrees\mm-sim-20261201`（0.12G）：不是本套工具建的，不碰
- C 盘 `x3p-wt-4078-a2-runtime-1124`（0.27G）、`x3p-wt-mecha-preview-l10n-6a7`：有未提交改动，没有 MR，闲置约 10 天。不在监控范围，仅供参考。

<sub>exit=0 用时 172s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 06:14（正式）
**三盘余量**：C 7.5G（黄）/ D 10.6G（黄）/ E 8.7G（黄）。三盘均低于 15G，没有红灯。
**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，五个登记 worktree 都不满足全部 5 条。
- 备份：`xmas-w1-art-fixes-20261202` 的备份已在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`，本次 `wt-backup` 返回「同样内容已备份过」，没有重复打包。
- 过程稿搬迁：无。`stage` 里 18 项 `move_ok=false`，原因都是 E 搬完会低于 15G（E 现 8.7G）。其中最大的是 `圣诞双至尊实机录屏_20261201`（2.37G），其次是 `异族大富翁实机录屏_R1_20261201` 下的 nuget（1.23G）和 server-build（1.48G）。
**待确认（6 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ MR !6513 已 closed，另有 75 个未提交改动。备份已存在。 ｜ 建议：确认备份完整后 `wt-remove`，可回收 D 盘约 4.9G。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘只剩 8.7G。 ｜ 建议：自定义上限 16~24G，重启后回收 10~18G。这是 E 盘最大的可回收项。
3. `D:\X3Rec_XmasW1_20261201`（3.59G）和 `D:\CodexEvidence\HeroSkinChroma_20261126`（2.34G） ｜ 共约 5.9G ｜ 都是 `agent_process_dir`，闲置约 2.2~2.5 天，还没到 3 天。 ｜ 建议：圣诞第 1 包验收完成后删除。D 盘现 10.6G，可回收约 5.9G。
4. `E:\X3Export\*` 和 `D:\X3Export\*` 共 9 个 df/xmas 导出目录 ｜ 每个约 0.46G，共约 4.2G ｜ 闲置约 2.3 天。 ｜ 建议：圣诞包合入后批量清理。
5. `E:\X3Worktrees\mm-mainline-20261201`（1.60G，588 个未提交改动，无 MR）和 `E:\X3Worktrees\_logs`（0.92G） ｜ 共约 2.5G ｜ 闲置约 2.8 天。 ｜ 建议：先确认 mm-mainline 的改动是否还要，再清理。
6. 大项只给建议，由你定：
   - `E:\P2` 约 220G，10-22 后没动，可整仓删或 `git lfs prune`。
   - `E:\D盘搬迁\CD_UI_NEW_2\.svn` 约 70G，可 `svn cleanup --vacuum-pristines`。
   - `D:\UGit\x2client` 做 `git lfs prune`，估 3~4G。
   - `C:\x3-project\.git\lfs` 先 `--dry-run` 看量，盘满时别跑 gc。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，且没有对应 MR（0.84G，闲置 248h）
- fishing-early-d16b-df-20261130：有 12 个未提交改动，且没有对应 MR（0.62G）
- monster-monopoly-df-20261125：工作区干净，但 MR !6206 仍是 opened（2.32G）
- xmas-w1-art-fixes-20261202：有 75 个未提交改动。HEAD 对应的 MR 已 closed，已备份。
- mm-mainline-20261201：有 588 个未提交改动，没有 MR（1.60G）
- `E:\X3Worktrees\mm-sim-20261201`（0.12G）不是登记的 worktree，不碰。
- C 盘的 `x3p-wt-*` 不在监控范围内。其中 `x3p-wt-4078-a2-runtime-1124`（0.27G，有未提交改动，无 MR）和 `x3p-wt-mecha-preview-l10n-6a7`（0.00G，有未提交改动，无 MR）已闲置超过 9 天，可以留意。

<sub>exit=0 用时 188s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 08:11（正式）
**三盘余量**：C 7.2G（黄）/ D 10.5G（黄）/ E 8.7G（黄）。三盘都低于 15G，没有红灯。

**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，没有同时满足 5 条的。
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed，75 个未提交改动）已在 `E:\wt_backup_20261202\` 备份过，这次跳过。只备份没删。
- 过程稿搬迁：无。17 项都是 `move_ok=false`，因为 E 搬完会低于 15G。

**待确认（5 条）**
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，75 个未提交改动（美术资源），已备份 ｜ 建议：确认备份完整后 remove；分支保留。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘只剩 8.7G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。这一项最能缓解 E 盘。
3. `D:\X3Rec_XmasW1_20261201`（3.59G）和 `D:\CodexEvidence\HeroSkinChroma_20261126`（2.34G） ｜ 圣诞过程稿，闲置 2.2~2.6 天 ｜ 建议：确认不再用后删。过 3 天线会自动进入清理。
4. `D:\KB_录屏过程稿\_D盘直写\圣诞双至尊实机录屏_20261201`（2.37G）和 `D:\X3Export` / `E:\X3Export` 下约 10 个 0.46G 的圣诞导出目录（约 4.6G） ｜ 过程稿，已过 3 天线但 E 盘放不下 ｜ 建议：确认后直接删，不要搬 E。
5. C 盘（7.2G）：`C:\x3p-wt-xmas-asteria-siren-20261203`（8.3G）、`C:\x3p-wt-xmas-puzzle-bg-20261203`（2.0G）、`C:\x3p-wt-xmas-digkeys-ui-20261203`（1.96G）等 MR 已合，目前只是 2 天内有写入而被保留 ｜ 建议：今天内确认不再用后 remove，可回收约 14G。

**其余未满足条件的 worktree**：
- `ai45301-vip-debt-master-20261123`（0.84G）：有 1 个未提交改动，HEAD 没有对应 MR，闲置 250h。
- `fishing-early-d16b-df-20261130`（0.62G）：有 12 个未提交改动，无 MR，闲置 78h。
- `monster-monopoly-df-20261125`（2.32G）：工作区干净，!6206 还开着，等合并。
- `E:\X3Worktrees\mm-mainline-20261201`（1.6G）：有 588 个未提交改动（ProtoGen 等产物），无 MR。
- `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）：有 7 个未提交改动，无 MR，闲置 9.6 天。
- `C:\x3p-wt-mecha-preview-l10n-6a7`：有 5 个 staged 改动，无 MR，闲置 10.8 天。
- 非登记目录（不碰）：`E:\X3Worktrees\mm-sim-20261201`（0.12G）。

<sub>exit=0 用时 189s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 10:16（正式）
**三盘余量**：C 0.8G（🔴红）/ D 10.5G（🟡黄）/ E 8.6G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，5 个登记 worktree 都不满足 5 条）
- 备份：xmas-w1-art-fixes-20261202 已在 `E:\wt_backup_20261202\` 备份过，内容相同，这次跳过
- 过程稿搬迁：无。20 项 `move_ok=false`，原因都是 E 盘搬完会低于 15G，最大一项是 `圣诞双至尊实机录屏_20261201`（2.37G）
**待确认（5 条）**：
1. C 盘整体 ｜ 余量 0.8G ｜ 红灯，C 上可直接删的只有 0.11G | 建议：优先把 C:\x3p-wt-* 里 MR 已合的 worktree 交给相应窗口收掉。这些目录都是近 2 天有写入，我这边不能动。已合的有 asteria-siren 8.30G（!6614）、puzzle-bg 2.00G（!6606）、digkeys-ui 1.96G（!6613）、march-fx 1.30G（!6612）。另外按「只给建议的大项」清单，`C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 看量，盘满时别跑 gc。
2. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 closed（不是 merged），有 75 个未提交改动，已备份到 E | 建议：确认这些改动不要了以后 remove，能腾 4.87G。
3. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G | 建议：改自定义上限 16~24G，重启后可回收 10~18G，是 E 盘最大的一块。
4. D:\X3Rec_XmasW1_20261201 3.59G、D:\CodexEvidence\HeroSkinChroma_20261126 2.34G、E:\X3Export\ 下约 8 个 xmas 导出目录（各 0.46~0.51G，合计约 4G） ｜ 闲置 2.3~2.7 天，快满 3 天 | 建议：确认不再需要后删，满 3 天后 disk_cleanup 可能自动处理。
5. E:\X3Worktrees\mm-mainline-20261201 1.60G（588 个未提交改动，无 MR，闲置约 3 天）、D:\X3Worktrees\ai45301-vip-debt-master-20261123 0.84G（1 个改动，无 MR，闲置 10 天）、fishing-early-d16b-df-20261130 0.62G（12 个改动，无 MR） | 建议：让各自负责的窗口确认有没有需要保留的改动，没有就 remove。mm-mainline 的 588 个改动像是 ProtoGen 产物，多半是残骸。
**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（2.32G）：!6206 还是 opened，没有 sha=HEAD 的 MR，git 干净
- mm-sim-20261201（E，0.12G）：未登记 worktree，不是本套工具建的，不碰，只列出

<sub>exit=0 用时 283s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 12:16（正式）
**三盘余量**：C 4.0G（🔴红）/ D 10.9G（🟡黄）/ E 11.4G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足 5 条的）
- 备份：`xmas-w1-art-fixes-20261202` 在 E:\wt_backup_20261202 已有同内容备份，本次跳过，未再打包
- 过程稿搬迁：无（22 个候选全部 `move_ok=false`，原因都是 E 搬完会低于 15G）

**待确认（6 条）**
1. C 盘整体 ｜ 余量 4.0G，红灯 ｜ 扫描显示 C 上可直接删 0G，需确认仅 0.76G，空间主要在 worktree 和 .git/lfs ｜ 建议：先清 C 盘已合并的 worktree（见第 2 条），再看 `C:\x3-project\.git\lfs` 做 `git lfs prune --verify-remote --dry-run`（盘满时别跑 gc）
2. C:\x3p-wt-* / C:\X3*_2026120x 一批已合并 worktree ｜ 合计约 27G（asteria-siren 8.30G、asteria-q4 5.08G、puzzle-bg 2.00G、digkeys-ui 1.96G、march-fx 1.30G 等）｜ MR 均已合并（!6614、!6645、!6606、!6613、!6612 等），但闲置不足 2 天，工具未动 ｜ 建议：确认没人再用后 remove，这是回收 C 盘的最大来源
3. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 E:\wt_backup_20261202 ｜ 建议：确认备份可用且改动不要了，再 remove
4. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，E 盘可借此脱离黄灯
5. E:\X3Worktrees\_logs ｜ 0.92G ｜ 扫描判定「可直接删」，已闲置 3 天，但 ClaudeDiskCleanup 还没处理 ｜ 建议：等下一轮自动清理，或查该任务为何没删
6. D:\X3Export\ 与 E:\X3Export\ 下 xmas-* / small-wheel-* 过程目录 ｜ 约 6G（D 约 3.6G + E 约 2.3G，闲置约 2~2.6 天）｜ 差几小时到 3 天，D 盘 `X3Rec_XmasW1_20261201`（3.59G）也是同类 ｜ 建议：过 3 天后让自动清理接手，注意 `small-wheel-r4` 含 82 个 junction，必须先拆链接再删

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，没有对应 MR，已闲置 254h（约 10.6 天），0.84G
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有对应 MR，0.62G
- monster-monopoly-df-20261125：工作区干净，但 !6206 仍是 opened，且有活跃会话占用，2.32G
- mm-mainline-20261201（E）：有 588 个未提交改动，没有对应 MR，1.60G
- E:\X3Worktrees\mm-sim-20261201：不是登记的 worktree，不碰，只列出
- 共享 Unity：空闲，状态正常，但桥接端口不通

<sub>exit=0 用时 320s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 14:15（正式）
**三盘余量**：C 6.8G（黄）/ D 11.1G（黄）/ E 21.7G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，5 条没有全满足的）
- 备份：xmas-w1-art-fixes-20261202（4.87G）此前已备份到 `E:\wt_backup_20261202\`，本次跳过，没有重复备份。
- 过程稿搬迁：`圣诞双至尊实机录屏_20261201`（2.27G）搬到 E 盘的命令已启动，搬了约 2 分钟还没跑完。E 盘余量已从 23.9G 降到 21.7G，说明正在复制。本次拿不到最终结果，也不再启动其他搬迁，避免并发把 E 盘挤到 15G 以下。下一轮 facts 会显示是否搬完。
- 其余 `move_ok=true` 的过程稿本轮暂缓：`异族大富翁…R1\server-build` 1.48G、`nuget` 1.23G、`overlay-rehearsal` 0.98G，以及小项和 `D:\KB_广告过程稿\S32/S33/S34`。
**待确认（4 条）**：
1. C 盘 ｜ 余量 6.8G ｜ 黄灯，接近红线 5G，本次没有能处理 C 盘的自动项 ｜ 建议：看 `scan_latest.md` 里 C 盘「需确认」大项，人工挑选清理。
2. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭，但有 75 个未提交改动，已备份在 `E:\wt_backup_20261202\` ｜ 建议：确认不再需要后 remove，可释放 4.87G。
3. D 盘过程稿 ｜ 约 7G（`圣诞双至尊实机录屏` 搬迁中，另有 `异族大富翁_R1` 约 4.3G） ｜ 搬迁受 E 盘「搬完需 ≥15G」限制，只能分批 ｜ 建议：等下一轮继续搬，同时清理 E 盘空间。
4. 共享 Unity 状态 ｜ — ｜ `x3_unity_lease status` 报 exit 3（环境异常）：桥接不通，主仓 git status 101 条，比基线 58 多 43 条，登记状态为 leader 空闲 ｜ 建议：leader 确认主仓多出的 43 条改动是否预期。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动，没有 sha=HEAD 的 MR，闲置 256 小时
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，没有 sha=HEAD 的 MR，闲置 84 小时
- monster-monopoly-df-20261125（2.32G）：没有 sha=HEAD 的 MR，且有活跃会话占用
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动，没有 sha=HEAD 的 MR
- 非登记目录 `E:\X3Worktrees\mm-sim-20261201`（0.12G）：不是本套工具建的，不碰

<sub>exit=0 用时 286s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

## 16:11（正式）运行失败：exit= timeout= 用时 0s，没解析到 REPORT 块
低于15G：C:9.2G D:13.9G
```n

```

## 18:11（正式）运行失败：exit= timeout= 用时 0s，没解析到 REPORT 块
低于15G：C:7.2G
```n

```

---
# 磁盘监控 12-04 20:26（正式）
**三盘余量**：C 8.7G（黄）/ D 18.1G（绿）/ E 17.9G（绿）
（开始时 C 8.8 / D 14.4 / E 21.7，D 因过程稿搬迁回到绿灯）

**本次自动处理**：
- 删除 worktree：无（5 个都不满足五条件）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，MR !6513 closed，75 个未提交）此前已备份到 `E:\wt_backup_20261202\`，本次跳过
- 过程稿搬迁（D→E，SHA256 校验通过，原位留目录链接）：`异族大富翁实机录屏_R1_20261201` 下的 `server-build` 1.48G、`nuget` 1.23G、`overlay-rehearsal` 0.98G，共约 3.7G
- 其余 `move_ok=true` 的过程稿合计约 1.9G（`dotnet-home`、`main_repo_baseline`、`monster-tests`、广告 `S32/S33/S34` 等）。E 已降到 17.9G，再搬会逼近 15G 底线，本次停手

**待确认（4 条）**：
1. C 盘 ｜ 余量 8.7G ｜ 黄灯，本次未自动处理 ｜ 建议：看 `scan_latest.md` 的「需确认」项（我没有 C 盘可执行的清理动作）
2. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ MR !6513 已关闭，但有 75 个未提交改动（已备份）｜ 建议：确认改动不要后，批准 remove 以释放 4.87G
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 内含 1 个目录链接，不自动搬 ｜ 建议：人工检查链接指向后手动搬到 E，或直接清理
4. E 盘 ｜ 17.9G ｜ 过程稿搬迁已把余量压到接近 15G 底线 ｜ 建议：E 上 `mm-mainline-20261201`（588 个未提交，80 小时无写入）如不再需要可清理

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，无对应 MR，262 小时无写入
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无对应 MR，90 小时无写入
- monster-monopoly-df-20261125：git 干净，但无对应 MR，且被活跃会话保护
- mm-mainline-20261201（E）：有 588 个未提交改动，无对应 MR

<sub>exit=0 用时 923s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-04 22:12（正式）
**三盘余量**：C 18.7G（绿）/ D 17.0G（绿）/ E 18.7G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，5 个 worktree 都不满足全部 5 条）
- 备份：未执行。对 xmas-w1-art-fixes-20261202 跑 `wt-backup` 时被权限拒绝（Bash 在 don't ask 模式下被拒），没有绕过。
- 过程稿搬迁：未执行。28 个目录 `move_ok=true`，合计约 2.2G，原因同上，没有尝试 `stage-move`。
**待确认（3 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动（NP_104_map.png 等图片），54 小时无写入 ｜ 建议：确认这些图不要后，手动备份到 E:\wt_backup_20261204\，再 remove。当前三盘都是绿灯，不急。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 3.1 天，里面有 1 个目录链接，工具不自动搬 ｜ 建议：人工看一下链接指向，再决定手动搬到 E 盘。
3. D:\KB_录屏过程稿\_D盘直写\ 下 27 个小目录加 D:\KB_广告过程稿\S32、S33、S34 ｜ 合计约 2.2G，`move_ok=true` ｜ 本次未搬 ｜ 建议：下次在有执行权限的环境跑 `stage-move`，或确认 E 盘搬完仍高于 15G 后手动搬。D 盘 17.0G 离黄灯只差 2G，这批值得搬。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动，没有 sha=HEAD 的 MR，闲置 264 小时（0.84G）
- fishing-early-d16b-df-20261130：12 个未提交改动，没有 MR，闲置 92 小时（0.62G）
- monster-monopoly-df-20261125：干净，但没有 MR，且被活跃会话保护（2.32G）
- mm-mainline-20261201（E 盘）：588 个未提交改动，没有 MR，闲置 82 小时（1.6G）

<sub>exit=0 用时 69s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
