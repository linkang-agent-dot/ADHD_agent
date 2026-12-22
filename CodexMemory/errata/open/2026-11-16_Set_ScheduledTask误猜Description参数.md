# Set-ScheduledTask误猜Description参数

- 日期：2026-11-16
- 现象：更新黑五任务说明时报无Description参数
- 根因：把任务属性误当Set-ScheduledTask命名参数，未先查语法
- 处理：先Get-Command核验InputObject签名，修改任务对象Description再回写
- 状态：已修正
