# Unity离线Editor编译不能并列引用facade与运行时模块

- 日期：2026-11-24
- 现象：Builder离线编译MenuItem重复定义，随后Image同名方法遮住枚举类型
- 根因：沿用Unity rsp已含Editor API facade，又追加CoreModule；helper方法名与Image类型同名
- 处理：保留rsp现有引用；枚举写完整UnityEngine.UI.Image.Type.Sliced
- 状态：已修正
