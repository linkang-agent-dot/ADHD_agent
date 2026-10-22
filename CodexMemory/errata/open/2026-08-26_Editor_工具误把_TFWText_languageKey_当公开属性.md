# Editor 工具误把 TFWText languageKey 当公开属性

- 日期：2026-08-26
- 现象：FrostCraftingFeatureInstaller 编译报 CS1061：TFWText 不存在公开 languageKey
- 根因：TFWText 仅公开只读 LanguageKey，实际 languageKey 是 private SerializedField，不能直接赋值
- 处理：先赋 fallback text，再用 SerializedObject.FindProperty('languageKey') 写入本地化键并 ApplyModifiedPropertiesWithoutUndo
- 状态：已修正
