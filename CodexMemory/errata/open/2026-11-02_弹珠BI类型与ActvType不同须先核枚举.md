# 弹珠BI类型与ActvType不同须先核枚举

- 日期：2026-11-02
- 现象：玩家活动流水首查activity_type=85返回0行，但资产已有弹珠发奖记录
- 根因：将活动配置ActvType85套到BIActivityType，源码Marble实际为17
- 处理：读取BIConst枚举后改查17，原0行只作为错误过滤记录，不判断无活动或未发奖
- 状态：已修正
