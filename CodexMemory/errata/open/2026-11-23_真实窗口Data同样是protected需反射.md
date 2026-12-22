# 真实窗口Data同样是protected需反射

- 日期：2026-11-23
- 现象：案例脚本EXTRA读取u.Data，与刚读取的真实UIBaseGeneric保护级别冲突
- 根因：旧替身公开Data假设也带入真实UI测试脚本
- 处理：改为真实protected Data反射Getter；不再直接访问外部UI.Data。修正后重新实录，初次失败保留
- 状态：已修正
