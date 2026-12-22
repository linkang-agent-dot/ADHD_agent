# 非TTY git commit钩子弹交互后stdin已关闭

- 日期：2026-08-26
- 现象：commit hook询问自动转码，exec返回session后write_stdin发送n失败，提示stdin closed
- 根因：非TTY提交无法可靠响应钩子交互，命令进程已退出但工具仍返回session片段
- 处理：后续先按hook报告离线转码并重新暂存，避免依赖交互；提交前预跑视频策略或使用明确非交互路径
- 状态：已修正

- 再犯 2026-11-12：批准V7c原片7.58Mbps触发6Mbps策略询问，exec stdin已关闭无法答n

- 再犯 2026-11-19：读取部署文档后对已经结束的浏览诊断session再次write_stdin，工具返回Unknown process id；无产物变动

- 再犯 2026-11-20：已读取完成并关闭的session20892再次write_stdin报Unknown process id，后续同exec脚本未执行

- 再犯 2026-11-20：恢复工具会话后write_stdin返回Unknown process id，原取回命令输出不可恢复

- 再犯 2026-11-20：df最后提交仍在exec session进行时开始编译，源码tree冻结到上一提交，输入核验发现缺最新23行
