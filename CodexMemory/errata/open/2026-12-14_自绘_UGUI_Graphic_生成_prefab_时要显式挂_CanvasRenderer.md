# 自绘 UGUI Graphic 生成 prefab 时要显式挂 CanvasRenderer

- 日期：2026-12-14
- 现象：圣诞炮击 Stage 3 第一批实机里靶环、水花和准星全不可见，自绘层的 CanvasRenderer.GetMesh 报 MissingComponentException
- 根因：UGUI prefab 生成器仅 AddComponent 自绘 MaskableGraphic，未为 Effects 和 Sight 节点显式创建 CanvasRenderer
- 处理：生成器先添加 CanvasRenderer 再挂自绘 Graphic，第二批实机确认红色靶环、准星和海面水线出现
- 状态：已修正
