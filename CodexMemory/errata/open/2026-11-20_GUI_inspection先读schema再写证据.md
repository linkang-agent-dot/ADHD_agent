# GUI inspection先读schema再写证据

- 日期：2026-11-20
- 现象：分片任务inspection首轮check提示invalid schema type
- 根因：用了reference字符串和owner/bindings而未先核现行检查字段
- 处理：按工具实际schema改references列表和layout_owner/binding_review，重新check
- 状态：已修正
