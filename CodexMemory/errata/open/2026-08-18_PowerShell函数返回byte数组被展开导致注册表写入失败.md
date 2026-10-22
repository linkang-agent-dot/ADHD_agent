# PowerShell函数返回byte数组被展开导致注册表写入失败

- 日期：2026-08-18
- 现象：RegistryKey.SetValue Binary收到object[]，两个最近项目值未能覆盖
- 根因：PowerShell函数return自动枚举byte[]元素
- 处理：不经函数返回，直接把Encoding.GetBytes结果赋给显式byte[]变量后写入
- 状态：已修正
