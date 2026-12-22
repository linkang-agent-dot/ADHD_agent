# 实机采集把UILayer值类型误当Enum

- 日期：2026-11-13
- 现象：首屏截图布局已生成，但layers枚举抛Type provided must be an Enum，批次停止
- 根因：从GetLayerTop参数名推断UILayer为Enum，未核IsEnum；实际为持有静态层实例的类型
- 处理：改只读反射UILayer公开静态同类型字段枚举；输出新批次，旧首屏保留，不冒认整批通过
- 状态：已修正
