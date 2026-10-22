# MCP 复用旧 Unity InstanceID 读取层级时对象已失效

- 日期：2026-08-25
- 现象：用上一轮保存的 UIHeroClub RectTransform InstanceID 读取 childCount，目标解析为空并抛 NullReferenceException
- 根因：Unity UI 异步切换/双缓冲后 InstanceID 引用可能失效，跨步骤不能长期缓存
- 处理：每次层级检查先从 WndMgr/UIRoot 重新获取新鲜对象引用，再读子节点；不复用旧 ID
- 状态：已修正
