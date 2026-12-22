# CollectCard R5 品质色 switch 缺目标类型触发 CS8506

- 日期：2026-12-04
- 现象：Unity 编译报告 new Color32 与 Color 分支的 var switch 表达式没有最佳类型
- 根因：Color32 与 Color 双向隐式转换，var 无法为表达式选择目标类型
- 处理：显式声明 Color tone 后重新请求后台原生 Editor 编译
- 状态：已修正
