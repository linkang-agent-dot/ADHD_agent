# 用client eval链式读取Reward Items失败

- 日期：2026-08-31
- 现象：尝试GameCommon.Cfg.CReward.I(210417).Items[0].ItemID时ReflectionDispatcher把链式目标类型解析错为CReward，报Items成员不存在。
- 根因：再次违反MCP eval只写最简表达式规则，直接使用静态调用+属性+索引多段链。
- 处理：停止链式eval；此类复杂配置读取改用生成类字段定义+schema解析，或落静态C#辅助方法后invoke。
- 状态：已修正
