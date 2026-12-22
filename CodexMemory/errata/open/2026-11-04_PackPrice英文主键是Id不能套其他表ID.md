# PackPrice英文主键是Id不能套其他表ID

- 日期：2026-11-04
- 现象：补审辅助取证以首列ID定位PackPrice表头报StopIteration，未写配置
- 根因：把其他配置表的英文ID大小写假设套到PackPrice
- 处理：先读取CSV逻辑头确认Id/Dollar/Points，按真实英文表头核验103=30点、105=50点后生成最终12SKU证据
- 状态：已修正
