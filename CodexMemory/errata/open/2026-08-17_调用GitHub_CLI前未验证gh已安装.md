# 调用GitHub_CLI前未验证gh已安装

- 日期：2026-08-17
- 任务：诊断GitHub推送链路
- 现象：直接调用gh auth status，但本机未安装或PATH无gh，命令报not recognized。
- 根因：把可选CLI当成环境必备，没有先Get-Command gh。
- 处理：后续先Get-Command验证；本轮改用Git原生命令和Windows凭据助手。
- 状态：已修正

- 再犯 2026-11-20：Get-Command awm及两条awm命令均找不到

- 再犯 2026-11-20：恢复监控时误用awm job status，CLI报unknown command，未影响已提交作业
