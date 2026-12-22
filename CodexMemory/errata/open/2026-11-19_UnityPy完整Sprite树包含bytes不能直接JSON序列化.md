# UnityPy完整Sprite树包含bytes不能直接JSON序列化

- 日期：2026-11-19
- 现象：打印Sprite原typetree时JSON序列化m_VertexData字节失败。
- 根因：诊断输出未限制到需要的rect/pivot/像素密度字段。
- 处理：只选Sprite几何元数据，二进制顶点数据不回显、不序列化。
- 状态：已修正

- 再犯 2026-11-19：直接json.dumps完整Unity typetree，m_VertexData.m_DataSize为bytes报TypeError。
