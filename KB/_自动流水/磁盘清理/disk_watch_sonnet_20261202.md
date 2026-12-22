
---
# 磁盘监控 12-02 10:15（DRY）
**三盘余量**：C 38.7G（绿）/ D 11.4G（黄）/ E 2.4G（红）
**本次自动处理**：
- DRY 模式：本应删除 6 个 worktree，共约 5.85G：
  - D 盘：xmas-supreme-fixes-20261201（1.25G，!6440 merged）、xmas-throne-prefab-df-20261201（1.13G，!6493 merged）、xmas-w1-precheck-fix-20261201（0.71G，!6490 merged）
  - E 盘：xmas-cardbook-df-20261201（1.26G，!6482 merged）、xmas-reprise-df-20261201（0.79G，!6489 merged）、xmas-samira-chroma-rank-20261201（0.71G，!6471 merged）
- 备份：无（没有备份候选）。过程稿搬迁：无（没有 stage 候选）。
- 预计效果：E 盘回收约 2.76G，可用升到约 5.2G，刚过红线，仍是黄灯。D 盘回收约 3.09G，升到约 14.5G，仍略低于 15G。

**待确认（5 条）**：
1. E:\X3Worktrees\xmas-w1-precheck-20261201 ｜ 3.36G ｜ detached HEAD，没有对应 MR，git 干净，闲置 11.8h ｜ 建议：E 盘最大的单个 worktree。确认已无用后手动 remove，约回收 3.4G。
2. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.6G ｜ 未提交改动 588 个（多为 ProtoGen/*.bytes），没有 MR，闲置 22h ｜ 建议：问清是不是生成物残留。如果是，可 `git checkout` 还原后 remove。
3. D:\X3Worktrees\xmas-samira-chroma-rank-20261201 ｜ 0.25G ｜ 154060 个 staged 删除，是坏 index 的残骸。另有 18 项未跟踪，detached HEAD，没有 MR。活跃会话 b8df6227 提到了它 ｜ 建议：先确认该会话已结束，再 remove。E 盘上同名的那个（!6471 merged）已在自动删除清单里。
4. E 盘整体紧张：scan 里 E 盘「可直接删」0G、「需确认」0G、「保留」44.68G，自动清理已经没东西可清 ｜ 建议：看一下 E 盘大头，包括分页文件、`E:\KB_录屏过程稿_fromD` 和备份目录。除 worktree 外要另找空间。
5. C 盘录屏帧 ｜ 约 0.7G ｜ 12-01 的 `实机验收录屏_圣诞双至尊*` 系列，含 1916 张 + 703 张拆帧图 ｜ 建议：验收完后搬到 D:\KB_录屏过程稿。D 盘也只剩 11.4G，搬过去会占 D，要先腾 D。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（D，0.84G）：未提交 1 个（DebtRecycle.tsv），没有 MR，闲置 8.5 天
- fishing-early-d16b-df-20261130（D，0.62G）：未提交 12 个，没有 MR
- fishing-early-extra-master-20261201（D，1.17G）：!6408 还开着
- monster-monopoly-df-20261125（D，2.32G）：没有 MR
- monster-monopoly-config-m4（E，1.01G）：没有 MR
- small-wheel-df-20261201（E，0.98G）：!6136 还开着
- xmas-samira-legend-chroma-df-20261201（E，0.59G）：!6497 还开着，带今天日期保护
- 非登记目录，不碰：D:\X3Worktrees\fishing-early-d16-df-20261130（0.77G）、small-random-wheel-20261124（0.35G）、small-random-wheel-r6-minimum-20261125（0.38G）、blackgold-frame-evidence-20261130（0.01G）；E:\X3Worktrees\mm-sim-20261201（0.12G）

<sub>exit=0 用时 106s NOTIFY=True</sub>

---
# 磁盘监控 12-02 10:15（正式）
**三盘余量**：C 38.6G（绿）/ D 11.4G（黄）/ E 2.4G（红）
**本次自动处理**：
- 删除 worktree：无。facts 里 6 个符合条件，我试了 3 个，3 个都被 wt-remove 拒绝（五条件复核第 4 条：进程 bash.exe 正在引用）。被拒的是 xmas-supreme-fixes-20261201（!6440）、xmas-throne-prefab-df-20261201（!6493）、xmas-cardbook-df-20261201（!6482）。引用者很可能是我自己的命令行（路径作为参数）。我没有绕过，其余 3 个没有再试。
- 备份：无候选 / 过程稿搬迁：无（stage 为空）
- 本应删除但未执行的 6 个（均 merged 到 dev_festival，合计约 5.85G，其中 D 盘 3.09G、E 盘 2.76G）：
  - D：xmas-supreme-fixes-20261201（1.25G，!6440）
  - D：xmas-throne-prefab-df-20261201（1.13G，!6493）
  - D：xmas-w1-precheck-fix-20261201（0.71G，!6490）
  - E：xmas-cardbook-df-20261201（1.26G，!6482）
  - E：xmas-reprise-df-20261201（0.79G，!6489）
  - E：xmas-samira-chroma-rank-20261201（0.71G，!6471）
**待确认（4 条）**：
1. E 盘整体 ｜ 余量 2.4G（红灯）｜ scan 显示 E 可直接删 0、需确认 0，保留 44.68G ｜ 建议：人工看 E 盘大头（保留项、分页文件、提交量），否则 E 上的清理空间不够
2. 上面 6 个已合并 worktree ｜ 约 5.85G ｜ 自动删除被 bash.exe 引用拦下 ｜ 建议：人工执行 `git worktree remove`（分支保留），或在无 bash 引用时再跑一次。优先清 E 盘 3 个（约 2.76G）
3. D:\X3Worktrees\xmas-samira-chroma-rank-20261201（detached）｜ 0.25G ｜ 154060 个 staged 删除，另有 18 个未跟踪，是坏 index 残骸 ｜ 建议：对应 MR !6471 已合，确认无用后 remove。目前有活跃会话 b8df6227 引用，需先确认会话已结束
4. E:\X3Worktrees\xmas-w1-precheck-20261201（detached）｜ 3.36G ｜ 最大的 worktree，git 干净，但没有 sha=HEAD 的 MR ｜ 建议：确认已合入哪个分支，没用就 remove
**其余未满足条件的 worktree**：
- D ai45301-vip-debt-master-20261123：未提交 1 个，无对应 MR，闲置 204h
- D fishing-early-d16b-df-20261130：未提交 12 个，无 MR
- D fishing-early-extra-master-20261201：!6408 仍开着
- D fix-cumrecharge-progress-df-20261202：今天日期、刚写入、无 MR
- D monster-monopoly-df-20261125（2.32G）：无 MR，有活跃会话
- E mm-mainline-20261201：未提交 588 个，无 MR
- E monster-monopoly-config-m4：无 MR
- E small-wheel-df-20261201：!6136 仍开着
- E xmas-samira-legend-chroma-df-20261201：!6497 仍开着，今天日期保护
- 非登记目录（不碰）：D blackgold-frame-evidence-20261130、fishing-early-d16-df-20261130、small-random-wheel-20261124、small-random-wheel-r6-minimum-20261125，E mm-sim-20261201

<sub>exit=0 用时 132s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-02 10:20（正式）
**三盘余量**：C 38.7G（绿）/ D 14.5G（黄）/ E 5.2G（黄，开始时 2.4G 红灯，已回升到红线以上）
**本次自动处理**：
- 删除 worktree（分支均保留，6 个，共约 5.85G）：
  - D:xmas-supreme-fixes-20261201（1.25G，!6440 merged）
  - D:xmas-throne-prefab-df-20261201（1.13G，!6493 merged）
  - D:xmas-w1-precheck-fix-20261201（0.71G，!6490 merged）
  - E:xmas-cardbook-df-20261201（1.26G，!6482 merged）
  - E:xmas-reprise-df-20261201（0.79G，!6489 merged）
  - E:xmas-samira-chroma-rank-20261201（0.71G，!6471 merged）
- 备份：无（没有备份候选）
- 过程稿搬迁：无（没有超过 3 天的候选）

**待确认（5 条）**：
1. E 盘整体 ｜ 剩 5.2G ｜ scan 显示 E 盘「可直接删」为 0，「保留」44.68G。worktree 清理只回收了约 2.8G，还在黄灯 ｜ 建议：人工看 E 盘大头，包括分页文件和提交量，再决定是否搬东西
2. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 无 MR，有 1 个未提交改动（DebtRecycle.tsv），闲置 8.5 天 ｜ 建议：确认改动是否还要。不要就 remove，要就先提 MR
3. D:\X3Worktrees\xmas-samira-chroma-rank-20261201（detached）｜ 0.25G ｜ 154060 个 staged 删除，另有 18 项未跟踪，疑似坏 index 残骸；活跃会话 b8df6227 正在引用 ｜ 建议：会话结束后确认，没价值就 remove
4. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 无 MR，7 个未提交改动加 2 项未跟踪，闲置 7.7 天 ｜ 建议：确认是否还要，不要就 remove
5. C 盘圣诞录屏拆帧（实机验收录屏_圣诞双至尊_R2_20261201 下的 R2b_原始连续采集帧\1017-main、native-followup 等，合计约 0.5G）｜ 建议：验收完成后搬到 D:\KB_录屏过程稿。但 D 盘只剩 14.5G，搬之前先看 D 盘余量

**其余未满足条件的 worktree**：
- D:ai45301-vip-debt-master-20261123：有未提交改动，没有对应 MR
- D:fishing-early-d16b-df-20261130：12 个未提交改动，没有对应 MR
- D:fishing-early-extra-master-20261201：!6408 还开着
- D:fix-cumrecharge-progress-df-20261202：没有对应 MR，刚写入，带今天日期保护
- D:monster-monopoly-df-20261125：没有对应 MR（HEAD 无 MR，闲置 11 小时）
- D:xmas-samira-chroma-rank-20261201：见待确认 3
- E:mm-mainline-20261201：588 个未提交改动，没有对应 MR
- E:monster-monopoly-config-m4：没有对应 MR
- E:small-wheel-df-20261201：!6136 还开着
- E:xmas-samira-legend-chroma-df-20261201：!6497 还开着，带今天日期保护
- E:xmas-w1-precheck-20261201（3.36G，detached）：没有对应 MR，HEAD 无 MR
**非登记目录（只列不碰）**：D:blackgold-frame-evidence-20261130、D:fishing-early-d16-df-20261130（0.77G）、D:small-random-wheel-20261124（0.35G）、D:small-random-wheel-r6-minimum-20261125（0.38G）、E:mm-sim-20261201

<sub>exit=0 用时 193s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-02 12:16（正式）
**三盘余量**：C 46.0G（绿）/ D 1.9G（🔴红灯，低于 5G）/ E 13.9G（🟡黄灯，低于 15G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足 5 条的）
- 备份：无（`wt_backup_candidates` 为空）
- 过程稿搬迁：无（`stage` 为空，没有超过 3 天的候选）

**待确认（4 条）**
1. D:\ 整盘 1.9G ｜ 红灯 ｜ scan「可直接删」为 0，「保留」35.5G 占大头，自动清理没有可动的东西 ｜ 建议：人工决定释放哪些东西。最快的是下面第 2、3 项和第 4 项的搬迁，另外可看 D:\KB_录屏过程稿\_D盘直写 的体量。
2. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 闲置 8.6 天，无 MR，有 1 个未提交改动（DebtRecycle__DebtRecycle.tsv） ｜ 建议：确认这个改动是否还要。不要了就 remove，要就先提 MR。
3. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 闲置 7.7 天，无 MR，7 个未提交改动加 2 个未跟踪文件，detached 在 58a3eb22553 ｜ 建议：确认有无价值，无价值就 remove。另有 C:\x3p-wt-mecha-preview-l10n-6a7（0.00G，闲置 8.9 天，无 MR，5 个未提交改动），处理方式同上。
4. C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\…\实机验收录屏_圣诞双至尊_R2_20261201\R2b_原始连续采集帧\1017-main ｜ 0.30G ｜ 图 1916 张的拆帧 ｜ 建议：录屏完成后搬到 D:\KB_录屏过程稿。但 D 盘只剩 1.9G，应先腾出 D 盘空间。C 盘本身有 46.0G，这项不急。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有未提交改动，无 MR
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- fishing-early-extra-master-20261201：!6408 仍开着
- fix-cumrecharge-progress-df-20261202：!6509 已合并，但 1.2 小时前有写入，且带今天日期，保护中
- monster-monopoly-df-20261125（2.32G）：无 MR，有活跃会话占用
- xmas-calendar-fix-20261202：!6508 已合并，但 1.0 小时前有写入，保护中
- xmas-chroma-icons-20261202：!6511 仍开着，近期有写入
- xmas-w1-art-fixes-20261202（4.87G）：76 个未提交改动，!6513 仍开着
- xmas-w1-ui-fixes-20261202：!6512 仍开着，近期有写入
- xmas-w1-ui-polish-df-20261202：!6515 仍开着，近期有写入
- E:mm-mainline-20261201：588 个未提交改动，无 MR
- E:monster-monopoly-config-m4：无 MR，闲置 25.1 小时
- E:small-wheel-df-20261201：19 个未提交改动，!6136 仍开着，活跃会话占用
- E:xmas-samira-legend-chroma-df-20261201：!6497 已合并，但带今天日期，保护中。**明天可 remove，约 0.59G**
- E:xmas-w1-precheck-20261201（3.36G，detached）：无 MR，闲置 13.8 小时
- 非登记目录（不碰）：D:blackgold-frame-evidence-20261130、D:fishing-early-d16-df-20261130（0.77G）、D:small-random-wheel-20261124（0.35G）、D:small-random-wheel-r6-minimum-20261125（0.38G）、E:mm-sim-20261201
- 共享 Unity：owner=leader，当前空闲。

<sub>exit=0 用时 271s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-02 14:14（正式）
**三盘余量**：C 42.0G（绿）/ D 1.9G（🔴红）/ E 14.0G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足 5 条的）
- 备份：无（没有「有改动且 MR 已合」的候选）
- 过程稿搬迁：无（没有超过 3 天未写入的过程稿目录）
- 说明：D 盘已红灯，但本次没有任何符合规则的自动动作。

**待确认（6 条）**：
1. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 闲置 8.7 天，无 MR，只有 1 个未提交的 tsv 改动（DebtRecycle） ｜ 建议：确认该改动是否还要。不要就 remove，要就先提 MR。
2. D:\X3Export\fishing-early-d16b / d16-dev / d16-master-20261130 ｜ 共约 1.36G ｜ 导表过程目录，闲置 2.1 天，未满 3 天线 ｜ 建议：fishing-early 的 MR !6408 若已验完，可手动删，立刻回收约 1.4G。
3. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ D 盘最大的 worktree。MR !6513 还开着，有 76 个未提交改动（Furniture 美术），2.6 小时前还有写入 ｜ 建议：先提交或推完，MR 合入后优先删，可回收约 4.9G。
4. D:\X3Worktrees 下已合 MR 的 worktree（共 5 个，约 3.0G）：xmas-calendar-fix（!6508）、xmas-chroma-icons（!6511）、xmas-w1-ui-fixes（!6512）、xmas-w1-ui-polish-df（!6515）、fix-cumrecharge-progress-df（!6509）。这几个都是 merged 且干净，只被「名字带今天日期」和 6 小时内写入的规则拦住 ｜ 建议：今晚或明天会自动满足条件，不用动。D 盘急的话，可以现在人工确认后手动 remove。
5. D:\_claude_archive ｜ 2.33G ｜ 旧会话归档，闲置 7.2 天 ｜ 建议：整体搬到 E 盘或 junction。注意 E 盘只剩 14G，搬完会低于线。
6. 大项建议（不执行）：E:\pagefile.sys 约 35G，峰值只用约 12G，改自定义上限 16~24G 重启后可回收 10~18G，这是缓解 E 盘最有效的办法。E:\P2 约 220G，10-22 之后没动，建议用户决定整仓处理。

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- fishing-early-extra-master-20261201：MR !6408 还开着
- monster-monopoly-df-20261125：无 MR，有活跃会话占用
- E:mm-mainline-20261201：588 个未提交改动，无 MR
- E:monster-monopoly-config-m4：无 MR
- E:small-wheel-df-20261201：6 个未提交改动，无 MR，1.2 小时前有写入，有活跃会话
- E:xmas-samira-legend-chroma-df-20261201：MR !6497 已合，只被今天日期保护拦住
- E:xmas-w1-precheck-20261201：detached HEAD，无 MR（3.36G）
- 非登记目录（不碰）：D:blackgold-frame-evidence、fishing-early-d16-df、small-random-wheel-20261124、small-random-wheel-r6-minimum-20261125、E:mm-sim-20261201

<sub>exit=0 用时 178s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-02 16:12（正式）
**三盘余量**：C 39.7G（绿）/ D 1.8G（🔴红）/ E 9.9G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，13 个登记 worktree 都有未满足的条件）
- 备份：无 / 过程稿搬迁：无（`stage` 为空）
- 说明：D 盘红灯，但可自动处理的东西都不满足条件。D 盘 scan「可直接删」仅 0.00G，所以这次没有释放空间。
**待确认（5 条）**：
1. D:\X3Export\（xmas-supreme-df-20261130、fishing-early-d16b/d16-dev/d16-master-20261130、ruletips40006）｜共约 1.8G｜agent 导表过程目录，闲置约 2.0~2.3 天，未到 3 天｜建议：D 盘已红灯，确认导表已完成后手动删，约可回收 1.8G。
2. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 闲置 8.8 天，有 1 个未提交改动（DebtRecycle.tsv），无 MR ｜ 建议：问负责人这个改动是否还要；不要就 remove，要就先提 MR。
3. D:\X3Worktrees\ 下的非登记旧目录（small-random-wheel-20261124、small-random-wheel-r6-minimum-20261125、fishing-early-d16-df-20261130）｜共约 1.5G｜闲置 2~8 天，仍被旧会话提到，含 junction｜建议：确认不用后先拆 junction 再删。
4. D:\_claude_archive ｜ 2.34G ｜ 旧会话归档 ｜ 建议：先搬到 E 或 C 盘（C 盘有 39.7G），别直接删，删了查不回历史会话。
5. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。E 盘 9.9G 是黄灯，这是最大的一笔。
   - 其余大项只给建议：E:\P2 约 220G，10-22 后没动，由你定是否整仓清理；D:\UGit\x2client 做 `lfs prune` 约 3~4G。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有未提交改动、无 MR
- fishing-early-d16b-df-20261130：12 个未提交改动、无 MR
- fishing-early-extra-master-20261201：!6408 还开着
- fix-cumrecharge-progress-df-20261202：!6509 已合，但 5.2h 内有写入，名字带今天日期
- monster-monopoly-df-20261125：11 个未提交 + 14 个未跟踪，!6206 还开着，有活跃会话
- xmas-calendar-fix-20261202：!6508 已合，5.0h 内有写入，带今天日期（晚些会自动满足）
- xmas-chroma-icons-20261202：!6511 已合，4.8h 内有写入，带今天日期
- xmas-w1-art-fixes-20261202（4.87G）：75 个未提交，!6513 还开着，0.3h 内有写入
- xmas-w1-ui-fixes-20261202：!6512 已合，4.1h 内有写入，带今天日期
- xmas-w1-ui-polish-df-20261202：!6515 已合，4.0h 内有写入，带今天日期
- E:mm-mainline-20261201：588 个未提交，无 MR，有活跃会话
- E:monster-monopoly-config-m4：干净但无对应 MR
- E:small-wheel-df-20261201：!6136 已合，0.3h 内有写入，有活跃会话
- E:xmas-samira-legend-chroma-df-20261201：!6497 已合，带今天日期
- E:xmas-w1-precheck-20261201（3.36G）：detached，无 MR

<sub>exit=0 用时 134s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-02 18:19（正式）
**三盘余量**：C 34.1G（绿）/ D 1.2G（🔴红）/ E 7.8G（黄；18:19 扫描时已降到 6.3G）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已跑 `wt-backup`，打包到 `E:\wt_backup_20261202\`，结果 0.0MiB、未跟踪文件 0 个。这个 worktree 没有被删。
- 过程稿搬迁：无候选

**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ 有 75 个未提交改动（NP_104 等铭牌 png），MR !6513 是 closed（非 merged）。备份实际为 0MiB，改动只在这个 worktree 里 ｜ 建议：D 盘红灯，这是 D 上最大的 worktree。先确认这批美术改动是否已被 !6529（merged）覆盖，是则可丢，再 remove。不是则先把改动保存下来。
2. D 盘红灯总体 ｜ D 仅剩 1.2G ｜ D:\X3Export 下有约 20 个 xmas-*/fishing-* 导表目录，每个约 0.46G，合计约 9G，另有 `small-wheel-r4-20261202` 1.93G。`D:\CodexEvidence`（HeroSkinChroma 2.34G、AutoCleanupRecovery 1.82G）、`D:\_claude_archive` 2.34G、`D:\X3Rec_XmasW1_20261201` 3.59G 也是大项 ｜ 建议：先让各窗口确认已合并 MR 对应的 X3Export 目录不再需要，再批量清理。其中 11-30 的目录闲置已 2 天以上，最先可清。
3. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 闲置 8.8 天，有 1 个未提交的 DebtRecycle.tsv 改动，没有 MR ｜ 建议：确认改动是否还要。不要就 remove，要就先提 MR。
4. 孤儿 worktree：`D:\X3Worktrees\small-random-wheel-20261124`（0.35G）、`small-random-wheel-r6-minimum-20261125`（0.38G）、`fishing-early-d16-df-20261130`（0.77G） ｜ 共约 1.5G ｜ 不在 git 登记里，含 junction，闲置 2~8 天，这套工具不碰 ｜ 建议：确认归属窗口后，先拆 junction 再删。
5. E 盘降到 6.3G ｜ E 盘 ｜ `E:\x3-lfs-store` 29G，其中 `E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G ｜ 建议：把分页文件改成自定义上限 16~24G，重启后可回收 10~18G。另有 `E:\P2` 约 220G（10-22 后没动）和 `D:\UGit\x2client`（`git lfs prune` 约 3~4G），由你定。

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无 MR，有活跃会话在用
- fishing-early-extra-master-20261201：MR !6408 closed，有活跃会话在用
- monster-monopoly-df-20261125：MR !6206 opened，有 6 个未提交改动，刚有写入
- xmas-bg-polish-20261202、xmas-cardbook-ui-theme-20261202：MR !6534、!6537 仍 opened，刚有写入
- fix-cumrecharge-progress-df-20261202、xmas-calendar-fix-20261202、xmas-chroma-icons-20261202、xmas-w1-ui-fixes-20261202、xmas-w1-art-v2-20261202、E:xmas-samira-legend-chroma-df-20261201：MR 已 merged，但名字带今天日期，被保护。明天满足条件后可自动清理，合计约 3.4G
- E:mm-mainline-20261201：588 个未提交改动，无 MR，有活跃会话在用
- E:monster-monopoly-config-m4：干净，但没有 sha=HEAD 的 MR
- E:xmas-w1-precheck-20261201：3.36G，detached HEAD，无 MR

<sub>exit=0 用时 495s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-02 20:12（正式）
**三盘余量**：C 34.5G（绿）/ D 1.2G（🔴红）/ E 7.4G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（wt_eligible 为空，14 个登记 worktree 均不满足五条件）
- 备份：xmas-w1-art-fixes-20261202（4.87G，75 个未提交改动，!6513 closed）。wt-backup 返回「同样内容已备份过」，已在 E:\wt_backup_20261202\，没有重复备份，也没有删除。
- 过程稿搬迁：无（stage 为空）

**待确认（5 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已 closed，仍有 75 个未提交改动，已备份。名字带今天日期，保护到明天。｜ 建议：确认 v2（!6529 merged）已覆盖这批美术改动，之后 remove。这是 D 盘红灯下最大的一块。
2. D:\X3Worktrees 下已 merged 且干净的 worktree，共约 3.0G（calendar-fix 0.61、chroma-icons 0.57、ui-fixes 0.79、art-v2 0.75、cumrecharge 0.08、bg-polish 0.16）｜ 全部 merged 到 dev_festival，被「今天日期」保护。｜ 建议：过 0 点后下一轮自动清；D 盘撑不住的话，由人确认后提前 remove。
3. D:\X3Worktrees\ai45301-vip-debt-master-20261123 ｜ 0.84G ｜ 闲置 8.9 天，无 MR，有 1 个未提交的 DebtRecycle.tsv 改动 ｜ 建议：确认该改动是否还需要，不要就 remove。
4. D:\X3Export 下 xmas-reprise、supreme、alicia-cg、club17（11-30 产物，共约 1.9G）｜ 闲置 2.0~2.2 天，差一天到 3 天线 ｜ 建议：明天可清，D 盘紧的话确认后提前删。
5. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G，从根上缓解 E 盘黄灯。另有 E:\P2（约 220G，10-22 后没动）和 D:\UGit\x2client（lfs prune 约 3~4G），由用户决定。

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无 MR，被活跃会话占用
- fishing-early-extra-master-20261201：!6408 closed，被活跃会话占用
- monster-monopoly-df-20261125：!6206 仍 opened，1.6 小时前有写入
- xmas-cardbook-ui-theme-20261202：!6537 仍 opened，1.5 小时前有写入
- xmas-bg-polish-20261202 / xmas-w1-art-v2-20261202：已 merged，近 6 小时有写入，且带今天日期
- xmas-calendar-fix / chroma-icons / ui-fixes / fix-cumrecharge：已 merged，被今天日期保护
- E:mm-mainline-20261201：588 个未提交改动，无 MR，被活跃会话占用
- E:monster-monopoly-config-m4：无 MR，闲置 33 小时
- E:xmas-samira-legend-chroma-df-20261201：已 merged，被今天日期保护
- E:xmas-w1-precheck-20261201：detached HEAD，无 MR，3.36G
- 非登记目录（未处理）：D:blackgold-frame-evidence、fishing-early-d16-df、small-random-wheel（两个）、E:mm-sim

<sub>exit=0 用时 167s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-02 22:15（正式）
**三盘余量**：C 34.3G（绿）/ D 1.2G（🔴红）/ E 7.6G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，75 个未提交改动）命令返回「同样内容已备份过」，已存在于 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`，本次没有重复备份，也没有删除原目录
- 过程稿搬迁：无（`stage` 为空）
- 共享 Unity：被 MonsterMonopoly-Pass10-R3 占用 1h，桥接不通，本次不碰

**待确认（6 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ MR !6513 已关闭（未合并），有 75 个未提交改动（图片资源），备份已在 E 盘 ｜ 建议：确认这批改动已不需要或已并入 v2（!6529 merged）后再 remove，可回收 D 盘约 4.9G，是解 D 盘红灯最大的一项
2. `D:\X3Export\*-20261130` 共 6 个目录（xmas-reprise / cardbook-bpprivilege / xmas-supreme-df / xmas-cardbook / xmas-alicia-cg-df / xmas-club17-df）｜ 合计约 2.8G ｜ 过程导出目录，闲置 2.1~2.3 天（还差不到 1 天到 3 天线）｜ 建议：明天自动清理线到后确认；如 D 盘继续紧张可提前删
3. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` ｜ 0.84G ｜ 闲置 9 天、无 MR、有 1 个未提交的 tsv 改动 ｜ 建议：确认 DebtRecycle 改动是否还要，不要则 remove
4. `E:\X3Worktrees\xmas-w1-precheck-20261201`（3.36G，detached，无 MR）和 `E:\X3Worktrees\mm-mainline-20261201`（1.6G，588 个未提交改动，无 MR）｜ 合计约 5G ｜ 建议：由负责人确认后处理，E 盘黄灯时这是主要回收来源
5. 系统级大项 `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G
6. 系统级大项 `E:\P2` ｜ 约 220G ｜ 10-22 后没动 ｜ 建议：由用户决定是否整仓删，或先跑 `git lfs prune`

**其余未满足条件的 worktree**：
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无 MR，活跃会话在用
- fishing-early-extra-master-20261201：MR !6408 已关闭，被活跃会话占用
- monster-monopoly-df-20261125：MR !6206 还开着，0.5h 内有写入，会话在用
- monster-monopoly-config-m4：无 MR（E 盘，1.01G）
- xmas-bg-polish / xmas-calendar-fix / xmas-cardbook-ui-theme / xmas-chroma-icons / xmas-w1-art-v2 / xmas-w1-ui-fixes / fix-cumrecharge-progress-df（均为 20261202）：MR 已合，但受「当日日期」保护，或 6h 内有写入，明天起可自动删
- xmas-samira-legend-chroma-df-20261201（E）：MR 已合，受日期保护（分支带 20261202）
- 非登记目录（不碰）：D:\X3Worktrees 下的 blackgold-frame-evidence / fishing-early-d16-df / small-random-wheel / small-random-wheel-r6-minimum，E:\X3Worktrees 下的 mm-sim-20261201

<sub>exit=0 用时 235s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
