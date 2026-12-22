# Unity布局导出直接序列化Vector触发normalized自引用

- 日期：2026-10-31
- 现象：Newtonsoft序列化RectTransform中Vector2时normalized无限递归，返回Self referencing loop；List直接return则只显示类型名
- 根因：没有把Unity struct投影成JSON基础数组
- 处理：统一导出float数组/字符串/布尔/普通字典，List先显式JSON序列化；实际父链与layout导出后inspect通过
- 状态：已修正

- 再犯 2026-11-09：标题原生渲染已保存PNG，但直接序列化Vector2.normalized产生Json循环引用异常
