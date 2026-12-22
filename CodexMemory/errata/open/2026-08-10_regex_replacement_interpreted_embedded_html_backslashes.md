# 正则替换字符串误解析内嵌 HTML 反斜杠

- 日期：2026-08-10
- 任务：批量把甘特图的 9 张缩略图替换为高清 data URI，并补入海妖形态图。
- 现象：重组 iframe `srcdoc` 时 `re.subn(..., replacement_string, ...)` 报 `bad escape \\s`；错误发生在最终写盘前，目标 HTML 未被改写。
- 根因：replacement string 包含完整页面脚本与反斜杠，Python 正则引擎把其中 `\\s` 等内容当成替换模板转义。
- 处理：改用 `re.subn(pattern, lambda _: replacement, ...)`，让完整 HTML 作为字面值返回；以后大段 HTML/base64/脚本替换禁用直接 replacement string。
- 状态：open

- 再犯 2026-11-19：只读LA清单诊断的raw string路径末尾反斜杠转义了引号，报unterminated string literal
