# 按裸tab拆TXT元数据漏掉CSV引号包裹字段

- 日期：2026-10-30
- 现象：本案补语言dry-run覆盖断言报只覆盖9键，AO/Item/Rank的TXT列识别为空；尚未写配置。
- 根因：TXT元数据单元格含CSV引号，raw split后startswith TXT_不能识别。
- 处理：源配置覆盖分析改用csv.reader解析metadata，实际写入仍按字节仅改单字段。完整27键与空字段边界断言通过后才允许apply。
- 状态：已修正

- 再犯 2026-11-04：本轮错误码只读复核脚本多一个右括号未执行
