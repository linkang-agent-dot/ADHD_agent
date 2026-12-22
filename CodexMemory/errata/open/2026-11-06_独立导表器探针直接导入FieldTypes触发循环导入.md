# 独立导表器探针直接导入FieldTypes触发循环导入

- 日期：2026-11-06
- 现象：FieldTypes→Utils→ExcelReader→FieldDef→FieldTypes半初始化ImportError，未修改配置
- 根因：绕过官方ExportTable入口直接加载内部converter模块，破坏官方初始化顺序
- 处理：按已跑通导表脚本先设本人WT cwd和X3_CLIENT_ROOT并import ExportTable，再从已初始化的FieldTypes/RowObjTransform调用原函数，不复制自造转换器
- 状态：已修正
