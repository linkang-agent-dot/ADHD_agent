# MemorialCard导表单测漏加table_exporter根路径

- 日期：2026-08-13
- 现象：python -m unittest 导入 memorialcardlevel_def 时，FieldTypes 导入 Const 失败
- 根因：测试仅加入 def 和 export_types 两个目录，漏掉 Const.py 所在的 Tools/table_exporter 根目录
- 处理：测试启动时同时加入 table_exporter 根目录，再原命令重跑
- 状态：已修正

- 再犯 2026-08-13：补齐 table_exporter 根路径后，单测导入 memorialcardlevel_def 触发 FieldTypes 与 Utils/TableData 的循环初始化

- 再犯 2026-08-13：直接读取 Tools/table_exporter/def/dialogue_def.py，但仓内无该文件，命令失败

- 再犯 2026-08-14：定点搜索 Tools/table_exporter/export_types/Const.py 报路径不存在

- 再犯 2026-11-05：只读导表器规则时误读table_exporter根下RowObjTransform.py导致路径不存在

- 再犯 2026-11-06：读取table_exporter根下battlepassscorereward_def.py不存在

- 再犯 2026-11-09：root工作目录内python -c导入token_value_basis报ModuleNotFoundError，模块实际在tools目录。

- 再犯 2026-11-25：M4读取actvmonstermonopolycfg_def.py失败，该表使用通用schema导出，没有同名独立def
