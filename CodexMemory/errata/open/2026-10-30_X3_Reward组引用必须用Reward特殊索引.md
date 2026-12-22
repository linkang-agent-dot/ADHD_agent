# X3 Reward组引用必须用Reward特殊索引

- 日期：2026-10-30
- 现象：老虎机QA全量导表引用检查报Reward.RewardID组号不存在，Reward实际已写8组
- 根因：Reward def聚合为RewardInfos；Utils.depend_checks仅对裸Reward走RewardInfos特殊索引，Reward.RewardID不会返回组集合
- 处理：新Slot奖励schema依赖改为Reward，保留完整两层真引用检查，重新官方生成并全量QA导表
- 状态：已修正
