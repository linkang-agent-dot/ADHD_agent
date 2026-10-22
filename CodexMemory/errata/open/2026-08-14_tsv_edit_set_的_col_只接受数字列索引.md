# tsv_edit set 的 --col 只接受数字列索引

- 日期：2026-08-14
- 现象：按字段名传 PreviewFace2ResourcePath，argparse 报 invalid int value
- 根因：set 子命令 help 未标注类型，仍按字段名假设；show 已给出数字索引却未使用
- 处理：依据 show 输出使用 --col 11/12，并继续用 --old 断言空值后再落写
- 状态：已修正

- 再犯 2026-08-19：在配置仓根目录执行 ExportTable.py --help，脚本忽略参数并按错误相对路径读取 C:\tsv 后退出

- 再犯 2026-08-20：tsv_edit set 明确要求--col但未注意argparse类型为int，传入DK_HeadIcon等字段名导致三次参数错误

- 再犯 2026-08-21：tsv_edit.py set 的 --col 传入 TimeController/BaseActvID 后报 invalid int value

- 再犯 2026-08-27：show --id 5304302 5304311 报unrecognized arguments

- 再犯 2026-08-27：调用 tsv_edit.py set 时使用了不存在的 --field，工具要求 --col，两个 dry-run 失败。

- 再犯 2026-08-27：节日分支改价时，首次set已实际落盘，随后又调用不存在的--apply导致参数错误。
