# Unity Prefab重复字段补丁误命中根节点

- 日期：2026-08-27
- 现象：只想上移billboard时，缺少对象上下文的apply_patch命中了prefab首个同名m_LocalPosition字段，短暂改到根节点。
- 根因：Unity YAML中多个Transform含完全相同的m_LocalPosition行，补丁只按单行匹配，未携带m_GameObject/fileID上下文。
- 处理：立即恢复根节点为0，并用m_GameObject fileID上下文精确修改billboard为Y=1；今后Prefab重复字段补丁必须带唯一对象上下文并以git diff复核。
- 状态：已修正
