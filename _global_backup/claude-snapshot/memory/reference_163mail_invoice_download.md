---
name: reference_163mail_invoice_download
description: "用浏览器批量下载 163 邮箱发票附件的链路与坑(接口取邮件列表/附件,浏览器下载没落盘,本机接收被拦)"
metadata:
  node_type: memory
  type: reference
  originSessionId: db6677f2-1bb0-4433-a017-097b7c59a6e1
  modified: 2026-12-02T10:27:50.859Z
---

2026-12-02 下高德打车发票（Claude in Chrome）：

- 用户邮箱是 mail.163.com（网易邮箱6.0），Chrome Default 配置已登录；高德发票邮件发件人 itinerary@ridesharing.amap.com，每封 4 个附件：发票.pdf / 发票.xml / 发票.ofd / 行程单.pdf。
- 页面内 JS（sid 从 location 取，别把带 sid 的值输出，会被工具拦成 `[BLOCKED: Cookie/query string data]`）：
  - 搜邮件：POST `/js6/s?sid=..&func=mbox:searchMessages`，body `var=<XML>`（JSON 报 FR_INVALID_REQUEST），条件 subject contains「高德打车电子发票」，fids=[1]，返回 mid 列表(按日期倒序)。
  - 取日期：`func=mbox:getMessageInfos`，XML `<array name="ids">`，读 receivedDate。
  - 取附件：GET `/js6/read/readdata.jsp?sid&mid&part=N&mode=download`（part 3-6），文件名在 content-disposition，MIME encoded-word 需解码。
- ☠坑：第一次下载会在浏览器里弹「允许下载」的确认，自动化截图看不到这个框，表现为文件不落盘。用户点了「允许」之后，点「下载」和 blob `<a download>`（间隔 500ms）都能正常落到 Downloads。之前怀疑是 FDM 拦截，已排除。卡住时先让用户看浏览器有没有弹出允许框。
- ☠坑：一封邮件可能合并多张发票（12-01 22:02 那封有 16 张发票 + 16 张行程单，附件编号排到 p50 以上）。不能只扫 part 2-9，要一直扫到连续 6 个编号为空才停。收尾按「发票数 = 行程单数」和发票合计金额核对。
- 结果（12-01~12-02）：14 封邮件，发票 30 张 + 行程单 30 张，合计 ¥1111.87（18:25、18:27 各补开了 1 张），文件名加了「收信时间_」前缀。
- 用户补开发票时：页面刷新后 window 变量会丢，重新搜最新 5 封，按 receivedDate 晚于上次最后一封来筛新邮件，下载后移进同一个文件夹，再重算张数和金额。
- ☠坑：页面 fetch `http://127.0.0.1` 自建接收服务会被 Chrome 的本机网络访问限制拦下（Failed to fetch），这条路不通。
- 目标目录约定：`C:\Users\linkang\Downloads\打车发票_<起>_至_<止>\`（Downloads 是指向 E:\C盘搬迁\home\Downloads 的链接）。
