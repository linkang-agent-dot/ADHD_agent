
---
# 磁盘监控 12-12 00:15（正式）
**三盘余量**：C 1.5G（红）/ D 6.1G（黄，本次清理前 3.2G 为红）/ E 10.0G（黄）
**本次自动处理**：
- 删除 worktree（分支均保留）：
  - xmas-fletcher-intimate-a2-df-20261211（0.16G，!7139 merged）
  - xmas-hide-elysia-104010-20261211（0.89G，!7118 merged）
  - xmas-liuliu-skin05-aurora-deer-df-20261211（0.91G，!7126 merged）
  - xmas-memorial-1088-story-df-20261211（0.89G，!7138 merged）
- 备份：无 / 过程稿搬迁：无（唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 6.84G，闲置 10.2 天，因里面有 1 个目录链接，工具不自动搬）
- 合计回收约 2.85G（D 盘）。
**待确认（4 条）**：
1. C 盘整体 ｜ 仅剩 1.5G（红）｜scan「可直接删」为 0，C 盘「需确认」才 0.67G，靠清理救不了 ｜ 建议：把 C 盘上的 worktree 和录屏拆帧搬走或删（见 2、3）。
2. C:\x3p-wt-4078-a2-runtime-1124（0.27G）、C:\x3p-wt-mecha-preview-l10n-6a7（0G）｜无 MR，有未提交改动，闲置 17~18 天｜建议：确认没用后 remove。前者还有 detached HEAD 和 2 个未跟踪项。
3. C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏（0.20G）及同目录 P2原版录屏（约 0.10G）｜C 盘录屏/拆帧｜建议：搬到 D:\KB_录屏过程稿（scan 已给目标路径）。
4. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜6.84G｜闲置 10.2 天，含 1 个目录链接，工具不搬｜建议：人工确认链接指向后搬到 E，或直接清理。注意 E 搬完要保持 ≥15G，E 现在只有 10G，所以大概率还是搬不了。
（另：E 盘 10G 黄灯，pagefile.sys 约 35G，建议改自定义上限 16~24G 重启后回收 10~18G；另有 D:\_claude_archive 4.22G 为旧会话归档。）
**其余未满足条件的 worktree**：
- master-12285-fix：活跃会话 7a7f7581 保护（!7168 merged）
- xmas-fletcher-103005-alien-pass-df-20261211：活跃会话 138cd272 保护（!7158 merged）
- xmas-hide-4-chroma-skins-df-20261211：活跃会话 138cd272 保护（!7156 merged）
- xmas-s1-collectcard-df-20261210（2.52G）：活跃会话 7a7f7581 保护（!7137 merged）
- monster-monopoly-df-20261125（3.32G）：有进程占用，HEAD 没有对应 MR
- xmas-coupon-packs-dev-20261209（0.88G）：!6976 还开着
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 4.1 天（还不到 7 天）
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 4.5 天（还不到 7 天）
- xmas-w1-qa-text-20261207：4 个未提交改动，detached HEAD，闲置 4.5 天
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 4.5 天
- w1-wheel-layout-01a24e80：2 个未提交改动，detached HEAD，闲置 4.5 天
- E:\checkin10-route-20261211（9.11G）：!7083 还开着，736 个改动，有活跃会话
- E:\fix-df-atlas-20261211：!7181 还开着，刚写入
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（9.11G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

<sub>exit=0 用时 219s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-12 02:13（正式）
**三盘余量**：C 1.5G（🔴红）/ D 6.1G（🟡黄）/ E 11.7G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 6.84G，`move_ok=false`，里面有 1 个目录链接，不自动搬）
- ClaudeDiskCleanup 的「可直接删」三盘均为 0。

**待确认（5 条）**：
1. C 盘整体 ｜ 仅余 1.5G（红）｜scan 里 C 盘能动的项合计约 0.67G，不够解决 ｜ 建议：C 盘必须腾大块。`~\.codex\sessions` 按月 robocopy 到 E 盘再建 junction；`C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 看量（盘满时别 gc）。
2. `E:\pagefile.sys` ｜ 约 35G ｜ 峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G，E 盘余量能一次解决。
3. C 盘录屏/拆帧（KB 下 NIKKE参考录屏 0.20G、P2原版录屏 0.05G，以及 acc_r2~r6_frames 等零碎）｜合计约 0.4G ｜ 建议：用 disk_cleanup 的 move_dir 搬到 D:\KB_录屏过程稿。D 盘也只剩 6.1G，搬完 D 更紧，建议先解决 E 的分页文件。
4. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 17.3 天，无 MR，7 个改动 + 2 个未跟踪，detached）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（0.00G，闲置 18.5 天，无 MR，5 个改动）｜建议：确认没用后 remove。这两个目前不满足自动处理条件（detached 或 C 盘路径，未进入 facts 的登记范围），需要人拍板。
5. 旧 worktree，闲置 4.6 天，有未提交改动、没有 MR：`xmas-w1-qa-20261207`（21 个改动）、`w1-wheel-layout-01a24e80`、`xmas-w1-qa-text-20261207`、`xmas-w1-skin-qa-20261207`，以及闲置 4.2 天的 `xmas-uitape-optimization-20261207`（7 个改动）｜每个都很小（<0.4G）｜建议：确认改动是否要保留。满 7 天后会自动进入「备份后删除」，其中 detached 的那两个不满足自动条件，需要人处理。

**补充**：D:\_claude_archive 4.22G（旧会话归档，闲置 7.2 天）不建议动。E:\wt_backup_20261202、E:\wt_backup_20261201 合计很小，不值得动。共享 Unity 空闲，桥接不通。

**其余未满足条件的 worktree**：
- master-12285-fix：MR !7168 已合，但被活跃会话 7a7f7581 保护
- monster-monopoly-df-20261125：没有 sha=HEAD 的 MR，且被 powershell 进程占用
- xmas-fletcher-103005-alien-pass-df-20261211：MR !7158 已合，被活跃会话 138cd272 保护
- xmas-hide-4-chroma-skins-df-20261211：MR !7156 已合，被活跃会话 138cd272 保护
- xmas-s1-collectcard-df-20261210：MR !7137 已合，被活跃会话 7a7f7581 保护
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- E:checkin10-route-20261211（9.11G）：MR !7083 还开着，有 736 个未提交改动，2.2 小时前还有写入，被会话 1dd299a2 保护
- E:fix-df-atlas-20261211：MR !7181 还开着，刚有写入
- 未登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（9.11G，似乎与 E 盘同名目录重复，建议人工确认）、E:\X3Worktrees\mm-sim-20261201（0.03G）

<sub>exit=0 用时 158s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-12 04:12（正式）
**三盘余量**：C 1.0G（🔴红）/ D 6.1G（🟡黄）/ E 8.5G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选被拒，原因见待确认第 5 条）
- scan「可直接删」为 0。

**待确认（6 条）**
1. `C:\x3-project\.git\lfs` ｜ 大小未量 ｜ C 盘只剩 1.0G，是最大的可回收来源 ｜ 建议：先跑 `git lfs prune --verify-remote --dry-run` 看量，确认后再清。盘满时别跑 gc。
2. `C:\ADHD_agent\KB\产出-数值设计\...\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` ｜ 0.20G ｜ C 盘录屏，18 个视频 ｜ 建议：搬到 D:\KB_录屏过程稿 同路径。同目录下的 `P2原版录屏`（0.05G）和 `frames` 也可一起搬。
3. `C:\ADHD_agent\KB\产出-数据分析\X3_节日持续付费含金量_r5a_三节对比_20261210\overnight\acc_r*_frames` ｜ 合计约 0.1G ｜ 拆帧图，r2 到 r6 共 7 个目录 ｜ 建议：该分析收尾后搬到 D，或直接清掉。
4. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ 7 处未提交改动、2 个未跟踪文件，detached，无 MR，闲置 17.4 天 ｜ 建议：确认没有价值后 remove。同类还有 `C:\x3p-wt-mecha-preview-l10n-6a7`（几乎 0G，闲置 18.6 天，有 staged 改动，无 MR）。
5. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 10.4 天，含 1 个目录链接，helper 不自动搬 ｜ 建议：人工拆链接后搬到 E。但 E 只剩 8.5G，搬完会低于 15G 线，要先给 E 腾空间。
6. `D:\_claude_archive` ｜ 4.22G ｜ 旧会话归档，闲置 7.3 天 ｜ 建议：D 盘黄灯，可考虑搬到 E 或清理。但删了就查不回历史会话，也要先看 E 的余量。

另：`E:\pagefile.sys` 约 35G，峰值只用约 12G。改成自定义上限 16~24G 并重启，可回收 10~18G，这是 E 盘最大的单项回收。

**其余未满足条件的 worktree**：
- master-12285-fix：MR !7168 已合并，被活跃会话 7a7f7581 保护
- xmas-fletcher-103005-alien-pass-df-20261211：MR !7158 已合并，被活跃会话 138cd272 保护
- xmas-hide-4-chroma-skins-df-20261211：MR !7156 已合并，被活跃会话 138cd272 保护
- xmas-s1-collectcard-df-20261210：MR !7137 已合并，被活跃会话 7a7f7581 保护
- monster-monopoly-df-20261125：1.5 小时前有写入，且 HEAD 没有对应 MR，被活跃会话 8a8f5b9d 保护
- xmas-coupon-packs-dev-20261209：MR !6976 还开着
- checkin10-route-20261211（E 盘，9.13G）：MR !7083 还开着，736 处未提交改动，被会话保护
- fix-df-atlas-20261211：MR !7181 还开着，0.6 小时前有写入
- xmas-cannon-nikke-df-20261212：MR !7210 还开着，带今天日期，受保护
- xmas-w1-qa-20261207 / xmas-w1-skin-qa-20261207 / xmas-w1-qa-text-20261207 / w1-wheel-layout-01a24e80：有未提交改动、无 MR，闲置 4.7 天，不到 7 天
- xmas-uitape-optimization-20261207：7 处未提交改动、无 MR，闲置 4.3 天，不到 7 天
- 非登记目录（不碰）：`D:\X3Worktrees\checkin10-route-20261211`（9.13G，1.9 小时前有写入）、`E:\X3Worktrees\mm-sim-20261201`（0.03G）
- 共享 Unity 看板：未被占用，但桥接不通。

<sub>exit=0 用时 121s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-12 06:12（正式）
**三盘余量**：C 0.9G（红）/ D 6.1G（黄）/ E 8.5G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 带备份删除 / 过程稿搬迁：无（备份候选、`wt_archive_eligible` 均为空；唯一的过程稿候选 move_ok=false）

**待确认（5 条）**：
1. C 盘整体 ｜ 余量 0.9G ｜ scan「需确认」在 C 盘只有 0.67G，C 盘清不出空间 ｜ 建议：人工看 C 盘大头（pagefile、temp、`C:\Users\linkang\AppData\Local\Temp\claude\s\666080045780` 2.52G 会话目录；闲置 9h，活跃会话结束后可清）。`C:\x3-wt\mm-newskins-client` 3.12G（!7129 merged）、`C:\x3-wt\fletcher-skin05` 1.30G（!7037 closed）、`C:\x3-wt\monopoly-itemid` 1.00G（!7042 closed）这三个 C 盘 worktree 在 scan 里是「保留」（近 2 天有写入），闲置满后可 remove。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 10.5 天，里面有 1 个目录链接，不能自动搬 ｜ 建议：人工确认链接指向后，搬到 E 或删除。E 只剩 8.5G，搬完会低于 15G，所以优先考虑删除或外存。
3. `D:\CodexEvidence\S1-R16-20261210` ｜ 2.12G ｜ 闲置 2.1 天，agent 过程目录 ｜ 建议：S1 收尾后删除。同类的有 `D:\CodexEvidence\demo_v7_r16` 0.11G。
4. `C:\x3p-wt-4078-a2-runtime-1124` 0.27G（无 MR，闲置 17.5 天，7 个未提交改动 + 2 个未跟踪，detached）和 `C:\x3p-wt-mecha-preview-l10n-6a7`（无 MR，闲置 18.7 天，5 个暂存改动）｜ 共约 0.3G ｜ 建议：确认没用后 remove。它们占的空间不大，但在 C 盘红灯时仍值得清掉。
5. `D:\X3Worktrees\xmas-w1-qa-20261207` 0.37G（21 个未提交改动）及同批 `w1-wheel-layout-01a24e80`、`xmas-w1-qa-text-20261207`、`xmas-w1-skin-qa-20261207`、`xmas-uitape-optimization-20261207` ｜ 都无 MR，闲置 4.4～4.8 天 ｜ 建议：确认改动是否要保留。要的话提 MR 或手动备份，不要的话等满 7 天由自动流程备份后删除。

**其余未满足条件的 worktree**：
- master-12285-fix：!7168 已合，但有活跃会话 7a7f7581 提到它（保护）
- xmas-fletcher-103005-alien-pass-df-20261211：!7158 已合，活跃会话 138cd272 保护
- xmas-hide-4-chroma-skins-df-20261211：!7156 已合，活跃会话 138cd272 保护
- xmas-s1-collectcard-df-20261210（2.52G）：!7137 已合，活跃会话 7a7f7581 保护
- monster-monopoly-df-20261125（3.32G）：HEAD 无对应 MR，3.5 小时前有写入，有活跃会话保护
- xmas-coupon-packs-dev-20261209：!6976 还开着
- fix-df-atlas-20261211：!7181 还开着，2.6 小时前有写入
- xmas-cannon-nikke-df-20261212：!7210 还开着，名字带今天日期
- E:\checkin10-route-20261211（9.13G）：736 个未提交改动，!7083 还开着，有活跃会话
- 非登记目录（不碰）：`D:\X3Worktrees\checkin10-route-20261211` 9.13G、`E:\X3Worktrees\mm-sim-20261201` 0.03G

**另**：共享 Unity 状态检查返回 exit 3（桥接不通、主仓 git 状态与基线不符），不影响本次磁盘处理。

<sub>exit=0 用时 109s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

---
# 磁盘监控 12-12 08:12（正式）
**三盘余量**：C 0.6G（红）/ D 6.0G（黄）/ E 8.5G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（无备份候选，无备份后删除候选）
- 过程稿搬迁：无（唯一候选被拒，见待确认第 4 条）

**待确认（5 条）**
1. C 盘整体 ｜ 余 0.6G ｜ 红灯，scan 里 C 盘「需确认」仅 0.67G，不够解围 ｜ 建议：优先处理下面 C 盘 worktree 和录屏帧，再看 `C:\x3-project\.git\lfs` 的 `git lfs prune --verify-remote --dry-run`（盘满时别跑 gc）
2. `C:\x3-wt\mm-newskins-client` ｜ 3.12G ｜ !7129 已合并，闲置 0.6 天，不在 D/E 自清范围 ｜ 建议：确认没人用后 `git worktree remove`，一次回收约 3G
3. `C:\x3-wt\fletcher-skin05`（1.30G，!7037 closed）、`C:\x3-wt\monopoly-itemid`（1.00G，!7042 closed）、`C:\x3-wt\mm-newskins`（0.21G，!7130 merged） ｜ 合计约 2.5G ｜ MR 已关或已合，各闲置 0.7~1.6 天 ｜ 建议：确认后 remove，分支保留
4. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 10.5 天，但内含 1 个目录链接，自动搬迁被拒 ｜ 建议：人工拆链接后搬 E，或确认不要后删；D 盘只剩 6.0G，E 盘搬完也会低于 15G
5. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 后重启，可回收 10~18G
另：`C:\x3p-wt-4078-a2-runtime-1124`（0.27G，无 MR，闲置 17.6 天，有 7 个未提交改动加 2 个未跟踪文件）可先备份再删。`D:\CodexEvidence\S1-R16-20261210` 2.12G 闲置 2.1 天，满 3 天后可删。

**其余未满足条件的 worktree**：
- master-12285-fix：!7168 已合并，但有活跃会话 7a7f7581 保护
- monster-monopoly-df-20261125：HEAD 没有对应 MR，5.5 小时内有写入，有活跃会话保护
- w1-wheel-layout-01a24e80：2 个未提交改动，detached，无 MR，闲置 4.9 天
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-fletcher-103005-alien-pass-df-20261211：!7158 已合并，有活跃会话 138cd272 保护
- xmas-hide-4-chroma-skins-df-20261211：!7156 已合并，有活跃会话 138cd272 保护
- xmas-s1-collectcard-df-20261210：!7137 已合并，有活跃会话 7a7f7581 保护
- xmas-uitape-optimization-20261207：7 个未提交改动，无 MR，闲置 4.5 天
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 4.9 天
- xmas-w1-qa-text-20261207：4 个未提交改动，detached，闲置 4.9 天
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 4.9 天
- E:checkin10-route-20261211（9.13G）：!7083 还开着，736 个未提交改动，有会话保护。此外 E:fix-df-atlas、E:xmas-cannon-nikke 的 MR 也还开着
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（9.13G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

<sub>exit=0 用时 108s NOTIFY=True</sub>
<sub>钉钉发送 exit=0</sub>

## 10:11（正式）运行失败：exit= timeout= 用时 0s，没解析到 REPORT 块
低于15G：C:0.0G D:9.4G E:8.5G
```n

```

## 12:11（正式）运行失败：exit= timeout= 用时 0s，没解析到 REPORT 块
低于15G：C:0.0G D:9.4G E:9.6G
```n

```

## 14:11（正式）运行失败：exit= timeout= 用时 0s，没解析到 REPORT 块
低于15G：C:0.0G D:9.4G E:9.7G
```n

```

## 16:11（正式）运行失败：exit= timeout= 用时 0s，没解析到 REPORT 块
低于15G：C:0.1G D:9.4G E:10.9G
```n

```

---
# 磁盘监控 12-12 18:11（正式）
**三盘余量**：C 1.3G（🔴红）/ D 9.8G（🟡黄）/ E 11.8G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates` 和 `wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` 6.84G、闲置 11 天，里面有 1 个目录链接，不自动搬）

**待确认（5 条）**：
1. `C:\x3-wt\monopoly-itemid` ｜ 1.00G ｜ C 盘红灯。scan 标为「可直接删」：!7042 已关闭、干净、闲置 2 天。它在 C 盘，不在我的 D/E 范围 ｜ 建议：交给每小时的 ClaudeDiskCleanup 清掉，或你确认后手动 remove。
2. `C:\x3p-wt-4078-a2-runtime-1124` 0.27G 和 `C:\x3p-wt-mecha-preview-l10n-6a7` 0G ｜ C 盘旧 worktree，闲置 18~19 天，无 MR，有未提交改动（前者 7 改 + 2 未跟踪，detached） ｜ 建议：确认没用后备份再 remove。收益小，主要是清理残留。
3. `D:\CodexEvidence` 下 2~3 天前的过程目录，合计约 3.7G（S1-R16-20261210 2.12G、s1_xmas_r17 1.01G，另有 demo_v7/v8/v9、r17/r18_assets 等小项） ｜ 闲置 2~2.6 天，快满 3 天 ｜ 建议：证据看完后清掉，D 盘可回收约 3.7G。
4. C 盘 `KB\产出-…\NIKKE参考录屏` 0.20G 等 c_media 项，合计约 0.4G ｜ 录屏/拆帧放在 C 盘 ｜ 建议：搬到 D:\KB_录屏过程稿（scan 已给出目标路径）。
5. 系统级大项：`E:\pagefile.sys` 约 35G，峰值只用约 12G；`C:\x3-project\.git\lfs` 需先 `git lfs prune --verify-remote --dry-run` ｜ 建议：pagefile 改自定义上限 16~24G 后重启，可回收 10~18G；盘满时别跑 gc。

另：`D:\KB_录屏过程稿\…\异族大富翁实机录屏_R2_20261201`（6.84G）因含目录链接未能自动搬，建议你确认链接后手动搬到 E。E 盘搬完会低于 15G，所以优先级低。
`x3_unity_lease status` 报环境异常（exit 3）：Unity 编辑器 0 个、桥接不通，共享 Unity 空闲，主仓 git status 129 条（基线 58）。这与磁盘无关，仅供留意。

**其余未满足条件的 worktree**：
- master-12285-fix：MR !7168 已合，活跃会话 7a7f7581 保护中
- monster-monopoly-df-20261125：HEAD 无对应 MR，会话 8a8f5b9d 保护中
- xmas-fletcher-103005-alien-pass-df-20261211：!7158 已合，会话 138cd272 保护中
- xmas-s1-collectcard-df-20261210：!7137 已合，会话 7a7f7581 保护中
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-w1-qa-20261207：21 个未提交，闲置 5.3 天（未满 7 天）
- xmas-w1-qa-text-20261207：4 个未提交，detached，闲置 5.3 天
- w1-wheel-layout-01a24e80：2 个未提交，detached，闲置 5.3 天
- xmas-w1-skin-qa-20261207：8 个未提交，闲置 5.3 天
- xmas-uitape-optimization-20261207：7 个未提交，闲置 4.9 天
- E 盘 checkin10-route-20261211（9.13G）：736 个未提交，!7083 还开着，会话 1dd299a2 保护中
- E 盘 fix-df-atlas-20261211：!7181 还开着
- E 盘 xmas-cannon-nikke-df-20261212：!7210 还开着，名字带今天日期
- 非登记目录（只列不碰）：`D:\X3Worktrees\checkin10-route-20261211` 9.13G、`E:\X3Worktrees\mm-sim-20261201` 0.03G

<sub>exit=0 用时 115s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-12 20:12（正式）
**三盘余量**：C 1.9G（🔴红）/ D 10.2G（🟡黄）/ E 13.6G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（无备份候选，无备后删候选）
- 过程稿搬迁：无（唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201，6.84G，闲置 11 天，`move_ok=false`：里面有 1 个目录链接，不自动搬）

**待确认（6 条）**
1. C:\x3-wt\mm-newskins-client ｜ 3.12G ｜ 在 C 盘，!7129 已合并，闲置 1.1 天 ｜ 建议：C 盘红灯，确认没人用后 remove（分支保留），最快回收空间。同在 C:\x3-wt 的 mm-newskins（0.21G，!7130 已合）和 monopoly-privdice（0.06G，!7071 已合）可一并处理
2. C:\x3p-wt-4078-a2-runtime-1124 ｜ 0.27G ｜ detached，有 7 处未提交改动和 2 个未跟踪项，无 MR，闲置 18 天 ｜ 建议：确认无用后先备份再 remove。C:\x3p-wt-mecha-preview-l10n-6a7（0 G，5 处改动，闲置 19 天）同理
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 过程稿闲置 11 天，含目录链接，工具不会自动搬 ｜ 建议：人工拆链接后搬 E 或删。注意 E 搬完要保持 ≥15G，目前余量不够，D 盘黄灯
4. D:\CodexEvidence 下 S1-R16-20261210（2.12G）、s1_xmas_r17（1.01G）及 demo_v7/v8/v9、r18_* 等小项（合计约 0.6G） ｜ 约 3.7G ｜ 闲置 2.1~2.6 天，满 3 天后可清 ｜ 建议：确认 R16/R17 验收已完成后删，可救 D 盘
5. C:\Users\linkang\AppData\Local\Temp\claude\s\666080045780 ｜ 2.52G ｜ 活跃会话（闲置 23h） ｜ 建议：会话结束后清理，是 C 盘最大的可回收项之一
6. 只给建议的大项 ｜ 约 10~18G ｜ E:\pagefile.sys 系统托管约 35G，峰值只用约 12G ｜ 建议：改自定义上限 16~24G 并重启，可回收 10~18G，同时救 C/E 余量。另外 C:\x3-project\.git\lfs 可先跑 `git lfs prune --verify-remote --dry-run` 看量

**其余未满足条件的 worktree**：
- D:monster-monopoly-df-20261125：HEAD 无对应 MR，且有活跃会话 8a8f5b9d 在用
- D:w1-wheel-layout-01a24e80：detached，2 处未提交，无 MR，闲置 5.4 天
- D:xmas-coupon-packs-dev-20261209：!6976 仍开着
- D:xmas-s1-collectcard-df-20261210：MR 已合，但有活跃会话 7a7f7581 保护，闲置 1.1 天
- D:xmas-uitape-optimization-20261207：7 处未提交，无 MR，闲置 5.0 天（满 7 天后可进备后删）
- D:xmas-w1-qa-20261207：21 处未提交，无 MR，闲置 5.4 天
- D:xmas-w1-qa-text-20261207：detached，4 处未提交，闲置 5.4 天
- D:xmas-w1-skin-qa-20261207：8 处未提交，无 MR，闲置 5.4 天
- E:checkin10-route-20261211（9.13G）：736 处未提交，!7083 仍开着，有活跃会话保护
- E:fix-df-atlas-20261211：!7181 仍开着
- E:xmas-cannon-nikke-df-20261212：!7210 仍开着，名字带今天日期

**非登记目录（不碰）**：D:\X3Worktrees\checkin10-route-20261211（9.13G）、E:\X3Worktrees\mm-sim-20261201（0.03G）
**其他**：共享 Unity 空闲，桥接不通（无 Unity 进程）。scan「可直接删」约 0.59G 由每小时的 ClaudeDiskCleanup 处理。

<sub>exit=0 用时 99s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-12 22:12（正式）
**三盘余量**：C 1.9G（红）/ D 10.2G（黄）/ E 14.3G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选和「备份后删除」候选均为空）
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201`，6.84G，被拒：里面有 1 个目录链接，不自动搬）

**待确认（5 条）**：
1. C 盘整体 ｜ 仅余 1.9G ｜ scan 里 C 盘「可直接删」只有 0.03G，「需确认」只有 0.67G，不够解压 ｜ 建议：优先处理下面第 2、3 条。
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached，有 7 个未提交改动，无 MR，闲置 18 天 ｜ 建议：确认后备份并 remove。
3. `C:\x3p-wt-mecha-preview-l10n-6a7` ｜ 约 0G ｜ 5 个未提交改动，无 MR，闲置 19 天 ｜ 建议：确认后 remove。
4. `C:\x3-wt\mm-newskins-client`（3.12G，!7129 merged）、`mm-newskins`（0.21G，!7130 merged）、`monopoly-privdice`（0.06G，!7071 merged） ｜ 共约 3.4G ｜ MR 都已合，但近 2 天有写入，本次不满足 6 小时规则 ｜ 建议：确认不用后 remove，这是腾 C 盘最快的办法。
5. `D:\CodexEvidence\S1-R16-20261210`（2.12G）和 `s1_xmas_r17`（1.01G） ｜ 共约 3.1G ｜ 过程证据，闲置 2.3~2.7 天，快满 3 天 ｜ 建议：确认后删除，D 盘可回到约 13G。

另外，scan 的「只给建议的大项」里有：`E:\pagefile.sys` 系统托管约 35G、峰值只用约 12G，改自定义上限 16~24G 重启后可回收 10~18G。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：没有对应 HEAD 的 MR；有活跃会话保护
- w1-wheel-layout-01a24e80：2 个未提交改动，detached，闲置 5.4 天
- xmas-w1-qa-20261207：21 个未提交改动，无 MR，闲置 5.4 天
- xmas-w1-qa-text-20261207：4 个未提交改动，detached，闲置 5.4 天
- xmas-w1-skin-qa-20261207：8 个未提交改动，无 MR，闲置 5.4 天
- xmas-uitape-optimization-20261207：7 个未提交改动，闲置 5.1 天
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-s1-collectcard-df-20261210：!7137 已合，但有活跃会话保护，闲置 1.2 天
- checkin10-route-20261211（E 盘，9.13G）：736 个未提交改动，!7083 还开着，有活跃会话
- fix-df-atlas-20261211：!7181 还开着
- xmas-cannon-nikke-df-20261212：!7210 还开着，名字带今天日期

**未登记目录（只列不碰）**：`D:\X3Worktrees\checkin10-route-20261211`（9.13G）、`E:\X3Worktrees\mm-sim-20261201`（0.03G）。

<sub>exit=0 用时 95s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
