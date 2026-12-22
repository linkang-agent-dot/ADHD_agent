# 混合默认Display与iOS Path覆写导致DK GUID假冲突

- 日期：2026-11-24
- 现象：借用资产审计对DK_Role_Spine_36_Lv1报默认Display GUID和iOS prefab GUID不同
- 根因：字典遍历把iOS Path覆盖默认Path，却仍用默认Display匹配
- 处理：默认链过滤iOS子目录，重新核68个默认DK的双登记与实体meta；iOS覆写明确未另验，不报配置死链
- 状态：已修正
