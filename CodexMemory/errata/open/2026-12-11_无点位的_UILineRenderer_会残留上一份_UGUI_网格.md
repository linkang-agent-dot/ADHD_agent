# 无点位的 UILineRenderer 会残留上一份 UGUI 网格

- 日期：2026-12-11
- 现象：十日充值签到零进度时滚到 Day6，资源和 Day10 文案正常却出现一排方块。禁 Day10 仍有；禁航线后消失。
- 根因：Unity UI Extensions 2.2.7 的 UILineRenderer 只在点或段非空时清 VertexHelper，启用空 RouteDone 会复用同批上一个控件的字形顶点。
- 处理：Prefab 默认禁用空 RouteDone，运行时只有至少两个点才启用同一个原生组件；比较 Day6 的零进度图和已进入红线路段，不改通用包。
- 状态：已修正
