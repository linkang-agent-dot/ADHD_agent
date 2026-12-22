
---
# 磁盘监控 12-05 00:20（正式）
**三盘余量**：C 18.7G（绿）/ D 19.8G（绿）/ E 17.2G（绿）。数据取自 00:19，三盘均高于 15G 门槛。

**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，5 个 worktree 都不满足 5 条。
- 备份：`xmas-w1-art-fixes-20261202` 已在 `E:\wt_backup_20261202\` 有同内容备份，本次跳过，未重复打包。
- 过程稿搬迁：29 个 `move_ok=true` 的目录中，28 个已搬到 E 盘，原位置留目录链接，SHA256 校验均通过。
  - 广告：S32、S33、S34。
  - 录屏 `_D盘直写` 圣诞类：csc_xmas_fixes、双至尊 R2、双至尊 R2b、第1包 ItemIcons、预购水晶球+狂猎铭牌。
  - 异族大富翁 R1 的 20 个子目录。
- 未确认：R1 下的 `monster-tests`（0.48G）。命令超过 120 秒转入后台，输出文件为空，我没看到结果。之后 Bash 被拒，我没法重新核对，也没有重跑，避免和后台那次搬迁冲突。
- 收尾核对没有做成。上面的余量是搬完 `monster-tests` 之外 28 个后、最后一次读到的。

**待确认（4 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ MR !6513 已 closed，但有 75 个未提交改动（主要是 UI 美术 png），已备份到 E 盘 ｜ 建议：确认这些改动不需要后，`wt-remove`。
2. `monster-tests` 搬迁结果不明 ｜ 0.48G ｜ 见上 ｜ 建议：下一轮 facts 里看它是否还在 D 盘 stage 列表，没搬成就补跑 `stage-move`。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 里面有 1 个目录链接，不自动搬 ｜ 建议：人工看链接指向，处理后再搬到 E。这是 D 盘最大的一块。
4. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.6G ｜ 588 个未提交改动（ProtoGen 的 bytes 文件），空闲 84 小时，没有 MR ｜ 建议：确认是否为导表产物残骸，再决定还原或备份后删除。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（D，0.84G）：1 个未提交改动（DebtRecycle.tsv），没有 sha=HEAD 的 MR，空闲 266 小时。
- fishing-early-d16b-df-20261130（D，0.62G）：12 个未提交改动，没有 sha=HEAD 的 MR，空闲 94 小时。
- monster-monopoly-df-20261125（D，2.32G）：工作区干净，没有 sha=HEAD 的 MR，且有活跃会话在引用，受保护。

<sub>exit=0 用时 516s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 02:12（正式）
**三盘余量**：C 19.0G（绿）/ D 20.3G（绿）/ E 17.2G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已在 `E:\wt_backup_20261202\` 备份过，本次跳过，没有重复备份
- 过程稿搬迁：无（唯一候选 `move_ok=false`）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭，HEAD 与 MR sha 一致。有 75 个未提交改动（如 NP_104_map.png），已备份，闲置 58 小时 ｜ 建议：确认备份完整、改动不再需要后手动 remove，约释放 D 盘 4.9G
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 3.3 天，目录内有 1 个目录链接，不自动搬 ｜ 建议：人工检查该链接指向后再搬到 E 盘。注意 E 盘只剩 17.2G，搬后低于 15G 门槛，建议先腾 E 盘或直接清理
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），HEAD 无对应 MR，闲置 268 小时
- fishing-early-d16b-df-20261130：有 12 个未提交改动，HEAD 无对应 MR，闲置 96 小时
- monster-monopoly-df-20261125：git 干净，但 HEAD 无对应 MR，闲置 34 小时
- mm-mainline-20261201（E 盘）：有 588 个未提交改动，HEAD 无对应 MR，闲置 86 小时

<sub>exit=0 用时 85s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 04:12（正式）
**三盘余量**：C 18.7G（绿）/ D 24.0G（绿）/ E 17.2G（绿）
**本次自动处理**：
- 删除 worktree：无（没有同时满足 5 条的）
- 备份：xmas-w1-art-fixes-20261202 此前已备份过，本次跳过，位置 E:\wt_backup_20261202\xmas-w1-art-fixes-20261202
- 过程稿搬迁：无（唯一候选被拒，见待确认）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（HEAD 匹配），但有 75 个未提交改动，已有备份 ｜ 建议：确认备份完整、改动不要了之后 remove
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 3.4 天，里面有 1 个目录链接，不能自动搬 ｜ 建议：人工看链接指向后手动搬到 E 盘，或确认不要后清理（搬后 E 需保持 ≥15G，当前 E 17.2G，余量紧）
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，无对应 MR
- fishing-early-d16b-df-20261130：有 12 个未提交改动，无对应 MR
- monster-monopoly-df-20261125：工作区干净，但没有 sha 等于 HEAD 的 MR
- mm-mainline-20261201（E 盘）：有 588 个未提交改动，无对应 MR

<sub>exit=0 用时 91s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 06:12（正式）
**三盘余量**：C 18.6G（绿）/ D 23.9G（绿）/ E 17.2G（绿）
**本次自动处理**：
- 删除 worktree：无（wt_eligible 为空）
- 备份：未执行。xmas-w1-art-fixes-20261202 的 wt-backup 被权限拒绝（don't ask 模式），未改动任何文件
- 过程稿搬迁：无（唯一候选 move_ok=false）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ 分支 fix/xmas-w1-art-20261202，HEAD 对应 !6513（closed，目标 dev_festival），有 75 个未提交改动，62 小时无写入 ｜ 建议：先确认这 75 个改动（多为 UI 美术 png）是否还要，要的话手动跑 wt-backup 备份到 E 盘，再决定 remove。备份需要放行 Bash 权限。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 3.5 天，里面有 1 个目录链接，不自动搬 ｜ 建议：人工看一下链接指向，确认后手动搬到 E:\KB_录屏过程稿_fromD，或直接删掉。三盘现在都是绿灯，不急。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：1 个未提交改动，没有 sha=HEAD 的 MR，272 小时无写入
- fishing-early-d16b-df-20261130（0.62G）：12 个未提交改动，没有 sha=HEAD 的 MR，100 小时无写入
- monster-monopoly-df-20261125（2.32G）：工作区干净，但没有 sha=HEAD 的 MR，38 小时无写入
- mm-mainline-20261201（E 盘，1.6G）：588 个未提交改动，没有 sha=HEAD 的 MR，90 小时无写入

<sub>exit=0 用时 66s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 08:12（正式）
**三盘余量**：C 18.3G（绿）/ D 23.9G（绿）/ E 17.2G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，5 个 worktree 都不满足全部 5 条）
- 备份：xmas-w1-art-fixes-20261202 已有相同内容的备份，本次跳过。备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`
- 过程稿搬迁：无（唯一候选 `move_ok=false`）

**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），但有 75 个未提交改动，如 `NP_104_map.png`，已备份 ｜ 建议：确认这些改动不需要保留后，手动 remove 该 worktree，分支保留
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 3.5 天没写入，但目录里有 1 个目录链接，不自动搬 ｜ 建议：人工查看链接指向，处理后再搬到 E 盘。注意 E 盘现为 17.2G，搬入 6.86G 后约剩 10.3G，低于 15G 的保留线

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），没有对应 HEAD 的 MR，已 274 小时没写入
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有对应 HEAD 的 MR
- monster-monopoly-df-20261125：git 干净，但没有对应 HEAD 的 MR
- mm-mainline-20261201（E 盘）：有 588 个未提交改动，没有对应 HEAD 的 MR

共享 Unity 当前空闲，归属 leader。`unregistered_in_wt_roots` 为空。

<sub>exit=0 用时 72s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 10:12（正式）
**三盘余量**：C 18.5G（绿）/ D 23.9G（绿）/ E 17.2G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已有相同内容的备份，本次跳过（`E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`）
- 过程稿搬迁：无（唯一候选不能自动搬）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（target dev_festival），HEAD 与该 MR 的 sha 一致，但有 75 个未提交改动（如 NP_104_map.png 等美术资源），已备份在 E:\wt_backup_20261202 ｜ 建议：确认这些改动不需要保留后，再 remove 此 worktree，可释放约 4.9G
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 3.6 天无写入，但目录里有 1 个目录链接，不自动搬 ｜ 建议：人工检查该链接的指向，再决定搬到 E 盘还是直接清理。注意 E 盘只剩 17.2G，搬完会低于 15G 的安全线
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动（DebtRecycle__DebtRecycle.tsv），没有 sha=HEAD 的 MR，已闲置 276 小时
- fishing-early-d16b-df-20261130：12 个未提交改动，没有 sha=HEAD 的 MR，已闲置 104 小时
- monster-monopoly-df-20261125：git 干净，但没有 sha=HEAD 的 MR，已闲置 42 小时
- mm-mainline-20261201（E 盘）：588 个未提交改动，没有 sha=HEAD 的 MR，已闲置 94 小时

<sub>exit=0 用时 97s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 12:12（正式）
**三盘余量**：C 19.1G（绿）/ D 26.2G（绿）/ E 17.3G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已在 E:\wt_backup_20261202\ 备份过，本次跳过重复备份。
- 过程稿搬迁：无（唯一候选 `move_ok=false`）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭（目标 dev_festival），有 75 个未提交改动，已备份到 E:\wt_backup_20261202\ ｜ 建议：确认这 75 个改动（多为 UI 图片，如 NP_104_map.png）是否还要。不要就 remove，要的话先另提 MR。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 3.7 天无写入，内含 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后手动搬到 E 盘，或直接删除。搬完 E 仍需保持 ≥15G（当前 17.3G，只剩约 2G 余量，搬 6.86G 会跌破 15G）。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），没有 sha 等于 HEAD 的 MR，已 278 小时无写入
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有 sha 等于 HEAD 的 MR，已 106 小时无写入
- monster-monopoly-df-20261125：工作区干净，但没有 sha 等于 HEAD 的 MR（2.32G）
- mm-mainline-20261201：有 588 个未提交改动，没有 sha 等于 HEAD 的 MR（E 盘，1.6G）

<sub>exit=0 用时 102s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 14:12（正式）
**三盘余量**：C 18.7G（绿）/ D 26.8G（绿）/ E 17.4G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 已有同内容备份，跳过。备份位置 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`
- 过程稿搬迁：无（唯一候选不满足搬迁条件，见待确认）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），有 75 个未提交改动，已备份到 E 盘 ｜ 建议：确认这些改动不再需要后，人工 remove 该 worktree，可回收约 4.9G
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 3.8 天没有写入，但目录里有 1 个目录链接，不自动搬迁 ｜ 建议：人工检查链接后手动搬到 E 盘，或确认不需要后删除。E 盘当前 17.4G，搬完会低于 15G 线，需先腾出 E 盘空间
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，没有 sha 等于 HEAD 的 MR
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有 sha 等于 HEAD 的 MR
- monster-monopoly-df-20261125：git 干净，但没有 sha 等于 HEAD 的 MR（0.5G 以上，2.32G）
- mm-mainline-20261201（E 盘）：有 588 个未提交改动，没有 sha 等于 HEAD 的 MR
**其他**：共享 Unity 由 CollectCard-R8Shop 占用 0h08m，状态正常。`unregistered_in_wt_roots` 为空。

<sub>exit=0 用时 77s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 16:12（正式）
**三盘余量**：C 18.7G（绿）/ D 26.8G（绿）/ E 16.8G（绿）
**本次自动处理**：
- 删除 worktree：无（5 个 worktree 都不满足全部 5 条）
- 备份：xmas-w1-art-fixes-20261202 已备份过，这次跳过。位置 E:\wt_backup_20261202\xmas-w1-art-fixes-20261202。只备份，没有删除。
- 过程稿搬迁：无（唯一候选 move_ok=false）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭，HEAD 与该 MR 的 sha 一致。工作区有 75 个未提交改动（如 Chat/Nameplate 贴图），已有备份。 ｜ 建议：确认这些改动不需要后，用 wt-remove 删除（分支保留）。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 3.9 天没写入，但目录里有 1 个目录链接，不自动搬迁。 ｜ 建议：人工检查链接指向后手动搬到 E 盘。搬完 E 盘余量约 9.9G，会低于 15G，所以也要先决定是否值得占 E 盘。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），且没有 sha=HEAD 的 MR。闲置 282 小时。
- fishing-early-d16b-df-20261130：有 12 个未提交改动，且没有 sha=HEAD 的 MR。闲置 110 小时。
- monster-monopoly-df-20261125：git 干净，但没有 sha=HEAD 的 MR。2.32G，闲置 48 小时。
- mm-mainline-20261201（E 盘）：有 588 个未提交改动（ProtoGen 等），且没有 sha=HEAD 的 MR。闲置 100 小时。

<sub>exit=0 用时 104s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 18:13（正式）
**三盘余量**：C 18.5G（绿）/ D 27.3G（绿）/ E 16.8G（绿，距 15G 黄线只剩 1.8G）
**本次自动处理**：
- 删除 worktree：无（5 个登记 worktree 都不满足全部 5 条）
- 备份：xmas-w1-art-fixes-20261202（4.87G，!6513 closed，75 个未提交改动）已备份在 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`。本次命令返回「同样内容已备份过」，没有重复打包，原目录未删。
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.86G，闲置 4 天）含 1 个目录链接，不自动搬。
**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ MR !6513 已关闭，有 75 个未提交改动，已备份 ｜ 建议：确认备份完整、改动不要了之后 remove。
2. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，有 588 个未提交改动（多为 ProtoGen 产物），闲置 4.3 天 ｜ 建议：确认是灌配置残留还是有价值的改动，再决定 remove。
3. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 3.3 天，含 82 个链接和 1 个非登记 git 仓 ｜ 建议：确认不再需要后，先拆链接再删。
4. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 含目录链接，无法自动搬到 E ｜ 建议：人工确认后手动搬。E 搬完只剩约 10G，低于 15G 线，所以搬之前要先腾 E 盘。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的回收空间。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），没有 MR 对应当前 HEAD，闲置 284 小时
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有 MR，闲置 112 小时
- monster-monopoly-df-20261125：工作区干净，但 MR !6206 仍在开着

<sub>exit=0 用时 150s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 20:12（正式）
**三盘余量**：C 16.4G（绿）/ D 27.3G（绿）/ E 16.8G（绿）。C 和 E 离 15G 黄灯线只差 1~2G。
**本次自动处理**：
- 删除 worktree：无（5 个 worktree 都不满足全部 5 条）
- 备份：xmas-w1-art-fixes-20261202 已有同内容备份，本次跳过，位置 E:\wt_backup_20261202\xmas-w1-art-fixes-20261202
- 过程稿搬迁：无
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（目标 dev_festival），工作区有 75 个未提交改动（多为 Nameplate 图片），已备份到 E 盘 ｜ 建议：确认 E 盘备份可用、改动不再需要后，人工 remove。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 4 天未写入，但目录内含 1 个目录链接，不会自动搬 ｜ 建议：人工确认链接指向后手动搬到 E，或直接归档。搬完 E 盘预计会跌破 15G 线，需先看 E 盘余量。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123（0.84G）：有 1 个未提交改动（DebtRecycle__DebtRecycle.tsv），HEAD 没有对应 MR，闲置 286 小时
- fishing-early-d16b-df-20261130（0.62G）：有 12 个未提交改动，HEAD 没有对应 MR，闲置 114 小时
- monster-monopoly-df-20261125（2.32G）：工作区干净，但 HEAD 没有对应 MR，闲置 52 小时
- mm-mainline-20261201（E 盘，1.6G）：有 588 个未提交改动，HEAD 没有对应 MR，闲置 104 小时

<sub>exit=0 用时 71s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-05 22:12（正式）
**三盘余量**：C 18.2G（绿）/ D 27.3G（绿）/ E 16.8G（绿）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：xmas-w1-art-fixes-20261202 此前已备份，本次跳过，位置 `E:\wt_backup_20261202\xmas-w1-art-fixes-20261202`
- 过程稿搬迁：无（唯一候选不满足搬迁条件）
**待确认（2 条）**：
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭（target dev_festival），有 75 个未提交改动（如 NP_104_map.png 等美术资源），已有备份 ｜ 建议：确认这些改动不用保留后 `wt-remove`，释放约 4.9G。
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 已 4.1 天无写入，内含 1 个目录链接，不自动搬 ｜ 建议：人工检查链接指向后手动搬到 E 盘，或确认不要后删除。D 盘现为 27.3G，暂不紧急。
**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动（DebtRecycle.tsv），没有对应 HEAD 的 MR，闲置 288h
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有对应 HEAD 的 MR，闲置 116h
- monster-monopoly-df-20261125：工作区干净，但没有对应 HEAD 的 MR（2.32G）
- mm-mainline-20261201：有 588 个未提交改动，没有对应 HEAD 的 MR（E 盘）

<sub>exit=0 用时 98s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
