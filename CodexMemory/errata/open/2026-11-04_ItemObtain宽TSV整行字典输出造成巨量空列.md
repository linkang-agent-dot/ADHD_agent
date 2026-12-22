# ItemObtain宽TSV整行字典输出造成巨量空列

- 日期：2026-11-04
- 现象：只读查询ItemObtain三行时完整dict包含逾16000空列，工具输出被截断
- 根因：未按所需英文字段或非空字段裁剪宽表输出
- 处理：改为只输出ID、ObtainType、Value、FunctionUnlockID等指定字段；源证据JSON仅保存非空字段；未写项目仓库
- 状态：已修正

- 再犯 2026-11-24：打印ItemObtain dict包含上万空列，输出被严重截断。
