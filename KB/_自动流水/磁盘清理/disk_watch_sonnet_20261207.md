
---
# 磁盘监控 12-07 00:12（正式）
**三盘余量**：C 23.2G（绿）/ D 30.3G（绿）/ E 17.2G（绿，离黄灯线 15G 只差 2.2G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已有同内容备份，跳过，位置 E:\wt_backup_20261202\xmas-w1-art-fixes-20261202
- 过程稿搬迁：无（唯一候选 move_ok=false）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭，但有 75 个未提交改动（如 NP_104_map.png 等美术资源），已备份到 E ｜ 建议：确认备份可用且这些改动不需要后，人工 remove。
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 3.4 天未写入，目录内有 32 个目录链接，不自动搬迁 ｜ 建议：人工检查链接后手动搬到 E，或清理。搬完 E 会低于 15G，所以这一项占用 E 空间的前提要先想好。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（DebtRecycle.tsv），没有 sha=HEAD 的 MR，已闲置 314 小时
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，没有 sha=HEAD 的 MR，已闲置 142 小时
- monster-monopoly-df-20261125（2.32G）：git 干净，但没有 sha=HEAD 的 MR，已闲置 80 小时
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动（ProtoGen 等导出产物），没有 sha=HEAD 的 MR，已闲置 132 小时

<sub>exit=0 用时 81s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 02:12（正式）
**三盘余量**：C 22.3G（绿）/ D 30.3G（绿）/ E 18.4G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，五条件全满足的一个都没有）
- 备份：xmas-w1-art-fixes-20261202 已跑 wt-backup，命令返回「同样内容已备份过」，没有新增备份，已有备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`
- 过程稿搬迁：无（唯一候选 `_D盘直写` 不满足搬迁条件，见待确认）

**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭（目标 dev_festival），HEAD 与 MR 的 sha 一致，但仍有 75 个未提交改动（如 `NP_104_map.png`）。已备份到 `E:\wt_backup_20261202\`，只备份未删除 ｜ 建议：确认这 75 个改动不再需要后执行 remove，可释放 4.87G。
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 3.5 天没写入，但里面有 32 个目录链接，`move_ok=false`，不自动搬 ｜ 建议：人工检查这些链接后再决定是否搬到 E 盘。E 盘现在 18.4G，搬完会低于 15G 红线，要先腾 E 盘。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（`DebtRecycle__DebtRecycle.tsv`），HEAD 没有对应 MR，已 316 小时无写入
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，HEAD 没有对应 MR
- monster-monopoly-df-20261125（2.32G）：git 干净，但 HEAD 没有对应 MR
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动，HEAD 没有对应 MR

<sub>exit=0 用时 78s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 04:12（正式）
**三盘余量**：C 22.6G（绿）/ D 30.3G（绿）/ E 18.4G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202（4.87G，!6513 closed）。同样内容已在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202` 备份过，本次跳过，未重复打包。只备份，未删除。
- 过程稿搬迁：无。唯一候选 D:\KB_录屏过程稿\_D盘直写 不满足搬迁条件。
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ 有 75 个未提交改动（含 `NP_104_map.png` 等 UI 图），MR !6513 状态是 closed，不是 merged，已备份到 E:\wt_backup_20261202 ｜ 建议：先确认这些美术改动是否要保留。MR 关闭可能是被取代，也可能是放弃。确认不要后再 remove。
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 3.6 天没写入，但内含 32 个目录链接，不自动搬 ｜ 建议：人工检查这些链接的指向。确认后可手动搬到 E 盘（E 盘余量 18.4G，搬后会低于 15G 红线，需先腾 E 盘空间），或直接清理。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（`DebtRecycle__DebtRecycle.tsv`），没有 sha=HEAD 的 MR，已闲置 318h
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，没有 sha=HEAD 的 MR，已闲置 146h
- monster-monopoly-df-20261125（2.32G）：git 干净，但没有 sha=HEAD 的 MR，已闲置 84h
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动，没有 sha=HEAD 的 MR，已闲置 136h

<sub>exit=0 用时 82s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 06:13（正式）
**三盘余量**：C 22.6G（绿）/ D 30.3G（绿）/ E 18.4G（绿）。三盘都高于 15G，E 盘离黄灯线最近。
**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，5 个登记 worktree 都没有同时满足 5 条。
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed）已有同内容备份，本次跳过，备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`。
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（7.44G，闲置 3.6 天）含 32 个目录链接，`move_ok=false`，不自动搬。
**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭到 dev_festival，仍有 75 个未提交改动，已备份 ｜ 建议：确认备份无误后 remove，分支保留。
2. `E:\x3-lfs-store` ｜ 31.82G ｜ 是 E 盘最大的需确认项，最新文件 12-04 11:07，闲置 2.8 天，未满 3 天线 ｜ 建议：确认没有任何 worktree 或 LFS 在用它，再决定是否清。这是 E 盘腾空间的主要来源。
3. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 4.8 天，含 82 个目录链接和一个非登记 git 仓 `server-suite-layout` ｜ 建议：先确认仓内没有未推送内容，再拆链接后删除。
4. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，有 588 个未提交改动（多为 ProtoGen 导出物），闲置 5.8 天 ｜ 建议：确认改动是否可丢，再 remove。
5. `D:\KB_录屏过程稿\_D盘直写` ｜ 7.44G ｜ 含 32 个目录链接，不能自动搬 ｜ 建议：人工确认链接指向后，再搬到 E 或清理。注意 E 搬完会逼近 15G 线，不建议搬到 E。

另有小项：C 盘 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）闲置 12.5 天，无 MR，有 7 个未提交改动；各处 `backup` 目录（ProtoGen/dll 备份）合计约 0.8G，可择机清理。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（D，0.84G）：有 1 个未提交改动，没有对应 MR，闲置 13.3 天
- fishing-early-d16b-df-20261130（D，0.62G）：有 12 个未提交改动，没有对应 MR
- monster-monopoly-df-20261125（D，2.32G）：工作区干净，但 !6206 仍是 opened，HEAD 没有对应已合并或已关闭的 MR

<sub>exit=0 用时 130s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 08:12（正式）
**三盘余量**：C 22.6G（绿）/ D 30.3G（绿）/ E 18.4G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，5 条件全满足的一个都没有）
- 备份：xmas-w1-art-fixes-20261202 已于 E:\wt_backup_20261202\ 备份过，本次跳过，未重复打包
- 过程稿搬迁：无（唯一候选 `_D盘直写` 不满足搬迁条件，见下）

**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），工作区仍有 75 个未提交改动（例：Nameplate/NP_104_map.png），已有备份在 E:\wt_backup_20261202\ ｜ 建议：确认这些美术改动是否已用别的 MR 进了分支或不再需要。确认后可 remove 释放 4.87G。
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 3.7 天无写入，但里面有 32 个目录链接，工具不自动搬 ｜ 建议：人工检查链接目标后再决定是否手动搬到 E 盘。E 盘现为 18.4G，搬完会低于 15G，需谨慎。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（DebtRecycle__DebtRecycle.tsv），HEAD 无对应 MR，闲置 322h
- fishing-early-d16b-df-20261130（0.62G）：有 12 个已暂存改动，HEAD 无对应 MR，闲置 150h
- monster-monopoly-df-20261125（2.32G）：工作区干净，但 HEAD 没有对应 MR，闲置 88h
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动（多为 ProtoGen .bytes），HEAD 无对应 MR，闲置 140h

<sub>exit=0 用时 82s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 10:17（正式）
**三盘余量**：C 22.3G（绿）/ D 29.3G（绿）/ E 18.3G（绿）。三盘都在 15G 线以上，但 E 盘离线只差 3G。

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202（4.87G，!6513 closed）。此前已备份过，这次跳过，备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`。未删除。
- 过程稿搬迁：无

**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ MR !6513 已关闭，有 75 个未提交改动，已备份 ｜ 建议：确认备份完整、改动不要后，再 wt-remove。
2. `E:\x3-lfs-store` ｜ 31.82G ｜ 闲置约 3.0 天，是 E 盘最大的一项 ｜ 建议：确认没有 LFS 对象只存在这里，再决定是否删。
3. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改成自定义上限 16~24G，重启后可回收 10~18G。
4. `D:\KB_录屏过程稿\_D盘直写` ｜ 7.44G ｜ 闲置 3.8 天，含 32 个目录链接，不能自动搬 ｜ 建议：手动处理链接后再搬到 E，但搬后 E 要保持在 15G 以上。
5. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 4.9 天，含 82 个链接和 1 个非登记 git 仓 ｜ 建议：确认不再需要后，先拆链接再删。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动，没有对应 HEAD 的 MR。
- card-expire-mail-df-20261207：无 MR，今天有写入，受保护。
- card-expire-mail-master-20261207：无 MR，今天有写入，受保护。
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，没有 MR。
- monster-monopoly-df-20261125（2.32G）：MR !6206 还开着，没有对应 HEAD 的 MR。
- mm-mainline-20261201（1.6G，在 E 盘）：有 588 个未提交改动，没有 MR。

<sub>exit=0 用时 331s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 12:12（正式）
**三盘余量**：C 21.6G（绿）/ D 27.0G（绿）/ E 16.7G（绿）。E 盘离 15G 黄线只差 1.7G。
**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，没有 worktree 同时满足 5 条。
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed，75 个未提交改动）。`wt-backup` 返回「同样内容已备份过」，位置在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`，本次没有新增备份。
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（7.44G，闲置 3.9 天）`move_ok=false`，原因是里面有 32 个目录链接，不自动搬。

**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，75 个未提交改动，已备份到 E 盘，闲置 116 小时，但活跃会话仍提到它 ｜ 建议：确认备份可用且不再需要后 remove。这是本批最大的一项。
2. `D:\KB_录屏过程稿\_D盘直写` ｜ 7.44G ｜ 内有 32 个目录链接，不能自动搬 ｜ 建议：人工确认链接指向后再搬到 E 盘。注意 E 盘只剩 16.7G，搬后会低于 15G 线，需要先给 E 盘腾地方。
3. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 588 个未提交改动（ProtoGen 产物），无 MR，闲置 6 天 ｜ 建议：确认是导表残骸后 remove。
4. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 2.32G ｜ 工作区干净，没有 sha=HEAD 的 MR，闲置 92 小时，活跃会话仍提到它 ｜ 建议：问负责人该分支是否已提 MR 或不再使用。
5. `D:\KB_录屏过程稿` 下各个 `backup` 目录 ｜ 合计约 0.8G（`_D盘直写\圣诞双至尊实机录屏_20261201\backup` 0.30G、`X3_圣诞第1包终验实机录屏_20261203\backup` 0.18G、`reshoot_06\backup` 0.17G，另有几个更小的）｜ 灌本地服前的 ProtoGen/dll 备份 ｜ 建议：验收完成后 delete_tree。

scan 里「可直接删」为 0。「需确认」共 44 项、3.31G，其余多是 3 天以上的录屏帧图，每项不足 0.03G。

**其余未满足条件的 worktree**：
- `ai45301-vip-debt-master-20261123`：有 1 个未提交改动，没有对应 MR，活跃会话提到它
- `card-expire-mail-df-20261207`：!6722 仍是 opened，写入 1.9 小时前，带今天日期
- `card-expire-mail-master-20261207`：!6721 已合并，但写入 1.9 小时前，带今天日期
- `fishing-early-d16b-df-20261130`：12 个未提交改动，没有 MR，活跃会话提到它
- `w1-wheel-layout-01a24e80`：2 个未提交改动，写入 0.5 小时前，没有 MR
- `xmas-w1-qa-20261207`：21 个未提交改动，写入 0.4 小时前，带今天日期
- `xmas-w1-qa-text-20261207`：4 个未提交改动，写入 0.6 小时前，带今天日期
- `xmas-w1-skin-qa-20261207`：8 个未提交改动，写入 0.4 小时前，带今天日期
- C 盘 `C:\x3p-wt-4078-a2-runtime-1124`（0.27G）：7 个未提交改动，另有 2 个未跟踪项，没有 MR，闲置 12.7 天。它不在 D/E 的 worktree 目录下，只出现在 scan 的「需确认」里，不是本套工具建的。

<sub>exit=0 用时 101s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 14:12（正式）
**三盘余量**：C 19.5G（绿）/ D 26.3G（绿）/ E 16.8G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足 5 条的项）
- 备份：xmas-w1-art-fixes-20261202 已有相同内容的备份，本次跳过，位置 E:\wt_backup_20261202\xmas-w1-art-fixes-20261202
- 过程稿搬迁：无（唯一候选 `_D盘直写` 不满足搬迁条件，见待确认）

**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ 对应 !6513 已关闭，但有 75 个未提交改动。已备份到 E:\wt_backup_20261202，空闲 118 小时。保护项：活跃会话 rollout 提到了它的路径。 ｜ 建议：确认备份完整、会话已不再使用后，再 `wt-remove` 释放 4.87G。
2. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 4.0 天无写入，但目录里有 32 个目录链接，工具不自动搬。 ｜ 建议：人工检查链接目标后手动搬到 E 盘。注意 E 盘余量只有 16.8G，搬完会低于 15G 门槛，所以暂不建议搬。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，没有对应 MR，活跃会话在引用
- card-expire-mail-df-20261207：!6722 仍是 opened，3.9 小时前有写入，名字带今天日期
- card-expire-mail-master-20261207：!6721 已合并，但 3.9 小时前有写入，名字带今天日期
- fishing-early-d16b-df-20261130：12 个未提交改动，没有 MR，活跃会话在引用
- monster-monopoly-df-20261125：没有对应 MR，活跃会话在引用
- w1-wheel-layout-01a24e80：2 个未提交改动，没有 MR，2.5 小时前有写入
- xmas-w1-qa-20261207：21 个未提交改动，没有 MR，名字带今天日期
- xmas-w1-qa-df-mr-20261207：!6744 仍是 opened，0.1 小时前有写入
- xmas-w1-qa-text-20261207：4 个未提交改动，没有 MR，名字带今天日期
- xmas-w1-skin-qa-20261207：8 个未提交改动，没有 MR，名字带今天日期
- E:\X3Worktrees\mm-mainline-20261201：588 个未提交改动，没有 MR

<sub>exit=0 用时 90s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 16:12（正式）
**三盘余量**：C 19.3G（绿）/ D 25.3G（绿）/ E 15.6G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有满足五条件的）
- 备份：xmas-w1-art-fixes-20261202 已在 E:\wt_backup_20261202\ 备份过，本次跳过，未重复打包。该 worktree 只备份没有删除。
- 过程稿搬迁：无（D:\KB_录屏过程稿\_D盘直写 7.44G 里有 32 个目录链接，工具不自动搬，`move_ok=false`）
**待确认（0 条）**：无
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 处未提交改动，没有对应 MR，有活跃会话占用
- card-expire-mail-df-20261207：!6722 还开着，5.9 小时内有写入，带今天日期
- card-expire-mail-master-20261207：!6721 已合并，但 5.9 小时内有写入，带今天日期
- fishing-early-d16b-df-20261130：12 处未提交改动，没有 MR，有活跃会话占用
- monster-monopoly-df-20261125：没有对应 MR，有活跃会话占用
- w1-wheel-layout-01a24e80：2 处未提交改动，没有 MR，4.5 小时内有写入
- xmas-w1-art-fixes-20261202：!6513 已关闭，但有 75 处未提交改动，有活跃会话占用，已备份
- xmas-w1-qa-20261207：21 处未提交改动，没有 MR，带今天日期
- xmas-w1-qa-dev-mr-20261207：!6749 已合并，但 1.6 小时内有写入，带今天日期
- xmas-w1-qa-df-mr-20261207：!6744 已合并，但 2.1 小时内有写入，带今天日期
- xmas-w1-qa-text-20261207：4 处未提交改动，没有 MR，带今天日期
- xmas-w1-skin-qa-20261207：8 处未提交改动，没有 MR，带今天日期
- E:mm-mainline-20261201：588 处未提交改动，没有 MR

<sub>exit=0 用时 89s NOTIFY=False</sub>

---
# 磁盘监控 12-07 18:14（正式）
**三盘余量**：C 18.7G（绿）/ D 25.1G（绿）/ E 14.5G（黄，低于 15G 线）
**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，没有满足五条的项。
- 备份：`xmas-w1-art-fixes-20261202` 跳过。同样内容已备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`。
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写`（7.44G，闲置 4.1 天）含 32 个目录链接，不自动搬。
**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 E:\wt_backup_20261202 ｜ 建议：确认备份可用后 remove，分支保留。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘处于黄灯 ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。
3. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，588 个未提交改动，闲置 6.3 天 ｜ 建议：确认是否还需要。不需要则备份后 remove。
4. `D:\X3Worktrees\ai45301-vip-debt-master-20261123`、`D:\X3Worktrees\fishing-early-d16b-df-20261130`、`C:\x3p-wt-4078-a2-runtime-1124`、`C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 共约 2.3G ｜ 均无 MR，有未提交改动，闲置 6.7~14.2 天 ｜ 建议：逐个确认是否放弃。
5. `D:\KB_录屏过程稿` 下的 `backup` 目录（约 0.8G）、`E:\P2`（约 220G）、`D:\UGit\x2client` ｜ 录屏 backup 是灌服前的 ProtoGen/dll 备份，`E:\P2` 自 10-22 后没动 ｜ 建议：backup 确认后删。`E:\P2` 整仓删或 `git lfs prune` 由你定，`x2client` 的 `git lfs prune` 估计可回收 3~4G。
**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 未合并，且名字带今天日期
- card-expire-mail-master-20261207：!6721 已合并，但名字带今天日期
- monster-monopoly-df-20261125：没有 sha 等于 HEAD 的 MR，且有活跃会话在用
- xmas-w1-qa-20261207、xmas-w1-qa-text-20261207、xmas-w1-skin-qa-20261207、w1-wheel-layout-01a24e80：有未提交改动，无 MR，带今天日期或写入在 6 小时内
- xmas-w1-qa-dev-mr-20261207：!6749 已合并，最近写入 3.6 小时前，且带今天日期
- xmas-w1-qa-df-mr-20261207：!6744 已合并，最近写入 4.1 小时前，且带今天日期

<sub>exit=0 用时 165s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 20:12（正式）
**三盘余量**：C 18.4G（绿）/ D 25.1G（绿）/ E 14.4G（黄，低于 15G 线）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有满足五条件的）
- 备份：`xmas-w1-art-fixes-20261202` 本应执行 `wt-backup`，但 Bash 权限被拒（don't ask 模式），没有备份，也没有换别的办法绕过
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（7.44G，闲置 4.2 天）含 32 个目录链接，不自动搬

**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，闲置 5.2 天，本次备份被拒 ｜ 建议：先确认这 75 个改动（Nameplate 贴图等）是否还要。要的话放行 wt-backup 备份到 E，不要的话直接 remove。E 现在只有 14.4G，备份前先看够不够。
2. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，588 个未提交改动（主要是 ProtoGen bytes），闲置 6.3 天 ｜ 建议：看起来是导表产物残骸。确认无用后 remove，E 盘能回收 1.6G，E 盘已黄灯。
3. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G。这是 E 盘根本的解法。
4. `D:\X3Worktrees\ai45301-vip-debt-master-20261123`（0.84G，闲置 13.9 天）和 `D:\X3Worktrees\fishing-early-d16b-df-20261130`（0.62G，12 个 staged 改动，闲置 6.7 天） ｜ 都无 MR，有未提交改动 ｜ 建议：确认改动是否已落到别处，不需要就 remove。
5. `D:\KB_录屏过程稿` 下多个「灌本地服前的 ProtoGen/dll backup」，合计约 0.8G，最大一个 0.30G；另有 `E:\wt_backup_20261201`（0.05G）、`E:\wt_backup_20261202`（0.00G）闲置 5 天以上 ｜ 建议：对应录屏验收已结束的话可删 backup 子目录，主要省 D 盘空间。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着，且带今天日期保护
- card-expire-mail-master-20261207：!6721 已合并，但带今天日期保护，明天可删
- monster-monopoly-df-20261125：没有 sha=HEAD 的 MR（扫描显示 !6206 还开着），有活跃会话引用
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，带今天日期保护
- xmas-w1-qa-dev-mr-20261207：!6749 已合并，但 5.6 小时内有写入，且带今天日期保护
- xmas-w1-qa-df-mr-20261207：!6744 已合并，但带今天日期保护，明天可删
- xmas-w1-qa-text-20261207：4 个未提交改动，无 MR，带今天日期保护
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，带今天日期保护

<sub>exit=0 用时 115s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-07 22:14（正式）
**三盘余量**：C 16.8G（绿）/ D 24.1G（绿）/ E 11.3G（黄，低于 15G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G）此前已备份到 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`，本次跳过，只备份没删。
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写` 不能搬，里面有 32 个目录链接）
**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 E 盘 ｜ 建议：确认备份可用且这些改动不要后，再 remove
2. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，588 个未提交改动（多为 ProtoGen 的 .bytes 文件），闲置 6.4 天 ｜ 建议：多半是灌本地服留下的残骸，确认后 remove
3. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘黄灯 ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G
4. `E:\P2` ｜ 约 220G ｜ 10-22 之后没动过 ｜ 建议：由你决定整仓删，或执行 `git lfs prune`，这是回收 E 盘空间最大的一项
5. `D:\KB_录屏过程稿\_D盘直写` ｜ 7.44G ｜ 闲置 4.3 天，含 32 个目录链接，不能自动搬 ｜ 建议：手动拆链接后搬到 E，或在 D 盘清理其中的 `backup` 子目录（合计约 0.6G）。注意 E 盘搬入后会低于 15G，所以优先清 E。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，无 MR，闲置 14 天
- card-expire-mail-df-20261207：!6722 仍开着，名字带今天日期
- card-expire-mail-master-20261207：!6721 已合并，因带今天日期受保护，明天可删
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- monster-monopoly-df-20261125：!6206 仍开着，有活跃会话
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，1.4 小时内有写入
- xmas-w1-groupB-df-20261207：刚有写入，无 MR
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，带今天日期
- xmas-w1-qa-dev-mr-20261207：!6749 已合并，因带今天日期受保护，明天可删
- xmas-w1-qa-df-mr-20261207：!6744 已合并，因带今天日期受保护，明天可删
- xmas-w1-qa-text-20261207 / xmas-w1-skin-qa-20261207：有未提交改动，无 MR，带今天日期

<sub>exit=0 用时 193s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
