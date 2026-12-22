# 跨盘依赖硬链接失败后PowerShell仍继续提交AWM

- 日期：2026-11-20
- 现象：E盘wheel缓存向D盘输入硬链接报WinError17；同一PowerShell命令继续提交编码作业。编码实际passed，但输入未携带依赖锁定证明，使用worker现有依赖。
- 根因：跨卷不能硬链接，且未在依赖步骤和提交步骤之间检查退出码。
- 处理：D包装helper跨盘wheels改copyfile；后续准备与提交分工具调用并核exit_code。当前作业保留原输入，以passed日志和实际GIF核验记录使用worker环境依赖，不伪补冻结输入。
- 状态：已修正
