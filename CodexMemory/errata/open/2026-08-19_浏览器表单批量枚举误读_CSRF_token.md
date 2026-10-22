# 浏览器表单批量枚举误读 CSRF token

- 日期：2026-08-19
- 现象：为确认 MR 目标分支，批量读取 form input 时把隐藏的 authenticity_token 一并输出到工具结果。
- 根因：未按字段名白名单读取，只做了数量截断。
- 处理：后续浏览器表单状态只查询明确白名单字段，禁止枚举 hidden/token/password 输入；该 token 不复用、不外传。
- 状态：已修正
