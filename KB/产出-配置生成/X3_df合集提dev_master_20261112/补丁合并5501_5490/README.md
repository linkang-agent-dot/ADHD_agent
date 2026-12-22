# 黑五待合补丁：两个合集入口

用户21:00定：master复用!5501、dev复用!5490；各带集卡册跳转防护+私密皮图标死链，关闭重复跳转MR。鉴赏证配置预览只在df修，禁止整份同步客户端文件。

| 目标 | 合集 | 当前tip | 重复单 |
|---|---|---|---|
| master | [!5501](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5501) | `51a1c0aea1be4581ec65a014e82e26829949c562` | !5508已关闭 |
| dev | [!5490](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5490) | 等本轮导表返回后推送，详见dev/publish_receipt.json | 推送合集后关闭!5507 |

master远端源分支仍为`feature/bf-privskin-icon-dk-master-20261112`。为不写ad占用的WT，本窗口使用`D:/x3p-wt-bf-smallbundle-master-20261112`、独立本地分支`fix/bf-smallbundle-master-local-20261112`，正常快进push HEAD至原远端源分支；未修改ad原WT。保持ad旧tip a895d9ea的两张TSV逐字节不变，只在UIActvMainPanel直达入口加6行guard（0删）。master编译7599源/343refs，exit0/0错，已改指定标题、close→reopen，远端SHA核实一致。

dev仍使用自有WT`D:/x3p-wt-bf-df-sync-dev-20261112`/`feature/bf-df-sync-dev-20261112`。在旧tip beec48f58fb3上真3-way合最新origin/dev e3ebec10c4d5，driver自动干净；对全部涉及TSV做三方双向审计BAD0，再按英文字段名定点改100657.ActvIcon、101920.ObtainIcon两格bf_icon_3→bf_icon_1。各表行数/其它行字节与各原行其它字段均不变，现有Path_Activity指向img_Activity_bf_icon_1.png且Display登记GUID d6c67df6d31f492e9a0fed9dd38865f0。源/目标修改都保留，不批量选边。最后仅插入相同6行guard，保留钓鱼/手动/BI。新编译7601源/343refs，exit0/0错。

本次两guard编译SHA均`ee10da830870f43940469996d2bfcd6d7ec0066f8007ec9ff583842373cf57d7`，相对本轮main_before去掉新增块逐字节相同。每份编译日志307条warning（305CS+2分析器），未逐条认定既有。不新跑配置导表到共享主仓；dev完整ExportTable在自有WT运行，命令/cwd/exit/log以dev/export_receipt.json为准。master本轮TSV未变，保留ad原配置验证证据，按指令增量编译。

df [!5505](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5505) 已由他人合入，merge `eceb5af40c54d525e39d7f24aa11fb78568f0341`，含df跳转与鉴赏证预览；本轮不再推它。dev/master的UICardBookHandbook仍写死11004×32/19003×13/7001×11/4302×4，保持未改，等待另行业务决定。

两个合集均不由本窗口合并/部署。C#随客户端DLC交付，配置部署配套；实机未验，GUI ledger runtime仍空，不调用complete。需共享Unity验集卡册退出后重开活动中心、普通页签落点、手动集卡册/钓鱼直达、仅直达页签边界；df另验鉴赏证预览6格。原!5490中QTE真包/音频进包、艾琳娜边框等遗留继续保留。

各子目录保存mr_before、setup、guard_audit、compile_receipt、commit/push/发布回执；dev另有threeway_audit/merge_audit、icon_cell_audit和导表回执。脚本consolidate_*在父目录。原两单最小防护的编译证据是历史，当前交付按本目录的新回执，不重复建MR。
