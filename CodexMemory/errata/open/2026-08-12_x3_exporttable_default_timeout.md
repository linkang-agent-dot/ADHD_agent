# X3 全表本地导出不能沿用 120 秒默认超时

- 日期：2026-08-12
- 任务：赛米拉 85 号纪念卡剧情配置校验
- 现象：`Tools/table_exporter/ExportTable.py` 超过 120 秒后被 shell timeout 终止，未取得终态证据。
- 根因：全表导出耗时高于通用命令超时，开跑前未按历史耗时设置长超时。
- 处理：确认无残留进程后，使用更长超时重新执行并等待明确 exit code；不把超时当作配置失败。
- 状态：已修正

- 再犯 2026-08-14：GenCSharp.py直接运行时缺少Tools/table_exporter/CfgProtoTextEx.cs并在复制阶段失败

- 再犯 2026-08-14：从配置仓根目录执行 python Tools\\table_exporter\\ExportTable.py，脚本把输入解析成 C:\\tsv 并立即退出。

- 再犯 2026-08-19：在gdconfig根目录直接运行python ExportTable.py，文件不存在

- 再犯 2026-08-20：scripts\sync_xlsx_tsv.py被解析到Tools\table_exporter\scripts并不存在
