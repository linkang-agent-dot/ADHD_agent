# 原Prefab脚本class未解析不等于空脚本

- 日期：2026-11-20
- 现象：SS1336原审计class为null，被保留在原空脚本待溯源组；实际m_Script是非零外部引用。
- 根因：只读根bundle无法解析共享bundle外部MonoScript。
- 处理：按FileID1/CAB287ec90d/PathID6091062304899514877解析原209667共享bundle，精确证实ParticleVisualEffect；保原组件，使用现有原方法；后续class null先追外部PPtr。
- 状态：已修正
