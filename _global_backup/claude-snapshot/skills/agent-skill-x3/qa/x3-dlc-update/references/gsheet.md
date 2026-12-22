# 发布表读写（Google Sheets）

## 🔴 读写一律用 `scripts/gsheet_rest.py`（2026-09-20 起）

```python
from gsheet_rest import read, write, write_release_row, append_revision, set_wrap_cols
rows = read("X3_2026!A80:H90")
write_release_row(87, [...8 列...])          # 发布表一行，自动补 F/G/H 换行
append_revision([...7 列...])                # Revision log 追加，自动补换行 + 批次交替上色
```

⚠️ **不要用 `gsheet_mcp.py` 的 `read_range` / `append_rows`** —— 那两个走 mcporter `--stdio` 转发，
本机实测会撞 GBK 解码错误直接抛 `RuntimeError`（连错误内容都读不出来）。实际发布时一直靠临时写
REST 脚本绕过去，2026-09-20 固化成 `gsheet_rest.py`。

`gsheet_mcp.py` **仍在用的部分**（`gsheet_rest` 内部复用它，别删）：
`_access_token()` OAuth、`sheets_batch_update()`、`format_filled_rows()` 上色、`SHEET_IDS`、`SSID`、批次色常量。
它的 server 目录默认 `D:\cursor\googlesheet\...`，换机时在本 skill `.env` 设
`X3_DLC_GSHEET_SERVER_CWD` 覆盖——与 `reauth_gsheet.py` **共用同一个值**
（`invalid_grant` 重授权那步靠它找 credentials.json），见 SKILL.md「Secrets」节。
**仅向 `X3_回退log` / `X3_Revision log` append 后调 `format_filled_rows(SHEET_IDS[页签], 起始行, 结束行, 列数, bg_hex=...)`；`X3_2026` 发布内容行不设批次底色**——
给新行加全边框 + 批次底色 + 日期列左对齐（append 会继承上一行格式，曾出现整行深底白字；
边框/对齐 MCP 无工具，该函数直调 Sheets REST，对 Google 直连偶发断连已内置重试）。
**两个 log 页签的批次底色规范（2026-07-20 定稿）**：每个发布批次的行块交替 `BATCH_BLUE`(#E3F2FD) / `BATCH_ORANGE`(#FFF3E0)
——先读表看上一批次是什么色，新批次用另一个。
通知内容(G列=更新内容)从 `X3_2026` 页签当次发布行读取。
⚠️ 表是 X2&X3 共用的，`X2_*` 页签绝对不碰。gws CLI / CSV 导出 / claude-in-chrome 三条通道均不可用（详见 config `gsheet._note`）。

## ⚠️ X3_2026 页签禁用 `append_rows`（2026-08-14 实证误写 Row 1）

该页签 **Row 1 是空行**（真表头在 Row 2/3），
`append_rows('X3_2026!A1',...)` 会把新行填进空的 Row 1 而不是表末尾（返回 range 显示 `A1:G1` 即中招）。
正确做法：先 `read` 找到末行号，用 `write` / `write_release_row` 精确写 `A<n>:H<n>`。误写 Row 1 的修复 = **清空该行内容还原**
（写空串覆盖），**不要删行**——删行整表上移会破坏他人按行号的引用。回退log/Revision log 表头在 Row 1、无此坑，append 可用。

## ⚠️ append 后必须用返回的实际落行号，不能预算行号（2026-08-14 实证）

同事可能并发插行——当天 Revision log
预计落 40 实落 42（李映荷中途插了 40~41 两行），按预算行号上色刷到了同事的行。规范：`gsheet_rest.append_revision` 使用 Sheets append API 返回的
`updatedRange` 取实际行号，读回确认后才格式化；上色前重读相邻行确认批次边界。

## 通道报 `invalid_grant` 时（2026-08-06 实证）

`gsheet_mcp.py` 全部读写返回 `Failed to read range: invalid_grant`，
直连 Google 换 token 拿到 `{"error":"invalid_grant","error_description":"Token has been expired or revoked."}`
= token.json 的 refresh_token 被撤销/过期。**不是用法坏了，是凭据要重授权**。
跑 `python scripts/reauth_gsheet.py` → 把打印的授权 URL 发给用户点一下（浏览器）→ 脚本自动接 code 换新 refresh_token 写回 token.json（旧文件自动备份 .bak-*）并自证。
比官方 `npm run setup`（终端交互式、需粘授权码）更适合本 harness。credentials.json（client `884507790220-...`，project jira-3303）不用重配。


## ⚠️ 新建行不继承格式，写完必须补自动换行（2026-09-20 实证）

`writeSpreadsheet` / REST `values.update` **只写值不写格式**。改已有行时能继承那一行原有的格式，
但**新建的行没有格式可继承**，会落成默认的 `OVERFLOW_CELL`——长内容横向溢出、被右边的列挡住看不全。

当天实证：X3_2026 新建 Row 87，F 列「iOS 主包（a3.appstore）—— 0.10.3834（仅 iOS 主包；本次不打俄罗斯包…）」
被 G 列挡掉后半句；同表 R80~R86 全是 `WRAP`，只有新建的 R87 是 `OVERFLOW_CELL`。

**用 `gsheet_rest.py` 的封装，别自己拼 write**：
- `write_release_row(n, [...8 列...])` —— 写 X3_2026 一行，自动补 F/G/H 换行
- `append_revision([...7 列...])` —— 追加 Revision log，自动补 D/G 换行 + 批次交替上色
- 手写时至少跟一句 `set_wrap_cols(页签名)`（整列设，以后新增行自动带上）

需要换行的列：`X3_2026` → F/G/H；`X3_Revision log` → D/G；`X3_回退log` → D~H。
