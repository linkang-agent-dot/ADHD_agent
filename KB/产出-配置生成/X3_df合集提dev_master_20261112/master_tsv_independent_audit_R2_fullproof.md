# Master合集独立双向TSV审计

结论：PASS；30表，182420最终业务key，0处不一致。

固定目标：`c7ea55679ef42e4babd00f97695219899432ed84`；WT：`D:\x3p-wt-bf-df-sync-master-20261112`。

MR顺序：!5450, !5350, !5327, !5466, !5478。

按每个MR的base→merge head逐字段叠加至固定目标；Text按单key、末行有效值，检查状态/备份/16语及所有非空校对字段，只忽略尾部空padding；AO白名单按集合增删保目标顺序。元数据独立比，未跳过重复主键。

| 表 | baseline key | expected key | WT key | 源变更key累计 | 源变更cell累计 | 不一致 |
|---|---:|---:|---:|---:|---:|---:|
|ActvBattlePassScore__BattlePassScore.tsv|90|90|90|1|6|0|
|ActvBattlePassScore__BattlePassScoreReward.tsv|1773|1793|1793|20|160|0|
|ActvExchange__ActvExchange.tsv|939|932|932|39|154|0|
|ActvFishingGameCfg__ActvFishingGameCfg.tsv|1|1|1|1|4|0|
|ActvFishingGameFarm__ActvFishingGameFarm.tsv|2|2|2|2|2|0|
|ActvFishingGameMilestone__ActvFishingGameMilestone.tsv|10|15|15|10|30|0|
|ActvFishingGameOrderRule__ActvFishingGameOrderRule.tsv|18|61|61|46|393|0|
|ActvFishingGameRank__ActvFishingGameRank.tsv|8|8|8|8|50|0|
|ActvFishingGameRod__ActvFishingGameRod.tsv|6|4|4|5|11|0|
|ActvKVKTask__ActvKvkTask.tsv|24|24|24|4|28|0|
|ActvOnline__ActvGroup.tsv|81|82|82|1|10|0|
|ActvOnline__ActvGroupSchedule.tsv|122|123|123|1|7|0|
|ActvOnline__ActvOnline.tsv|920|923|923|13|170|0|
|ActvPuzzle__ActvPuzzle.tsv|45|46|46|1|8|0|
|ActvPuzzle__ActvPuzzleReward.tsv|495|506|506|11|44|0|
|ActvPuzzle__ActvPuzzleTask.tsv|425|450|450|25|325|0|
|ActvScore__ActvScoreTask.tsv|228|229|229|1|5|0|
|ActvUnionRechargeBargain__ActvUnionRechargeBargainScore.tsv|28|34|34|6|36|0|
|Dialogue__Dialogue.tsv|12005|12021|12021|16|160|0|
|HeroClubInteract__HeroClubInteract.tsv|65|66|66|2|39|0|
|Hero__HeroSkin.tsv|192|193|193|1|29|0|
|Item__Item.tsv|2699|2704|2704|6|182|0|
|MemorialCard__MemorialCard.tsv|165|166|166|1|19|0|
|MemorialCard__MemorialCardLevel.tsv|780|786|786|6|63|0|
|Pack__ChainPack.tsv|316|317|317|1|9|0|
|Pack__Pack.tsv|7472|7483|7483|11|443|0|
|Rank__RankCfg.tsv|297|297|297|7|7|0|
|Rank__RankRewardSlotCfg.tsv|1468|1475|1475|14|49|0|
|Reward__Reward.tsv|45494|45578|45578|302|3209|0|
|Text__Text.tsv|105918|106011|106011|107|1919|0|

## 边界与证据

git cat-file --batch：1个进程，108次blob读取、752170199字节。逐表处理，行值使用压缩payload以限制内存。耗时46.91秒。

结果仅证明当前TSV与选定MR累计意图及固定目标保留项一致；不替代导表、编译、资源依赖或运行验收。每张WT表均保存SHA256，末尾再次核验未变。

原始明细：`master_tsv_independent_audit_R2_fullproof.json`；可重跑工具：`audit_bundle_tsv.py`。

补充检查：解析器6项对抗断言通过（pipe拆键、末行有效、重复计数、尾空padding、非空校对列、引号内换行）。Reward全组连续ID与DisplayOrder唯一性回归通过：基线19486组→结果19535组，新增/变化结构问题0，既有问题原样保留。详见master_reward_group_structure.json。
