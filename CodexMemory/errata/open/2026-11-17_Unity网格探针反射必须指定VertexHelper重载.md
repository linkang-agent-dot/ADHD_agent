# Unity网格探针反射必须指定VertexHelper重载

- 日期：2026-11-17
- 现象：实机验收探针GetMethod OnPopulateMesh抛AmbiguousMatchException，录屏前停止。
- 根因：MaskableGraphic基类还有Mesh重载，只用名称和BindingFlags匹配不唯一。
- 处理：指定VertexHelper参数类型准确选择重载，保留失败证据runtime-v1后新建v2继续；未改产品代码。
- 状态：已修正
