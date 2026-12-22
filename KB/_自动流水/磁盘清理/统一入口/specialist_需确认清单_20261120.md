# 磁盘清理第三档：待 leader 转用户确认

受众关心：哪些空间能补足D/E目标、涉及谁的内容、哪些绝对不能动。

本清单只读，未删除/移动任何需确认项。体积来自本轮scan；补测的两个保护目录遇junction即跳过，截断则仅为下界。

优先建议：若D仍不足10GiB，可先批准下面两项闲置过程目录（合计约0.71GiB）；执行前仍需复核最近写入/占用/链接。

- `D:\X3Export\coupon-v2-20261117`：约0.46GiB，旧导表输出；本轮仅因闲置未满3天列需确认。
- `D:\X3AWM`：约0.25GiB，旧AWM过程资料；本轮仅因闲置未满3天列需确认。
- E盘仍不足15GiB时，另外申请 `E:\X3FishingHitFeedback_20261117`约0.64GiB及 `E:\X3LocalRestart_20261116`约0.45GiB（两项均因闲置未满3天需确认）。
`D:\X3_v5_round5`另有约0.18GiB，但实查包含backup/orig，不纳入上述优先删除建议。

`D:\x3wt_parked\x3p-wt-regatta-tier`（6个未提交TSV）、`D:\x3wt_parked\x3p-wt-webactv`（13个未推提交）强制保留；不拿父目录3.82GiB当可删空间。

| 路径 | GiB | 最新文件时间 | 归属/负责人 | 建议与理由 |
|---|---:|---|---|---|
| `D:\CodexEvidence\AutoCleanupRecovery` | 4.456 | 2026-11-20 15:33:15 | 主仓自动清理恢复备份 | 保留；保留；需用户明确批准才能处理 |
| `D:\x3wt_parked` | 3.822 | 2026-11-17 14:22:38 | 具体认领者待leader核对；类别=agent_process_dir | 保留；最新文件 11-17 14:22（闲置 3.1 天）；内含 worktree x3p-wt-regatta-tier【需确认】；内含 worktree x3p-wt-webactv【需确认】 |
| `D:\_claude_archive` | 2.741 | 2026-11-13 14:31:10 | Claude历史会话归档 | 保留；保留；可另批迁移/删旧归档 |
| `D:\X3Worktrees\daily-sibling-price-copy-df11-20261104` | 1.571 | 2026-11-04 17:06:23 | feature/daily-sibling-price-copy-df11-20261104 | 保留；1 个提交不在任何远端分支；feature/daily-sibling-price-copy-df11-20261104｜无MR｜闲置 15.9 天 |
| `E:\X3Rec_fuxiang_20261112` | 1.302 | 2026-11-12 16:43:27 | 具体认领者待leader核对；类别=agent_process_dir | 保留；最新文件 11-12 16:43（闲置 8.0 天）；内含 worktree cand【需确认】 |
| `D:\X3Media` | 1.013 | 2026-11-17 20:25:15 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 20:25（闲置 2.8 天） |
| `E:\x3p-wt-fishing-review-fixes-20261113` | 0.802 | 2026-11-13 20:24:34 | feature/fishing-review-fixes-df-20261113 | 保留；未提交改动 1 个（已排除 .githooks）如  M gdconfig/tsv/Reward__Reward.tsv；未跟踪 1 项 如 gdconfig/temp_review_20261113/；1 个提交不在任何远端分支；feature/fishing-review-fixes-df-20261113｜无MR｜闲置 6.8 天 |
| `E:\x3p-wt-fishing-web-restore-20261112` | 0.769 | 2026-11-13 12:21:13 | feature/fishing-web-restore-df-20261112 | 保留；未提交改动 17 个（已排除 .githooks）如  M client/Assets/Res/Config/ProtoGen/AllTableDataMd5.txt；1 个提交不在任何远端分支；feature/fishing-web-restore-df-20261112｜无MR｜闲置 7.1 天 |
| `D:\X3MergeAndRuntime_20261104` | 0.739 | 2026-11-04 11:56:07 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；最新文件 11-04 11:56（闲置 16.2 天）；内含非登记 git 仓 D:\X3MergeAndRuntime_20261104\fixture_v6\repo |
| `E:\X3FishingHitFeedback_20261117` | 0.644 | 2026-11-17 17:03:55 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 17:03（闲置 2.9 天） |
| `D:\X3MainInflightPatch_01a1a18e_20261105_1231` | 0.481 | 2026-11-05 12:32:29 | 具体认领者待leader核对；类别=agent_process_dir | 保留；名字像备份/回滚现场，不自动删；最新文件 11-05 12:32（闲置 15.1 天） |
| `D:\X3Export\coupon-v2-20261117` | 0.465 | 2026-11-17 20:21:17 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 20:21（闲置 2.8 天） |
| `E:\X3LocalRestart_20261116` | 0.452 | 2026-11-18 13:01:12 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-18 13:01（闲置 2.1 天） |
| `D:\X3Worktrees\nameplate-hide-20261106` | 0.397 | 2026-11-06 15:44:54 | fix/nameplate-hide-df-20261106 | 保留；未提交改动 1 个（已排除 .githooks）如  M gdconfig/tsv/PlayerTitle__PlayerTitle.tsv；fix/nameplate-hide-df-20261106｜无MR｜闲置 14.0 天 |
| `D:\X3AWM` | 0.253 | 2026-11-17 22:12:19 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 22:12（闲置 2.7 天） |
| `D:\X3InflightPatchScratch_01a1a18e_20261105_1231` | 0.204 | 2026-11-05 12:32:22 | 具体认领者待leader核对；类别=agent_process_dir | 保留；名字像备份/回滚现场，不自动删；最新文件 11-05 12:32（闲置 15.1 天） |
| `D:\X3_v5_round5` | 0.179 | 2026-11-17 19:52:38 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 19:52（闲置 2.8 天） |
| `D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\B补图_20261112\codex_01a1ca6a\staged` | 0.144 | 2026-11-12 11:08:33 | 具体认领者待leader核对；类别=rec_raw_tmp | 保留；灌本地服前的 ProtoGen/dll 备份，不在录屏规则内 |
| `D:\KB_录屏过程稿\产出-本地化与美术\X3\11月至尊层3QTE_20261110\多语嘴型_20261116\实机录屏_20261117\run\backup` | 0.136 | 2026-11-17 04:23:49 | 具体认领者待leader核对；类别=rec_raw_tmp | 保留；灌本地服前的 ProtoGen/dll 备份，不在录屏规则内 |
| `D:\X3Runtime` | 0.091 | 2026-11-17 17:34:57 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 17:34（闲置 2.9 天） |
| `D:\x3slot_r6` | 0.079 | 2026-11-18 11:28:58 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-18 11:28（闲置 2.2 天） |
| `E:\X3FishingHookFloat_20261117` | 0.056 | 2026-11-17 15:57:52 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 15:57（闲置 3.0 天） |
| `D:\X3MainFreeze_01a1a18e_20261105_1648` | 0.036 | 2026-11-05 16:48:28 | 具体认领者待leader核对；类别=agent_process_dir | 保留；名字像备份/回滚现场，不自动删；最新文件 11-05 16:48（闲置 15.0 天）；☠含 1 个 junction/链接（先拆链接再删）如 D:\X3MainFreeze_01a1a18e_20261105_1648\files |
| `D:\x3coupon_icons` | 0.032 | 2026-11-17 19:22:56 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 19:22（闲置 2.9 天） |
| `D:\X3Export\coupon-list-20261117` | 0.025 | 2026-11-17 16:19:39 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 16:19（闲置 3.0 天） |
| `D:\KB_录屏过程稿\产出-验证报告\X3_钓鱼3749_完整玩法_20261117\backup` | 0.006 | 2026-11-17 19:58:17 | 具体认领者待leader核对；类别=rec_raw_tmp | 保留；灌本地服前的 ProtoGen/dll 备份，不在录屏规则内 |
| `D:\X3Export\slot-anchor-df-20261117` | 0.003 | 2026-11-17 17:46:15 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 17:46（闲置 2.9 天） |
| `D:\X3Export\slot-r6-df-20261117` | 0.002 | 2026-11-17 18:42:50 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；闲置不满 3 天；最新文件 11-17 18:42（闲置 2.9 天） |
| `D:\X3_v5_backup` | 0.002 | 2026-11-17 06:51:12 | 具体认领者待leader核对；类别=agent_process_dir | 保留；名字像备份/回滚现场，不自动删；最新文件 11-17 06:51（闲置 3.4 天） |
| `D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\3733阶段奖修复_20261112\backup` | 0.002 | 2026-11-05 17:41:40 | 具体认领者待leader核对；类别=rec_raw_tmp | 保留；灌本地服前的 ProtoGen/dll 备份，不在录屏规则内 |
| `E:\wt_backup_20261111` | 0.002 | 2026-11-10 18:24:38 | 具体认领者待leader核对；类别=agent_process_dir | 保留；名字像备份/回滚现场，不自动删；最新文件 11-10 18:24（闲置 9.9 天） |
| `D:\X3MainRollbackFixture_01a1a18e_20261105_1440_v3` | 0.000 | 2026-11-05 14:38:15 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；最新文件 11-05 14:38（闲置 15.0 天）；内含非登记 git 仓 D:\X3MainRollbackFixture_01a1a18e_20261105_1440_v3\windows_git_path_rejected\repo |
| `D:\X3MainRollbackFixture_01a1a18e_20261105_1415_v2` | 0.000 | 2026-11-05 14:15:43 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；最新文件 11-05 14:15（闲置 15.1 天）；内含非登记 git 仓 D:\X3MainRollbackFixture_01a1a18e_20261105_1415_v2\windows_git_path_rejected\repo |
| `D:\X3MainRollbackFixture_01a1a18e_20261105_1405` | 0.000 | 2026-11-05 14:07:19 | 具体认领者待leader核对；类别=agent_process_dir | 候选删除，须批准后复核；最新文件 11-05 14:07（闲置 15.1 天）；内含非登记 git 仓 D:\X3MainRollbackFixture_01a1a18e_20261105_1405\unknown_later_write_rejected\repo |
| `D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\MR5441实机核_20261112\backup` | 0.000 | 2026-11-05 17:41:39 | 具体认领者待leader核对；类别=rec_raw_tmp | 保留；灌本地服前的 ProtoGen/dll 备份，不在录屏规则内 |
| `D:\gui_sop_backup_20261104` | 0.000 | 2026-11-04 19:14:27 | 具体认领者待leader核对；类别=agent_process_dir | 保留；名字像备份/回滚现场，不自动删；最新文件 11-04 19:14（闲置 15.9 天） |

永久保护：E:\x3-lfs-store、C:\x3-project、D:\CompetitorRender_fromE及其E盘junction、KB成品、开放MR/未提交/未推worktree、活跃作业、所有宿主/脚本/manifest与最终媒体。

已授权操作及30分钟巡检结果：CodexDispatch/reports/01a1f7eb-1d55-7731-937f-cadfe60351f4.md。
