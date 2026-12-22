# protobuf解析未处理类型surrogate导致将字符串当嵌套消息

- 日期：2026-11-17
- 现象：GoT RepeatableTask解码在Stat字段报truncated length
- 根因：只提取ProtoMember，遗漏Stat的ProtoContract surrogate，字符串被按Stat成员解码
- 处理：核实Stat surrogate后按声明解码；失败未生成报告，依赖步骤分开执行
- 状态：已修正
