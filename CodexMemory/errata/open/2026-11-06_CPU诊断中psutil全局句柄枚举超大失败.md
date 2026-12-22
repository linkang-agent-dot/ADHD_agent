# CPU诊断中psutil全局句柄枚举超大失败

- 日期：2026-11-06
- 现象：调用psutil.Process.open_files时抛出SystemExtendedHandleInformation buffer too big，诊断脚本中断
- 根因：Windows全局句柄枚举缓冲区超限；捕获psutil.Error不能覆盖RuntimeError
- 处理：CPU排查改用进程CPU与IO计数和父链，不再枚举open_files；可选诊断捕获普通Exception并降级
- 状态：已修正

- 再犯 2026-11-06：结束find后依据psutil的100百分比声称仍满载；一版逐进程采样还出现超过100百分比
