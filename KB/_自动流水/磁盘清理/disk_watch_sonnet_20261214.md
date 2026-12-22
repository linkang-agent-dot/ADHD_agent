
---
# 磁盘监控 12-14 00:12（正式）
**三盘余量**：C 8.0G（黄）/ D 16.2G（绿）/ E 4.7G（🔴红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（备份候选、备份后删除候选均为空）
- 过程稿搬迁：无（唯一候选 D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 6.84G，`move_ok=false`，里面有 1 个目录链接，不自动搬）

**待确认（5 条）**：
1. E:\pagefile.sys ｜ 约 35G ｜ E 盘只剩 4.7G。分页文件由系统托管，峰值只用约 12G ｜ 建议：改成自定义上限 16~24G，重启后可回收 10~18G。这是回收量最大的一项
2. E:\CodexEvidence ｜ 13.63G ｜ 闲置 2.2 天，有活跃会话 7a7f7581 引用，含 38 个 junction ｜ 建议：Checkin10 验收结束后，先拆链接再清。E 盘上最大的可回收项
3. D:\X3Tmp 3.34G、D:\CodexEvidence\Checkin10_20261211-spill 2.11G、D:\tmp_acc_r5_export 0.99G ｜ 共 6.44G ｜ 闲置 2.3~2.4 天，差不到 3 天的删除线，今天晚些时候就会满足 ｜ 建议：由 ClaudeDiskCleanup 在满 3 天后清理，或现在确认后手动清 ｜ 这三项在 D 盘，对 E 盘没帮助
4. 共享 Unity 占用 ｜ XmasCannon-Stage2 已占用 11h39m，状态为「☠疑似挂死」 ｜ 建议：确认这次后台构建和录屏是否还在跑，没在跑就释放租约。E:\CodexTemp 2.51G 也和它有关
5. E:\X3Worktrees\checkin10-route-20261211 ｜ 9.42G ｜ MR !7083 还开着，有 736 个未提交改动，0.2 小时前还有写入，有活跃会话 ｜ 建议：现在不要动。MR 合并后再核对这 736 个改动，是不是 Config.meta 之类的 index 残骸。合并后它是 E 盘最大的可释放 worktree

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：（3.32G）HEAD 没有对应 MR，有活跃会话 8a8f5b9d 引用
- xmas-coupon-packs-dev-20261209：（0.88G）MR !6976 还开着
- xmas-cannon-nikke-df-20261212：（1.5G）MR !7210 还开着，有活跃会话引用
- fix-master-skinpack-pop-20261213：MR !7307 还开着
- fix-df-atlas-20261211：（0.07G）干净，HEAD 没有对应 MR，闲置 0.5 天
- xmas-w1-qa-20261207：（0.37G）21 个未提交改动，闲置 6.5 天，差半天满 7 天，明天可进备份后删除
- xmas-uitape-optimization-20261207：7 个未提交改动，闲置 6.1 天，约 1 天后满 7 天
- xmas-w1-skin-qa-20261207：8 个未提交改动，闲置 6.5 天，约 0.5 天后满 7 天
- xmas-w1-qa-text-20261207、w1-wheel-layout-01a24e80：均为 detached HEAD，有未提交改动。不满足备份后删除条件
- 非登记目录（只列不碰）：D:\X3Worktrees\checkin10-route-20261211 9.42G、E:\X3Worktrees\mm-sim-20261201 0.03G

<sub>exit=0 用时 96s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 02:14（正式）
**三盘余量**：C 8.0G（黄）/ D 15.9G（绿，贴近15G线）/ E 4.7G（红）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` 6.84G，里面有 1 个目录链接，不自动搬）

**待确认（5 条）**：
1. `E:\pagefile.sys` ｜ 约 35G ｜ 系统托管，峰值只用约 12G。E 盘红灯（4.7G）的最大可回收项 ｜ 建议：把上限改成 16~24G 后重启，可回收 10~18G
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.84G ｜ 闲置 12.3 天，含目录链接，工具不自动搬 ｜ 建议：人工确认链接后手动搬到 E，或直接清理。注意 E 只剩 4.7G，搬过去会让 E 更紧，所以建议先清 E 再搬
3. `E:\CodexEvidence`（13.63G）和 `E:\x3-lfs-store`（33.01G） ｜ E 盘最大两项 ｜ CodexEvidence 闲置 2.3 天，含 38 个 junction，有活跃会话引用；lfs-store 近期有写入 ｜ 建议：CodexEvidence 的 Checkin10 证据用完后，先拆链接再清；lfs-store 可在 E 盘有余量时 `git lfs prune`
4. `D:\X3Tmp` 3.34G、`D:\CodexEvidence\Checkin10_20261211-spill` 2.11G、`D:\tmp_acc_r5_export` 0.99G ｜ 共约 6.4G，闲置约 2.3~2.5 天，快满 3 天 ｜ 建议：下一轮若仍无写入即可确认删除，用来给 D 盘留余量
5. C 盘黄灯（8.0G）｜ `C:\x3p-wt-4078-a2-runtime-1124` 0.27G（无 MR，闲置 19 天）；打飞艇 NIKKE 版策划案目录下的 `NIKKE参考录屏` 0.20G ｜ 建议：前者确认没用后 remove，后者搬到 D。这两项都小，C 盘的大头需要另查：`C:\x3-project\.git\lfs` 先用 `git lfs prune --verify-remote --dry-run` 看量

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：HEAD 没有对应 MR，且有活跃会话 8a8f5b9d 引用（3.32G）
- w1-wheel-layout-01a24e80：detached，2 个未提交，闲置 6.6 天
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-uitape-optimization-20261207：7 个未提交，闲置 6.2 天，离 7 天备份后删的线还差不到 1 天
- xmas-w1-qa-20261207：21 个未提交，闲置 6.6 天
- xmas-w1-qa-text-20261207：detached，4 个未提交
- xmas-w1-skin-qa-20261207：8 个未提交，闲置 6.6 天
- checkin10-route-20261211（E，9.42G）：!7083 还开着，736 个未提交，活跃会话占用
- fix-df-atlas-20261211：干净，但有活跃会话引用，且无 sha=HEAD 的 MR
- fix-master-skinpack-pop-20261213：!7307 还开着
- xmas-cannon-nikke-df-20261212：!7210 还开着，正在写入
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211 9.42G、E:\X3Worktrees\mm-sim-20261201 0.03G

**附注**：共享 Unity 已被 XmasCannon-Stage2 占用 13h40m，系统标为疑似挂死（>6h），但 Unity 进程和桥接都在。建议 leader 确认是否释放。

<sub>exit=0 用时 179s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 04:12（正式）
**三盘余量**：C 7.7G（黄）/ D 21.5G（绿）/ E 10.7G（黄）
**本次自动处理**：
- 删除 worktree：无（wt_eligible 为空）
- 备份 / 备份后删除：无
- 过程稿搬迁：无（唯一候选 move_ok=false）

**待确认（5 条）**：
1. C:\ 盘本身 7.7G ｜ 黄灯，且 scan「可直接删」为 0 ｜ 建议：C 盘可回收的大头只剩 `C:\x3-project\.git\lfs`（先 `git lfs prune --verify-remote --dry-run` 看量，盘满时别跑 gc）和 `~\.codex\sessions`（按月 robocopy 到 E 并建 junction）。
2. E:\pagefile.sys ｜ 约 35G ｜ E 盘黄灯 10.7G ｜ 建议：系统托管约 35G，峰值只用约 12G。改自定义上限 16~24G，重启后可回收 10~18G。
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 12.4 天，因含 1 个目录链接，工具不自动搬 ｜ 建议：人工确认链接指向后，手动搬到 E（E 现为 10.7G，搬后会低于 15G，需先腾 E）。
4. D:\X3Tmp 3.34G、D:\CodexEvidence\Checkin10_20261211-spill 2.11G、D:\tmp_acc_r5_export 0.99G ｜ 共约 6.4G ｜ 闲置 2.4~2.5 天，快满 3 天 ｜ 建议：确认 checkin10 相关证据不再需要后，由小时清理或人工删除。
5. C:\x3p-wt-4078-a2-runtime-1124（0.27G，19.4 天、无 MR、有 7 处改动和 2 个未跟踪）和 C:\x3p-wt-mecha-preview-l10n-6a7（5 处改动，20.6 天、无 MR） ｜ 合计约 0.3G ｜ 建议：确认无用后 remove。这两个是 C 盘的残留 worktree，体量小，主要为了清理。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.32G）：MR 已合，但 HEAD 无对应 MR，且 powershell(115872) 占用
- xmas-coupon-packs-dev-20261209（0.88G）：!6976 仍开着
- xmas-w1-qa-20261207：21 处改动，闲置 6.7 天，未到 7 天档
- xmas-w1-skin-qa-20261207：8 处改动，闲置 6.7 天
- xmas-uitape-optimization-20261207：7 处改动，闲置 6.3 天
- xmas-w1-qa-text-20261207 / w1-wheel-layout-01a24e80：detached HEAD，有改动，闲置 6.7 天
- checkin10-route-20261211（E，9.42G）：736 处改动，!7083 开着，活跃会话占用
- xmas-cannon-nikke-df-20261212（E）：!7210 开着，1.2 小时前有写入
- fix-master-skinpack-pop-20261213（E）：!7307 开着
- fix-df-atlas-20261211（E）：无 HEAD 对应 MR，活跃会话占用
- 非登记目录（只列不碰）：D:\X3Worktrees\checkin10-route-20261211 9.42G、E:\X3Worktrees\mm-sim-20261201 0.03G

<sub>exit=0 用时 90s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

## 06:11（正式）运行失败：exit=-1 timeout=True 用时 3001s，没解析到 REPORT 块
低于15G：C:7.6G E:10.7G
```n

```

---
# 磁盘监控 12-14 08:11（正式）
**三盘余量**：C 7.8G（黄）/ D 21.4G（绿）/ E 10.7G（黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空）
- 备份 / 备份后删除：无（`wt_backup_candidates`、`wt_archive_eligible` 均为空）
- 过程稿搬迁：无（唯一候选 `move_ok=false`，见待确认第 3 条）

**待确认（5 条）**：
1. C:\ 下 x3p-wt-4078-a2-runtime-1124 和 x3p-wt-mecha-preview-l10n-6a7 ｜ 0.27G / 约 0G ｜ 闲置 19.6 天 / 20.8 天，都没有 MR。前者有 7 个未提交改动、2 项未跟踪、detached HEAD；后者有 5 个未提交改动 ｜ 建议：确认没用后 remove。C 盘只剩 7.8G，这是 C 盘上能直接处理的 worktree。
2. C:\ADHD_agent\KB\产出-数值设计\…\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏 ｜ 0.20G ｜ 18 个视频，在 C 盘 ｜ 建议：搬到 D:\KB_录屏过程稿，C 盘上另有一批同类拆帧目录，量都很小（合计约 0.2G）。
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.84G ｜ 闲置 12.5 天，不能自动搬，因为目录里有 1 个目录链接 ｜ 建议：确认后手动处理该链接，再搬到 E。E 现在只剩 10.7G，搬完会低于 15G，不如直接删或转存别处。
4. D:\X3Tmp 3.34G、D:\CodexEvidence\Checkin10_20261211-spill 2.11G、D:\tmp_acc_r5_export 0.99G ｜ 合计 6.44G ｜ 闲置约 2.6~2.7 天，差一点到 3 天 ｜ 建议：下次扫描满 3 天后若仍没人用，确认后删。
5. E 盘 ｜ pagefile.sys 系统托管约 35G，峰值只用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G，这是 E 盘最大的收益。E:\CodexEvidence（13.63G）有活跃会话在用，先不动。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：HEAD 没有对应 MR；powershell(115872) 占用
- w1-wheel-layout-01a24e80：2 个未提交改动，detached，闲置 6.9 天
- xmas-coupon-packs-dev-20261209：!6976 还开着
- xmas-uitape-optimization-20261207：7 个未提交改动，闲置 6.5 天
- xmas-w1-qa-20261207：21 个未提交改动，闲置 6.9 天
- xmas-w1-qa-text-20261207：4 个未提交改动，detached，闲置 6.9 天
- xmas-w1-skin-qa-20261207：8 个未提交改动，闲置 6.9 天
- checkin10-route-20261211（E）：736 个未提交改动，!7083 还开着，有活跃会话
- fix-df-atlas-20261211：HEAD 没有对应 MR；有活跃会话
- fix-master-skinpack-pop-20261213：!7307 还开着
- xmas-cannon-nikke-df-20261212：!7210 还开着，5.2 小时前有写入，有活跃会话
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211（9.42G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

补充：共享 Unity 状态检查返回 exit 3（环境异常：桥接不通，主仓 git 状态比基线多 71 条）。这与本次磁盘处理无关。

<sub>exit=0 用时 100s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 10:13（正式）
**三盘余量**：C 7.6G（黄）/ D 22.3G（绿）/ E 10.0G（黄）

**本次自动处理**：
- 删除 worktree：xmas-coupon-packs-dev-20261209（0.88G，!6976 closed，分支保留，D 盘回收到 22.3G）
- 删除 worktree：fix-master-skinpack-pop-20261213（0.00G，!7307 merged，分支保留）
- 备份：无
- 过程稿搬迁：无（2 个候选 move_ok=false，原因见下）

**待确认（5 条）**：
1. C 盘余量 7.6G（黄，距红线 5G 还有 2.6G）｜C:\ 下可确认项只有 0.67G，不够｜原因：C 盘本身空间紧｜建议：优先看 `C:\x3-project\.git\lfs` 先跑 `git lfs prune --verify-remote --dry-run` 估量，以及 `~\.codex\sessions` 按月搬到 E。C 盘上 KB 下的录屏/拆帧（NIKKE 参考录屏 0.20G 等）可搬 D:\KB_录屏过程稿。
2. E:\pagefile.sys ｜约 35G｜E 盘 10.0G（黄）的主因｜建议：把分页文件上限改成 16~24G，重启后可回收约 10~18G。这是回收 E 盘空间最大的一项。
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜6.84G｜闲置 12.6 天，但目录里有 1 个目录链接，不自动搬｜建议：确认链接指向后手动搬到 E，或在 D 盘空间紧时再处理（D 目前绿灯）。R1（2.11G，含 24 个链接）同理。
4. D:\X3Tmp 3.34G、D:\CodexEvidence\Checkin10_20261211-spill 2.11G、D:\tmp_acc_r5_export 0.99G｜过程目录，闲置约 2.7 天，满 3 天后 disk_cleanup 会再判｜建议：确认没人用后可删，释放约 6.4G。
5. E:\X3Worktrees\checkin10-route-20261211（9.42G，MR !7083 还开着，有 736 个未提交改动）；D:\X3Worktrees\checkin10-route-20261211（9.42G，非登记目录，不碰）｜建议：!7083 合并或关闭后，这个 worktree 再走清理，可回收约 9G。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：3.32G，没有 sha=HEAD 的 MR，且有活跃会话在引用
- w1-wheel-layout-01a24e80：detached HEAD，未提交改动 2 个，闲置 6.9 天
- xmas-uitape-optimization-20261207：未提交改动 7 个，闲置 6.6 天（满 7 天后可走备份后删除）
- xmas-w1-qa-20261207：未提交改动 21 个，闲置 6.9 天（0.37G）
- xmas-w1-qa-text-20261207：detached HEAD，未提交改动 4 个，闲置 6.9 天
- xmas-w1-skin-qa-20261207：未提交改动 8 个，闲置 6.9 天
- checkin10-route-20261211（E）：MR !7083 还开着，736 个未提交改动，有活跃会话
- fix-df-atlas-20261211：没有 sha=HEAD 的 MR，有活跃会话引用
- xmas-cannon-nikke-df-20261212：MR !7210 还开着，有活跃会话引用
- 非登记目录（只列不碰）：D:\X3Worktrees\checkin10-route-20261211（9.42G）、E:\X3Worktrees\mm-sim-20261201（0.03G）

<sub>exit=0 用时 138s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 12:13（正式）
**三盘余量**：C 4.9G（🔴红）/ D 24.8G（绿）/ E 10.6G（🟡黄）
**本次自动处理**：
- 删除 worktree：无
- 备份后删除：本应对 `D:\X3Worktrees\xmas-w1-qa-20261207`（0.37G，21 处未提交，无 MR，闲置 7 天）和 `D:\X3Worktrees\xmas-w1-skin-qa-20261207`（约 0G，8 处未提交，无 MR，闲置 7 天）执行 `wt-archive-remove`。命令被权限拒绝，**未执行**，需要放开 Bash 权限，或人工跑。
- 备份 / 过程稿搬迁：无（过程稿 2 个 `move_ok=false`）
**待确认（5 条）**：
1. C 盘整体 ｜ 仅剩 4.9G ｜ 红灯，scan 里 C 盘可直接删为 0，需确认项仅 0.67G ｜ 建议：先看 `C:\x3-project\.git\lfs`（`git lfs prune --verify-remote --dry-run`），再看 `~\.codex\sessions` 迁到 E 盘做 junction；C 上的录屏/拆帧（NIKKE参考录屏 0.2G 等）建议搬到 D:\KB_录屏过程稿
2. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached、7 处未提交 + 2 个未跟踪、无 MR、闲置 19.7 天 ｜ 建议：确认无用后 remove（因 detached，自动清理不会碰）
3. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G（R1 另有 2.11G）｜ 闲置 3.1 天，含目录链接（R2 有 1 个，R1 有 24 个），不自动搬 ｜ 建议：人工确认后手动搬到 E，或者清掉链接再搬。注意 E 搬完要保持 ≥15G，现在 E 只有 10.6G，搬 R2 会让 E 更低，优先考虑别搬到 E
4. E 盘 10.6G（黄）｜ `E:\pagefile.sys` 系统托管约 35G，峰值仅用约 12G ｜ 建议：改自定义上限 16~24G，重启后可回收 10~18G
5. `E:\wt_backup_20261201` 0.05G / `E:\wt_backup_20261202` / `E:\wt_backup_20261208`（约 0G）｜ 备份残留，闲置 6~12 天 ｜ 建议：确认对应 worktree 无需恢复后删除
**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125（3.32G）：干净，但 HEAD 无对应 MR sha。scan 称 MR 已合，facts 五条件不满足，以 facts 为准，不动
- w1-wheel-layout-01a24e80 / xmas-w1-qa-text-20261207：detached，有未提交改动，不能自动备份删除
- xmas-uitape-optimization-20261207：7 处未提交，无 MR，闲置 6.6 天，明天可能满足备份后删除
- checkin10-route-20261211（9.47G）：!7083 仍开着，有活跃会话，写入 1h 前
- xmas-cannon-nikke-df-20261212（1.5G）：!7210 仍开着，活跃会话
- fix-df-atlas-20261211：有活跃会话保护
- fix-df-s1-collectcard-20261214：!7364 已合，但写入 0.9h 前且名字带今天日期
- skin-reframe-20261214：无 MR，今天日期保护
- 登记外目录：`D:\X3Worktrees\checkin10-route-20261211`（9.47G），不是本套工具建的，只列出来不碰
- 共享 Unity：XmasCannon-Stage3 占用 2h05m（桥正常）

<sub>exit=0 用时 125s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 14:14（正式）
**三盘余量**：C 4.1G（红）/ D 24.8G（绿）/ E 13.2G（黄）
**本次自动处理**：
- 备份后删除 worktree（分支保留）：
  - xmas-w1-qa-20261207（0.37G，21 处未提交改动，无 MR，闲置 7.1 天）→ 备份在 E:\wt_backup_20261214\xmas-w1-qa-20261207
  - xmas-w1-skin-qa-20261207（约 0G，8 处未提交改动，无 MR，闲置 7.1 天）→ 备份在 E:\wt_backup_20261214\xmas-w1-skin-qa-20261207
- 五条件删除：无（`wt_eligible` 为空）
- 过程稿搬迁：无，两个候选都 `move_ok=false`
- 这两次回收的空间只有 D 盘约 0.4G，C 盘仍是红灯。
**待确认（5 条）**：
1. C 盘（共 4.1G）｜红灯，C 盘 scan 里「需确认」合计 0.67G，救不了 C 盘｜建议：C 盘空间要靠大项。先对 `C:\x3-project\.git\lfs` 跑 `git lfs prune --verify-remote --dry-run` 看量，盘满时别跑 gc。
2. `C:\Users\linkang\AppData\Local\Temp\claude\s\666080045780` ｜ 2.19G ｜ 会话已闲置 65h，但仍被活跃会话 8a8f5b9d 引用 ｜ 建议：确认该会话不再用后清掉 scratchpad，是 C 盘里最大的可回收项。
3. `C:\x3p-wt-4078-a2-runtime-1124` ｜ 0.27G ｜ detached HEAD，无 MR，7 处未提交改动和 2 个未跟踪项，闲置 19.8 天 ｜ 建议：确认内容无用后 remove；`C:\x3p-wt-mecha-preview-l10n-6a7`（几乎 0G，无 MR，闲置 21 天，5 处暂存改动）同理。
4. `C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` 等 KB 录屏/拆帧 ｜ 合计约 0.4G ｜ 建议：搬到 D:\KB_录屏过程稿（scan 已给目标路径）。
5. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201`（2.11G）和 `…_R2_20261201`（6.85G）｜ 闲置 3.2 天，目录里分别有 24 个和 1 个目录链接，不能自动搬 ｜ 建议：人工拆链接后搬到 E，但 E 现在只有 13.2G，搬完会低于 15G，需先腾 E 盘。
- 补充：E:\pagefile.sys 系统托管约 35G，峰值只用约 12G，可改自定义上限 16~24G，重启后回收 10~18G；这是 E 盘最大的单项。
**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：已干净，但没有 sha 等于当前 HEAD 的 MR，闲置 2.5 天
- xmas-uitape-optimization-20261207：7 处未提交改动，无 MR，闲置 6.7 天（再过约 0.3 天可走备份后删除）
- xmas-w1-qa-text-20261207：detached HEAD，4 处未提交改动
- w1-wheel-layout-01a24e80：detached HEAD，2 处未提交改动
- cardbook-reconnect-20261214：!7382 还开着，名字带今天日期
- checkin10-route-20261211（E，9.47G）：!7083 还开着，736 处未提交改动，有活跃会话引用
- fix-df-atlas-20261211：干净，有活跃会话引用，HEAD 没有对应 MR
- fix-df-s1-collectcard-20261214：!7364 已合并，但名字带今天日期且 2.9 小时内有写入
- skin-reframe-20261214：无 MR，名字带今天日期
- xmas-cannon-nikke-df-20261212（E，1.5G）：!7210 还开着，有活跃会话引用
- 非登记目录（不碰）：D:\X3Worktrees\checkin10-route-20261211，9.47G

<sub>exit=0 用时 174s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 16:15（正式）
**三盘余量**：C 3.1G（红）/ D 17.4G（绿）/ E 7.5G（黄）
**本次自动处理**：
- 删除 worktree：无。`wt_eligible` 为空，没有同时满足五条件的。
- 备份：`s1-i18n-1214`（1.07G，!7394 merged）只有 1 个未跟踪文件 `S1_i18n_清单.md`。已打包到 `E:\wt_backup_20261214\s1-i18n-1214`，约 0 MiB。worktree 保留，没有删。
- 备份后删除：无。`wt_archive_eligible` 为空。
- 过程稿搬迁：无。4 项都是 `move_ok=false`：
  - 2 项含目录链接，不自动搬。
  - 2 项搬完 E 会低于 15G。

**待确认（5 条）**
1. `C:` 整盘 3.1G（红）｜可直接删仅 0.14G，需确认 0.67G｜C 盘上的录屏/拆帧（NIKKE 参考录屏 0.20G、P2 原版录屏及 frames 约 0.1G、r2~r6 frames 约 0.1G）｜建议：确认后用 scan 的 move_dir 搬到 D:\KB_录屏过程稿。这些加起来不到 1G，C 盘要真正脱离红灯得做大项：
   - `~\.codex\sessions` 按月 robocopy 到 E 并建 junction。
   - `C:\x3-project\.git\lfs` 先跑 `lfs prune --verify-remote --dry-run` 看量。
2. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 干净，MR !7040 和 !6206 均已合并，闲置 2.6 天，但 HEAD 不等于任何 MR 的 sha｜建议：确认 HEAD 后的提交已在分支上或已推送，没问题就 `worktree remove`，分支保留。
3. `E:\pagefile.sys` ｜ 约 35G ｜ E 盘黄灯（7.5G）。系统托管，峰值只用约 12G｜建议：改自定义上限 16~24G 并重启，可回收 10~18G。
4. `D:\X3Worktrees\xmas-uitape-optimization-20261207` ｜ 0G ｜ 7 个未提交改动，无 MR，闲置 6.8 天（明天满 7 天，会进入备份后删除）｜建议：确认改动是否还要。要的话先提交或备份。
5. `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 19.9 天）、`C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 21.1 天）｜都有未提交改动且无 MR，在 C 盘｜建议：确认改动是否有价值。没价值就备份后 remove，可释放约 0.27G。

**其余未满足条件的 worktree**：
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动，无 MR
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动，无 MR
- cardbook-reconnect-20261214：MR !7382 merged，但名字带今天日期受保护，且 2.1h 内有写入
- fix-df-s1-collectcard-20261214：MR !7364 merged，但名字带今天日期受保护，且 4.9h 内有写入
- xmas-nameplate-1214：MR !7397 merged，但有活跃会话引用，且 0.5h 内有写入
- s1-i18n-1214：MR !7394 merged，但名字带今天日期受保护，且 0.9h 内有写入，有 1 个未跟踪文件（已备份）
- checkin10-route-20261211（E，9.47G）：MR !7083 还开着，736 个未提交改动，有活跃会话引用
- xmas-cannon-nikke-df-20261212（1.5G）：MR !7210 还开着，20 个未提交改动，有活跃会话
- export-xmasfix-1214：detached HEAD，无 MR，有活跃会话
- fix-df-atlas-20261211：有活跃会话引用，HEAD 无对应 MR
- skin-reframe-20261214：名字带今天日期受保护，5.1h 内有写入，无 MR
- 非登记目录 `D:\X3Worktrees\checkin10-route-20261211`（9.47G）：不碰，仅列出

<sub>exit=0 用时 209s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 18:17（正式）
**三盘余量**：C 3.1G（🔴红）/ D 14.9G（🟡黄）/ E 5.9G（🟡黄）
**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有满足五条件的）
- 备份：`E:\X3Worktrees\s1-i18n-1214`（1.07G，!7394 已合，有 1 个未跟踪文件 `S1_i18n_清单.md`）。内容之前已备份过，跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。只备份没删，今天日期保护，闲置不到 2 天。
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 个候选都是 `move_ok=false`，见待确认）

**待确认（5 条）**：
1. C 盘整体 ｜ 剩 3.1G（红） ｜ scan 里 C 盘可直接删只有 0.16G，需确认 0.67G，自动清理救不了 ｜ 建议：优先把 C 上的录屏/拆帧搬到 D，共约 0.4G：`C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\打飞艇_NIKKE版_策划案_20261209\NIKKE参考录屏` 0.20G、`P2原版录屏` 0.05G，另有数据分析 `acc_r*_frames` 等若干小目录。同时看 C 盘分页文件和 Temp 增长。
2. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 3.4 天，含 1 个目录链接，不自动搬 ｜ 建议：人工确认链接指向后，搬到 E 或删掉。同目录 `_R1_20261201` 2.11G 含 24 个目录链接，同样处理。D 盘黄灯，这两个合计约 9G，是最大的 D 盘空间来源。
3. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ git 干净，闲置 2.6 天。scan 显示 !7040、!6206 已合，但 facts 判定 HEAD 后又有提交，没有 MR 的 sha 等于 HEAD，所以未满足条件 2 ｜ 建议：确认 HEAD 的提交是否已推送或已进 MR，确认后可 `git worktree remove`，能腾 3.3G。
4. `E:\X3Worktrees\checkin10-route-20261211` ｜ 9.47G ｜ !7083 还开着，736 个未提交改动 + 4 个未跟踪文件，且有活跃会话在用 ｜ 建议：E 盘余量只有 5.9G，等 MR 合入后第一时间处理。`D:\X3Worktrees\checkin10-route-20261211` 也是 9.47G，是非登记目录，不碰，建议确认是否为同一份残留。
5. 7 天以上闲置、未提交改动、无 MR 的 worktree，共 5 个 ｜ 合计约 0.3G ｜ `C:\x3p-wt-4078-a2-runtime-1124`（0.27G，闲置 20 天）、`C:\x3p-wt-mecha-preview-l10n-6a7`（闲置 21 天）、`D:\X3Worktrees\xmas-w1-qa-text-20261207`（detached，闲置 7.3 天）、`D:\X3Worktrees\w1-wheel-layout-01a24e80`（detached，闲置 7.3 天）、`D:\X3Worktrees\xmas-uitape-optimization-20261207`（闲置 6.9 天，未提交 7 个文件）。建议：确认改动是否还要，不要就让我备份后删。收益很小，但能清掉 C 盘残留。

**其余未满足条件的 worktree**：
- `cardbook-reconnect-20261214`：!7382 已合，4.1h 内有写入，今天日期保护
- `fix-df-s1-collectcard-20261214`：!7364 已合，今天日期保护
- `xmas-nameplate-1214`：!7397 已合，有活跃会话，2.6h 内有写入
- `s1-i18n-1214`：!7394 已合，有 1 个未跟踪文件，2.9h 内有写入
- `xmas-cannon-nikke-df-20261212`：!7210 还开着，6 个未提交改动，在写入中
- `oap-lottery-deliver-20261214`：8 个未提交改动，在写入中，今天日期保护
- `skin-reframe-20261214`：无 MR，今天日期保护
- `export-xmasfix-1214`：detached，4 个未跟踪文件，2.3h 内有写入
- `fix-df-atlas-20261211`：git 干净，闲置 1.3 天，facts 判定没有 sha=HEAD 的 MR
- `unregistered_in_wt_roots`：`D:\X3Worktrees\checkin10-route-20261211` 9.47G，非本套工具建的，不碰

共享 Unity：被 XmasCannon-Stage4 占用 2h52m，桥接正常。

<sub>exit=0 用时 325s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 20:15（正式）
**三盘余量**：C 20.9G（绿）/ D 3.9G（红）/ E 4.8G（红）

**本次自动处理**：
- 删除 worktree：无（`wt_eligible` 为空，没有满足五条件的）
- 备份：s1-i18n-1214（!7394 merged，只有 1 个未跟踪文件 S1_i18n_清单.md）此前已备份过，内容没变，跳过，备份在 `E:\wt_backup_20261214\s1-i18n-1214`。它今天有活跃保护，没有删。
- 备份后删除：无（`wt_archive_eligible` 为空）
- 过程稿搬迁：无（3 个候选都不能自动搬，原因见待确认）

**待确认（5 条）**：
1. `D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201` ｜ 6.85G ｜ 闲置 3.4 天，里面有 1 个目录链接，不自动搬 ｜ 建议：D 盘红灯里最大的一项。确认不再用后，手动拆链接再搬到 E 或删。同目录 R1 另有 2.11G（24 个链接）。
2. `E:` 盘整体 4.8G 红灯 ｜ 大头在 `E:\x3-lfs-store` 33.4G、`E:\CodexEvidence` 7.2G、`E:\CodexTemp` 4.9G（含 junction） ｜ 三者近期都有写入，所以没动 ｜ 建议：确认哪些会话已收工，释放 CodexEvidence/CodexTemp；看 lfs-store 能否 gc。
3. `D:\CodexEvidence\CollectCard_20261204` 5.31G 和 `D:\_claude_archive` 4.40G ｜ 前者闲置 4.1 天，但 scan 显示 Unity Hub 进程在引用；后者是旧会话归档，删了查不回历史会话 ｜ 建议：确认 CollectCard 取证素材已交付后，关掉 Unity Hub 引用再清；`_claude_archive` 视是否需要历史会话决定。
4. `D:\X3Worktrees\monster-monopoly-df-20261125` ｜ 3.32G ｜ 干净，闲置 2.7 天。facts 判它没有 sha=HEAD 的 MR，也就是 HEAD 之后又有提交。scan 里显示 !7040、!6206 已合，但 scan 是更早的结果 ｜ 建议：确认 HEAD 提交已进 dev_festival 后手动 remove，可腾 3.3G 给 D 盘。
5. `D:\X3Worktrees\checkin10-route-20261211`（9.47G，未登记）和 `E:\X3Worktrees\checkin10-route-20261211`（9.47G，!7083 还开着，736 个未提交改动，有活跃会话） ｜ 两处各一份同名目录 ｜ 建议：先确认 D 上那份是否为残留副本，确认是就可删，能腾 9.5G；E 上那份别动。

**共享 Unity**：登记为 XmasCannon-Stage4 占用中（0h11m），但 `x3_unity_lease.py status` 返回环境异常（exit 3）：Unity 编辑器 0 个，桥接不通；主仓 git 状态 186 条，基线 58。请确认这个占用是否还有效。

**其余未满足条件的 worktree**：
- oap-lottery-deliver-20261214：16 处未提交，带今天日期，无 MR
- xmas-cannon-nikke-df-20261212：47 处未提交，!7210 开着，有活跃会话
- fix-df-s1-collectcard-20261214：未跟踪 2 项，写入 0.0h 前，带今天日期
- s1-i18n-1214：!7394 已合，但有未跟踪文件，写入 4.9h 前，带今天日期
- xmas-nameplate-1214：!7397 已合，写入 4.5h 前，有活跃会话
- cardbook-reconnect-20261214：!7382 已合，只因带今天日期被保护，明天可删
- skin-reframe-20261214：干净，无 MR，带今天日期
- fix-df-atlas-20261211：干净，无 sha=HEAD 的 MR，闲置 1.3 天
- export-xmasfix-1214：detached，有 4 项未跟踪，写入 4.3h 前
- xmas-uitape-optimization-20261207：7 处未提交，无 MR，闲置 7.0 天（刚好未满 7 天，很快会进自动备份删除）
- w1-wheel-layout-01a24e80、xmas-w1-qa-text-20261207：detached，有未提交，无 MR，闲置约 7.3 天
（说明：本次 scan 在后台未跑完，上面引用的 scan 结果是 18:16 的旧文件，仅作参考。）

<sub>exit=0 用时 309s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>

---
# 磁盘监控 12-14 22:12（正式）
**三盘余量**：C 10.5G（黄）/ D 11.6G（黄）/ E 11.4G（黄）

**本次自动处理**：
- 删除 worktree：xmas-nameplate-1214（1.08G，!7397 merged，分支保留）
- 备份后删除：xmas-uitape-optimization-20261207（0.0G，7 个未提交改动，MR 从未提过且闲置 7 天；备份在 E:\wt_backup_20261214\xmas-uitape-optimization-20261207，分支保留）
- 备份：s1-i18n-1214（!7394 merged，仅 1 个未跟踪文件 S1_i18n_清单.md）已有相同内容备份 E:\wt_backup_20261214\s1-i18n-1214，本次跳过，未删除
- 过程稿搬迁：无（3 项均 move_ok=false）

**待确认（4 条）**：
1. E:\X3Worktrees\checkin10-route-20261211 ｜ 9.47G ｜ !7083 还开着，736 个未提交改动（client/Assets/Res/Config.meta 等），有活跃会话占用 ｜ 建议：先确认是否坏 index 残骸或正常改动，等 MR 处理完再决定
2. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R2_20261201 ｜ 6.85G ｜ 闲置 3.5 天，含 1 个目录链接不能自动搬 ｜ 建议：人工确认后手动搬到 E 或删除
3. D:\KB_录屏过程稿\_D盘直写\异族大富翁实机录屏_R1_20261201 ｜ 2.11G ｜ 闲置 3.5 天，含 24 个目录链接不能自动搬 ｜ 建议：同上
4. D:\X3Worktrees\checkin10-route-20261211（非登记目录）｜ 9.47G ｜ 不是本套工具建的，在 D 盘 ｜ 建议：确认是否是 E 盘同名 worktree 的残留拷贝；若是，D 盘可释放约 9.5G

其他备注：scan 显示 D 盘「可直接删」3.32G，由每小时的 ClaudeDiskCleanup 处理。共享 Unity 状态：owner=XmasCannon-AgyR1 占用 0h36m，桥接不通（ports 21891-21896 无应答），需留意是否卡住。

**其余未满足条件的 worktree**：
- monster-monopoly-df-20261125：无 sha=HEAD 的 MR（闲置 2.8 天，干净，3.32G）
- oap-lottery-deliver-20261214：16 个未提交改动，带今天日期保护，3.7h 内有写入
- w1-wheel-layout-01a24e80：detached HEAD，2 个未提交改动
- xmas-w1-qa-text-20261207：detached HEAD，4 个未提交改动
- cardbook-reconnect-20261214：!7382 已合，带今天日期保护
- checkin10-route-20261211：见待确认 1
- export-xmasfix-1214：detached HEAD，4 个未跟踪，6.3h 内有写入
- fix-df-atlas-20261211：干净，无 MR（闲置 1.4 天）
- fix-df-s1-collectcard-20261214：!7434 已合，但 1.8h 内有写入，带今天日期保护
- s1-i18n-1214：!7394 已合，带今天日期保护（已备份）
- skin-reframe-20261214：无 MR，带今天日期保护
- xmas-cannon-nikke-df-20261212：!7210 还开着，有活跃会话

<sub>exit=0 用时 181s NOTIFY=True</sub>
<sub>钉钉发送 exit=1</sub>
