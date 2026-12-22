# Unity Prefab重复字段补丁误命中根节点

- 日期：2026-08-27
- 现象：只想上移billboard时，缺少对象上下文的apply_patch命中了prefab首个同名m_LocalPosition字段，短暂改到根节点。
- 根因：Unity YAML中多个Transform含完全相同的m_LocalPosition行，补丁只按单行匹配，未携带m_GameObject/fileID上下文。
- 处理：立即恢复根节点为0，并用m_GameObject fileID上下文精确修改billboard为Y=1；今后Prefab重复字段补丁必须带唯一对象上下文并以git diff复核。
- 状态：已修正

- 再犯 2026-08-28：期望修改 Bottom 的 HorizontalLayoutGroup，却因补丁上下文只有 m_Name/m_Padding，命中了文件更靠前的另一个组件；运行时一直读到0

- 再犯 2026-10-29：每日礼包金砖图标以为在 bg/goldstrick，实为 bg/title/goldstrick，导致黑金底栏刷新空引用

- 再犯 2026-11-05：GUI静态排查脚本把stripped RectTransform当完整记录，缺m_GameObject时触发NoneType。
