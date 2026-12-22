# 直接嵌入现役UIBase视觉树须复核Prefab根节点序列化缩放

- 日期：2026-12-08
- 现象：黑五每日礼包行存在且事件可触发但所有世界角点重合、实机整页不可见
- 根因：UICardBookDailyPack prefab根为零缩放，仍依赖 WndMgr 初始化，Stretch不重置或补Scale
- 处理：嵌入实例按模板1000宽及容器比例明确赋予localScale，再验视口实显和末行入框
- 状态：已修正
