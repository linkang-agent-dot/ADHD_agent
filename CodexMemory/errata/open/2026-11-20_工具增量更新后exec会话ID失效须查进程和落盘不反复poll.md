# 工具增量更新后exec会话ID失效须查进程和落盘不反复poll

- 日期：2026-11-20
- 现象：219原根扫描返回session98710，工具增量更新后write_stdin报Unknown process id
- 根因：执行器会话句柄已失效，不代表脚本结果或当前进程状态
- 处理：按精确脚本名查进程并检查最终结构化文件/部分计数；有完整产物直接吸收，无进程无完整产物才幂等重跑落日志
- 状态：已修正

- 再犯 2026-11-20：摘要保留编码session84274，恢复轮询返回Unknown process id

- 再犯 2026-11-20：恢复摘要后83598和19542会话已关闭，write_stdin返回Unknown process id；导出候选与GIF实际已完整落盘。

- 再犯 2026-11-24：读取了摘要猜出的源码或脚本路径，且一次轮询已结束exec会话，产生路径不存在和Unknown process id

- 再犯 2026-11-25：提交已被后续push成功证实结束，仍对旧commit exec id调用write_stdin返回Unknown process id，导致同批后续MR更新没有执行

- 再犯 2026-11-25：R6调用write_stdin时误用了已经结束的63966和未在工具返回中确认的68178，返回Unknown process id。

- 再犯 2026-11-25：R6中对已结束63966和未存在68178调用write_stdin，工具返回Unknown process id。
