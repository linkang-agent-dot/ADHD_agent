
---
# 磁盘监控 12-03 00:15（正式）
**三盘余量**：C 34.4G（绿）/ D 6.2G（黄，开始时 1.9G 红）/ E 8.2G（黄）
**本次自动处理**：
- 删除 worktree（共 8 个，分支都保留）：
  - D：fishing-early-extra-master-20261201（1.17G，!6408 closed）
  - D：fix-cumrecharge-progress-df-20261202（0.08G，!6509 merged）
  - D：xmas-bg-polish-20261202（0.16G，!6534 merged）
  - D：xmas-calendar-fix-20261202（0.61G，!6508 merged）
  - D：xmas-chroma-icons-20261202（0.57G，!6511 merged）
  - D：xmas-w1-art-v2-20261202（0.75G，!6529 merged）
  - D：xmas-w1-ui-fixes-20261202（0.79G，!6512 merged）
  - E：xmas-samira-legend-chroma-df-20261201（0.59G，!6497 merged）
- 备份：xmas-w1-art-fixes-20261202 的 75 个未提交改动此前已备份到 E:\wt_backup_20261202\，本次跳过。
- 过程稿搬迁：无（没有超过 3 天的候选）。
**待确认（5 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已 closed，但有 75 个未提交的美术改动（已备份） ｜ 建议：确认这批改动已被 v2（!6529 merged）取代后 remove。这是 D 盘最大的单项。
2. D:\X3Export\ 下 11-30 的过程目录，共 10 个（fishing-early-d16 系列、xmas-reprise、cardbook-bpprivilege、xmas-supreme-df、xmas-cardbook、xmas-alicia-cg-df、xmas-club17-df 等） ｜ 约 4.9G ｜ 闲置 2.1~2.6 天，差一点满 3 天 ｜ 建议：对应 MR 都已完成就手动删，或等满 3 天后由 cleanup 处理。
3. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 无 MR，有 1 个未提交的 tsv 改动，闲置 9 天 ｜ 建议：确认是否还要，不要就 remove。
4. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 无 MR，有未提交改动，闲置 8 天 ｜ 建议：确认后 remove；C:\x3p-wt-mecha-preview-l10n-6a7 同理，只占 0.00G。
5. D:\_claude_archive ｜ 2.34G ｜ 旧会话归档 ｜ 建议：D 盘继续紧张时才考虑，删了查不回历史会话。另外 E:\x3-lfs-store 占 29G（保留项），E 盘只剩 8.2G，建议看看能不能瘦身。
**其余未满足条件的 worktree**：
- D:ai45301-vip-debt-master：有未提交改动，且没有 sha 对应的 MR
- D:fishing-early-d16b-df：有 12 个未提交改动，且没有 MR
- D:monster-monopoly-df-20261125：!6206 还开着，2.5 小时内有写入，有活跃会话占用
- D:xmas-cardbook-ui-theme：!6537 已 merged，但 2.3 小时内有写入，有活跃会话占用（下次再评估）
- D:xmas-w1-art-fixes：有 75 个未提交改动（见待确认 1）
- E:mm-mainline-20261201：有 588 个未提交改动，且没有 MR
- E:monster-monopoly-config-m4：HEAD 没有对应的 MR
- E:xmas-w1-precheck-20261201：detached，没有 MR，占 3.36G
- 非登记目录（不碰）：D:blackgold-frame-evidence-20261130、D:fishing-early-d16-df-20261130（0.77G）、E:mm-sim-20261201

<sub>exit=0 用时 258s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 02:14（正式）
**三盘余量**：C 34.4G（绿）/ D 6.2G（黄）/ E 8.2G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`xmas-w1-art-fixes-20261202` 之前已备份过相同内容，已跳过（备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`）
- 过程稿搬迁：无（`stage` 为空）

**待确认（5 条）**
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动（美术资源），已备份到 E ｜ 建议：确认备份完整、改动不要了之后 remove，可回收 D 约 4.9G
2. `D:\X3Export\*-20261130` 共约 12 个目录（每个 0.45~0.92G，合计约 6G，含 `fishing-early-d16-20261130` 0.92G）｜ 过程稿，闲置 2.2~2.7 天，快满 3 天 ｜ 建议：下一轮满 3 天后确认清理，D 盘黄灯可立刻回收约 6G
3. `D:\X3Worktrees\fishing-early-d16-df-20261130` ｜ 0.77G ｜ 非登记目录，内含 18 个 junction ｜ 建议：确认已无用后，先拆链接再删
4. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 闲置 9.2 天，有 1 个未提交改动（DebtRecycle.tsv），无 MR ｜ 建议：确认改动是否需要。要就提 MR，不要就 remove
5. `C:\x3p-wt-4078-a2-runtime-1124` 0.27G 和 `C:\x3p-wt-mecha-preview-l10n-6a7` 0.00G ｜ 闲置 8~9 天，有未提交改动，无 MR ｜ 建议：确认后处理。C 盘不紧张，优先级低

另有两点：
- D、E 盘接近黄灯边界，E 盘 `x3-lfs-store` 占 29G，是近期有写入的保护项，不动。
- `D:\_claude_archive` 2.34G 是旧会话归档，删了查不回历史会话，需你拍板。

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无 MR
- monster-monopoly-df-20261125：!6206 仍开着，4.5 小时前有写入，有活跃会话
- xmas-cardbook-ui-theme-20261202：!6537 已合并，但 4.3 小时前有写入，约 2 小时后可删
- mm-mainline-20261201：有 588 个未提交改动，无 MR
- monster-monopoly-config-m4：无 MR
- xmas-w1-precheck-20261201：detached，无 MR
- ai45301-vip-debt-master-20261123：有未提交改动，无 MR

<sub>exit=0 用时 190s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 04:14（正式）
**三盘余量**：C 34.4G（绿）/ D 6.4G（黄）/ E 8.2G（黄）
**本次自动处理**：
- 删除 worktree：xmas-cardbook-ui-theme-20261202（0.13G，!6537 merged，分支保留）
- 备份：xmas-w1-art-fixes-20261202 已在 E:\wt_backup_20261202 有同内容备份（本次跳过，未删原目录）
- 过程稿搬迁：无（没有超 3 天的候选）

**待确认（5 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭，仍有 75 个未提交改动（已备份到 E:\wt_backup_20261202）｜ 建议：确认备份完整、改动不要了，就 remove，D 盘可回收约 4.9G
2. D:\X3Export\* 的 11-30 / 12-01 过程目录（约 15 个，合计约 6G，都是 0.45G 左右一份）｜ 闲置 2.1~2.8 天，快满 3 天 ｜ 建议：D 盘黄灯，确认这些导出不再用就删，满 3 天后可被自动流程接手
3. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的回收点
4. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.6G ｜ 588 个未提交改动（多为 ProtoGen 导出物），无 MR，闲置 40h ｜ 建议：确认是导表残骸后清理，或补提 MR
5. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 闲置 9 天，无 MR，有 1 个 tsv 改动（DebtRecycle）｜ 建议：确认这条改动是否还要，不要就 remove

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- monster-monopoly-df-20261125：!6206 MR 还开着
- monster-monopoly-config-m4（E）：无对应 MR，闲置 41h
- xmas-w1-precheck-20261201（E）：detached，无 MR，3.36G
- 非登记目录（只列不碰）：blackgold-frame-evidence-20261130、fishing-early-d16-df-20261130（0.77G）、E:\mm-sim-20261201

<sub>exit=0 用时 189s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 06:14（正式）
**三盘余量**：C 34.2G（绿）/ D 6.4G（黄）/ E 8.2G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已在 `E:\wt_backup_20261202\` 备份过，内容相同，本次跳过。只备份没删。
- 过程稿搬迁：无（`stage` 为空）

**待确认（6 条）**
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，但有 75 个未提交改动（NP_104_map.png 等 UI 贴图）；已备份 ｜ 建议：确认改动已进别的 MR 或已不需要后 remove。可立刻回收 D 盘 4.9G。
2. D:\X3Export\ 下 11-30 的 12 个过程目录 ｜ 合计约 5.5G，每个约 0.45G（fishing-early-d16 系列、xmas-reprise、cardbook-*、xmas-supreme-df 等）｜ 闲置约 2.4~2.8 天，快满 3 天，不满足自动清理 ｜ 建议：确认已不用后整批 delete。另有 `D:\X3Export\fishing-early-d16-20261130`（0.92G）和 `D:\X3Worktrees\fishing-early-d16-df-20261130`（0.77G，含 18 个链接，要先拆链接）。
3. `E:\P2` ｜ 约 220G ｜ 10-22 后没动 ｜ 建议：用户定是否整仓删或 `git lfs prune`。这是 E 盘最大的一块。
4. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。
5. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 闲置 9.3 天，无 MR，有 1 个未提交 tsv 改动（DebtRecycle）｜ 建议：确认这个改动还要不要，不要就 remove。同类还有 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，7 个改动加 2 个未跟踪）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（5 个改动），都闲置 9 天以上。
6. `D:\_claude_archive` ｜ 2.34G ｜ 旧会话归档，闲置 7.4 天 ｜ 建议：删了就查不回历史会话，要删需用户拍板。另有 `D:\UGit\x2client` 做 `git lfs prune`，预估 3~4G。

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130（0.62G）：有 12 个暂存改动（M 状态），无 MR，闲置 2.2 天
- monster-monopoly-df-20261125（2.32G）：!6206 还开着，闲置 0.4 天
- mm-mainline-20261201（E，1.6G）：有 588 个未提交改动，无 MR
- monster-monopoly-config-m4（E，1.01G）：无 MR，工作区干净，闲置 1.8 天
- xmas-w1-precheck-20261201（E，3.36G）：detached，无 MR，工作区干净，闲置 1.3 天
- 非登记目录（不碰）：blackgold-frame-evidence-20261130、fishing-early-d16-df-20261130、mm-sim-20261201

<sub>exit=0 用时 184s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 08:16（正式）
**三盘余量**：C 32.6G（绿）/ D 6.4G（黄）/ E 6.5G（黄；08:16 scan 时一度只有 2.1G，已进红线，波动大）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed）此前已备份到 `E:\wt_backup_20261202\`，内容相同，本次跳过。只备份不删。
- 过程稿搬迁：无（`stage` 为空）

**待确认（5 条）**：
1. E 盘余量 ｜ 6.5G（scan 时 2.1G）｜ 最大占用是 `E:\x3-lfs-store` 29.2G（今天仍在写）、`E:\pagefile.sys` 约 35G、`E:\P2` 约 220G ｜ 建议：先看谁在往 E 盘写。分页文件改自定义上限 16~24G 重启后可回收 10~18G。`E:\P2` 整仓处理由你定。
2. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 E ｜ 建议：确认这些改动不要后，再 remove 释放 D 盘 4.9G。
3. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 无 MR，1 个未提交改动（DebtRecycle.tsv），闲置 9.4 天 ｜ 建议：确认改动是否作废，作废则 remove。
4. `D:\X3Export\*-20261130` 共 12 个目录 ｜ 约 5.7G ｜ 过程导出目录，闲置 2.2~2.9 天，快满 3 天，另有 `D:\X3Worktrees\fishing-early-d16-df-20261130`（0.77G，含 18 个 junction）｜ 建议：到 3 天后确认删除，是 D 盘最快的回收来源。
5. C 盘残留 worktree：`C:\x3p-wt-4078-a2-runtime-1124`（0.27G，7 个未提交改动 + 2 个未跟踪）、`C:\x3p-wt-mecha-preview-l10n-6a7`（5 个未提交改动），均无 MR，闲置 8~10 天 ｜ 建议：确认后 remove。C 盘 32.6G，不急。

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130（D，0.62G）：12 个未提交改动，无 MR，闲置 53.8h
- monster-monopoly-df-20261125（D，2.32G）：!6206 仍 opened，闲置 10.5h
- mm-mainline-20261201（E，1.6G）：588 个未提交改动，无 MR，闲置 44h
- monster-monopoly-config-m4（E，1.01G）：无 MR，闲置 45h
- xmas-w1-precheck-20261201（E，3.36G）：detached，无 MR，闲置 34h
- 非登记目录（不碰）：D:\X3Worktrees\blackgold-frame-evidence-20261130、D:\X3Worktrees\fishing-early-d16-df-20261130、E:\X3Worktrees\mm-sim-20261201

备注：共享 Unity 被 XmasW1-FinalRec 占用 1h38m，不碰。

<sub>exit=0 用时 312s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 10:17（正式）
**三盘余量**：C 28.4G（绿）/ D 6.4G（黄）/ E 4.0G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，7 个登记 worktree 都有条件不满足）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，75 个未提交改动）早已备份到 `E:\wt_backup_20261202\`，本次是同内容跳过，没有新增占用
- 过程稿搬迁：无（`stage` 为空）
**待确认（5 条）**：
1. `E:\pagefile.sys` ｜约 35G ｜E 盘红灯，峰值只用约 12G ｜建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的单项收益
2. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜4.87G ｜!6513 closed（不是 merged），75 个未提交改动，已备份到 E ｜建议：确认改动已无用或已进别的 MR 后 `wt-remove`，可释放 D 约 4.9G
3. `D:\X3Export\*-20261130`（约 14 个，每个 0.45~0.92G，合计约 6G）｜闲置 2.3~2.9 天，快满 3 天 ｜建议：明天 3 天线过后会进自动清理。D 盘黄灯，可提前人工确认删除
4. `E:\P2`、`D:\UGit\x2client`、`E:\D盘搬迁\CD_UI_NEW_2\.svn` ｜P2 约 220G、svn pristine 约 70G、x2client 估 3~4G ｜P2 自 10-22 后没动 ｜建议：由你定是否整仓删，或跑 `git lfs prune` / `svn cleanup --vacuum-pristines`
5. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜0.84G ｜无 MR，1 个未提交的 tsv 改动，闲置 9.5 天 ｜建议：确认改动是否要保留，不要就 remove
**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- monster-monopoly-df-20261125：!6206 MR 还开着
- mm-mainline-20261201（E 盘）：588 个未提交改动，无 MR
- monster-monopoly-config-m4（E 盘）：干净，但无 MR
- xmas-w1-precheck-20261201（E 盘）：detached，干净，无 MR
- 非登记目录（不碰）：blackgold-frame-evidence-20261130、fishing-early-d16-df-20261130、mm-sim-20261201

<sub>exit=0 用时 384s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 12:13（正式）
**三盘余量**：C 27.2G（绿）/ D 4.7G（🔴红）/ E 5.5G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（wt_eligible 为空）
- 备份：xmas-w1-art-fixes-20261202 已有同内容备份，跳过（`E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`）
- 过程稿搬迁：无。6 个目录（D:\KB_广告过程稿 S32/S33/S34，共约 0.5G）都被拒，原因是 E 搬完会低于 15G
- 共享 Unity：MonsterMonopoly-Pass12-R4 占用中（实机录屏，约 0h56m）

**待确认（5 条）**
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 E ｜ 建议：确认备份没问题后 remove，D 盘能回收约 4.9G，是最大的一项
2. D 盘 `D:\X3Export\*-20261130` 等约 14 个过程目录 ｜ 合计约 6.5G（来自 10:17 的 scan） ｜ 都是闲置 2.3~2.9 天，快满 3 天 ｜ 建议：到 3 天后让清理任务处理，或现在人工确认后删除
3. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 无 MR，有 1 个未提交的 tsv 改动，已闲置 9.6 天 ｜ 建议：确认改动是否要保留，不要的话 remove
4. `D:\X3Worktrees\fishing-early-d16b-df-20261130` ｜ 0.62G ｜ 无 MR，有 12 个暂存改动 ｜ 建议：问负责人，不要了就 remove
5. E 盘 5.5G ｜ 系统分页文件约 35G，峰值只用约 12G ｜ 建议：把分页文件上限改成 16~24G，重启后可回收 10~18G；`E:\X3Worktrees\mm-mainline-20261201`（588 个未提交改动，1.6G）也请确认是否还要

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：MR !6206 还开着，且 0 小时内有写入，有活跃会话
- mm-mainline-20261201（E）：有 588 个未提交改动，没有对应 MR
- xmas-w1-precheck-20261201（E，3.36G）：git 干净，但没有 sha 等于 HEAD 的 MR（detached HEAD）
- 非登记目录（不碰）：blackgold-frame-evidence-20261130、fishing-early-d16-df-20261130（0.77G）、E:\mm-sim-20261201

<sub>exit=0 用时 162s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 14:12（正式）
**三盘余量**：C 27.1G（绿）/ D 7.0G（黄）/ E 5.6G（黄，scan 时 5.3G，贴近红线）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足 5 条的）
- 备份：`xmas-w1-art-fixes-20261202` 同样内容已备份过，跳过（`E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`）
- 过程稿搬迁：无。D:\KB_广告过程稿 的 S32 build/prompts/qa/ref、S33、S34 共 6 项已超 3 天，但搬完 E 会低于 15G，只报告

**待确认（5 条）**：
1. E:\wt_backup_20261202 ｜ 约 4.9G ｜ 备份已在 E，E 仅余 5.6G ｜ 建议：先确认备份完好，再对 D:\X3Worktrees\xmas-w1-art-fixes-20261202 执行 remove（!6513 已 closed，有 75 个未提交改动）。D 盘可释放 4.87G；备份留在 E 会继续占 E 的空间
2. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.6G ｜ 588 个未提交改动（ProtoGen 产物居多）、无 MR、闲置约 50h ｜ 建议：确认 ProtoGen 是产物可丢后 remove
3. E:\X3Worktrees\_logs ｜ 0.92G ｜ 闲置 2.1 天的日志 ｜ 建议：E 盘紧张，确认后删
4. D:\X3Export\ 下 11-30 的导出目录 ｜ 合计约 3.3G（xmas-reprise、cardbook-bpprivilege、xmas-supreme-df、xmas-cardbook、xmas-alicia-cg-df、xmas-club17-df、fishing-early-localtest，各 0.45~0.53G）｜ 闲置 2.7~2.9 天，快到 3 天线 ｜ 建议：确认没人用后由 cleanup 清理，D 盘可回收约 3.3G
5. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 无 MR，1 个未提交改动（DebtRecycle.tsv），闲置 9.7 天 ｜ 建议：确认改动是否要保留，不要就 remove

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- monster-monopoly-df-20261125：!6206 仍开着，1.6h 前有写入，有活跃会话占用
- xmas-w1-precheck-20261201（E，3.36G）：detached，无 MR（HEAD 无对应 MR），git 干净
- 非登记目录（不碰）：D:\X3Worktrees\blackgold-frame-evidence-20261130、D:\X3Worktrees\fishing-early-d16-df-20261130、E:\X3Worktrees\mm-sim-20261201
- 共享 Unity 被 XmasW1-ShortReshoot-20261203 占用中

<sub>exit=0 用时 158s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 16:23（正式）
**三盘余量**：C 22.9G（绿）/ D 7.2G（黄）/ E 0.6G（红）。facts 采样 16:15 时 E 只有 0.6G，scan 16:22 时已显示 8.5G，仍低于 15G。E 在短时间内波动很大，值得查。
**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，没有满足五条件的。
- 备份：xmas-w1-art-fixes-20261202 已有备份（`E:\wt_backup_20261202\`），本次跳过，原因是「同样内容已备份过」。
- 过程稿搬迁：无。`D:\KB_广告过程稿` 的 S32/S33/S34 共 0.75G，因为 E 搬完会低于 15G，全部 `move_ok=false`。
**待确认（5 条）**：
1. `E:\` 整盘｜E 红灯 0.6G，scan 时 8.5G｜E 余量在 15 分钟内波动，且低于红线｜建议：先看谁在写 E，重点是 `E:\x3-lfs-store`（29.4G，今天 15:51 还在写）。另有 `pagefile.sys` 约 35G，可改自定义上限 16~24G，重启后回收 10~18G。
2. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已 closed，但有 75 个未提交改动 ｜ 已备份到 E。建议确认备份可用、改动不要了之后 remove。注意 E 紧张，备份本身占 E 的空间。
3. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.6G ｜ 无 MR，588 个未提交改动（ProtoGen bytes 等，疑似导表产物）｜ 建议确认是否可丢，可丢则 remove。
4. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 无 MR，1 个未提交改动（DebtRecycle.tsv），闲置 9.8 天 ｜ 建议确认该改动是否要保留，否则 remove。
5. D 黄灯（7.2G）：`D:\X3Export\*` 过程目录合计约 3G（xmas-reprise、cardbook、alicia-cg、club17 等 0.45~0.53G 各一个，已闲置 2.8 天）｜建议确认不再用后删除。另外 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，无 MR，闲置 8.9 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（几乎 0G，无 MR，闲置 10.1 天）也都有未提交改动，可一并处理。
**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR。
- monster-monopoly-df-20261125：!6206 还开着，0.3 小时前有写入，活跃会话保护中。
- xmas-w1-precheck-20261201（E，detached）：干净，但无 MR，闲置 41.8 小时。
- 非登记目录（不碰）：`D:\X3Worktrees\blackgold-frame-evidence-20261130`、`E:\X3Worktrees\mm-sim-20261201`。
- 共享 Unity：MonsterMonopoly-Pass14-R5 占用中（实机录屏，已占 0h56m），桥接不通，主仓 git 差 +4 条。属环境提示，不处理。

<sub>exit=0 用时 710s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 18:14（正式）
**三盘余量**：C 17.2G（绿）/ D 7.2G（黄）/ E 9.7G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202（4.87G，!6513 closed，75 个未提交改动）同样内容已在 `E:\wt_backup_20261202\` 备份过，本次跳过，未删除
- 过程稿搬迁：无。D:\KB_广告过程稿 的 S32 / S33 / S34（0.37 / 0.26 / 0.12G）`move_ok=false`，E 搬完会低于 15G
**待确认（5 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭，75 个未提交改动，已备份到 E:\wt_backup_20261202 ｜ 建议：确认备份完整、改动不要后，执行 remove，可回收 D 盘约 4.9G
2. D:\X3Export 下 6 个导出目录（xmas-reprise、cardbook-bpprivilege、xmas-cardbook、xmas-alicia-cg-df、fishing-early-localtest-58a3、xmas-club17-df）｜ 各约 0.45~0.53G，合计约 2.8G ｜ 过程稿，闲置 2.7~3.0 天 ｜ 建议：确认不再用后清掉。xmas-club17-df 已满 3 天，在「可直接删」清单里，下一轮每小时清理可能处理
3. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.60G ｜ 588 个未提交改动，无 MR，闲置 2.3 天 ｜ 建议：ProtoGen 等导表产物残骸的可能性大，确认后 remove，可回收 E 盘 1.6G
4. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G。E 盘 9.7G 的最大解法
5. E:\X3Worktrees\_logs ｜ 0.92G ｜ 闲置 2.3 天 ｜ 建议：确认日志不用后清理。另外 D:\_claude_archive（2.45G，旧会话归档，删了查不回历史会话）可由用户决定
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动（DebtRecycle.tsv），没有 MR，闲置 236h
- fishing-early-d16b-df-20261130：12 个未提交改动（staged），没有 MR
- monster-monopoly-df-20261125：MR !6206 仍开着，2.3h 内有写入，有活跃会话占用
- mm-mainline-20261201：588 个未提交改动，没有 MR
- xmas-w1-precheck-20261201：detached HEAD，没有 MR，闲置 43.8h
- 非登记目录（不碰）：D:\X3Worktrees\blackgold-frame-evidence-20261130、E:\X3Worktrees\mm-sim-20261201

<sub>exit=0 用时 181s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 20:30（正式）
**三盘余量**：C 11.2G（黄，20:17 时曾低至 3.1G 红，波动大）/ D 7.6G（黄）/ E 4.0G（红，一直在降）
**本次自动处理**：
- 删除 worktree：无，`wt_eligible` 为空。
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed）此前已备份过，本次跳过。备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`。备份只备份不删。
- 过程稿搬迁：无。D:\KB_广告过程稿 的 S32、S33、S34 共 0.75G，`move_ok=false`，因为 E 搬完会低于 15G。
- 另有提示：共享 Unity 状态检查返回 exit 3（主仓 git status 超时），Unity 登记状态为空闲。

**待确认（6 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已 closed，有 75 个未提交改动，已备份到 E ｜ 建议：确认备份完整、改动不要后，`wt-remove`，可回收 D 盘 4.87G。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：E 盘已红，改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的一笔。
3. `E:\P2` ｜ 约 220G ｜ P2 客户端仓，10-22 后没动 ｜ 建议：由你定，整仓删或 `git lfs prune`，E 盘一次性解压力。
4. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，588 个未提交改动（多为 ProtoGen 产物），闲置 2.3 天 ｜ 建议：确认是不是 ProtoGen 残骸，是则备份后 remove。
5. `D:\CodexEvidence\HeroSkinChroma_20261126` ｜ 2.34G ｜ 闲置 2.1 天，再过 1 天可自动清 ｜ 建议：确认证据已归档后删除。
6. `D:\X3Export\` 下一批 xmas、fishing 导出目录，每个约 0.45G，共 5 个以上，闲置 2~3 天（如 `cardbook-bpprivilege-20261130`、`xmas-cardbook-20261130`、`xmas-samira-chroma-rank-20261201`、`fishing-early-localtest-58a3-20261130`） ｜ 约 2.3G ｜ 建议：确认导表验证已完成后批量删。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（D）：有 1 个未提交改动，无 MR，闲置 238h
- fishing-early-d16b-df-20261130（D）：有 12 个未提交改动，无 MR
- monster-monopoly-df-20261125（D）：!6206 仍 opened，4.3h 内有写入，有活跃会话占用
- mm-mainline-20261201（E）：588 个未提交改动，无 MR
- xmas-w1-precheck-20261201（E）：工作区干净，但 HEAD 没有对应 MR（detached）
- 非登记目录（不碰）：`D:\X3Worktrees\blackgold-frame-evidence-20261130`（0.01G）、`E:\X3Worktrees\mm-sim-20261201`（0.12G）

<sub>exit=0 用时 960s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-03 22:14（正式）
**三盘余量**：C 9.9G（黄）/ D 9.1G（黄）/ E 0.4G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足 5 条的）
- 备份：`xmas-w1-art-fixes-20261202` 已有相同内容的备份（`E:\wt_backup_20261202\`），本次跳过，没有新增备份。MR !6513 状态是 closed，工作区还有 75 个未提交改动。
- 过程稿搬迁：无。`D:\KB_广告过程稿` 下的 S32、S33、S34 已闲置 3 天以上，但 E 盘只剩 0.4G，搬迁条件不满足（`move_ok=false`），只报告。

**待确认（6 条）**：
1. `E:` 盘整体 ｜ 剩 0.4G ｜ 红灯，几乎写满。`E:\x3-lfs-store` 占 31.6G，仍在写入。`pagefile.sys` 约 35G，峰值只用到约 12G ｜ 建议：先把分页文件上限改成 16~24G，重启后可回收 10~18G。同时评估 `E:\P2`（约 220G，10-22 后没动）要不要清。
2. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ MR !6513 已 closed，有 75 个未提交改动，已备份到 `E:\wt_backup_20261202` ｜ 建议：确认这批改动不要了，就 remove 这个 worktree，D 盘回收 4.9G。
3. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.6G ｜ 没有 MR，有 588 个未提交改动，其中包含 ProtoGen 的 .bytes 文件，闲置 58 小时 ｜ 建议：先看是不是导表残骸；是的话还原改动后 remove。
4. `E:\X3Export\xmas-*-20261201` 共 5 个，各 0.46G，约 2.3G ｜ 闲置 2 天，属于过程稿 ｜ 建议：确认不再用后删除。`E:\X3Worktrees\_logs`（0.92G）可一并清。
5. `D:\CodexEvidence\HeroSkinChroma_20261126` ｜ 2.34G ｜ 闲置 2.2 天 ｜ 建议：证据归档完成后删除，D 盘回收 2.3G。
6. C 盘 ｜ 约 1.1G ｜ 圣诞双至尊录屏拆帧共约 0.6G（`ADHD_agent\KB\产出-数值设计\...\R2b_原始连续采集帧`，1017-main 0.30G 等），还有废弃 worktree `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，9 天无 MR） ｜ 建议：录屏拆帧搬到 D:\KB_录屏过程稿；废弃 worktree 确认后 remove。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（`DebtRecycle.tsv`），没有 MR 对应当前 HEAD
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有 MR
- monster-monopoly-df-20261125：工作区干净，但 !6206 仍是 opened，且 6.3 小时前还有写入
- xmas-w1-precheck-20261201（E 盘）：工作区干净，detached HEAD，没有 MR
- 非登记目录 `E:\X3Worktrees\mm-sim-20261201`（0.12G）：不是本套工具建的，不碰

<sub>exit=0 用时 202s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
