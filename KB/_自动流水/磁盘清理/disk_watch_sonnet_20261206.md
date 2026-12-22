
---
# 磁盘监控 12-06 00:13（正式）
**三盘余量**：C 18.2G（绿）/ D 27.3G（绿）/ E 16.8G（绿，距 15G 黄线只剩 1.8G）
**本次自动处理**：
- 删除 worktree：无。facts 里 `wt_eligible` 为空，没有 worktree 同时满足 5 条。
- 备份：xmas-w1-art-fixes-20261202（4.87G）之前已备份到 `E:\wt_backup_20261202\`，`wt-backup` 返回「同样内容已备份过」，未重复打包。
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.86G，闲置 4.2 天）含 1 个目录链接，工具不自动搬（`move_ok=false`）。
**待确认（5 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动（备份已在 E:\wt_backup_20261202） ｜ 建议：确认备份能用、改动不要了，就 remove。
2. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 3.5 天，含 82 个链接和 1 个非登记 git 仓 server-suite-layout ｜ 建议：先确认仓里没有未推送内容，再拆链接后删除。
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 含目录链接，工具不搬 ｜ 建议：人工拆链接后搬到 E，但 E 余量只有 16.8G，搬完会低于 15G，需先腾 E 或改搬到别处。
4. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.60G ｜ 无 MR，588 个未提交改动（多为 ProtoGen 产物），闲置 4.5 天 ｜ 建议：确认是不是 ProtoGen 残留，不是则清理后 remove。
5. D:\CodexEvidence\MonsterMonopoly_Pass11 与 Pass13 ｜ 合计 2.60G ｜ 闲置约 2.4 到 2.5 天，各含 18 个链接 ｜ 建议：验收完成后拆链接删除。
**E 盘建议**：E:\pagefile.sys 系统托管约 35G，峰值只用约 12G。改自定义上限 16 到 24G 并重启，可回收 10 到 18G。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，没有 sha 等于 HEAD 的 MR。
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有 sha 等于 HEAD 的 MR。
- monster-monopoly-df-20261125：工作区干净，但 !6206 仍是 opened。

<sub>exit=0 用时 147s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 02:12（正式）
**三盘余量**：C 18.1G（绿）/ D 27.3G（绿）/ E 16.8G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202（!6513 closed，75 个未提交改动）。同样内容已在 12-02 备份过，本次跳过，备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`。只备份未删除。
- 过程稿搬迁：无。`异族大富翁实机录屏_R2_20261201`（6.86G，闲置 4.3 天）含 1 个目录链接，不自动搬。
**待确认（0 条）**：
无。三盘都是绿灯，没有需要人拍板的项目。备份已存在的 xmas-w1-art-fixes-20261202（4.87G）可由人决定是否 remove。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，且没有 sha=HEAD 的 MR
- fishing-early-d16b-df-20261130：有 12 个未提交改动，且没有 sha=HEAD 的 MR
- monster-monopoly-df-20261125：工作区干净，但没有 sha=HEAD 的 MR
- xmas-w1-art-fixes-20261202：有 75 个未提交改动（MR !6513 已关闭，已备份）
- mm-mainline-20261201（E 盘）：有 588 个未提交改动，且没有 sha=HEAD 的 MR

<sub>exit=0 用时 99s NOTIFY=False</sub>

---
# 磁盘监控 12-06 04:12（正式）
**三盘余量**：C 18.0G（绿）/ D 27.3G（绿）/ E 16.8G（绿）。E 盘离 15G 黄线只差 1.8G。

**本次自动处理**：
- 删除 worktree：无。facts 里 `wt_eligible` 为空。
- 备份：xmas-w1-art-fixes-20261202 已在 `E:\wt_backup_20261202\` 有同内容备份，本次跳过，没有重复打包。
- 过程稿搬迁：无。唯一候选 `异族大富翁实机录屏_R2_20261201`（6.86G，闲置 4.4 天）`move_ok=false`，原因是里面有 1 个目录链接，不能自动搬。

**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，但有 75 个未提交改动，闲置 3.5 天 ｜ 建议：备份已在 E:\wt_backup_20261202，确认这些美术改动不要后，执行 wt-remove。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 过程稿超过 3 天，含目录链接，不自动搬 ｜ 建议：人工拆掉链接后再搬到 E 盘。搬之前先看 E 盘余量，E 搬完要保持在 15G 以上，现在只有 16.8G，很可能搬不动。
3. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 588 个未提交改动，无 MR，闲置 4.7 天 ｜ 建议：先确认是不是只是 ProtoGen 灌配置产生的变更，再决定是否 remove。
4. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 3.7 天，含 82 个目录链接和一个非登记 git 仓 ｜ 建议：先拆链接再删，确认 server-suite-layout 仓不需要。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改成自定义上限 16~24G，重启后可回收 10~18G。E 盘余量小，这是最大的一笔。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），没有 sha=HEAD 的 MR，闲置 12.3 天
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无 MR
- monster-monopoly-df-20261125：工作区干净，但 !6206 仍是 opened
- mm-mainline-20261201：见待确认第 3 条

<sub>exit=0 用时 129s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 06:12（正式）
**三盘余量**：C 18.0G（绿）/ D 27.3G（绿）/ E 16.8G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已有相同内容的备份（E:\wt_backup_20261202\xmas-w1-art-fixes-20261202），本次跳过，未重复打包
- 过程稿搬迁：无（唯一候选 move_ok=false）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），有 75 个未提交改动（如 NP_104_map.png 等美术资源），已有备份 ｜ 建议：确认这些改动不再需要后，人工 remove 此 worktree 释放约 4.9G（分支保留）
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 4.5 天没有写入，但里面有 1 个目录链接，不自动搬 ｜ 建议：人工检查链接指向后手动搬到 E 盘。注意 E 盘现在只有 16.8G，搬完会低于 15G 阈值，需先给 E 盘腾空间
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），没有对应 HEAD 的 MR（已闲置 296 小时）
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有对应 HEAD 的 MR（闲置 124 小时）
- monster-monopoly-df-20261125：git 干净，但没有对应 HEAD 的 MR（闲置 62 小时，2.32G）
- mm-mainline-20261201（E 盘）：有 588 个未提交改动，没有对应 HEAD 的 MR（闲置 114 小时）

<sub>exit=0 用时 95s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 08:12（正式）
**三盘余量**：C 17.7G（绿）/ D 27.2G（绿）/ E 16.8G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：未执行。对 `xmas-w1-art-fixes-20261202` 跑 `wt-backup` 时，Bash 权限被拒（don't ask 模式），没有重试，也没有绕过。
- 过程稿搬迁：无（唯一候选 `move_ok=false`）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已 closed（目标 dev_festival），HEAD 与 MR sha 一致，但有 75 个未提交改动（如 NP_104_map.png 等美术资源），已 88 小时没有写入 ｜ 建议：先确认这些改动是否还要，再决定备份还是丢弃。备份到 E:\wt_backup_20261206\ 需要放开 `wt-backup` 的执行权限，或由人手动跑。备份时要注意 E 盘只剩 16.8G，备份后不能低于 15G。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 4.5 天没有写入，但目录内含 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后手动搬到 E 盘。注意 E 盘搬完后只剩约 9.9G，会低于 15G，因此更建议先确认录屏是否还要保留，或改搬到别处。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），也没有对应 MR
- fishing-early-d16b-df-20261130：有 12 个未提交改动，也没有对应 MR
- monster-monopoly-df-20261125：工作区干净，但没有 sha=HEAD 的 MR
- mm-mainline-20261201（E 盘）：有 588 个未提交改动，也没有对应 MR

<sub>exit=0 用时 71s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 10:11（正式）
**三盘余量**：C 17.7G（绿）/ D 27.2G（绿）/ E 16.9G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 跳过，相同内容已备份过，位置 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`
- 过程稿搬迁：无（唯一候选 `move_ok=false`）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），HEAD 与该 MR 的 sha 一致，但有 75 个未提交改动（例：Nameplate/NP_104_map.png）。已有备份，还没删。 ｜ 建议：确认这 75 个改动不再需要后，手动 remove worktree，可回收约 4.9G。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 4.6 天没有写入，但目录里有 1 个目录链接，不会自动搬迁。 ｜ 建议：人工检查该链接指向后，再手动搬到 E 盘。注意 E 盘只剩 16.9G，搬完会低于 15G 的下限，所以先腾 E 盘空间，或者直接归档、删除。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（DebtRecycle.tsv），没有 sha 等于 HEAD 的 MR
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，没有 sha 等于 HEAD 的 MR
- monster-monopoly-df-20261125（2.32G）：工作区干净，但没有 sha 等于 HEAD 的 MR
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动，没有 sha 等于 HEAD 的 MR

<sub>exit=0 用时 99s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 12:12（正式）
**三盘余量**：C 23.9G（绿）/ D 28.8G（绿）/ E 16.5G（绿，距 15G 黄线仅 1.5G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：尝试对 `xmas-w1-art-fixes-20261202` 跑 wt-backup，被权限拒绝，未执行（不是条件不满足）
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 含 1 个目录链接，`move_ok=false`）
**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，但有 75 个未提交改动，闲置 3.8 天 ｜ 建议：先确认改动是否要留。要留就备份到 `E:\wt_backup_<日期>\`（本次被拒，需放行或手动跑），不要留就 remove。
2. `E:\x3-lfs-store` ｜ 31.82G ｜ 闲置 2.0 天，未满 3 天 ｜ 建议：E 盘余量只有 16.5G，这是最大的一项。确认没有工作在用后再清，或等满 3 天。
3. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 4.0 天，含 82 个 junction，内有非登记 git 仓 `server-suite-layout` ｜ 建议：先确认仓库内容无用，拆链接后再删。
4. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，588 个未提交改动，闲置 5.0 天 ｜ 建议：改动量大，先问负责人是否还要，再决定备份或移除。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是缓解 E 盘最有效的办法。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动，无 MR，闲置 302h
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR，闲置 130h
- monster-monopoly-df-20261125：git 干净，但 !6206 仍是 opened，闲置 68h

<sub>exit=0 用时 163s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 14:12（正式）
**三盘余量**：C 23.7G（绿）/ D 28.8G（绿）/ E 16.4G（绿，离黄灯线 15G 只差 1.4G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，五条件全满足的一个都没有）
- 备份：未执行。对 xmas-w1-art-fixes-20261202 跑 `wt-backup` 时,Bash 被「don't ask」模式拒绝。命令没有运行,也没有试其他办法。
- 过程稿搬迁：无。唯一候选 `move_ok=false`。
**待确认（3 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭,但有 75 个未提交改动,空闲 94 小时 ｜ 建议：人工确认这些改动不要了就 remove,要留就手动跑 `wt-backup` 打包到 E 盘(E 盘余量紧,备份前先看大小)。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 4.8 天没写入,但目录内有 1 个目录链接,自动搬迁拒绝 ｜ 建议：人工检查链接指向后手动搬到 E 盘。注意 E 盘搬完会接近或低于 15G,更建议先压缩或删除录屏中间文件。
3. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.6G ｜ 588 个未提交改动(含 ProtoGen/*.bytes,像是导表产物),没有对应 MR,空闲 122 小时 ｜ 建议：确认是导表残留后丢弃改动再 remove,或确认该分支是否还要用。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动(DebtRecycle.tsv),没有 sha=HEAD 的 MR,空闲 304 小时
- fishing-early-d16b-df-20261130：12 个未提交改动,没有 sha=HEAD 的 MR,空闲 132 小时
- monster-monopoly-df-20261125：工作区干净,但没有 sha=HEAD 的 MR(HEAD 之后有新提交,或从没提过 MR),空闲 70 小时,2.32G
- 非登记目录：无

<sub>exit=0 用时 69s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 16:12（正式）
**三盘余量**：C 23.6G（绿）/ D 29.9G（绿）/ E 16.5G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已有相同内容的备份，本次跳过。备份位置 E:\wt_backup_20261202\xmas-w1-art-fixes-20261202
- 过程稿搬迁：无（唯一候选 `move_ok=false`）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭，HEAD 等于该 MR 的 sha。但有 75 个未提交改动（多为 UI 图片，如 NP_104_map.png），已备份 ｜ 建议：确认这些改动不要了，再 remove。分支保留。
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 3.1 天没写入。里面有 32 个目录链接，不能自动搬 ｜ 建议：人工看一下链接指向。要释放 D 盘空间的话，手动搬到 E 盘。E 盘现在只剩 16.5G，搬完会低于 15G 的门槛，所以暂不建议搬。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle__DebtRecycle.tsv），没有对应 HEAD 的 MR。已 306 小时没写入。
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有对应 HEAD 的 MR。已 134 小时没写入。
- monster-monopoly-df-20261125：git 干净，但没有对应 HEAD 的 MR。已 72 小时没写入。
- mm-mainline-20261201：E 盘，有 588 个未提交改动，没有对应 HEAD 的 MR。已 124 小时没写入。

<sub>exit=0 用时 101s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 18:13（正式）
**三盘余量**：C 23.6G（绿）/ D 29.9G（绿）/ E 16.8G（绿，距 15G 黄线只差 1.8G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`xmas-w1-art-fixes-20261202` 已有相同内容的备份，跳过，位置 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`
- 过程稿搬迁：无（`_D盘直写` 含 32 个目录链接，不自动搬）

**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已 closed（目标 dev_festival），有 75 个未提交改动（Nameplate 等美术图）｜ 建议：确认备份内容完整，并确认这些改动不需要重提 MR，再 `wt-remove`
2. `E:\x3-lfs-store` ｜ 31.82G ｜ 占 E 盘最大，12-04 11:07 后无写入（闲置 2.3 天，未满 3 天）｜ 建议：E 盘余量只剩 16.8G，请确认是否仍有 worktree 或本地服依赖它，再决定是否清理
3. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 4.3 天，含 82 个链接和 1 个非登记 git 仓 `server-suite-layout` ｜ 建议：确认仓内没有未推送的内容，再拆链接后删除
4. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，588 个未提交改动（主要是 ProtoGen 产物），闲置 5.3 天 ｜ 建议：确认是不是纯生成物，是则可 remove
5. `D:\KB_录屏过程稿\_D盘直写` ｜ 7.44G ｜ 闲置 3.1 天，`move_ok=false`（含 32 个目录链接）｜ 建议：手动处理链接后搬到 E 盘，或直接清掉其中的 `backup` 子目录（合计约 0.6G）。注意搬到 E 盘会让 E 盘低于 15G，要先腾出 E 盘空间

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），HEAD 无对应 MR，闲置 12.8 天
- fishing-early-d16b-df-20261130：有 12 个未提交改动，HEAD 无对应 MR，闲置 5.7 天
- monster-monopoly-df-20261125：工作区干净，但 !6206 仍是 opened，保留
- C:\x3p-wt-4078-a2-runtime-1124：7 个未提交改动加 2 个未跟踪项，无 MR，闲置 12 天
- C:\x3p-wt-mecha-preview-l10n-6a7：5 个未提交改动，无 MR，闲置 13.2 天
- C:\X3NEW4108_20261203\dev 和 \dev_festival：!6611、!6610 仍是 opened，保留

<sub>exit=0 用时 137s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 20:12（正式）
**三盘余量**：C 23.6G（绿）/ D 29.9G（绿）/ E 16.7G（绿，离黄灯线 15G 只差 1.7G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 此前已备份过，本次未重复打包。备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`，没有删除原目录。
- 过程稿搬迁：无（唯一候选 `move_ok=false`）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），HEAD 与 MR 一致，但有 75 个未提交改动（例如 Chat/Nameplate 贴图），已备份到 E 盘 ｜ 建议：确认这 75 个改动不需要保留后，由人拍板 remove。分支会保留。
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 3.2 天没写入，但目录内有 32 个目录链接，不自动搬 ｜ 建议：人工检查这些链接的指向。确认后手工搬到 E 盘，或者保留不动。注意 E 盘只剩 16.7G，搬完会低于 15G，需要先腾 E 盘空间。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（DebtRecycle.tsv），没有对应 MR。已 310 小时无写入。
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，没有对应 MR。
- monster-monopoly-df-20261125（2.32G）：工作区干净，但没有 sha 等于 HEAD 的 MR。
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动（ProtoGen 等），没有对应 MR。
**说明**：本次没有跑 `disk_cleanup scan`，因为三盘都是绿灯。非登记目录为 0 个。共享 Unity 空闲，归属 leader。

<sub>exit=0 用时 90s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-06 22:12（正式）
**三盘余量**：C 23.6G（绿）/ D 30.3G（绿）/ E 16.7G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 此前已备份过相同内容，已存在于 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`，本次跳过，未新增占用
- 过程稿搬迁：无（唯一候选 `_D盘直写` 不满足搬迁条件，见待确认）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），但有 75 个未提交改动，已备份到 E 盘 ｜ 建议：确认这些改动不再需要后，人工 remove 该 worktree（分支保留），可释放约 4.9G
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 3.3 天无写入，但里面有 32 个目录链接，不自动搬 ｜ 建议：人工检查这些链接的指向后手动搬到 E 盘，或确认不需要后清理。注意 E 盘只剩 16.7G，搬完会低于 15G 线，需要先腾出空间
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（DebtRecycle.tsv），没有对应 HEAD 的 MR，已闲置 312 小时
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，没有对应 HEAD 的 MR，已闲置 140 小时
- monster-monopoly-df-20261125（2.32G）：git 干净，但没有对应 HEAD 的 MR
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动，没有对应 HEAD 的 MR，已闲置 130 小时

<sub>exit=0 用时 107s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
