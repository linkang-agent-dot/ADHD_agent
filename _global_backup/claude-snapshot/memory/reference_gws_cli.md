---
name: reference_gws_cli
description: GWS CLI（Google Workspace CLI）本机安装路径/项目ID/账号、读GSheet入口脚本、Token过期(401)重授权流程
metadata: 
  node_type: memory
  type: reference
  originSessionId: 6662964b-398d-4bbb-a4b2-089beb425648
  modified: 2026-09-23T06:33:47.934Z
---

# GWS CLI（Google Workspace CLI）

## 基本信息
- 安装路径：`C:\Users\linkang\AppData\Roaming\npm\gws`
- GCP 项目 ID：`calm-repeater-489707-n1`
- 授权账号：linkang@nibirutech.com

## 读 GSheet
- 入口：`node C:\ADHD_agent\scripts\gws_stdin.js`
- 交互授权已发起、任务要自动续跑时：`python C:\ADHD_agent\scripts\wait_gws_auth.py --timeout 600 --interval 3`。脚本用只读 Sheets metadata 请求轮询；401 继续等待，凭证恢复 exit 0，其他错误 exit 1，超时 exit 2。不要再要求用户授权后额外回复“好了”。

## 按文件名搜 Drive（找"某个策划案在哪"）
服务名是 `drive` 不是 `files`（2026-09-23 写错一次报 Unknown service）。PowerShell 里用 hashtable 转 JSON 传 `--params`，含中文也不会被 CMD 毁：
```powershell
$q=@{q="name contains '运动会' and trashed = false"; fields="files(id,name,mimeType,modifiedTime,owners(displayName),webViewLink)"; pageSize=50; supportsAllDrives=$true; includeItemsFromAllDrives=$true; corpora='allDrives'} | ConvertTo-Json -Compress
gws drive files list --params $q --format json
```
列页签：`gws sheets spreadsheets get --params (@{spreadsheetId=$id; fields='properties.title,sheets.properties(title,sheetId,gridProperties(rowCount,columnCount))'}|ConvertTo-Json -Compress)`；读内容仍走 `gsheet_utils.get_values`。

## Markdown → Google 文档（用户要"弄成谷歌文档看看"时走这条，2026-09-23 实证）
两步，不用 pandoc/docx：
1. 原样上传 md（不带 mimeType 转换，直接转会 400 Bad Request）：
   `gws drive files create --params (@{uploadType='multipart';fields='id,webViewLink'}|ConvertTo-Json -Compress) --json (@{name='x.md'}|ConvertTo-Json -Compress) --upload <md路径>`
2. 用 **copy 转格式**：`gws drive files copy --params (@{fileId=<上一步id>;fields='id,webViewLink'}|ConvertTo-Json -Compress) --json (@{name='文档名';mimeType='application/vnd.google-apps.document'}|ConvertTo-Json -Compress)`
   → 标题层级（#/##/### → H1/H2/H3）、表格、粗体全部保留（2.8 万字/31 张表实测无损）。
3. 转完 `gws drive files delete` 删中间 md。☠ `files delete` 会在 cwd 落一个 0 字节 `download.html`，删掉。
验结构：`gws docs documents get --params (@{documentId=<id>;fields='title,body.content(paragraph(paragraphStyle.namedStyleType),table(rows,columns))'}|ConvertTo-Json -Compress)` 统计 HEADING_x / table 数。

## Token 过期（401）重授权
1. 跑 `gws auth login -s sheets,drive`
2. `cat` 日志抓出授权 URL，**贴给用户手点**（不会自动弹浏览器）。
- ⚠️ **该命令是交互 TUI**：即使传了 `-s`，仍会停在「Select OAuth scopes」确认页等回车——后台/重定向跑会**永久挂死、连 URL 都不吐**（2026-07-08 实摔）。无头正确姿势：`cmd /c "echo. | gws auth login -s sheets,drive > log 2>&1"`（管道回车确认默认全选 scope），几秒后 log 里就有授权 URL。挂死的旧 gws 进程要先 `Stop-Process` 再重跑（端口/锁）。
- ☠ **Claude Code 的 Bash 工具里别用 `cmd /c`**（2026-09-16 实摔）：scratchpad 路径形如 `C:/Users/.../claude/C--Users-linkang/...`，cmd 把 `/C--Users-linkang` 当成命令行开关，结果重定向失效、直接开出交互式 cmd 挂住 120s。正确姿势用 **PowerShell 工具**：
  `Start-Process cmd.exe -ArgumentList "/c echo. | gws auth login -s sheets,drive > `"$log`" 2>&1" -WindowStyle Hidden` + `Start-Sleep 10` + `Get-Content $log`，10 秒内就能拿到授权 URL 贴给用户。
- 401 的暴露层级：`gsheet_utils.run_gws` 失败**静默返 None**（list_tabs 返空列表不报错）——读表返回空先用 `gs._call(...)` 看 rc/text，401 invalid_grant 就走重授权，别误判成表没权限。

## 相关指针
- GSheet 读写统一工具（读/写/删/备份全封装，优先用）：`KB\运营skill\Skills-游戏配置\GSheet工具集.md`
- gws.cmd 角括号传参失败坑（改用 node+run-gws.js）：[[feedback_atomic_write_and_escape_pitfalls]]
- gws 读中文后 stdout 是 GBK 导致搜索失败坑（用行号范围读）：[[feedback_atomic_write_and_escape_pitfalls]]

## OAuth回调页面报错但已成功（2026-11-06）

本机localhost回调页可能显示ERR_CONNECTION_REFUSED，而`auth login`日志已有`Authentication successful`且凭证已保存。先用`gsheet_utils._call`做目标Sheet metadata真实只读验证，再判成败；不要只凭浏览器错误页重复授权。实证：P2美元锚表11_Lt3X-HPcuS9U9VQKbYMHDJkB7ROwXw5Xpgi5uMkwk恢复读取4124行，见KB\产出-数值设计\X3_11月黑五节日\钓鱼优化_数值_20261105\sources\p2\value_anchor_20261106_authorized.json。

- Google Forms 读回答/关表：`gws auth login -s sheets,drive,forms` 实际只发 drive+sheets scope（forms 被忽略），但 drive scope 已够 `forms.responses.list` 和 `forms.setPublishSettings`（2026-11-17 皮肤调研问卷实证，见 [[project_x3_closed_cases_index]]）。
