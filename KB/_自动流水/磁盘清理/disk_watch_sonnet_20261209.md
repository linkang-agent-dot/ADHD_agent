
---
# 磁盘监控 12-09 00:14（正式）
**三盘余量**：C 11.5G（黄）/ D 23.1G（绿）/ E 2.0G（红）
**本次自动处理**：
- 删除 worktree：xmas-w1-qa-all-master-20261208（0.96G，!6824 merged，分支保留）
- 备份：无 / 过程稿搬迁：无（唯一候选 `_D盘直写\异族大富翁实机录屏_R2_20261201` 6.86G，因内含 1 个目录链接，不自动搬）
**待确认（5 条）**：
1. E:\pagefile.sys ｜ ~35G ｜ E 盘仅剩 2.0G（红灯），系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 7.2 天，含目录链接，不能自动搬 ｜ 建议：人工确认后手动搬到 E，或直接清理。注意 E 只剩 2G，搬过去会更紧，所以不建议搬到 E
3. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 6.5 天，含 82 个链接和 1 个非登记 git 仓 ｜ 建议：确认不再需要后，先拆链接再删
4. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached，7 处未提交改动，无 MR，闲置 14 天 ｜ 建议：确认改动是否要保留，再备份后 remove（C 盘黄灯）
5. C 盘录屏/拆帧 valentine_frames 等 5 项（合计约 0.56G）｜ c_media ｜ 建议：搬到 D:\KB_录屏过程稿（scan 已给出目标路径）
**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：有 16 处改动，有活跃会话，0 小时内有写入
- regatta-ship-skin-df-20261208：MR 已合，但 3.2h 前有写入，且有活跃会话保护
- regatta-tc-df / dev / master-20261208：MR !6879/!6880/!6881 还开着，2.8h 内有写入
- card-expire-mail-df-20261207：MR !6722 还开着
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207：21 处改动，无 MR，闲置 1.5 天
- xmas-w1-skin-qa-20261207：8 处改动，无 MR，闲置 1.5 天
- xmas-uitape-optimization-20261207：7 处改动，无 MR，闲置 1.1 天
- xmas-w1-qa-text-20261207：detached，4 处改动，无 MR
- w1-wheel-layout-01a24e80：detached，2 处改动，无 MR

<sub>exit=0 用时 150s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 02:12（正式）
**三盘余量**：C 11.2G（黄）/ D 23.5G（绿）/ E 3.9G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选均为空）
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.86G 不能自动搬，`move_ok=false`，原因是里面有 1 个目录链接）

**待确认（5 条）**：
1. E 盘红灯 3.9G ｜ 大头 `E:\x3-lfs-store` 32G（近 2 天有写入，不动）｜ E 盘已低于 5G，自动搬迁和备份都有被拒的风险 ｜ 建议：处理 `E:\pagefile.sys`，系统托管约 35G，峰值只用约 12G，改自定义上限 16~24G 重启后可回收 10~18G
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 闲置 7.3 天，含 1 个目录链接，自动搬迁被拒 ｜ 建议：手动拆链接后搬到 E，或确认不要后删；注意 E 搬完会低于 15G，建议先腾 E 盘
3. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 6.6 天，含 82 个 junction，内含非登记 git 仓 `server-suite-layout` ｜ 建议：确认无用后先拆链接再删，不要直接删
4. C 盘黄灯 11.2G，可回收项合计约 0.76G：
   - `C:\ADHD_agent\KB\产出-…` 下的录屏/拆帧 4 项共约 0.49G，建议搬到 D:\KB_录屏过程稿
   - `C:\x3p-wt-4078-a2-runtime-1124`：0.27G，7 个未提交改动 + 2 个未跟踪，无 MR，闲置 14.3 天，建议确认后备份再 remove
   - `C:\x3p-wt-mecha-preview-l10n-6a7`：0.00G，5 个未提交改动，无 MR，闲置 15.5 天，建议同上
   - 这几项都不够解决 C 盘黄灯，建议配合 `C:\x3-project\.git\lfs` 做 `git lfs prune --verify-remote --dry-run` 先看量
5. D 盘灯色绿但可顺手清 ｜ 约 1.0G ｜ 7 个「灌本地服前的 ProtoGen/dll backup」目录，不在录屏规则内 ｜ 建议：确认录屏验收已结束后统一删除。另有 `D:\_claude_archive` 3.45G 闲置 7 天，是旧会话归档，删了查不回历史会话，不建议动。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：无对应 MR，0.2h 内有写入，活跃会话占用
- regatta-ship-skin-df-20261208：MR !6858 已合并，但 5.2h 内有写入，且有活跃会话占用（再过约 1h 可能满足）
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-df-20261208：MR !6879 还开着，活跃会话占用
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，闲置 1.6 天
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 1.2 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 1.6 天
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR，闲置 1.6 天
- 另有 xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 1.6 天

<sub>exit=0 用时 111s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 04:15（正式）
**三盘余量**：C 10.7G（黄）/ D 22.2G（绿）/ E 1.3G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（没有备份候选，也没有符合备份后删除条件的）
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.86G，`move_ok=false`：目录内有 1 个目录链接，不自动搬）

**待确认（6 条）**：
1. E 盘整体 ｜ 剩 1.3G（红）｜ 空间已近耗尽，主要占用是 `E:\x3-lfs-store` 32G，近 2 天有写入，不能清 ｜ 建议：`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G。改自定义上限 16~24G 并重启后可回收 10~18G，这是最大的一笔
2. `D:\X3Export\small-wheel-r4-20261202` ｜ 1.93G ｜ 闲置 6.7 天，内含 82 个 junction，还有一个非登记 git 仓 `server-suite-layout` ｜ 建议：确认不再需要后，先拆链接再删
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.86G ｜ 闲置 7.4 天，内含目录链接，不能自动搬 ｜ 建议：人工看过链接后搬到 E，或直接清理。注意 E 只剩 1.3G，搬过去会更紧，更应该清理而不是搬
4. 圣诞/大富翁录屏目录下的多个 `backup` 目录（灌本地服前的 ProtoGen/dll 备份）｜ 合计约 0.75G ｜ 不在录屏规则内，不自动删 ｜ 建议：确认录屏已验收后可删
5. C 盘上的录屏/拆帧（`valentine_frames` 0.18G、圣诞双至尊 0.13G、R2 0.11G、终验录屏 0.07G）｜ 合计约 0.49G ｜ 建议：搬到 D:\KB_录屏过程稿（C 盘只剩 10.7G）
6. C 盘游离 worktree `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，有 7 个未提交改动、2 个未跟踪，无 MR，闲置 14.4 天）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（几乎为 0，5 个未提交改动，闲置 15.6 天）｜ 建议：确认改动不要后 remove；有价值的先备份

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 MR 还开着
- monster-monopoly-df-20261125：有 11 个未提交改动，0.1 小时前有写入，活跃会话保护中
- regatta-ship-skin-df-20261208：!6858 已合并，但被活跃会话保护（该会话提到了此目录）
- regatta-tc-dev-20261208：!6880 MR 还开着
- regatta-tc-df-20261208：!6879 MR 还开着，另有活跃会话保护
- regatta-tc-master-20261208：!6881 MR 还开着
- w1-wheel-layout-01a24e80：detached HEAD，有 2 个未提交改动，闲置 1.7 天
- xmas-uitape-optimization-20261207：有 7 个未提交改动，无 MR，闲置 1.3 天
- xmas-w1-groupB-df-20261207：!6802 MR 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 MR 还开着
- xmas-w1-qa-20261207：有 21 个未提交改动，无 MR，闲置 1.7 天
- xmas-w1-qa-text-20261207 / xmas-w1-skin-qa-20261207：都有未提交改动，无 MR，闲置 1.7 天

<sub>exit=0 用时 144s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 06:13（正式）
**三盘余量**：C 10.6G（黄）/ D 21.9G（绿）/ E 0.2G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（备份候选和备份后删除候选都是空）
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201`，6.86G，被拒，原因是含 1 个目录链接，不自动搬）
- 共享 Unity：agy-monopoly-r9 占用中，已占 0h21m。

**待确认（5 条）**
1. E:\ 整盘 ｜ 剩 0.2G（红灯）｜ E 盘几乎写满，会影响备份落盘、过程稿搬迁和 LFS 写入 ｜ 建议：先处理 pagefile。`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G，改自定义上限 16~24G 并重启，可回收 10~18G。
2. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 6.8 天，含 82 个 junction，另有一个非登记 git 仓 `server-suite-layout` ｜ 建议：确认无用后先拆链接再删。
3. D:\KB_录屏过程稿\…\backup 共 8 处（圣诞双至尊、终验录屏、R2、R2b、pass4 等）｜ 合计约 0.8G ｜ 灌本地服前的 ProtoGen/dll 备份，不在录屏规则内 ｜ 建议：录屏已交付就一并删。
4. C:\ 下 c_media 录屏/拆帧 4 项 ｜ 合计约 0.5G ｜ `valentine_frames` 0.18G、圣诞双至尊录屏 0.13G 和 0.11G、终验录屏 0.07G ｜ 建议：搬到 D:\KB_录屏过程稿 对应路径。C 盘黄灯（10.6G），搬走能缓一点。
5. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 7 处未提交改动加 2 个未跟踪文件，detached，无 MR，闲置 14.5 天 ｜ 建议：先确认改动要不要留，要留就备份。
另：`C:\x3p-wt-mecha-preview-l10n-6a7`（0G，5 处改动，无 MR）建议顺手确认；`D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.86G）需要人工拆链接后搬到 E，但 E 盘现在没空间，要等第 1 条处理后再说。

**其余未满足条件的 worktree**（D:\X3Worktrees）
- card-expire-mail-df-20261207：!6722 还开着
- monster-monopoly-df-20261125：2.42G，11 处未提交改动，2.1 小时前有写入，无 MR
- regatta-ship-skin-df-20261208：!6858 已合并，但活跃会话 abb994b6 在引用，受保护
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-df-20261208：!6879 还开着，另有活跃会话保护
- regatta-tc-master-20261208：!6881 还开着
- w1-wheel-layout-01a24e80：detached，2 处未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 处未提交改动，无 MR
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- xmas-w1-qa-20261207：21 处未提交改动，无 MR，闲置 1.8 天
- xmas-w1-qa-text-20261207：detached，4 处未提交改动
- xmas-w1-skin-qa-20261207：8 处未提交改动，无 MR

<sub>exit=0 用时 115s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 08:13（正式）
**三盘余量**：C 10.3G（黄）/ D 22.0G（绿）/ E 0.2G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `异族大富翁实机录屏_R2_20261201` 6.86G，`move_ok=false`：目录里有 1 个目录链接，不自动搬）

**待确认（5 条）**：
1. E:\ 整盘 ｜ 余 0.2G ｜ 红灯，几乎写满。`E:\x3-lfs-store` 占 32G，近 2 天有写入，不能删。`pagefile.sys` 约 35G，峰值只用约 12G ｜ 建议：先把 pagefile 上限改成 16~24G 并重启，可回收 10~18G。现在这个量 E 可能已经影响 LFS 和备份写入，优先处理
2. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 6.9 天，含 82 个 junction，另有 1 个非登记 git 仓 `server-suite-layout` ｜ 建议：确认不用后先拆链接再删。这样 D 能多出约 2G，不过 D 本来是绿灯
3. D:\KB_录屏过程稿\…\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 闲置 7.5 天，里面有 1 个目录链接，自动搬迁被拒 ｜ 建议：人工拆链接后搬到 E。但 E 只剩 0.2G，装不下，要先解决第 1 条
4. 各目录下的 `backup`（灌本地服前的 ProtoGen/dll 备份）共 8 处，约 0.74G。主要在 `D:\KB_录屏过程稿\…`，其中圣诞双至尊 0.30G、终验 0.18G、reshoot_06 0.17G ｜ 建议：确认录屏已验收完毕后删除
5. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 未提交改动 7 个、未跟踪 2 项，detached，无 MR，闲置 14.6 天 ｜ 建议：确认没用后先备份再 remove。C 盘 10.3G 是黄灯，另外 C 上还有约 0.5G 录屏/拆帧（`c_media`）可搬到 D（`valentine_frames` 0.18G 等）

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：未提交改动 11 个，4.1h 前有写入，无 MR 对应当前 HEAD（2.42G）
- regatta-ship-skin-df-20261208：!6858 已合并，但活跃会话保护中
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-df-20261208：MR !6879 还开着，另有活跃会话保护
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：detached，未提交改动 2 个，无 MR
- xmas-uitape-optimization-20261207：未提交改动 7 个，无 MR
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207：未提交改动 21 个，无 MR
- xmas-w1-qa-text-20261207 / xmas-w1-skin-qa-20261207：未提交改动 4 / 8 个，无 MR（闲置 1.9 天，不满足 7 天）

共享 Unity 当前被 agy-monopoly-r9 占用，桥接端口不通，`x3_unity_lease.py status` 返回 code 3。主仓有 267 条 git 变更，比基线多 209 条。以上两项只作记录，没有操作。

<sub>exit=0 用时 153s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 10:15（正式）
**三盘余量**：C 10.0G（黄）/ D 21.5G（绿）/ E 9.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和备份后删除候选都为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.86G，闲置 7.6 天）`move_ok=false`，里面有 1 个目录链接，不自动搬。

**待确认（5 条）**
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘只剩 9.3G，分页文件是最大的可回收项（峰值只用约 12G） ｜ 建议：改成自定义上限 16~24G，重启后回收 10~18G
2. D:\X3Export\small-wheel-r4-20261202 ｜ 1.93G ｜ 闲置 6.9 天，含 82 个 junction，还有 1 个非登记 git 仓（server-suite-layout） ｜ 建议：确认不用后先拆链接再删，别直接 rm
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.86G ｜ 过程稿已闲置 7.6 天，因含目录链接不能自动搬 ｜ 建议：手工处理链接后，搬到 E 或删掉。注意 E 只剩 9.3G，搬过去会低于 15G 线，更适合直接清理
4. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached，有 7 处未提交改动和 2 个未跟踪文件，没有 MR，闲置 14.7 天 ｜ 建议：确认改动不要后 remove。C 盘黄灯，另有 C:\x3p-wt-mecha-preview-l10n-6a7（0 G，没有 MR，闲置 15.8 天）可一并处理
5. C 盘 KB 下的录屏/拆帧目录（valentine_frames 0.18G、圣诞双至尊录屏 0.13G 和 0.11G、圣诞终验 0.07G，共约 0.5G） ｜ 约 0.5G ｜ scan 标为 move_dir ｜ 建议：搬到 D:\KB_录屏过程稿 对应路径

**C 盘补充**：C 盘 scan 的「可直接删」共 0.17G，每小时的自动清理会处理，不用我重复。长期要腾空间，可以按「只给建议」清单跑 `git lfs prune --dry-run` 看量（C:\x3-project\.git\lfs）。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：有 14 处未提交改动，0.5h 前写过，活跃会话占用
- regatta-ship-skin-df-20261208：MR !6858 已合，但活跃会话 abb994b6 占用
- regatta-tc-df-20261208：MR !6879 已合，但活跃会话 abb994b6 占用
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：detached，有 2 处改动，没有 MR，闲置 1.9 天
- xmas-uitape-optimization-20261207：有 7 处改动，没有 MR，闲置 1.6 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207：有 21 处改动，没有 MR，闲置 1.9 天
- xmas-w1-qa-text-20261207：detached，有 4 处改动，没有 MR，闲置 1.9 天
- xmas-w1-skin-qa-20261207：有 8 处改动，没有 MR，闲置 1.9 天
（共 13 个，已全部列出。）

共享 Unity 现由 agy-s1-r13 占用。非登记目录：无。

<sub>exit=0 用时 148s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 12:13（正式）
**三盘余量**：C 13.9G（黄）/ D 21.3G（绿）/ E 14.7G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（无备份候选，无备后删候选）
- 过程稿搬迁：无（唯一候选被拒，见待确认第 1 条）

**待确认（5 条）**：
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 7.7 天，目录里有 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后手动搬到 E，但 E 现在 14.7G，搬完会低于 15G，建议先腾 E 再搬，或确认成片已归档后删帧
2. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ 未提交改动 7 个、未跟踪 2 项，detached，无 MR，闲置 14.7 天 ｜ 建议：确认改动是否还要，不要就 remove。C 盘是黄灯，这是 C 盘唯一的清理项
3. C:\x3p-wt-mecha-preview-l10n-6a7 ｜ 0.00G ｜ 5 个已暂存改动，分支 fix/mecha-preview-l10n-20261123-6a7，无 MR，闲置 15.9 天 ｜ 建议：确认是否要提 MR，不要就 remove
4. D:\X3Export\card-expire-mail-20261207 ｜ 0.95G ｜ 过程稿，闲置 2.1 天；对应 MR !6722 还开着 ｜ 建议：MR 合并后可删
5. E:\wt_backup_20261201 + E:\wt_backup_20261202 ｜ 0.05G ｜ 旧 worktree 备份，闲置 6.7~7.1 天 ｜ 建议：确认没人需要后手动删。量很小，不解决 E 盘黄灯

**E 盘黄灯说明**：E 盘主要被 `E:\x3-lfs-store`（32G，近期有写入）占着。`E:\pagefile.sys` 系统托管约 35G，峰值只用约 12G，改自定义上限 16~24G 重启后能回收 10~18G，这是 E 盘最大的回收空间。

**另有自动清理会处理的项**：D 盘录屏帧 0.50G（>3 天的 jpg/png，属于每小时清理任务的规则项，本次未动）。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：6 个未提交改动，0.2 小时前还有写入（2.43G）
- regatta-ship-skin-df-20261208：!6858 已合并，但被活跃会话 abb994b6 保护
- regatta-tc-df-20261208：!6879 已合并，但被活跃会话 abb994b6 保护
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-master-20261208：MR !6881 还开着
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 1.6 天
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 2.0 天
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 2.0 天

<sub>exit=0 用时 119s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 14:14（正式）
**三盘余量**：C 13.3G（黄）/ D 18.4G（绿）/ E 15.0G（绿，刚好在 15G 线上）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 7.8 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。
**待确认（4 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 含目录链接，工具不自动搬，闲置 7.8 天 ｜ 建议：人工确认链接指向，再手动搬到 E 或清掉。注意 E 现在只剩 15.0G，搬过去会跌破线，更适合直接清理或搬走链接目标。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ C 盘黄灯，detached、无 MR、闲置 14.8 天，有 7 个未提交改动和 2 个未跟踪项 ｜ 建议：确认不要后 remove，用来给 C 盘腾空间。
3. `C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 约 0G ｜ 无 MR，闲置 16 天，有 5 个 staged 改动 ｜ 建议：确认不要后 remove。
4. `D:\X3Export\card-expire-mail-20261207` ｜ 0.95G ｜ 过程目录，闲置 2.2 天，对应 !6722 仍开着 ｜ 建议：!6722 合并后删除。

C 盘黄灯的可回收量有限。可直接删 0G，需确认的 C 盘项合计只有约 0.27G。大头在"只给建议"项：`C:\x3-project\.git\lfs` 可先跑 `git lfs prune --verify-remote --dry-run` 看量，盘满时别跑 gc。`~\.codex\sessions` 可按月搬到 E 并建 junction，但 E 现在也只有 15G。

**其余未满足条件的 worktree**（均在 D:\X3Worktrees）：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：有 6 个未提交改动，0.2h 前有写入，没有 sha=HEAD 的 MR。scan 里列了 !6206 opened，但 facts 里没查到，未核实。
- regatta-ship-skin-df-20261208：!6858 已合并，被活跃会话 abb994b6 保护
- regatta-tc-df-20261208：!6879 已合并，被活跃会话 abb994b6 保护
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- w1-wheel-layout-01a24e80：detached，2 个未提交改动，无 MR，闲置 2.1 天
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 1.7 天
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 2.1 天，距 7 天线还差约 5 天
- xmas-w1-qa-text-20261207：detached，4 个未提交改动，无 MR；xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR（这两项合并为一行）

<sub>exit=0 用时 165s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 16:13（正式）
**三盘余量**：C 12.6G（黄）/ D 16.9G（绿）/ E 10.1G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 归档删除：无（备份候选、归档候选均为空）
- 过程稿搬迁：无。`D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 7.9 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 含目录链接，不能自动搬 ｜ 建议：人工确认链接指向后手动搬到 E，或直接清理。E 盘只剩 10.1G，搬过去会低于 15G 线，优先确认能不能删。
2. `D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80` ｜ 1.90G ｜ 过程取证目录，闲置 2.1 天 ｜ 建议：QA 取证用完后删除，满 3 天后自动清理也会处理。
3. `D:\X3Export\card-expire-mail-20261207` ｜ 0.95G ｜ 导出过程目录，闲置 2.2 天，对应 !6722 还开着 ｜ 建议：!6722 合并后一起清理。
4. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ C 盘 worktree，闲置 14.9 天，无 MR，有 7 个未提交改动和 2 个未跟踪文件，detached ｜ 建议：确认没用后 remove（C 盘黄灯，可回收空间有限）。`C:\x3p-wt-mecha-preview-l10n-6a7` 同理，0G，闲置 16.1 天，无 MR，5 个已暂存改动。
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G，是 E 盘黄灯最大的解法。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：!6722 还开着
- monster-monopoly-df-20261125：有 6 处未提交改动，2.2 小时前有写入，无 sha=HEAD 的 MR（scan 里写 !6206 还开着）
- regatta-ship-skin-df-20261208：!6858 已合并，但被活跃会话 abb994b6 保护，闲置 0.8 天，之后可自动清
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-df-20261208：detached，0.4 小时前有写入，被活跃会话保护，无 MR
- regatta-tc-master-20261208：!6881 还开着
- w1-wheel-layout-01a24e80：detached，2 处未提交改动，闲置 2.2 天，无 MR
- xmas-uitape-optimization-20261207：7 处未提交改动，无 MR，闲置 1.8 天
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- xmas-w1-qa-20261207：21 处未提交改动，无 MR，闲置 2.2 天（满 7 天后可归档删除）
- xmas-w1-qa-text-20261207：detached，4 处未提交改动，无 MR，闲置 2.2 天
- xmas-w1-skin-qa-20261207：8 处未提交改动，无 MR，闲置 2.2 天

<sub>exit=0 用时 130s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 18:11（正式）
**三盘余量**：C 11.5G（黄）/ D 13.4G（黄）/ E 5.8G（黄，距红线 5G 仅 0.8G）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible`、`wt_archive_eligible`、`wt_backup_candidates` 均为空）
- 备份：无 / 过程稿搬迁：无（唯一候选 `move_ok=false`）

**待确认（5 条）**：
1. `E:\pagefile.sys` ｜ 约 35G ｜ E 盘只剩 5.8G，分页文件是最大头 ｜ 建议：系统托管峰值只用约 12G，改自定义上限 16~24G，重启后回收 10~18G。这是 E 盘最有效的一步。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 已闲置 8 天，但里面有 1 个目录链接，不能自动搬 ｜ 建议：人工确认链接指向后手动搬到 E 盘，或确认不需要后清理。注意 E 盘只剩 5.8G，搬过去会更紧，优先考虑清理。
3. `D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80` ｜ 1.90G ｜ 闲置 2.2 天，再过约 0.8 天满 3 天 ｜ 建议：确认 QA 取证已归档后删除。同类的还有 `D:\X3Export\card-expire-mail-20261207`（0.95G，闲置 2.3 天）。
4. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 闲置 15 天，无 MR，有 7 处未提交改动和 2 个未跟踪项，detached HEAD ｜ 建议：先确认改动是否还要，不要就 remove；C 盘仅 11.5G，这是 C 盘上较大的一项。
5. `D:\_claude_archive` ｜ 3.98G ｜ 旧会话归档，闲置 7 天 ｜ 建议：D 盘余量 13.4G，可考虑搬到 E 盘以外的位置或压缩；删除后查不回历史会话，不建议直接删。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：有 14 处未提交改动，1 小时前有写入，有活跃会话占用
- regatta-ship-skin-df-20261208：!6858 已合，但活跃会话占用，闲置 0.9 天
- regatta-tc-df-20261208：detached，无 MR，2.4 小时前有写入，有活跃会话占用
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- card-expire-mail-df-20261207：!6722 还开着
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- xmas-coupons-dev-20261209：!6962 还开着，带今天日期
- xmas-coupons-p3-df-20261209 / xmas-discount-df-20261209：MR 已合，但带今天日期且 1 小时内有写入
- xmas-uitape-optimization-20261207、xmas-w1-qa-20261207、xmas-w1-qa-text-20261207、xmas-w1-skin-qa-20261207、w1-wheel-layout-01a24e80：有未提交改动、无 MR，闲置约 2 天，不到 7 天

<sub>exit=0 用时 162s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 20:16（正式）
**三盘余量**：C 10.3G（黄）/ D 11.7G（黄）/ E 0.9G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选不能自动搬，见待确认第 3 条）
- 说明：`disk_cleanup scan` 重扫超时，转后台继续跑。下面「需确认」引用的是 18:13 的旧 `scan_latest.md`，当时 E 为 5.8G，现在已掉到 0.9G。

**待确认（5 条）**：
1. E 盘整体 ｜ 剩 0.9G（红）｜ 离满盘只差一点，比 18:13 又少了约 4.9G，写入可能随时失败 ｜ 建议：立刻查谁在写 E 盘。头号嫌疑是 `E:\x3-lfs-store`（32G，17:24 仍有写入）。同时看 `E:\pagefile.sys`（系统托管约 35G，峰值只用约 12G），改成 16~24G 上限并重启，可回收 10~18G。
2. `D:\CodexTemp` ｜ 9.67G ｜ 17:18 仍有写入，D 盘黄灯 ｜ 建议：确认是否有可清的 Codex 临时产物，另有 `D:\CodexEvidence\CollectCard_20261204` 5.14G 同理。
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 已闲置 8.1 天，但内含 1 个目录链接，不自动搬 ｜ 建议：人工确认链接指向。E 盘只剩 0.9G，也搬不动，只能先腾 E 盘；或确认不要后直接删。
4. `D:\_claude_archive` ｜ 3.98G ｜ 旧会话归档，闲置 7.1 天 ｜ 建议：确认不再需要查历史会话后再清。`D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80`（1.90G）和 `D:\X3Export\card-expire-mail-20261207`（0.95G）闲置 2.2~2.3 天，满 3 天后可清。
5. C 盘黄灯（10.3G）｜ scan 里 C 盘可清项只有 0.27G（`C:\x3p-wt-4078-a2-runtime-1124`，有 7 个未提交改动，无 MR，闲置 15 天）｜ 建议：该目录可备份后移除。其余要靠 `C:\x3-project\.git\lfs` 先 `prune --verify-remote --dry-run` 看量，C 盘满时别跑 gc。

**其余未满足条件的 worktree**：
- card-expire-mail-df-20261207：MR !6722 还开着
- monster-monopoly-df-20261125：14 个未提交改动，3 小时前有写入（2.42G）
- regatta-ship-skin-df-20261208：MR !6858 已合，但有活跃会话 abb994b6 保护
- regatta-tc-dev-20261208：MR !6880 还开着
- regatta-tc-master-20261208：MR !6881 还开着
- regatta-tc-df-20261208：detached HEAD，无 MR，4.5 小时前有写入
- xmas-w1-groupB-df-20261207：MR !6802 还开着
- xmas-w1-groupB-review-dev-20261208：MR !6829 还开着
- xmas-coupons-dev-20261209、xmas-coupons-p3-df-20261209、xmas-discount-df-20261209：MR 已合，但名字带今天日期受保护，且 2~3 小时内有写入
- xmas-coupon-packs-df-20261209：无 MR，名字带今天日期受保护，刚有写入
- xmas-uitape-optimization-20261207、xmas-w1-qa-20261207、xmas-w1-qa-text-20261207、xmas-w1-skin-qa-20261207、w1-wheel-layout-01a24e80：有未提交改动、无 MR、闲置 2~2.4 天，未到 7 天，不自动处理

<sub>exit=0 用时 522s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-09 22:13（正式）
**三盘余量**：C 9.5G（黄）/ D 7.4G（黄）/ E 4.4G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有同时满足五条件的）
- 备份 / 备份后删除：无（备份候选和 `wt_archive_eligible` 均为空）
- 过程稿搬迁：无。唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`（6.84G，闲置 8.1 天）`move_ok=false`，原因是里面有 1 个目录链接，不自动搬。
- 共享 Unity：agy-monopoly-r9 占用中（0h06m），桥接不通。`status` 返回 exit 3，是环境异常提示，不影响本次判断。

**待确认（5 条）**：
1. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 8.1 天，含目录链接，自动搬迁被拒 ｜ 建议：人工确认录屏已交付后，手动搬到 E 或删除。E 只剩 4.4G，搬过去要先腾 E 盘。
2. E:\pagefile.sys ｜ 约 35G ｜ E 盘红灯（4.4G），分页文件占的空间最大 ｜ 建议：改成自定义上限 16~24G 并重启，可回收约 10~18G，这是 E 盘最有效的办法。
3. D:\CodexEvidence\X3_XmasW1_QABugs_20261207_01a24e80 + D:\X3Export\card-expire-mail-20261207 + D:\CodexEvidence\X3_UITape_Optimization_20261207 ｜ 合计约 3.0G（1.90 + 0.95 + 0.14）｜ 过程目录，闲置 2.1~2.5 天，差几小时就满 3 天 ｜ 建议：到期后由每小时清理自动处理；D 盘紧时可提前人工确认删除。
4. D:\_claude_archive ｜ 3.98G ｜ 旧会话归档，闲置 7 天 ｜ 建议：D 盘黄灯（7.4G）。删了就查不回历史会话，确认不需要再删；也可搬到 E 之外的位置。
5. D:\X3Worktrees\xmas-w1-qa-20261207 ｜ 0.37G ｜ 21 个未提交改动，无 MR，闲置 2.4 天 ｜ 建议：先确认改动是否还要。需要就提 MR 或备份，不需要则等闲置满 7 天由 `wt-archive-remove` 处理。另有 `xmas-w1-skin-qa`、`xmas-w1-qa-text`、`w1-wheel-layout` 三个同批 worktree，都是 detached 或本地分支且有未提交改动，体积约 0，处理方式相同。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（2.42G）：17 个未提交改动，0.1 小时前有写入，在用
- card-expire-mail-df-20261207：!6722 还开着
- regatta-tc-dev-20261208：!6880 还开着
- regatta-tc-master-20261208：!6881 还开着
- xmas-coupon-packs-dev-20261209：!6976 还开着，今天日期保护
- xmas-w1-groupB-df-20261207：!6802 还开着
- xmas-w1-groupB-review-dev-20261208：!6829 还开着
- regatta-ship-skin-df-20261208：!6858 已合并，但活跃会话保护
- xmas-coupon-chariot-off-df-20261209：!6985 已合并，最近写入 1.7 小时前，今天日期保护
- xmas-coupon-packs-df-20261209：!6975 已合并，最近写入 1.9 小时前，今天日期保护
- xmas-coupons-dev-20261209、xmas-coupons-p3-df-20261209、xmas-discount-df-20261209：均已合并，闲置 4~5 小时，今天日期保护，等明天再处理
- regatta-tc-df-20261208：detached，无 MR，闲置 6.4 小时
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 2.1 天

<sub>exit=0 用时 158s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>
