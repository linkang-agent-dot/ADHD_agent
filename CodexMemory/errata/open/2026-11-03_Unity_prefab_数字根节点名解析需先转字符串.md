# Unity prefab 数字根节点名解析需先转字符串

- 日期：2026-11-03
- 现象：只读解析P2老虎机21201666 prefab时YAML把m_Name数字当int，路径拼接报can only concatenate str not int。
- 根因：PyYAML会自动把无引号纯数字m_Name解析为int，解析器假设名称恒为str。
- 处理：路径生成统一str(m_Name)，同时stripped RectTransform须沿PrefabInstance.m_TransformParent与m_Name覆盖解析父链；本轮已读出完整main布局。
- 状态：已修正

- 再犯 2026-11-12：批量导出图鉴prefab遇到m_Name纯数字，路径拼接TypeError。
