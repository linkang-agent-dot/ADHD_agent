# X3通行证GM参数必须传运行时activityId

- 日期：2026-09-04
- 现象：把ActvOnline配置ID 102259当作通行证GM的activityId传入，返回activity not opened
- 根因：服务器玩家活动数据按运行时实例雪花ID索引，配置ID只能用于GetActivityCfg回退，不能定位玩家活动实例
- 处理：改用实际实例ID 7681184255310823424；在说明中区分配置ID与运行时activityId
- 状态：已修正
