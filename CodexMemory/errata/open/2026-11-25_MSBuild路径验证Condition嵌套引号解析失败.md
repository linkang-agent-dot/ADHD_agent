# MSBuild路径验证Condition嵌套引号解析失败

- 日期：2026-11-25
- 现象：Protocol独立项目路径守卫报MSB4092无法解析GetFullPath内嵌参数
- 根因：Condition字符串内直接嵌套带单引号的property function
- 处理：先在PropertyGroup计算绝对路径，再让Condition只比较展开属性
- 状态：已修正
