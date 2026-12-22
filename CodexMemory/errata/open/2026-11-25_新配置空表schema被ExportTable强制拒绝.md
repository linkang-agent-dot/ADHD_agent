# 新配置空表schema被ExportTable强制拒绝

- 日期：2026-11-25
- 现象：7张异族新表只有表头，ExportTable在PythonWriter报X3NEW20至少一行占位数据
- 根因：未提前核导表器对空表的已有限制
- 处理：新主表追加Enabled开关并设0，七表各一行仅生成schema的占位，无AO绑定和生产道具奖励数值；再跑官方导表
- 状态：已修正
