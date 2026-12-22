# ClientRules 序列化 Prefab 测试须纳入暂存快照

- 日期：2026-12-03
- 现象：工作区 NUnit 130/130，但提交钩子的临时快照报 MSB3030 找不到 feature prefab
- 根因：check_client_rules 的暂存导出只包含 Rules 与 qa，新增序列化合同测试需读取实际 Prefab
- 处理：在 SOURCE_ROOTS 中声明该精确 fixture，保留强制钩子，按暂存内容重跑
- 状态：已修正
