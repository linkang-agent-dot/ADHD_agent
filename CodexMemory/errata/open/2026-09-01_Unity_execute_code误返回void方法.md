# Unity execute_code误返回void方法

- 日期：2026-09-01
- 现象：return OpenCrafting(...) 编译失败，void 不能转 object
- 根因：未先确认测试桥方法返回类型
- 处理：先调用 void 方法，再 return 固定字符串
- 状态：已修正
