---
aliases: [google-workspace-cli, gws, gsheet-replace, branch-diff]
tags: [kind/skill, domain/配置换皮, proj/通用, year/2026-04]
---

# GSheet 工具集

## 一、Google Workspace CLI（gws）
**路径**：`.cursor/skills/google-workspace-cli/`
**触发**：`gsheet` `gws` `读gsheet` `写gsheet` `Google表格` `Google Drive`

统一 CLI 工具，支持：
- **Sheets** — 读写 Google 表格
- **Docs** — 创建/编辑 Google 文档
- **Drive** — 文件管理/上传
- **Forms** — 表单操作
- **Keep** — 笔记管理
- **Slides** — 演示文稿

### gws 子技能一览

| 子技能 | 路径 | 功能 |
|--------|------|------|
| gws-shared | `.cursor/skills/gws-shared/` | 认证、全局参数、输出格式 |
| gws-sheets | `.cursor/skills/gws-sheets/` | Sheets v4 全功能 |
| gws-sheets-read | `.cursor/skills/gws-sheets-read/` | 读取范围 |
| gws-sheets-append | `.cursor/skills/gws-sheets-append/` | 追加行 |
| gws-docs | `.cursor/skills/gws-docs/` | Docs API |
| gws-docs-write | `.cursor/skills/gws-docs-write/` | 追加文本 |
| gws-drive | `.cursor/skills/gws-drive/` | Drive v3 |
| gws-drive-upload | `.cursor/skills/gws-drive-upload/` | 上传文件 |
| gws-forms | `.cursor/skills/gws-forms/` | Forms API |
| gws-keep | `.cursor/skills/gws-keep/` | Keep API |
| gws-slides | `.cursor/skills/gws-slides/` | Slides API |

---

## 二、GSheet 批量替换（gsheet-config-replace）
**路径**：`.cursor/skills/gsheet-config-replace/`
**触发**：`批量替换` `ID替换` `配置替换` `gsheet replace`

在 GSheet 配置表内做精确字符串替换（含 JSON 内的 ID 替换），支持 dry-run 预览。

### 脚本
- `scripts/gsheet_replace.py` — 替换主脚本

---

## 三、分支差异对比（branch-diff-gsheet）
**路径**：`.cursor/skills/branch-diff-gsheet/`
**触发**：`分支差异` `差异汇总` `对比分支` `diff到表格`

对比 `x2gdconf` 两个分支的 `fo/config` 差异，生成带颜色标注的 Google Sheet。

### 脚本
- `scripts/create_diff_sheet.py` — 差异生成脚本

## 补充：memory 并入（2026-12-01 清理）

> 以下原在 memory `reference_gsheet_toolkit.md`。**任何 GSheet 读写先用统一工具 `gsheet_utils.py`，别现写一次性脚本**。

- 统一工具：`C:\ADHD_agent\scripts\gsheet_utils.py`（与 gws_stdin.js 同目录）。库用法：`import sys; sys.path.insert(0, r'C:\ADHD_agent\scripts'); import gsheet_utils as gs`。
- 函数：`list_tabs(SID)` / `get_values(SID,'页签','A1:K90')` / `dump_tabs(SID,[('页签','A1:I90')],out)`（写 UTF-8 文件避乱码）/ `find_row_by_value(SID,'页签','B','某项')`（★按内容定位行号，改格前用，别手算）/ `update_cell` / `update_range(SID,'页签','A48:K64',rows2d)` / `append_rows_safe` / `backup_tab(SID,'页签')`（→`_bak_MMDD_页签`，写前必做）/ `delete_rows(SID,'页签',[(218,227),(2,139)])`（闭区间自动从后往前）/ `ensure_grid(SID,'页签',rows=72,cols=11)` / `add_tab(sid,tab,rows=1000,cols=26)`（幂等）/ `create_spreadsheet('表标题',tabs=[...])`→(id,url)。
- 命令行只读：`python C:\ADHD_agent\scripts\gsheet_utils.py tabs <SID>`；`... dump <SID> "<页签>!A1:K90" [out.txt]`。
- 封装的 5 个坑：①传输走 node + gws_stdin.js（stdin 传 payload），不用 gws.cmd（`<>` 被 CMD 当重定向毁 JSON）②raw stdout 本身是 UTF-8，乱码只在 print 到控制台，读结果写文件看 ③读用 single get 不用 batchGet（中文页签名被序列化破坏报 "Unable to parse range"）④改格用 find_row_by_value 定位 ⑤写禁 append INSERT_ROWS；删行从后往前；写前 backup_tab。
- ☠`update_range` 返回 False 就是整块没落地，**必须检查返回值**。两种独立失败：①任一行列数 > A1 范围列数（范围列数取 `max(len(r) for r in rows)`，别写死；手动补齐 `['']*(负数)=[]` 不会截断）②单批行数过多（1500+ 行整块失败，**300 行/批**稳，写完 `get_values` 回读首/末行校验）。
- ☠往不存在的页签写 = 整块失败（`ensure_grid`/`update_range` 都不建页签）。标准写法：`assert gs.add_tab(SID, tab, ...)` → `ensure_grid` → 分批 `update_range`（每批检查返回值）。
- ☠追加内容别用 `get_values` 返回的行数当最后一行：API 裁尾部空行，且 A 列为空的行会让返回提前截断（09-02 64 行内容只返回 41 行，追加压掉用户刚改的 44~64 行）。正确：整块读 `A1:H400` 从后往前找整行全空的最后一行，或直接写新页签。
- 批量写：读整行→内存改→一次 `update_range` 整行写回，别逐格 `update_cell`（每格一次 node 启动，几百格要数分钟，后台跑会随 turn 结束被杀）。`backup_tab` 别放在可能重跑的脚本里反复调。
- 旧工具 `.cursor\skills\gsheet-config-replace\scripts\gsheet_utils.py`（gws.cmd + 只有写）仅 gsheet-config-replace skill 还在用；新场景一律用新版。
