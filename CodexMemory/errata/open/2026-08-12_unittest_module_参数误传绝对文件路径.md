# unittest module 参数误传绝对文件路径

- 日期：2026-08-12
- 现象：python -m unittest 传 Windows 绝对文件路径触发 ValueError Empty module name
- 根因：unittest CLI 将参数按模块名解析而非脚本路径
- 处理：直接执行测试脚本，或在测试目录用 discover/module 名运行
- 状态：已修正
