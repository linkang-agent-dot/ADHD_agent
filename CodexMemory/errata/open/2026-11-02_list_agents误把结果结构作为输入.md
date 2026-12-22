# list_agents误把结果结构作为输入

- 日期：2026-11-02
- 现象：collaboration.list_agents传入agents字段被schema拒绝
- 根因：误将预期响应结构作为工具实参，实际只支持可选path_prefix
- 处理：改为空对象调用，已成功确认验收agent运行中
- 状态：已修正
