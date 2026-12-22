# 误把ParticleSystemRenderMode4解释为None而非Mesh

- 日期：2026-11-21
- 现象：940原m_RenderMode=4三空主材质PS被判None，R14b尾单仍在lizi002原null主材质处失败，0原帧；工具已卸载
- 根因：只读了原数字未核Unity原枚举常量；实际Mesh=4/None=5，Plane001原网格729顶点且索引7680字节，不能当无渲染几何
- 处理：已用原Cpp2IL枚举和宿主DLL常量双核；更正全部当前指针，保失败/旧判断历史不改冻结输入，不重试同条件、不补材质，940标施工中
- 状态：已修正
