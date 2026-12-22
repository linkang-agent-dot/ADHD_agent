# 服务器热更发布留痕（Google Sheets + 钉钉）

Step 0 检查通道 → Step 1 一次确认并预登记 → 按原流程热更 → Step 8 更新实际结果 → Step 9 发群消息。
只改本流程不触发热更、写实表或发群消息；实际执行须对应用户已授权的那一轮热更。

## 通道与记录位置

复用同仓 `qa/x3-dlc-update` 的配置、OAuth、Sheets REST 和钉钉机器人，不另抄凭据：

- Google Sheets：DLC 配置的「X2&X3版本发布」文档，独立页签 **`X3_服务器热更`**。客户端发布表只记前端的约定继续保留，不写 `X3_2026` / `X3_Revision log` / `X3_回退log`，不碰 `X2_*`。
- 登记：本 skill 的 `scripts/record-release.py`，调用 DLC 的 `gsheet_rest.py` / `gsheet_mcp.py` 的 OAuth、读取与格式函数。仅新增服务器页签时可 append；返回实际落行号后回读，不按预计行号上色。
- 钉钉：DLC 的 `scripts/notify-dlc.js` + `config.json` 的正式发布群、已有 @ 名单。正文必须包含机器人关键词 `entrance`，见下方模板。可选 `.env` 覆盖 webhook 时先核群，不能默认仍是正式群。
- 本轮 JSON、登记回执、通知预览和发送回执放当前任务证据目录，记录路径即可，不能夹带 token、cookie 或 webhook。脚本不改 `.x3_hotfix_state.json`，也不把表格状态当热更门禁结果。

`<DLC_DIR>` 指同仓 `qa/x3-dlc-update`，`<SKILL_DIR>` 指 `server/x3-svr-hotfix`。

## Step 0 / Step 1：确认并预登记

先运行只读预检：

```bash
python <SKILL_DIR>/scripts/record-release.py --check
```

OAuth 失效先跑 DLC 的 `scripts/reauth_gsheet.py`；换机的凭据目录使用 DLC 已有的 `X3_DLC_GSHEET_SERVER_CWD` 配置。
预检不创建页签、不写值、不发消息。它只证明可读，实际写权限仍以 `--apply` 结果为准。

**凭据从哪来**：该目录需要两个文件。
- `credentials.json`：GCP 项目 `jira-3303` 下 OAuth 客户端（client `884507790220-...`）的应用级文件，不含个人令牌。缺这个文件时，向已经跑通 `qa/x3-dlc-update` 表格登记的同事或 `jira-3303` 项目管理员索取。操作人自己没有该 GCP 项目的权限，在控制台下载不到。
- `token.json`：每人用自己的 Google 账号授权生成，不要拷别人的。放好 credentials.json 后运行 `reauth_gsheet.py` 生成，授权账号须有该表的编辑权限。

2026-11-03 gold 实例：本机目录里只有一个内容为空的 `token.json`，没有 `credentials.json`，`--check` 失败。

**备用路径（没有 API 凭据，或本轮来不及补凭据）**：在已登录 Google 的浏览器里直接写表。没有凭据时必须走这条路径，不能只把登记标成待补；浏览器也写不进才算登记失败。

- 写入（浏览器自动化）：
  1. 切页签：对 tab 元素依次派发 `mousedown` / `mouseup` / `click`。
  2. 定位单元格：在名称框 `#t-name-box` 输入 A1 地址后按 Enter。
  3. 写值：向 `#waffle-rich-text-editor` 派发合成的 `ClipboardEvent('paste')`，DataTransfer 里放整行 TSV。
- 回读：用 `https://docs.google.com/spreadsheets/d/<SSID>/gviz/tq?tqx=out:csv&gid=<页签 gid>` 拉 CSV 逐列比对（`X3_服务器热更` 页签 gid=`1900875412`）。回读一致即视为登记完成。
- 代价：只写进了值，批次底色和自动换行都没有。最终汇报写明「格式待补」；之后由有凭据的人用同一份 JSON、同一 `batch_id` 再跑一次 `--apply`，脚本会按批次号更新原行并补上格式。前提是浏览器写入的环境、原版本、目标版本三列（C/F/G）与 JSON 逐字一致，否则脚本拒绝覆盖。所以粘贴的 TSV 要从同一份 JSON 生成。
- 行号以回读为准，不按预计行号写；写前先按批次号查一遍表，避免重复插行。按批次号查只能防重复，看不出中间的空档。
- **定位下一行**：逐格查 `gviz/tq?...&range=A{n}:B{n}`，找到最后一条记录之后的第一个空行，并确认它的上一行就是最后一条记录。不能用整页 CSV 的 `split('\n')` 行数（「更新内容」「验证结论」单元格带换行，行数偏大），也不能用 range 查询返回的行数（gviz 会压掉中间的空行，`A1:B100` 只返回有值的行）。2026-11-17 实例：按 CSV 行数写到第 92 行，正确位置是第 45 行，留下 47 行空档。
- **报失败不代表没执行**：每次写入或菜单动作之后，都先按单元格回读确认结果，再决定要不要重试。wmux 报 `not_clickable`、零尺寸 `.goog-menuitem` 的 DOM 点击看似没反应，Sheets 实际都可能已经执行。删行、插行不幂等，绝不能凭报错直接重点。2026-11-17 实例：「删除第 45–91 行」被执行两次，误删了上移的 3 条记录，撤销也没恢复。
- **写错或误删的恢复**：不用整表「还原此版本」，那样会冲掉别人在其它页签的修改。做法：版本历史 → 目标版本 ⋮ → Make a copy（不勾共享）→ 从副本读出原值 → 粘回原表对应行 → 把副本移到回收站。同源 fetch 读私有副本的 gviz 必须带 `authuser=0`，否则返回 ACCESS_DENIED（共享原表不受影响）。粘回去的是纯值，底色、换行、行高都会丢，归入上面的「格式待补」。

Step 1 的改动确认中同时展示登记草稿和下方通知模板，确认操作人和通知范围。
不要套用客户端 DLC 默认负责人，也不要仅凭共享构建账号猜真人。用户确认后，按本轮 `plan` 的 `ts` 生成固定批次号 `env-plan.ts`；从同仓 `.x3_hotfix_state.json` 的目标环境读取，不能重新用当前时间造批次号。
同环境热更继续遵守原有串行约定，同一批次不可并发登记。

将以下结构填为本轮实际内容，保存为 `release-trace.json`（示意值执行前替换）：

```json
{
  "batch_id": "gold-<本轮plan.ts>",
  "time": "<本次更新时间，ISO 8601，含+08:00时区>",
  "env": "gold",
  "operator": "<实际操作人>",
  "scope": "计划：PlayService 全部在线非审核服；Map/Center 未动",
  "base": "<C_prev，确实未知写UNKNOWN>",
  "head": "<实际构建C_new完整commit>",
  "build_release": "构建#<history-id>；释放未执行",
  "content": "<Step 1已确认的本波更新摘要，可含JIRA单号/配置表名>",
  "status": "待执行",
  "verification": "未执行",
  "evidence": "<本轮计划与后续验证证据目录>"
}
```

表格 A~L 依次对应：批次号、更新时间、环境、操作人、实际服务/服范围、原版本、目标版本、构建/释放工作流、更新内容、状态、验证结论、证据/关联批次。只保留追溯关键信息，完整日志放证据目录，不抄入单元格。

```bash
# 离线预览，交给用户与 Step 1 的改动范围一并确认
python <SKILL_DIR>/scripts/record-release.py --file <证据目录>/release-trace.json
# 用户已确认、plan 已登记后执行，释放前完成预登记
python <SKILL_DIR>/scripts/record-release.py --file <证据目录>/release-trace.json --apply
```

首次 `--apply` 在服务器页签不存在时创建并写表头；同名页签列结构不匹配则停止，不改已有表头。
批次不存在才 append，重复执行按批次号更新原行，批次色蓝/橙交替；发现同批次已有多行则停止核实。
输出实际行号、A1 区间与行链接，保存为登记回执。不要因为不在本机 state 就覆盖历史行。

## Step 8：更新实际结果

Step 7 收尾完成后更新 JSON 的时间、范围、构建/释放工作流、状态、验证和证据，再用原 `batch_id` 跑一次 `--apply`。

- 成功：试水 `verify`、1/5/10 分钟观察、`verify-all` 覆盖率与收尾检查都有对应证据；定向热更写实际目标及单服验证，不套全服结果。
- 实际范围：列出试水服、全服成功数/应更数、审核服豁免和失败/未更名单；多服务分别写结果，不能用 Play 成功代替 Map/Center。
- 状态可用：`待执行` / `执行中` / `成功` / `失败` / `部分完成` / `已中止` / `已回滚` / `回滚失败`。有未核实项就写明，不能预填成功。
- 中途失败或 ABORT：保留已释放/已 reload 的实际范围，照样更新记录并发对应结果消息，不为补表继续不该做的热更。
- 回滚：原行记录失败与回滚去向；重新 plan 的回滚使用新批次，相互引用，不抹掉原始失败记录。

`--apply` 回读一致且格式处理完成才返回 0；写入后超时或格式失败也可能已有记录，下次先按批次号查表，再补写同一行。网络请求不会自动重试 append。并发插行导致回读不符时停止核实，不能按旧行号盲写。

## Step 9：发送钉钉群结果通知

从表格回读本轮的更新摘要，保持与登记一致。走浏览器备用路径写入时，行链接用回读确认的行号拼 `.../edit#gid=<gid>&range=A<n>:L<n>`;gid 取浏览器地址栏里该页签的实际值(当前 `1900875412`,页签删除重建后会变)。
API 和浏览器都写不进时，使用已确认的本轮 JSON 并明确“表格待补”，不能编造行链接。
Kadmin「代码Md5」通知发生在释放阶段，此处另发实际热更结果。

成功模板（仅在验证与收尾通过后使用）：

```text
✅【X3 Gold】服务器热更成功
批次：<batch_id>
范围：PlayService <实际目标与成功数/应更数>；Map/Center 未动
版本：<C_prev短hash> → <C_new短hash>
验证：试水<服ID>通过；1/5/10分钟观察通过；全服覆盖<实测结果>；收尾检查通过
登记：<Google Sheets实际行链接>
本次未操作客户端 entrance。

更新内容：
<服务器记录的更新摘要原文>
```

失败/部分完成/中止/回滚时改标题与验证块，说明实际影响范围、停止原因与后续处理，不能残留“成功”或“全服通过”。
机器人关键词以“本次未操作客户端 entrance”这句真实范围说明满足，禁止沿用默认“dlc更新成功”标题或让脚本自动补成“entrance已生效”。若同轮也包含客户端发布，按实际情况改写并保留关键词。

```bash
# --versions 装上方范围/版本/验证/登记块，--content 取表格的更新摘要原文
# MSYS_NO_PATHCONV=1 不能省：参数里带 https:// 时，Git Bash 会把整个参数按路径转换，\n 变成 /n，脚本就不认了
MSYS_NO_PATHCONV=1 node <DLC_DIR>/scripts/notify-dlc.js --env gold \
  --title "✅【X3 Gold】服务器热更成功" \
  --versions "批次：<batch_id>\n范围：<实际范围>\n版本：<base> → <head>\n验证：<实际验证>\n登记：<行链接>\n本次未操作客户端 entrance。" \
  --content "<表格更新摘要原文>"
# 把全文作为进度报告展示；Step 1 已授权本轮登记与通知，不另等一次确认
# 原样运行上一条命令并追加 --send，保存完整响应
```

复用通知脚本已有的预览戳记，不绕过它；实际内容有改动就重新预览。不把正式群作为自测目标，离线验证使用 `--self-test` 或 stub。
预览与实际发送都使用 text 格式，不夹 markdown。发送响应明确 `errcode=0` 才记录为已通知；机器人拒绝可修正后重试，超时等结果不明先核群消息，避免重复 @。

**最终汇报**：热更实际结果 + Google Sheets 行链接 + 钉钉发送时间/`errcode=0` 回执位置。任一留痕失败写“热更结果为……；登记/通知待补……”，不把热更重新执行一遍来修复留痕。
