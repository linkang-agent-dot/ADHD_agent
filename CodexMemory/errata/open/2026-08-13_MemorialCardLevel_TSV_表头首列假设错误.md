# MemorialCardLevel TSV 表头首列假设错误

- 日期：2026-08-13
- 现象：诊断脚本强制找 ID 首列导致 StopIteration
- 根因：未按 X3 多表头规则读取真实首字段，Level 表首列为 Group
- 处理：先打印前几行确认首字段，再按 Group/Level 表头解析；不把诊断后半段失败误判为配置失败
- 状态：已修正
