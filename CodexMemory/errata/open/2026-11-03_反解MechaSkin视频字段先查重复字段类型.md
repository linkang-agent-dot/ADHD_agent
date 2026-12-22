# 反解MechaSkin视频字段先查重复字段类型

- 日期：2026-11-03
- 现象：本地导表成功后反查DKSirenVideo时，对RepeatedScalarContainer调用startswith报错。
- 根因：DKSirenVideo为repeated string，两槽视频，未核字段cardinality就按单字符串处理。
- 处理：改按视频列表首项/逐项核引用，完整反查门槛资源及关键bytes一致；导表本身exit0不受诊断脚本错误影响。
- 状态：已修正
