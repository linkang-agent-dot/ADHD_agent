# 集合筛选误用单值rows_where导致奖励链干跑取零行

- 日期：2026-08-18
- 现象：尼罗成就礼包脚本干跑预期24行却得到0行
- 根因：把RewardID集合传给了仅支持字符串等值比较的rows_where helper
- 处理：改为显式遍历Reward表并用in SOURCE_REWARDS筛选，后续helper调用先核对签名
- 状态：已修正
