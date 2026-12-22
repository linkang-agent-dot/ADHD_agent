# 未核Singleton成员就使用TgsHelper.Instance读取SDK状态

- 日期：2026-11-06
- 现象：Editor桥读取TFW.TgsHelper.Instance三个属性连续MissingMember；未改变客户端状态。
- 根因：只看到Singleton继承就按其他SDK惯例猜Instance，没有先核查父类实际成员。
- 处理：先定位Singleton父类或调用点确认I/Instance，再单次验证成员链；首个公共前缀失败后停止同前缀后续调用。
- 状态：已修正
