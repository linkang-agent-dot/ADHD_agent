# 同名Unity容器多子资产不能用containers字典取根

- 日期：2026-11-18
- 现象：LA海盗特效缓存containers.json同路径指到Mesh，按该值查GameObject根导致KeyError。
- 根因：原AssetBundle.m_Container同路径含多个type子资产，字典只留最后Mesh；已知DW也有同类事实，本轮未应用。
- 处理：直接只读原AssetBundle.m_Container按完整路径且目标type=GameObject唯一取根，保留源index指针及真实type差异。避免UnityPy env.container便利层可能触发全资产转换，直接read_typetree读AssetBundle列表。
- 状态：已修正

- 再犯 2026-11-20：SS状态机时钟验证报KeyError m_Speed
