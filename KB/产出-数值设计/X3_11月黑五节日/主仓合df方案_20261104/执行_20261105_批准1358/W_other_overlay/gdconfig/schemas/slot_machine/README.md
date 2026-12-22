# 3791 独立 schema

本目录仅存字段结构，未进入生产TSV扫描。正式六类符号/代币/奖励映射审批后，才复制六行表头到对应生产TSV并填真实值：

- ActvSlotMachine：成本、倍率、结果组、六符号显示、外显预览、每日组、轴概率开关、规则排序。
- ActvSlotMachineReward：完整216结果及权重，引用X3 Reward组。
- ActvSlotMachineDailyTask：六档每日目标、符号、前档达标链、奖励与顺序。

禁止在生产tsv留空表或假RewardID占位。QA_ONLY完整测试表和bytes在D:/x3-slotmachine-validation-20261030/QA_ONLY；测试奖励不是正式数值，原P2数量也不自动成为X3定稿。

官方生成链：TsvSheet + Utils.loadTableDef → GenProto.gen_proto_file → TableProtoGen --only_gen --no-upload。C#产物由官方工具生成，禁止手改。

接管唯一入口：KB/产出-数值设计/X3_11月黑五节日/第3包_20261030/老虎机与多倍券开发交接.md。
