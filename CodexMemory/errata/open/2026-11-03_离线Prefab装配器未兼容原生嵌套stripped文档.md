# 离线Prefab装配器未兼容原生嵌套stripped文档

- 日期：2026-11-03
- 现象：将原生UIConfirmPopup作为基底时，stripped GameObject不含m_Name导致解析报错。
- 根因：此前仅在无nested实例的六页原型验证，错误假定全部GameObject和RectTransform字段完整。
- 处理：保留stripped头和原PrefabInstance完整字节内容，跳过其不可解析名字；只编辑普通完整节点。随后独立核引用与嵌套实例完整性。
- 状态：已修正

- 再犯 2026-11-03：R5 inspection解析器假设每个224块都有m_GameObject，遇到stripped引用块报错

- 再犯 2026-11-20：导出原界面标题尺寸时，对stripped矩形强读m_GameObject字段报空

- 再犯 2026-11-25：内联parser在UIItemReceive的stripped块取m_Name时报None

- 再犯 2026-11-25：审计V7Prize时按整行19列硬断言失败，实际语言表头定义16语，行末还有8个空列；初读UnityYAML时也遇到stripped对象没有m_Name字段
