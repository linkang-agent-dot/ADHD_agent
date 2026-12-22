# GitLab MR create returned empty PowerShell object

- 日期：2026-08-31
- 现象：MR create command exited zero but all formatted MR fields were empty.
- 根因：PowerShell response handling did not prove whether the GET or POST returned a concrete MR object.
- 处理：Query GitLab by exact source and target and inspect raw JSON/status before retrying creation; never infer creation from exit code.
- 状态：已修正

- 再犯 2026-11-20：POST创建后GET diffs短暂为空，1文件断言失败
