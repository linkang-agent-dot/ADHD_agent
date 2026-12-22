# 原始Prefab追动画时不应顺带解析未知MonoBehaviour

- 日期：2026-11-17
- 现象：第三方Prefab中未还原脚本的typetree长度36与已读32不一致，阻断Animator追踪
- 根因：遍历所有组件时无差别读自定义脚本，动画链路并不需要该脚本字段
- 处理：保留组件类型和源对象ID，仅解析所需Transform、Animator、Animation、粒子、TrailRenderer；不放宽原生类长度校验
- 状态：已修正
