# 跨Python与NET还原注册表DWORD须保留有符号位模式

- 日期：2026-11-23
- 现象：4078现场恢复把Python winreg返回的unsigned DWORD直接交给旧C#恢复器显式int转换，超过Int32max溢出，尚未完成偏好还原
- 根因：Python winreg与.NET Registry对DWORD的整数表示不同；旧C#恢复器原先基于.NET采集的signed值
- 处理：原raw备份不改，派生编辑器恢复JSON将大于等于2^31的DWORD减2^32，按同一32位模式还原；随后重跑并逐键核原kind/value。
- 状态：已修正
