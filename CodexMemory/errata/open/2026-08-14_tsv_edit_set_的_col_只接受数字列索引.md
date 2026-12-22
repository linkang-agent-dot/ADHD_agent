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

- 再犯 2026-08-28：调整X3翻译单元格时将文件路径放在set子命令前，argparse直接退出

- 再犯 2026-08-28：对 X3 TSV 调 tsv_edit.py set 时给 --col MailID，argparse 报 invalid int value

- 再犯 2026-08-31：tsv_edit.py返回invalid choice query

- 再犯 2026-09-01：按 --field/--value 调用时报缺少 --col/--old/--new，配置未写入

- 再犯 2026-09-01：set子命令的 --col 需要整数列号，却传了 ItemID/ItemNum 字段名。

- 再犯 2026-09-07：直接用正则 ^[0-9] 读取 Hero__Hero.tsv 并按固定列号转 int，遇到多行表头/文本行报转换错误并得出错误分组统计
