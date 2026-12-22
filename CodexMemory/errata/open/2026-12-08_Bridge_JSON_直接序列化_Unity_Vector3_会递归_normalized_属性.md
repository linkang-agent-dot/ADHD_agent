# Bridge JSON 直接序列化 Unity Vector3 会递归 normalized 属性

- 日期：2026-12-08
- 现象：Picker readiness probe 直接输出 panel.localScale 触发 JsonSerializationException 自递归
- 根因：UnityEngine.Vector3 公共计算属性 normalized 返回 Vector3，Newtonsoft 默认序列化会继续追自身
- 处理：只读输出所需的 scaleX、scaleY 标量，纯读错误不当产品故障
- 状态：已修正
