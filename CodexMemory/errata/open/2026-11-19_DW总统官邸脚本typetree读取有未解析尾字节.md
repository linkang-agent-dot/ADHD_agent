# DW总统官邸脚本typetree读取有未解析尾字节

- 日期：2026-11-19
- 现象：复核原world六个MonoBehaviour时出现Expected to read 36 bytes but only read 32 bytes。
- 根因：原脚本没有完整类型布局，UnityPy通用typetree不能把脚本负证据读全。
- 处理：保留未确定，按组件逐个记录读取错误，不关闭严格读取后推静态；待原类型或运行时证据。
- 状态：已修正
