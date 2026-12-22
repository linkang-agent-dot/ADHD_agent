
---
# 磁盘监控 12-08 00:12（正式）
**三盘余量**：C 16.2G（绿）/ D 24.3G（绿，清理后）/ E 10.4G（黄）
**本次自动处理**：
- 删除 worktree（分支均保留）：card-expire-mail-master-20261207（0.41G，!6721 merged）、xmas-w1-qa-dev-mr-20261207（0.38G，!6749 merged）、xmas-w1-qa-df-mr-20261207（0.38G，!6744 merged）
- 备份：xmas-w1-art-fixes-20261202 此前已备份到 E:\wt_backup_20261202\，内容相同，本次跳过
- 过程稿搬迁：无

**待确认（3 条）**：
1. E: 盘余量 ｜ 10.4G（黄） ｜ 低于 15G ｜ 建议：查分页文件和提交量。scan 里 E 盘「需确认」共 1.66G，不执行，请人工挑选。
2. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ MR !6513 已关闭，有 75 个未提交改动（多为 UI 贴图），已备份到 E:\wt_backup_20261202 ｜ 建议：确认备份完整、改动不要后，手动 remove，可释放约 4.9G
3. D:\KB_录屏过程稿\_D盘直写 ｜ 7.44G ｜ 已 4.4 天没写入，但内含 32 个目录链接，不自动搬 ｜ 建议：人工检查链接后搬到 E，或直接清理。注意 E 搬完会低于 15G，建议先腾出 E 的空间。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，没有 MR 对应当前 HEAD（已闲置 338 小时）
- card-expire-mail-df-20261207：MR !6722 还开着
- fishing-early-d16b-df-20261130：有 12 个未提交改动，没有 MR（已闲置 166 小时）
- monster-monopoly-df-20261125：没有 MR，1.8 小时内有写入，有活跃会话
- w1-wheel-layout-01a24e80：有 2 个未提交改动，没有 MR
- xmas-uitape-optimization-20261207：有 7 个未提交改动，没有 MR，3.4 小时内有写入，有活跃会话
- xmas-w1-groupB-dev-20261207：MR !6803 还开着，1.5 小时内有写入
- xmas-w1-groupB-df-20261207：MR !6802 还开着，1.5 小时内有写入
- xmas-w1-qa-20261207：有 21 个未提交改动，没有 MR，有活跃会话
- xmas-w1-qa-text-20261207：有 4 个未提交改动，没有 MR
- xmas-w1-skin-qa-20261207：有 8 个未提交改动，没有 MR
- E:mm-mainline-20261201：有 588 个未提交改动（多为 ProtoGen 导出物），没有 MR（已闲置 156 小时）

<sub>exit=0 用时 266s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 02:16（正式）
**三盘余量**：C 15.1G（绿，贴线）/ D 24.2G（绿）/ E 4.1G（红；02:16 scan 复测 5.8G，仍在黄线以下，波动大）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，13 个 worktree 都不满足五条件）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G）此前已备份到 `E:\wt_backup_20261202\`，内容相同，本次跳过，未删除原目录
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写`（7.44G，闲置 4.5 天）`move_ok=false`，原因是里面有 32 个目录链接，不自动搬
**待确认（5 条）**：
1. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 E ｜ 建议：确认备份可用后 remove（分支保留）。这是 D 盘最大的可释放项，但只释放 D 盘空间，E 盘不会变。
2. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，588 个未提交改动（ProtoGen .bytes 为主），闲置 6.6 天 ｜ 建议：多半是导表产物，确认无需保留后 remove，直接释放 E 盘空间。
3. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，是解决 E 盘红灯的根本办法。
4. `E:\P2` ｜ 约 220G ｜ P2 客户端仓，10-22 后没动 ｜ 建议：由你决定整仓删除或 `git lfs prune`。
5. `D:\X3Worktrees\ai45301-vip-debt-master-20261123`（0.84G，无 MR，1 个 tsv 改动，闲置 14 天）和 `D:\X3Worktrees\fishing-early-d16b-df-20261130`（0.62G，无 MR，12 个 staged 改动，闲置 7 天） ｜ 建议：确认改动是否已落入别的分支后 remove。两项都在 D 盘，对 E 盘无帮助。
**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：有改动，0.2h 内有写入，活跃会话占用
- xmas-uitape-optimization-20261207：有 7 个改动，5.4h 内有写入，活跃会话占用
- xmas-w1-qa-20261207：有 21 个改动，无 MR，活跃会话占用
- xmas-w1-qa-text-20261207：有 4 个改动，无 MR
- xmas-w1-skin-qa-20261207：有 8 个改动，无 MR
- w1-wheel-layout-01a24e80：有 2 个改动，无 MR
- card-expire-mail-df-20261207：!6722 仍开着
- xmas-w1-groupB-df-20261207：!6802 仍开着，3.6h 内有写入
- xmas-w1-groupB-dev-20261207：!6803 仍开着，3.5h 内有写入
- 非登记目录：无
- 共享 Unity：MonsterMonopoly-v51-R2 占用中，已 0h41m

<sub>exit=0 用时 309s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 04:13（正式）
**三盘余量**：C 15.3G（绿，刚过线）/ D 24.2G（绿）/ E 5.6G（黄，离红线 5G 只差 0.6G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed）此前已备份到 `E:\wt_backup_20261202\`，本次跳过重复备份，未删原目录
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.86G 里有 1 个目录链接，不自动搬）

**待确认（6 条）**
1. `E:` 整盘 ｜ 余量 5.6G ｜ 黄灯，再掉 0.6G 就红灯。`E:\x3-lfs-store` 31.85G 和 `E:\pagefile.sys` ~35G 是大头 ｜ 建议：pagefile 改自定义上限 16~24G，重启后可回收 10~18G。LFS 库今天还在写入，不动。
2. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 `E:\wt_backup_20261202` ｜ 建议：确认备份完整后 remove，释放 D 盘 4.87G（备份在 E 盘，E 盘不会因此多出空间）
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 闲置 6.4 天，含 1 个目录链接 ｜ 建议：人工拆链接后搬到 E 搬迁区；注意 E 只剩 5.6G，搬完会掉到红线下，不建议搬
4. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 5.7 天，含 82 个 junction，还有非登记 git 仓 `server-suite-layout` ｜ 建议：确认仓内没有未推提交后，先拆链接再删
5. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.60G ｜ 无 MR，有 588 个未提交改动（多为 ProtoGen .bytes），闲置 6.7 天 ｜ 建议：确认是导表产物后 remove，直接释放 E 盘 1.6G，是缓解黄灯最快的一项
6. `D:\X3Worktrees\ai45301-vip-debt-master-20261123` 0.84G（闲置 14.3 天，改动 1 个 tsv，无 MR）和 `D:\X3Worktrees\fishing-early-d16b-df-20261130` 0.62G（闲置 7.1 天，12 个已暂存改动）｜ 建议：确认改动是否要保留或补提 MR，不要就 remove

另：D 盘 `backup` 子目录（灌本地服前的 ProtoGen/dll 备份）合计约 0.8G，可删。

**其余未满足条件的 worktree**
- card-expire-mail-df-20261207：!6722 还开着
- monster-monopoly-df-20261125：无 HEAD 对应 MR，2 小时内有写入，有活跃会话占用
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR
- xmas-w1-groupB-dev-20261207：!6803 还开着，5.5 小时前有写入
- xmas-w1-groupB-df-20261207：!6802 还开着，5.5 小时前有写入
- xmas-w1-qa-20261207：21 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR

<sub>exit=0 用时 179s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 06:13（正式）
**三盘余量**：C 15.1G（绿，贴线）/ D 24.2G（绿）/ E 5.6G（黄，接近红线 5G）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足 5 条的）
- 备份：xmas-w1-art-fixes-20261202（4.87G，!6513 closed）已在 `E:\wt_backup_20261202\` 有同内容备份，本次跳过，未重复占用 E 盘
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.86G 含 1 个目录链接，不自动搬）

**待确认（6 条）**
1. E:\pagefile.sys ｜ ~35G ｜ 系统托管，峰值只用 ~12G，E 盘只剩 5.6G | 建议：改自定义上限 16~24G，重启后回收 10~18G，这是 E 盘最大的一笔
2. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已 closed，75 个未提交改动，已备份到 E:\wt_backup_20261202 | 建议：确认备份完整后 `wt-remove`，释放 D 盘 4.87G
3. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 5.8 天，含 82 个链接和非登记 git 仓 server-suite-layout | 建议：确认仓无用后先拆链接再删
4. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.60G ｜ 无 MR，588 个未提交改动（疑似 ProtoGen 导出），闲置 6.8 天 | 建议：确认不需要后 remove，直接回收 E 盘 1.6G
5. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 6.5 天，含目录链接，不能自动搬 | 建议：手动拆链接后搬到 E，或直接压缩；注意搬过去 E 会低于 15G，不如先处理 pagefile
6. E:\P2 ｜ ~220G ｜ P2 客户端仓，10-22 后没动 | 建议：用户决定整仓删或 `git lfs prune`，对 E 盘影响最大

另有小项：各录屏目录里的 `backup`（灌本地服前的 ProtoGen/dll 备份，约 0.8G，D 盘）可清；C 盘 `x3p-wt-4078-a2-runtime-1124`（0.27G，无 MR，闲置 13.5 天）、`C:\x3p-wt-mecha-preview-l10n-6a7` 可清。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动，无 MR（闲置 14 天）
- card-expire-mail-df-20261207：!6722 还开着
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR（闲置 7 天）
- monster-monopoly-df-20261125：!6206 还开着，3.9 小时前有写入，有活跃会话占用
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR
- xmas-w1-groupB-dev-20261207：!6803 还开着
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR
- mm-mainline-20261201（E）：见待确认第 4 条

<sub>exit=0 用时 189s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 08:12（正式）
**三盘余量**：C 15.0G（绿，刚过线）/ D 24.1G（绿）/ E 9.5G（黄）
**本次自动处理**：
- 删除 worktree：无（没有同时满足 5 条的）
- 备份：xmas-w1-art-fixes-20261202（4.87G，!6513 closed）已在 E:\wt_backup_20261202 备份过，本次跳过，未再打包。
- 过程稿搬迁：无（唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 6.86G，含 1 个目录链接，不自动搬）

**待确认（6 条）**
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已备份到 E:\wt_backup_20261202 ｜ 建议：确认备份完整后 remove，一次回收 D 盘 4.87G。
2. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 5.9 天，含 82 个 junction，内有非登记 git 仓 server-suite-layout ｜ 建议：确认仓里没有未推送内容，先拆链接再删。
3. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.60G ｜ 无 MR，588 个未提交改动（多为 ProtoGen 生成物），闲置 6.8 天 ｜ 建议：确认改动都是生成物后 remove。**这是 E 盘上唯一能回收的项。**
4. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 6.5 天，含目录链接，自动搬迁被拒 ｜ 建议：手工搬到 E 前要先确认 E 搬完仍高于 15G。E 现在只有 9.5G，搬不了，建议先清 E 盘。
5. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G。这是 E 盘治本的办法。
6. D:\KB_录屏过程稿 下 6 处「灌本地服前的 backup」目录 ｜ 合计约 0.8G ｜ 不在录屏规则内，不自动删 ｜ 建议：确认录屏已验收后批量删。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动，无 MR，闲置 14 天
- card-expire-mail-df-20261207：!6722 还开着
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR，闲置 7 天
- monster-monopoly-df-20261125：!6206 开着，5.9 小时内有写入，有活跃会话
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR
- xmas-w1-groupB-dev-20261207：!6803 还开着
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR
- 非登记目录：无

<sub>exit=0 用时 100s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 10:14（正式）
**三盘余量**：C 14.6G（黄）/ D 24.1G（绿）/ E 9.5G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，五条件无一项全满足）
- 备份：xmas-w1-art-fixes-20261202 已在 E:\wt_backup_20261202 备份过，本次跳过
- 过程稿搬迁：无（唯一候选 `move_ok=false`）

**待确认（5 条）**
1. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已关闭，75 个未提交改动，已有 E 盘备份，闲置 5.8 天 ｜ 建议：确认备份完整后 `wt-remove`，可回收 D 盘 4.9G。
2. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 5.9 天，含 82 个 junction，内有非登记 git 仓 server-suite-layout ｜ 建议：确认仓内没有未推送内容，先拆链接再删。
3. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.60G ｜ 无 MR，588 个未提交改动（多为 ProtoGen 产物），闲置 6.9 天 ｜ 建议：确认改动可丢弃后 remove。这是 E 盘黄灯下最容易回收的一项。
4. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 6.6 天，含 1 个目录链接，不能自动搬 ｜ 建议：手动拆链接后搬到 E，但 E 只剩 9.5G，搬后会低于 15G，所以要先腾 E 盘。
5. E:\pagefile.sys ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘根治办法。

补充：D 盘各录屏目录下的 `backup`（合计约 0.8G，灌本地服前的 ProtoGen/dll 备份）可清。C 盘 0.27G 的 C:\x3p-wt-4078-a2-runtime-1124 无 MR，有 7 个未提交改动，闲置 13.7 天。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动，无 MR
- card-expire-mail-df-20261207：!6722 还开着
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- monster-monopoly-df-20261125：无 sha=HEAD 的 MR，闲置仅 7.9h
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR
- xmas-w1-groupB-dev-20261207：!6803 还开着
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR

<sub>exit=0 用时 164s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 12:13（正式）
**三盘余量**：C 13.2G（黄）/ D 23.0G（绿，删完后）/ E 4.9G（红）
**本次自动处理**：
- 删除 worktree：xmas-w1-groupB-dev-20261207（0.63G，!6803 merged，分支保留）
- 备份：xmas-w1-art-fixes-20261202 已于之前备份到 E:\wt_backup_20261202，本次跳过（内容相同）
- 过程稿搬迁：无。唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201（6.86G）里有 1 个目录链接，不自动搬。

**待确认（6 条）**
1. E:\pagefile.sys ｜ ~35G ｜ 系统托管，峰值只用约 12G，E 盘红灯主因 ｜ 建议：改自定义上限 16~24G，重启后回收 10~18G
2. E:\P2 ｜ ~220G ｜ P2 客户端仓，10-22 后没动 ｜ 建议：你定是否整仓删或 `git lfs prune`，这是回收 E 盘最大的一块
3. D:\X3Worktrees\xmas-w1-art-fixes-20261202 ｜ 4.87G ｜ !6513 已 closed，有 75 个未提交改动（NP_104 等美术资源），已备份到 E:\wt_backup_20261202 ｜ 建议：确认备份完整后 remove
4. E:\X3Worktrees\mm-mainline-20261201 ｜ 1.6G ｜ 无 MR，588 个未提交改动（ProtoGen 的 .bytes 等，像坏 index 或导表残骸），闲置 7 天 ｜ 建议：确认无需保留后 remove，可直接回收 E 盘
5. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 6 天，含 82 个 junction 和 1 个非登记 git 仓 server-suite-layout ｜ 建议：确认仓内没有未推送内容，先拆链接再删
6. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 6.7 天，含目录链接 1 个，不能自动搬 ｜ 建议：手动处理链接后搬到 E 太大（E 仅 4.9G），更建议先清 E 盘再说；也可在 D 盘原地压缩。

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：有 1 个未提交改动，无对应 MR
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR
- xmas-w1-qa-20261207：21 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR
- card-expire-mail-df-20261207：!6722 还开着
- xmas-w1-groupB-df-20261207：!6802 还开着，0.6h 内有写入
- xmas-w1-groupB-review-dev-20261208：!6829 还开着，今日日期保护
- xmas-w1-qa-all-master-20261208：!6824 还开着，今日日期保护
- monster-monopoly-df-20261125：有未提交改动，无 MR，当前有写入，被活跃会话保护

<sub>exit=0 用时 176s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 14:15（正式）
**三盘余量**：C 12.4G（黄）/ D 22.9G（绿）/ E 3.3G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，13 个 worktree 无一满足五条件）
- 备份：`xmas-w1-art-fixes-20261202`（4.87G，!6513 closed）此前已备份到 `E:\wt_backup_20261202\`，本次跳过，只备份不删
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.86G，含 1 个目录链接，不自动搬）

**待确认（6 条）**：
1. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G，E 盘红灯（3.3G）｜ 建议：改自定义上限 16~24G，重启后回收 10~18G，这是 E 盘最大的一块空间
2. `D:\X3Worktrees\xmas-w1-art-fixes-20261202` ｜ 4.87G ｜ !6513 已关闭，有 75 个未提交改动，已有备份 ｜ 建议：确认备份完整、改动无用后 `wt-remove`，可释放 D 盘 4.87G
3. `E:\X3Worktrees\mm-mainline-20261201` ｜ 1.6G ｜ 588 个未提交改动（疑似 ProtoGen 导表残骸），无 MR，闲置 7 天 ｜ 建议：确认无用后 remove，E 盘直接回收 1.6G
4. `C:\X3NEW4108_20261203\dev_festival` ｜ 0.57G ｜ 干净，!6610 merged，闲置 4.7 天 ｜ 建议：每小时自动清理会处理；C 盘黄灯，可手动加速
5. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 含 82 个 junction 和一个非登记 git 仓，闲置 6 天 ｜ 建议：确认无用后先拆链接再删
6. `E:\x3-lfs-store` ｜ 31.85G ｜ 占 E 盘大头，今天仍在写入（保留项）｜ 建议：评估 `git lfs prune`。另有 `E:\P2`（约 220G，10-22 后没动），由你定是否整仓删

**其余未满足条件的 worktree**：
- ai45301-vip-debt-master-20261123：1 个未提交改动，无 MR，闲置 14.7 天
- card-expire-mail-df-20261207：!6722 仍开着
- fishing-early-d16b-df-20261130：12 个未提交改动，无 MR，闲置 7.5 天
- monster-monopoly-df-20261125：5 个未提交改动，活跃会话占用，刚写入
- w1-wheel-layout-01a24e80：2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR
- xmas-w1-groupB-df-20261207：!6802 仍开着，2.7h 内有写入
- xmas-w1-groupB-review-dev-20261208：!6829 仍开着，今日保护
- xmas-w1-qa-20261207：21 个未提交改动，无 MR
- xmas-w1-qa-all-master-20261208：!6824 已合并，但 2.7h 内有写入且今日保护，明天可自动清理
- xmas-w1-qa-text-20261207：4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR

<sub>exit=0 用时 246s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 16:20（正式）
**三盘余量**：C 11.9G（黄）/ D 26.5G（绿）/ E 约 10.1G（黄）。E 盘在 facts 里是 9.5G，scan 时回升到 10.1G。

**本次自动处理**（共 4 个 worktree，全部「备份并回读校验后删除」，分支都保留）：
- xmas-w1-art-fixes-20261202：4.87G，MR !6513 已关闭，有 75 个未提交改动。备份在 `E:\wt_backup_20261202\`。
- ai45301-vip-debt-master-20261123：0.84G，没提过 MR，有 1 个未提交改动。备份在 `E:\wt_backup_20261208\`。
- fishing-early-d16b-df-20261130：0.62G，没提过 MR，有 12 个未提交改动。备份在 `E:\wt_backup_20261208\`。
- mm-mainline-20261201（E 盘）：1.6G，没提过 MR，有 588 个未提交改动。备份在 `E:\wt_backup_20261208\`。
- 效果：D 盘 20.0G → 26.5G，E 盘 9.5G → 11.1G（scan 时测到 10.1G）。
- 五条件删除：无符合项。
- 过程稿搬迁：无。

**待确认（5 条）**：
1. C 盘 / E 盘低于 15G 黄线 ｜ C 11.9G，E 约 10.1G ｜ 建议：E 盘 `pagefile.sys` 系统托管约 35G，峰值只用约 12G，改自定义上限 16~24G 重启后可回收 10~18G。C 盘可看 `C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run`。
2. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 6.2 天，里面有 82 个链接，还有一个非登记 git 仓 `server-suite-layout` ｜ 建议：确认该仓没有未推送内容后，先拆链接再删。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 闲置 6.9 天，里面有 1 个目录链接，不能自动搬 ｜ 建议：手动处理链接后搬到 E，或确认不要了再删。
4. 各录屏目录下的 `backup`（灌本地服前的 ProtoGen/dll 备份），一共约 0.8G ｜ 建议：录屏验收完成后统一删。最大的两个：`圣诞双至尊实机录屏_20261201\backup` 0.30G、`X3_圣诞第1包终验实机录屏_20261203\backup` 0.18G。
5. C 盘残留 worktree：`C:\x3p-wt-4078-a2-runtime-1124` 0.27G（闲置 13.9 天，没提过 MR，有 7 个改动和 2 个未跟踪项）、`C:\x3p-wt-mecha-preview-l10n-6a7` 约 0G。另有 C 盘 KB 里的录屏/拆帧约 0.5G ｜ 建议：逐个确认后 remove 或搬到 D。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：最近 0.1 小时有写入，且有活跃会话占用
- regatta-ship-skin-df-20261208：MR !6858 开着，有写入，名字带今天日期
- w1-wheel-layout-01a24e80：detached HEAD，有 2 个改动，闲置 1.2 天
- xmas-uitape-optimization-20261207：有 7 个未提交改动，闲置 0.8 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 开着，名字带今天日期
- xmas-w1-qa-20261207：有 21 个改动，闲置 1.2 天
- xmas-w1-qa-all-master-20261208：MR !6824 已合并，但名字带今天日期，4.7 小时内有写入
- xmas-w1-qa-text-20261207：detached HEAD，有 4 个改动
- xmas-w1-skin-qa-20261207：有 8 个未提交改动

**其他提示**：共享 Unity 的 status 返回环境异常（exit 3）：Unity 被 codex-xmas-s1-r7 占用，桥接端口不通，主仓 git status 比基线多 60 条。这只是状态提示，我没有做任何动作。

<sub>exit=0 用时 299s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 18:13（正式）
**三盘余量**：C 11.4G（黄）/ D 25.6G（绿）/ E 9.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（没有备份候选，也没有 `wt_archive_eligible` 项）
- 过程稿搬迁：无（唯一候选没搬，原因见待确认第 1 条）
- 注：`x3_unity_lease.py status` 返回 exit 3（环境异常：Unity 桥接 21891-21896 不通）。共享 Unity 当前由 codex-xmas-s1-r8 占用 0h02m，磁盘数据是正常的。

**待确认（5 条）**：
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 过程稿已闲置 7 天，但里面有 1 个目录链接，工具不自动搬（`move_ok=false`） ｜ 建议：人工确认链接指向后再搬到 E，或者直接处理。注意 E 只剩 9.3G，搬过去会低于 15G，需先腾 E 的空间。
2. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 6.3 天，含 82 个 junction 和 1 个非登记 git 仓（server-suite-layout） ｜ 建议：确认不再需要后，先拆链接再删。
3. C:\ADHD_agent\KB 下的 5 个 c_media 录屏目录（valentine_frames 0.18G、圣诞双至尊实机录屏_20261201 0.13G、_R2 0.11G、终验实机录屏_20261203 0.07G）｜ 合计约 0.5G ｜ C 盘黄灯 ｜ 建议：按 scan 的建议搬到 D:\KB_录屏过程稿 对应路径。
4. D:\KB_录屏过程稿 下 8 个 `backup` 目录（灌本地服前的 ProtoGen/dll 备份）｜ 合计约 0.8G ｜ 12-01 至 12-03 ｜ 建议：确认本地服配置已稳定后删除。
5. C:\x3p-wt-4078-a2-runtime-1124（0.27G，有 7 个未提交改动和 2 项未跟踪，detached，无 MR，闲置 14 天）、C:\x3p-wt-mecha-preview-l10n-6a7（约 0G，有 5 个未提交改动，无 MR，闲置 15 天）｜ 建议：确认改动是否要保留，不要就 remove；要保留就先备份。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 MR 还开着
- monster-monopoly-df-20261125（2.41G）：有 9 个未提交改动，最近 0.2h 有写入，有活跃会话保护
- regatta-ship-skin-df-20261208：!6858 MR 还开着，未提交 1 个，今天日期保护
- w1-wheel-layout-01a24e80：detached，未提交 2 个，无 MR
- xmas-uitape-optimization-20261207：未提交 7 个，无 MR
- xmas-w1-groupB-df-20261207：!6802 MR 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 MR 还开着，今天日期保护
- xmas-w1-qa-20261207：未提交 21 个，无 MR
- xmas-w1-qa-all-master-20261208：!6824 已合并，但被今天日期保护，明天起可自清
- xmas-w1-qa-text-20261207：detached，未提交 4 个，无 MR
- xmas-w1-skin-qa-20261207：未提交 8 个，无 MR

<sub>exit=0 用时 145s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 20:12（正式）
**三盘余量**：C 10.8G（黄）/ D 25.3G（绿）/ E 10.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.86G，闲置 7 天）`move_ok=false`，原因：内含 1 个目录链接，不自动搬。

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 闲置 7 天，因目录链接不能自动搬 ｜ 建议：人工确认录屏已交付后，拆链接再搬到 E 或删除。注意 E 只剩 10.3G，搬过去会让 E 更低，优先考虑直接删。
2. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 6.4 天，含 82 个 junction，还有一个非登记 git 仓 `server-suite-layout` ｜ 建议：确认 server-suite-layout 无未推送内容后，先拆链接再删。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ C 盘，detached，7 个未提交改动 + 2 个未跟踪，无 MR，闲置 14 天 ｜ 建议：确认改动是否还要，不要就 remove。C 盘黄灯，可顺手回收。
4. C 盘的录屏/拆帧残留 ｜ 约 0.5G（`valentine_frames` 0.18G、圣诞双至尊实机验收录屏 0.13G 和 R2 0.11G、圣诞第1包终验录屏 0.07G）｜ C 盘黄灯 ｜ 建议：搬到 D:\KB_录屏过程稿 对应路径（scan 已给目标路径）。
5. D 盘录屏目录下的 `backup`（灌本地服前的 ProtoGen/dll 备份）｜ 合计约 0.8G（0.30 + 0.18 + 0.17 + 0.04 + 0.04 + 其余零碎）｜ 不在录屏规则内，不自动删 ｜ 建议：确认录屏验收完成后统一删除。

另有只给建议的大项：`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G；改自定义上限 16~24G 重启后可回收 10~18G，这是 E 盘最大的回收空间。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：没有对应 HEAD 的 MR，1.4h 前有写入，活跃会话引用
- regatta-ship-skin-df-20261208：有 1 个未提交改动，MR !6858 还开着，带今天日期
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，闲置 1.4 天
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 1.0 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着，带今天日期
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 1.3 天
- xmas-w1-qa-all-master-20261208：MR !6824 已合并，但带今天日期受保护，明天起可清
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 1.3 天

<sub>exit=0 用时 109s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-08 22:14（正式）
**三盘余量**：C 11.8G（黄）/ D 22.6G（绿）/ E 3.4G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份后删除：无（`wt_archive_eligible` 为空）
- 备份 / 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.86G，因内含 1 个目录链接，不自动搬）
**待确认（5 条）**：
1. E 盘整体 ｜ 剩 3.4G（红）｜ 保留项里 `E:\x3-lfs-store` 32G，近 2 天有写入 ｜ 建议：E 是红灯，先查是什么在涨；`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G，可改自定义上限 16~24G，重启后回收 10~18G
2. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 6.4 天，含 82 个链接，内有非登记 git 仓 `server-suite-layout` ｜ 建议：确认无用后先拆链接再删
3. `D:\KB_录屏过程稿\...\backup` 共 8 个（`圣诞双至尊实机录屏_20261201` 0.30G、终验录屏 `backup` 0.18G、`reshoot_06\backup` 0.17G、`R2b` 0.04G、`R2` 0.04G 等）｜ 合计约 0.75G ｜ 灌本地服前的 ProtoGen/dll 备份 ｜ 建议：确认录屏已验收后删除
4. C 盘 `c_media` 录屏/拆帧 4 处（`valentine_frames` 0.18G、圣诞双至尊 `_20261201` 0.13G、`R2_20261201` 0.11G、终验录屏 0.07G）｜ 合计约 0.5G ｜ 建议：搬到 D:\KB_录屏过程稿（scan 已给出目标路径），C 盘在黄灯，可缓解
5. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 7 处未提交改动、2 个未跟踪、无 MR、闲置 14.2 天 ｜ 建议：先确认改动是否要保留。`C:\x3p-wt-mecha-preview-l10n-6a7` 同理（5 处改动、无 MR、闲置 15.3 天，约 0G）
另：`E:\wt_backup_20261201` 和 `E:\wt_backup_20261202` 是备份现场，共约 0.05G，不自动删，要不要清由你定。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125（2.41G）：有 9 处未提交改动、无 sha=HEAD 的 MR、1 小时内有写入，且有活跃会话占用
- regatta-ship-skin-df-20261208：!6858 已合，但 1.2 小时内有写入，名字带今天日期
- regatta-tc-dev/df/master-20261208：MR !6880/!6879/!6881 还开着，且带今天日期
- w1-wheel-layout-01a24e80：有 2 处未提交改动，detached，闲置 1.4 天
- xmas-uitape-optimization-20261207：有 7 处未提交改动，无 MR，闲置 1.1 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着，带今天日期
- xmas-w1-qa-20261207：有 21 处未提交改动，无 MR，闲置 1.4 天
- xmas-w1-qa-all-master-20261208：!6824 已合，但带今天日期，10.7 小时内有写入
- xmas-w1-qa-text-20261207：有 4 处未提交改动，detached，闲置 1.4 天
- xmas-w1-skin-qa-20261207：有 8 处未提交改动，无 MR，闲置 1.4 天

**备注**：共享 Unity 被 `codex-xmas-s1-r11` 占用中（0h01m），桥接端口不通，`x3_unity_lease.py status` 退出码 3。

<sub>exit=0 用时 179s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
